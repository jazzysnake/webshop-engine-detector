from webshop_tech_detector.models import (
    DetectionContext,
    DetectorId,
    DetectorType,
    Engine,
    Evidence,
    FetchResult,
    MatchScope,
    ScanTarget,
)


def test_detector_id_exposes_engine_and_detector_type() -> None:
    detector_id = DetectorId.SHOPIFY_META_TAG

    assert detector_id.engine is Engine.SHOPIFY
    assert detector_id.detector_type is DetectorType.META_TAG


def test_evidence_derives_engine_and_detector_type_from_detector_id() -> None:
    evidence = Evidence(
        detector_id=DetectorId.WOOCOMMERCE_JS_GLOBAL,
        scope=MatchScope.INLINE_JS,
        summary="  Found WooCommerce global  ",
        value="wc_add_to_cart_params",
    )

    assert evidence.summary == "Found WooCommerce global"
    assert evidence.engine is Engine.WOOCOMMERCE
    assert evidence.detector_type is DetectorType.JS_GLOBAL


def test_detection_context_defaults_to_fetch_result_values_and_copies_inputs() -> None:
    header_source = {"server": "cloudflare"}
    cookie_source = {"session": "abc123"}
    meta_source = ({"name": "generator", "content": "Shopify"},)
    fetch_result = FetchResult(
        target=ScanTarget("example.com"),
        requested_url="https://example.com",
        final_url="https://www.example.com",
        status_code=200,
        headers=header_source,
        body="<html></html>",
    )

    context = DetectionContext(
        result=fetch_result,
        headers=header_source,
        cookies=cookie_source,
        inline_js=["window.Shopify = {}"],
        meta_tags=meta_source,
        script_srcs=["/cdn/shopifycloud/app.js"],
        link_hrefs=["/products/widget"],
    )

    header_source["server"] = "nginx"
    cookie_source["session"] = "mutated"

    assert context.final_url == "https://www.example.com"
    assert context.html_raw == "<html></html>"
    assert context.headers["server"] == "cloudflare"
    assert context.cookies["session"] == "abc123"
    assert context.inline_js == ("window.Shopify = {}",)
    assert context.meta_tags[0]["name"] == "generator"


def test_evidence_rejects_blank_summary() -> None:
    try:
        Evidence(
            detector_id=DetectorId.SHOPIFY_HEADER,
            scope=MatchScope.HEADERS,
            summary="   ",
        )
    except ValueError as exc:
        assert "summary" in str(exc)
    else:
        raise AssertionError("Expected blank evidence summary to be rejected.")
