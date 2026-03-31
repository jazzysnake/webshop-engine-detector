"""Explicit configured detector registry."""

from __future__ import annotations

import re
from types import MappingProxyType
from typing import Mapping

from webshop_tech_detector.detectors.asset import AssetHostDetector, AssetPathDetector
from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.detectors.cookie import CookieNameDetector
from webshop_tech_detector.detectors.dom import DomSelectorDetector
from webshop_tech_detector.detectors.header import HeaderContainsDetector
from webshop_tech_detector.detectors.meta_tag import MetaTagDetector, MetaTagRule
from webshop_tech_detector.detectors.metadata import DETECTOR_METADATA
from webshop_tech_detector.detectors.regex_scope import RegexScopeDetector
from webshop_tech_detector.models import DetectorId, MatchScope


def _pattern(pattern: str, *, flags: int = 0) -> re.Pattern[str]:
    return re.compile(pattern, flags)


UNAS_COOKIE_DETECTOR = CookieNameDetector(
    detector_id=DetectorId.UNAS_COOKIE,
    cookie_names=frozenset({"UnasID", "UnasServiceProxyID"}),
    summary_template="UNAS cookie present: {cookie}",
)

UNAS_JS_GLOBAL_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.UNAS_JS_GLOBAL,
    scope=MatchScope.INLINE_JS,
    patterns=(
        _pattern(r"\bUNAS\.shop\s*="),
        _pattern(r"\bUNAS\.design\s*="),
        _pattern(r"\bvar\s+UNAS\s*=\s*UNAS\s*\|\|\s*\{\s*\}"),
        _pattern(r"\bunas_design_url\b"),
        _pattern(r"\bunas_shop_url\b"),
    ),
    summary="UNAS homepage JavaScript global present",
)

UNAS_ASSET_PATH_DETECTOR = AssetPathDetector(
    detector_id=DetectorId.UNAS_ASSET_PATH,
    path_patterns=(
        _pattern(r"/!common_packages/"),
        _pattern(r"/!common_design/"),
        _pattern(r"/temp/shop_\d+_[0-9a-f]{8,}\.(?:css|js)\b"),
    ),
    summary="UNAS asset path convention present",
)

UNAS_ROUTE_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.UNAS_ROUTE_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(
        _pattern(r"/shop_ajax/[^\s\"'>]+"),
        _pattern(r"/shop_search\.php\b"),
        _pattern(r"/shop_cart\.php\b"),
        _pattern(r"/shop_order_track\.php\b"),
    ),
    summary="UNAS homepage route pattern present",
)

UNAS_DOM_MARKER_DETECTOR = DomSelectorDetector(
    detector_id=DetectorId.UNAS_DOM_MARKER,
    selectors=("#ud_shop_start", ".page_shop_start", ".design_ver4", ".design_ver5"),
    summary_template="UNAS DOM marker present: {selector}",
)

UNAS_HTML_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.UNAS_HTML_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(_pattern(r"<!--\s*UnasElement\s*\{type:editor\}\s*-->", flags=re.IGNORECASE),),
    summary="UNAS HTML comment marker present",
)

SHOPRENTER_JS_GLOBAL_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPRENTER_JS_GLOBAL,
    scope=MatchScope.INLINE_JS,
    patterns=(
        _pattern(r"\bShopRenter\.shop\s*="),
        _pattern(r"\bShopRenter\.theme\s*="),
        _pattern(r"\bShopRenter\.page\s*="),
        _pattern(r"\bvar\s+ShopRenter\s*=\s*ShopRenter\s*\|\|\s*\{\s*\}"),
    ),
    summary="Shoprenter homepage JavaScript global present",
)

SHOPRENTER_BACKEND_IDENTITY_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPRENTER_BACKEND_IDENTITY,
    scope=MatchScope.INLINE_JS,
    patterns=(
        _pattern(
            r"ShopRenter\.shop\s*=\s*\{.*?[\"']domain[\"']\s*:\s*[\"'][^\"']+\.myshoprenter\.hu[\"']",
            flags=re.DOTALL,
        ),
    ),
    summary="Shoprenter backend identity exposed in homepage JavaScript",
)

SHOPRENTER_ASSET_HOST_DETECTOR = AssetHostDetector(
    detector_id=DetectorId.SHOPRENTER_ASSET_HOST,
    host_suffixes=("cdn.shoprenter.hu",),
    summary="Shoprenter CDN asset host present",
)

