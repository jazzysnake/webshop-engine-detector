import asyncio
from dataclasses import dataclass, field

from webshop_tech_detector.models import (
    ClassificationPolicy,
    DetectorId,
    Evidence,
    FetchErrorKind,
    FetchResult,
    MatchScope,
    ScanTarget,
    ScoringPolicy,
    Engine,
)
from webshop_tech_detector.scanner.scan_targets import scan_targets, scan_targets_from_csv


@dataclass
class FakeFetchClient:
    results_by_domain: dict[str, FetchResult]
    calls: list[str] = field(default_factory=list)

    async def fetch_homepage(self, target: ScanTarget) -> FetchResult:
        self.calls.append(target.domain)
        return self.results_by_domain[target.domain]


@dataclass
class FakeDetector:
    detector_id: DetectorId
    emitted_evidence: tuple[Evidence, ...]
    calls: list[tuple[str, DetectorId]]

    def detect(self, ctx) -> list[Evidence]:
        self.calls.append((ctx.result.target.domain, self.detector_id))
        return list(self.emitted_evidence)


def test_scan_targets_from_csv_orchestrates_pipeline_and_collapses_detector_ids(tmp_path) -> None:
    csv_path = tmp_path / "targets.csv"
    csv_path.write_text("domain\nexample.com\n", encoding="utf-8")

    target = ScanTarget("example.com")
    fetch_result = FetchResult(
        target=target,
        requested_url="https://example.com",
        final_url="https://example.com/",
        status_code=200,
        body="<html></html>",
    )
    fetch_client = FakeFetchClient({target.domain: fetch_result})
    detector_calls: list[tuple[str, DetectorId]] = []
    repeated_meta_evidence = Evidence(
        detector_id=DetectorId.SHOPIFY_META_TAG,
        scope=MatchScope.META_TAGS,
        summary="Shopify meta tag present",
        value="id=shopify-digital-wallet",
    )
    detectors = (
        FakeDetector(
            detector_id=DetectorId.SHOPIFY_META_TAG,
            emitted_evidence=(repeated_meta_evidence, repeated_meta_evidence),
            calls=detector_calls,
        ),
        FakeDetector(
            detector_id=DetectorId.SHOPIFY_SCRIPT_TAG,
            emitted_evidence=(
                Evidence(
                    detector_id=DetectorId.SHOPIFY_SCRIPT_TAG,
                    scope=MatchScope.DOM,
                    summary="Shopify script tag present",
                    value="script#shopify-features",
                ),
            ),
            calls=detector_calls,
        ),
    )
    scoring_policy = ScoringPolicy(
        detector_weights={DetectorId.SHOPIFY_META_TAG: 4, DetectorId.SHOPIFY_SCRIPT_TAG: 3},
        combo_bonuses={frozenset({DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG}): 1},
        max_scores={engine: 10 for engine in Engine},
    )
    classification_policy = ClassificationPolicy(threshold=0.7, min_margin=0.2)

    results = asyncio.run(
        scan_targets_from_csv(
            csv_path,
            fetch_client=fetch_client,
            detectors=detectors,
            scoring_policy=scoring_policy,
            classification_policy=classification_policy,
        )
    )

    assert fetch_client.calls == ["example.com"]
    assert detector_calls == [
        ("example.com", DetectorId.SHOPIFY_META_TAG),
        ("example.com", DetectorId.SHOPIFY_SCRIPT_TAG),
    ]

    result = results[0]
    assert result.target == target
    assert len(result.evidence) == 3
    assert result.fired_detector_ids == frozenset(
        {DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG}
    )
    assert result.classification.is_valid is True
    assert result.classification.engine is Engine.SHOPIFY
    assert result.scores[0].raw_score == 8.0
    assert result.scores[0].normalized_score == 0.8


