import re

import pytest

BeautifulSoup = pytest.importorskip("bs4").BeautifulSoup

from webshop_tech_detector.detectors import (
    AssetHostDetector,
    AssetPathDetector,
    CookieNameDetector,
    DomSelectorDetector,
    HeaderContainsDetector,
    MetaTagDetector,
    MetaTagRule,
    RegexScopeDetector,
)
from webshop_tech_detector.models import DetectionContext, DetectorId, FetchResult, MatchScope, ScanTarget


def _context(
    *,
    headers: dict[str, str] | None = None,
    cookies: dict[str, str] | None = None,
    html_raw: str | None = None,
    inline_js: tuple[str, ...] = (),
    meta_tags: tuple[dict[str, str], ...] = (),
    script_srcs: tuple[str, ...] = (),
    link_hrefs: tuple[str, ...] = (),
    final_url: str = "https://example.com/",
    dom: object | None = None,
) -> DetectionContext:
    return DetectionContext(
        result=FetchResult(
            target=ScanTarget("example.com"),
            requested_url="https://example.com",
            final_url=final_url,
            status_code=200,
            body=html_raw,
        ),
        headers=headers or {},
        cookies=cookies or {},
        html_raw=html_raw,
        inline_js=inline_js,
        meta_tags=meta_tags,
        script_srcs=script_srcs,
        link_hrefs=link_hrefs,
        final_url=final_url,
        dom=dom,
    )


def test_cookie_name_detector_matches_only_configured_cookie_names() -> None:
    detector = CookieNameDetector(
        detector_id=DetectorId.UNAS_COOKIE,
        cookie_names=frozenset({"UnasID", "UnasServiceProxyID"}),
        summary_template="Cookie present: {cookie}",
    )

    evidence = detector.detect(_context(cookies={"UnasID": "abc", "session": "x"}))

    assert [item.value for item in evidence] == ["UnasID"]
    assert evidence[0].scope is MatchScope.COOKIES
    assert detector.detect(_context(cookies={"unasid": "abc"})) == []


def test_header_contains_detector_can_require_multiple_fragments() -> None:
    detector = HeaderContainsDetector(
        detector_id=DetectorId.SHOPRENTER_HEADER,
        header_name="vary",
        value_fragments=("Currency", "Language", "device"),
        summary="Shoprenter vary header present",
        match_all_fragments=True,
    )

    positive = detector.detect(
        _context(headers={"vary": "Currency,Language,CustomerGroup,device"})
    )
    negative = detector.detect(_context(headers={"vary": "Accept-Encoding,Language"}))

    assert len(positive) == 1
    assert positive[0].value == "Currency,Language,CustomerGroup,device"
    assert negative == []


def test_regex_scope_detector_matches_supported_scope_and_deduplicates_values() -> None:
    detector = RegexScopeDetector(
        detector_id=DetectorId.SHOPIFY_BACKEND_IDENTITY,
        scope=MatchScope.INLINE_JS,
        patterns=(re.compile(r'Shopify\.shop\s*=\s*"[^"]+\.myshopify\.com"'),),
        summary="Shopify backend identity present",
    )

    evidence = detector.detect(
        _context(
            inline_js=(
                'Shopify.shop = "demo.myshopify.com";',
                'Shopify.shop = "demo.myshopify.com";',
            )
        )
    )

    assert [item.value for item in evidence] == ['Shopify.shop = "demo.myshopify.com"']


def test_regex_scope_detector_required_substrings_reduce_overlap_risk() -> None:
    detector = RegexScopeDetector(
        detector_id=DetectorId.SHOPRENTER_ROUTE_PATTERN,
        scope=MatchScope.HTML_RAW,
        patterns=(re.compile(r"index\.php\?route=[^\"'\s<]+"),),
        summary="Route pattern present",
        required_substrings=("ShopRenter",),
    )

    assert detector.detect(_context(html_raw='<a href="index.php?route=product/search">Search</a>')) == []
    assert detector.detect(
        _context(html_raw='ShopRenter<a href="index.php?route=product/search">Search</a>')
    )


def test_meta_tag_detector_matches_rule_attributes_only() -> None:
    detector = MetaTagDetector(
        detector_id=DetectorId.WOOCOMMERCE_META_TAG,
        rules=(
            MetaTagRule(
                summary="Woo meta",
                attributes={
                    "name": re.compile(r"^generator$", re.IGNORECASE),
                    "content": re.compile(r"WooCommerce", re.IGNORECASE),
                },
            ),
        ),
    )

    positive = detector.detect(
        _context(meta_tags=({"name": "generator", "content": "WooCommerce 9.4.2"},))
    )
    negative = detector.detect(
        _context(meta_tags=({"name": "generator", "content": "WordPress 6.8"},))
    )

    assert len(positive) == 1
    assert positive[0].value == "name=generator, content=WooCommerce 9.4.2"
    assert negative == []


def test_asset_detectors_distinguish_host_and_path_signals() -> None:
    host_detector = AssetHostDetector(
        detector_id=DetectorId.SHOPRENTER_ASSET_HOST,
        host_suffixes=("cdn.shoprenter.hu",),
        summary="Shoprenter CDN host present",
    )
    path_detector = AssetPathDetector(
        detector_id=DetectorId.SHOPIFY_ASSET_PATH,
        path_patterns=(re.compile(r"/cdn/shopifycloud/"),),
        summary="Shopify asset path present",
    )

    context = _context(
        script_srcs=("https://store.cdn.shoprenter.hu/web/compiled/js/base.js",),
        link_hrefs=("https://cdn.example.com/cdn/shopifycloud/storefront.js",),
    )

    host_evidence = host_detector.detect(context)
    path_evidence = path_detector.detect(context)

    assert [item.value for item in host_evidence] == ["store.cdn.shoprenter.hu"]
    assert [item.value for item in path_evidence] == ["/cdn/shopifycloud/"]


def test_dom_selector_detector_matches_css_selectors_against_dom() -> None:
    detector = DomSelectorDetector(
        detector_id=DetectorId.WOOCOMMERCE_DOM_MARKER,
        selectors=(".woocommerce-shop", ".product.type-product"),
        summary_template="DOM marker present: {selector}",
    )
    soup = BeautifulSoup(
        '<body class="woocommerce-shop"><li class="product type-product"></li></body>',
        "html.parser",
    )

    evidence = detector.detect(_context(dom=soup))

    assert [item.value for item in evidence] == [".woocommerce-shop", ".product.type-product"]
    assert detector.detect(_context(dom=BeautifulSoup("<html></html>", "html.parser"))) == []