SHOPRENTER_ASSET_PATH_DETECTOR = AssetPathDetector(
    detector_id=DetectorId.SHOPRENTER_ASSET_PATH,
    path_patterns=(
        _pattern(r"/web/compiled/js/base\.js\b"),
        _pattern(r"/web/compiled/js/vue/manifest\.bundle\.js\b"),
        _pattern(r"/web/compiled/js/vue/customerEventDispatcher\.bundle\.js\b"),
    ),
    summary="Shoprenter compiled asset path present",
)

SHOPRENTER_HEADER_DETECTOR = HeaderContainsDetector(
    detector_id=DetectorId.SHOPRENTER_HEADER,
    header_name="vary",
    value_fragments=("Currency", "Language", "CustomerGroup", "device"),
    summary="Shoprenter vary header exposes storefront dimensions",
    match_all_fragments=True,
)

SHOPRENTER_ROUTE_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPRENTER_ROUTE_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(_pattern(r"index\.php\?route=[^\"'\s<]+"),),
    summary="Shoprenter route-style pattern present alongside ShopRenter markers",
    required_substrings=("ShopRenter",),
)

SHOPRENTER_HTML_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPRENTER_HTML_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(_pattern(r"\bhx:include\s*="),),
    summary="Shoprenter HTML fragment marker present alongside ShopRenter markers",
    required_substrings=("ShopRenter",),
)

SHOPIFY_BACKEND_IDENTITY_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPIFY_BACKEND_IDENTITY,
    scope=MatchScope.INLINE_JS,
    patterns=(_pattern(r"Shopify\.shop\s*=\s*[\"'][^\"']+\.myshopify\.com[\"']"),),
    summary="Shopify backend identity exposed in homepage JavaScript",
)

SHOPIFY_META_TAG_DETECTOR = MetaTagDetector(
    detector_id=DetectorId.SHOPIFY_META_TAG,
    rules=(
        MetaTagRule(
            summary="Shopify digital wallet meta tag present",
            attributes={"id": _pattern(r"^shopify-digital-wallet$", flags=re.IGNORECASE)},
        ),
        MetaTagRule(
            summary="Shopify checkout API token meta tag present",
            attributes={"name": _pattern(r"^shopify-checkout-api-token$", flags=re.IGNORECASE)},
        ),
    ),
)

SHOPIFY_SCRIPT_TAG_DETECTOR = DomSelectorDetector(
    detector_id=DetectorId.SHOPIFY_SCRIPT_TAG,
    selectors=("script#shopify-features[type='application/json']",),
    summary_template="Shopify script tag present: {selector}",
)

SHOPIFY_ASSET_PATH_DETECTOR = AssetPathDetector(
    detector_id=DetectorId.SHOPIFY_ASSET_PATH,
    path_patterns=(
        _pattern(r"/cdn/shopifycloud/"),
        _pattern(r"/checkouts/internal/preloads\.js\b"),
    ),
    summary="Shopify asset path convention present",
)

SHOPIFY_HEADER_DETECTOR = HeaderContainsDetector(
    detector_id=DetectorId.SHOPIFY_HEADER,
    header_name="powered-by",
    value_fragments=("Shopify",),
    summary="Shopify powered-by header present",
)

SHOPIFY_COOKIE_DETECTOR = CookieNameDetector(
    detector_id=DetectorId.SHOPIFY_COOKIE,
    cookie_names=frozenset({"_shopify_essential", "_shopify_y", "_shopify_s"}),
    summary_template="Shopify cookie present: {cookie}",
)

SHOPIFY_HTML_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPIFY_HTML_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(
        _pattern(r"shopify\.content_for_header\.start"),
        _pattern(r"\bwindow\.ShopifyAnalytics\b"),
        _pattern(r"\b__TREKKIE_SHIM_QUEUE\b"),
        _pattern(r"\bvar\s+__st\s*="),
    ),
    summary="Shopify analytics or bootstrap marker present",
)

OPENCART_COOKIE_DETECTOR = CookieNameDetector(
    detector_id=DetectorId.OPENCART_COOKIE,
    cookie_names=frozenset({"OCSESSID"}),
    summary_template="OpenCart cookie present: {cookie}",
)