def test_scan_targets_returns_invalid_result_for_fetch_failure() -> None:
    target = ScanTarget("timeout.example")
    fetch_result = FetchResult(
        target=target,
        requested_url="https://timeout.example",
        error_kind=FetchErrorKind.TIMEOUT,
        error="timed out",
    )
    fetch_client = FakeFetchClient({target.domain: fetch_result})

    results = asyncio.run(scan_targets([target], fetch_client=fetch_client, detectors=()))

    result = results[0]
    assert result.fetch_result.error_kind is FetchErrorKind.TIMEOUT
    assert result.evidence == ()
    assert result.fired_detector_ids == frozenset()
    assert result.classification.is_valid is False
    assert result.classification.engine is None
    assert all(score.raw_score == 0.0 for score in result.scores)


def test_scan_targets_end_to_end_with_real_detectors_and_default_policies() -> None:
    target = ScanTarget("shop.example")
    html = """
    <html>
      <head>
        <meta id="shopify-digital-wallet" />
        <script id="shopify-features" type="application/json">{"shop":"demo"}</script>
        <script src="/cdn/shopifycloud/app.js"></script>
        <script>
          Shopify.shop = "demo-store.myshopify.com";
          var __st = { page_type: "index" };
        </script>
      </head>
      <body></body>
    </html>
    """
    fetch_result = FetchResult(
        target=target,
        requested_url="https://shop.example",
        final_url="https://shop.example/",
        status_code=200,
        headers={"powered-by": "Shopify"},
        cookies={"_shopify_y": "cookie-value"},
        body=html,
    )
    fetch_client = FakeFetchClient({target.domain: fetch_result})

    results = asyncio.run(scan_targets([target], fetch_client=fetch_client))

    result = results[0]
    assert result.classification.is_valid is True
    assert result.classification.engine is Engine.SHOPIFY
    assert result.scores[0].engine is Engine.SHOPIFY
    assert DetectorId.SHOPIFY_BACKEND_IDENTITY in result.fired_detector_ids
    assert DetectorId.SHOPIFY_META_TAG in result.fired_detector_ids
    assert DetectorId.SHOPIFY_SCRIPT_TAG in result.fired_detector_ids


def test_scan_targets_classifies_offerman_style_woocommerce_homepage_as_valid() -> None:
    target = ScanTarget("offermanwoodshop.com")
    html = """
    <html>
      <head>
        <link rel="stylesheet" href="https://offermanwoodshop.com/wp-content/plugins/woocommerce/assets/client/blocks/wc-blocks.css?ver=wc-10.4.3" />
        <script>
          var wc_add_to_cart_params = {"wc_ajax_url":"/?wc-ajax=%%endpoint%%"};
          var woocommerce_params = {"ajax_url":"/wp-admin/admin-ajax.php","wc_ajax_url":"/?wc-ajax=%%endpoint%%"};
        </script>
        <script src="https://offermanwoodshop.com/wp-content/plugins/woocommerce/assets/js/frontend/woocommerce.min.js?ver=10.4.3"></script>
      </head>
      <body class="home wp-theme-something woocommerce-no-js">
        <a href="/cart/">Cart</a>
      </body>
    </html>
    """
    fetch_result = FetchResult(
        target=target,
        requested_url="https://offermanwoodshop.com",
        final_url="https://offermanwoodshop.com",
        status_code=200,
        body=html,
    )
    fetch_client = FakeFetchClient({target.domain: fetch_result})

    results = asyncio.run(scan_targets([target], fetch_client=fetch_client))

    result = results[0]
    assert DetectorId.WOOCOMMERCE_ASSET_PATH in result.fired_detector_ids
    assert DetectorId.WOOCOMMERCE_JS_GLOBAL in result.fired_detector_ids
    assert DetectorId.WOOCOMMERCE_ROUTE_PATTERN in result.fired_detector_ids
    assert DetectorId.WOOCOMMERCE_DOM_MARKER in result.fired_detector_ids
    assert result.classification.is_valid is True
    assert result.classification.engine is Engine.WOOCOMMERCE
