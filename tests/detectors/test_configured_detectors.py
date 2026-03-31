import pytest

BeautifulSoup = pytest.importorskip("bs4").BeautifulSoup

from webshop_tech_detector.detectors import DETECTORS, DETECTORS_BY_ID, DETECTOR_ENGINES, DETECTOR_METADATA
from webshop_tech_detector.detectors.registry import (
    OPENCART_ASSET_PATH_DETECTOR,
    OPENCART_COOKIE_DETECTOR,
    OPENCART_DOM_MARKER_DETECTOR,
    OPENCART_ROUTE_PATTERN_DETECTOR,
    SHOPIFY_ASSET_PATH_DETECTOR,
    SHOPIFY_BACKEND_IDENTITY_DETECTOR,
    SHOPIFY_COOKIE_DETECTOR,
    SHOPIFY_HEADER_DETECTOR,
    SHOPIFY_HTML_PATTERN_DETECTOR,
    SHOPIFY_META_TAG_DETECTOR,
    SHOPIFY_SCRIPT_TAG_DETECTOR,
    SHOPRENTER_ASSET_HOST_DETECTOR,
    SHOPRENTER_ASSET_PATH_DETECTOR,
    SHOPRENTER_BACKEND_IDENTITY_DETECTOR,
    SHOPRENTER_HEADER_DETECTOR,
    SHOPRENTER_JS_GLOBAL_DETECTOR,
    SHOPRENTER_ROUTE_PATTERN_DETECTOR,
    UNAS_ASSET_PATH_DETECTOR,
    UNAS_COOKIE_DETECTOR,
    UNAS_DOM_MARKER_DETECTOR,
    UNAS_HTML_PATTERN_DETECTOR,
    UNAS_JS_GLOBAL_DETECTOR,
    UNAS_ROUTE_PATTERN_DETECTOR,
    WOOCOMMERCE_ASSET_PATH_DETECTOR,
    WOOCOMMERCE_DOM_MARKER_DETECTOR,
    WOOCOMMERCE_JS_GLOBAL_DETECTOR,
    WOOCOMMERCE_META_TAG_DETECTOR,
    WOOCOMMERCE_ROUTE_PATTERN_DETECTOR,
)
from webshop_tech_detector.models import DetectionContext, DetectorId, FetchResult, ScanTarget