OPENCART_ROUTE_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.OPENCART_ROUTE_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(
        _pattern(r"index\.php\?route=checkout/cart/add\b"),
        _pattern(r"index\.php\?route=account/wishlist/add\b"),
        _pattern(r"index\.php\?route=product/compare/add\b"),
        _pattern(r"index\.php\?route=product/search\b"),
        _pattern(r"index\.php\?route=common/cart/info\b"),
    ),
    summary="OpenCart route pattern present",
)

OPENCART_ASSET_PATH_DETECTOR = AssetPathDetector(
    detector_id=DetectorId.OPENCART_ASSET_PATH,
    path_patterns=(
        _pattern(r"/catalog/view/javascript/common\.js\b"),
        _pattern(r"/catalog/view/javascript/bootstrap/"),
        _pattern(r"/catalog/view/theme/[^/?#]+/"),
    ),
    summary="OpenCart asset path convention present",
)

OPENCART_DOM_MARKER_DETECTOR = DomSelectorDetector(
    detector_id=DetectorId.OPENCART_DOM_MARKER,
    selectors=(".route-common-home",),
    summary_template="OpenCart DOM marker present: {selector}",
)

OPENCART_HTML_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.OPENCART_HTML_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(_pattern(r"Powered by OpenCart", flags=re.IGNORECASE),),
    summary="OpenCart footer marker present",
)

WOOCOMMERCE_META_TAG_DETECTOR = MetaTagDetector(
    detector_id=DetectorId.WOOCOMMERCE_META_TAG,
    rules=(
        MetaTagRule(
            summary="WooCommerce generator meta tag present",
            attributes={
                "name": _pattern(r"^generator$", flags=re.IGNORECASE),
                "content": _pattern(r"\bWooCommerce\b", flags=re.IGNORECASE),
            },
        ),
    ),
)

WOOCOMMERCE_JS_GLOBAL_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.WOOCOMMERCE_JS_GLOBAL,
    scope=MatchScope.INLINE_JS,
    patterns=(
        _pattern(r"\bwc_add_to_cart_params\b"),
        _pattern(r"\bwoocommerce_params\b"),
        _pattern(r"\bwc_cart_fragments_params\b"),
        _pattern(r"\bwc_ajax_url\b"),
    ),
    summary="WooCommerce JavaScript global present",
)

WOOCOMMERCE_ASSET_PATH_DETECTOR = AssetPathDetector(
    detector_id=DetectorId.WOOCOMMERCE_ASSET_PATH,
    path_patterns=(_pattern(r"/wp-content/plugins/woocommerce/assets/"),),
    summary="WooCommerce asset path convention present",
)

WOOCOMMERCE_DOM_MARKER_DETECTOR = DomSelectorDetector(
    detector_id=DetectorId.WOOCOMMERCE_DOM_MARKER,
    selectors=(
        ".woocommerce",
        ".woocommerce-page",
        ".woocommerce-shop",
        ".woocommerce-no-js",
        ".product.type-product",
        ".woocommerce-LoopProduct-link",
        ".add_to_cart_button.ajax_add_to_cart",
        ".wc-block-mini-cart",
        "[data-wp-interactive='woocommerce/mini-cart']",
    ),
    summary_template="WooCommerce DOM marker present: {selector}",
)

WOOCOMMERCE_ROUTE_PATTERN_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.WOOCOMMERCE_ROUTE_PATTERN,
    scope=MatchScope.HTML_RAW,
    patterns=(
        _pattern(r"/\?add-to-cart=\d+\b"),
        _pattern(r"/\?wc-ajax=[^\"'\s<]+"),
    ),
    summary="WooCommerce storefront route pattern present",
)

DETECTORS: tuple[Detector, ...] = (
    UNAS_COOKIE_DETECTOR,
    UNAS_JS_GLOBAL_DETECTOR,
    UNAS_ASSET_PATH_DETECTOR,
    UNAS_ROUTE_PATTERN_DETECTOR,
    UNAS_DOM_MARKER_DETECTOR,
    UNAS_HTML_PATTERN_DETECTOR,
    SHOPRENTER_JS_GLOBAL_DETECTOR,
    SHOPRENTER_BACKEND_IDENTITY_DETECTOR,
    SHOPRENTER_ASSET_HOST_DETECTOR,
    SHOPRENTER_ASSET_PATH_DETECTOR,
    SHOPRENTER_HEADER_DETECTOR,
    SHOPRENTER_ROUTE_PATTERN_DETECTOR,
    SHOPRENTER_HTML_PATTERN_DETECTOR,
    SHOPIFY_BACKEND_IDENTITY_DETECTOR,
    SHOPIFY_META_TAG_DETECTOR,
    SHOPIFY_SCRIPT_TAG_DETECTOR,
    SHOPIFY_ASSET_PATH_DETECTOR,
    SHOPIFY_HEADER_DETECTOR,
    SHOPIFY_COOKIE_DETECTOR,
    SHOPIFY_HTML_PATTERN_DETECTOR,
    OPENCART_COOKIE_DETECTOR,
    OPENCART_ROUTE_PATTERN_DETECTOR,
    OPENCART_ASSET_PATH_DETECTOR,
    OPENCART_DOM_MARKER_DETECTOR,
    OPENCART_HTML_PATTERN_DETECTOR,
    WOOCOMMERCE_META_TAG_DETECTOR,
    WOOCOMMERCE_JS_GLOBAL_DETECTOR,
    WOOCOMMERCE_ASSET_PATH_DETECTOR,
    WOOCOMMERCE_DOM_MARKER_DETECTOR,
    WOOCOMMERCE_ROUTE_PATTERN_DETECTOR,
)

DETECTORS_BY_ID: Mapping[DetectorId, Detector] = MappingProxyType(
    {detector.detector_id: detector for detector in DETECTORS}
)

if len(DETECTORS_BY_ID) != len(DETECTORS):
    raise RuntimeError("Duplicate detector identifiers are registered.")

if set(DETECTORS_BY_ID) != set(DETECTOR_METADATA):
    missing = sorted(detector_id.value for detector_id in set(DETECTOR_METADATA) - set(DETECTORS_BY_ID))
    extra = sorted(detector_id.value for detector_id in set(DETECTORS_BY_ID) - set(DETECTOR_METADATA))
    raise RuntimeError(f"Detector registry mismatch; missing={missing}, extra={extra}")


__all__ = [
    "DETECTORS",
    "DETECTORS_BY_ID",
    "OPENCART_ASSET_PATH_DETECTOR",
    "OPENCART_COOKIE_DETECTOR",
    "OPENCART_DOM_MARKER_DETECTOR",
    "OPENCART_HTML_PATTERN_DETECTOR",
    "OPENCART_ROUTE_PATTERN_DETECTOR",
    "SHOPIFY_ASSET_PATH_DETECTOR",
    "SHOPIFY_BACKEND_IDENTITY_DETECTOR",
    "SHOPIFY_COOKIE_DETECTOR",
    "SHOPIFY_HEADER_DETECTOR",
    "SHOPIFY_HTML_PATTERN_DETECTOR",
    "SHOPIFY_META_TAG_DETECTOR",
    "SHOPIFY_SCRIPT_TAG_DETECTOR",
    "SHOPRENTER_ASSET_HOST_DETECTOR",
    "SHOPRENTER_ASSET_PATH_DETECTOR",
    "SHOPRENTER_BACKEND_IDENTITY_DETECTOR",
    "SHOPRENTER_HEADER_DETECTOR",
    "SHOPRENTER_HTML_PATTERN_DETECTOR",
    "SHOPRENTER_JS_GLOBAL_DETECTOR",
    "SHOPRENTER_ROUTE_PATTERN_DETECTOR",
    "UNAS_ASSET_PATH_DETECTOR",
    "UNAS_COOKIE_DETECTOR",
    "UNAS_DOM_MARKER_DETECTOR",
    "UNAS_HTML_PATTERN_DETECTOR",
    "UNAS_JS_GLOBAL_DETECTOR",
    "UNAS_ROUTE_PATTERN_DETECTOR",
    "WOOCOMMERCE_ASSET_PATH_DETECTOR",
    "WOOCOMMERCE_DOM_MARKER_DETECTOR",
    "WOOCOMMERCE_JS_GLOBAL_DETECTOR",
    "WOOCOMMERCE_META_TAG_DETECTOR",
    "WOOCOMMERCE_ROUTE_PATTERN_DETECTOR",
]