def _context(
    *,
    headers: dict[str, str] | None = None,
    cookies: dict[str, str] | None = None,
    html_raw: str | None = None,
    inline_js: tuple[str, ...] = (),
    meta_tags: tuple[dict[str, str], ...] = (),
    script_srcs: tuple[str, ...] = (),
    link_hrefs: tuple[str, ...] = (),
    dom: object | None = None,
) -> DetectionContext:
    return DetectionContext(
        result=FetchResult(
            target=ScanTarget("example.com"),
            requested_url="https://example.com",
            final_url="https://example.com/",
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
        dom=dom,
    )


def test_registry_is_explicit_and_metadata_covers_all_detector_ids() -> None:
    assert len(DETECTORS) == len(DetectorId)
    assert set(DETECTORS_BY_ID) == set(DetectorId)
    assert set(DETECTOR_METADATA) == set(DetectorId)
    assert set(DETECTOR_ENGINES) == set(DetectorId)


def test_unas_configured_detectors_match_strong_and_supporting_signals() -> None:
    context = _context(
        cookies={"UnasID": "abc123"},
        inline_js=('var UNAS = UNAS || {}; UNAS.shop = { id: 1 };',),
        script_srcs=("https://example.com/!common_packages/jquery/common.js",),
        link_hrefs=("https://example.com/temp/shop_69091_245aa49b530e2fff22726a1263b63735.css",),
        html_raw='<!-- UnasElement {type:editor} --><a href="/shop_search.php">Search</a>',
        dom=BeautifulSoup('<div id="ud_shop_start" class="page_shop_start"></div>', "html.parser"),
    )

    assert UNAS_COOKIE_DETECTOR.detect(context)
    assert UNAS_JS_GLOBAL_DETECTOR.detect(context)
    assert UNAS_ASSET_PATH_DETECTOR.detect(context)
    assert UNAS_ROUTE_PATTERN_DETECTOR.detect(context)
    assert UNAS_DOM_MARKER_DETECTOR.detect(context)
    assert UNAS_HTML_PATTERN_DETECTOR.detect(context)


def test_shoprenter_configured_detectors_match_conservative_homepage_signals() -> None:
    context = _context(
        headers={
            "vary": "Currency,Language,CustomerGroup,admin_logged_in,device,auroraMarketingCookieAccepted"
        },
        html_raw='ShopRenter<a href="index.php?route=product/search">Search</a>',
        inline_js=(
            'var ShopRenter=ShopRenter||{};ShopRenter.shop={"domain":"idrinks.myshoprenter.hu"};',
            'ShopRenter.theme={"family":"budapest"};',
        ),
        script_srcs=("https://idrinks.cdn.shoprenter.hu/web/compiled/js/base.js",),
    )

    assert SHOPRENTER_BACKEND_IDENTITY_DETECTOR.detect(context)
    assert SHOPRENTER_JS_GLOBAL_DETECTOR.detect(context)
    assert SHOPRENTER_ASSET_HOST_DETECTOR.detect(context)
    assert SHOPRENTER_ASSET_PATH_DETECTOR.detect(context)
    assert SHOPRENTER_HEADER_DETECTOR.detect(context)
    assert SHOPRENTER_ROUTE_PATTERN_DETECTOR.detect(context)


def test_shoprenter_route_detector_rejects_generic_overlap_without_shoprenter_marker() -> None:
    context = _context(html_raw='<a href="index.php?route=product/search">Search</a>')

    assert SHOPRENTER_ROUTE_PATTERN_DETECTOR.detect(context) == []


def test_shopify_configured_detectors_match_strong_homepage_signals() -> None:
    context = _context(
        headers={"powered-by": "Shopify"},
        cookies={"_shopify_y": "abc"},
        html_raw='shopify.content_for_header.start window.ShopifyAnalytics = {}; var __st = {};',
        inline_js=('Shopify.shop = "demo.myshopify.com";',),
        meta_tags=(
            {"id": "shopify-digital-wallet", "name": "shopify-digital-wallet", "content": "/wallet"},
            {"name": "shopify-checkout-api-token", "content": "token"},
        ),
        script_srcs=(
            "https://example.com/checkouts/internal/preloads.js?locale=en-US",
            "https://example.com/cdn/shopifycloud/storefront/assets/shop.js",
        ),
        dom=BeautifulSoup(
            '<script id="shopify-features" type="application/json">{"shopId":1}</script>',
            "html.parser",
        ),
    )

    assert SHOPIFY_BACKEND_IDENTITY_DETECTOR.detect(context)
    assert SHOPIFY_META_TAG_DETECTOR.detect(context)
    assert SHOPIFY_SCRIPT_TAG_DETECTOR.detect(context)
    assert SHOPIFY_ASSET_PATH_DETECTOR.detect(context)
    assert SHOPIFY_HEADER_DETECTOR.detect(context)
    assert SHOPIFY_COOKIE_DETECTOR.detect(context)
    assert SHOPIFY_HTML_PATTERN_DETECTOR.detect(context)


def test_shopify_asset_detector_rejects_generic_shopify_cdn_reference() -> None:
    context = _context(script_srcs=("https://cdn.shopify.com/s/files/widget.js",))

    assert SHOPIFY_ASSET_PATH_DETECTOR.detect(context) == []


def test_opencart_configured_detectors_match_researched_signals() -> None:
    context = _context(
        cookies={"OCSESSID": "xyz"},
        html_raw='{"add_cart_url":"index.php?route=checkout/cart/add"}',
        script_srcs=("https://example.com/catalog/view/javascript/common.js",),
        link_hrefs=("https://example.com/catalog/view/theme/default/stylesheet/stylesheet.css",),
        dom=BeautifulSoup('<html class="route-common-home"></html>', "html.parser"),
    )

    assert OPENCART_COOKIE_DETECTOR.detect(context)
    assert OPENCART_ROUTE_PATTERN_DETECTOR.detect(context)
    assert OPENCART_ASSET_PATH_DETECTOR.detect(context)
    assert OPENCART_DOM_MARKER_DETECTOR.detect(context)


def test_opencart_route_detector_rejects_generic_route_pattern() -> None:
    context = _context(html_raw='index.php?route=extension/module/example')

    assert OPENCART_ROUTE_PATTERN_DETECTOR.detect(context) == []


def test_woocommerce_configured_detectors_match_conservative_signals() -> None:
    context = _context(
        html_raw='/?add-to-cart=3009',
        inline_js=('var wc_add_to_cart_params = {"wc_ajax_url":"/?wc-ajax=%%endpoint%%"};',),
        meta_tags=({"name": "generator", "content": "WooCommerce 9.4.2"},),
        script_srcs=("https://example.com/wp-content/plugins/woocommerce/assets/js/frontend/add-to-cart.min.js",),
        dom=BeautifulSoup(
            '<body class="woocommerce woocommerce-shop"></body>'
            '<li class="product type-product"></li>'
            '<a class="button add_to_cart_button ajax_add_to_cart"></a>',
            "html.parser",
        ),
    )

    assert WOOCOMMERCE_META_TAG_DETECTOR.detect(context)
    assert WOOCOMMERCE_JS_GLOBAL_DETECTOR.detect(context)
    assert WOOCOMMERCE_ASSET_PATH_DETECTOR.detect(context)
    assert WOOCOMMERCE_DOM_MARKER_DETECTOR.detect(context)
    assert WOOCOMMERCE_ROUTE_PATTERN_DETECTOR.detect(context)


def test_woocommerce_meta_detector_rejects_generic_wordpress_generator() -> None:
    context = _context(meta_tags=({"name": "generator", "content": "WordPress 6.8"},))

    assert WOOCOMMERCE_META_TAG_DETECTOR.detect(context) == []


def test_woocommerce_dom_detector_matches_woocommerce_no_js_marker() -> None:
    context = _context(dom=BeautifulSoup('<body class="home woocommerce-no-js"></body>', "html.parser"))

    evidence = WOOCOMMERCE_DOM_MARKER_DETECTOR.detect(context)

    assert evidence
    assert {item.value for item in evidence} == {".woocommerce-no-js"}
