"""Default scoring and classification policy configuration."""

from __future__ import annotations

from webshop_tech_detector.models import ClassificationPolicy, DetectorId, Engine, ScoringPolicy


DEFAULT_SCORING_POLICY = ScoringPolicy(
    detector_weights={
        DetectorId.UNAS_COOKIE: 3.0,
        DetectorId.UNAS_JS_GLOBAL: 4.0,
        DetectorId.UNAS_ASSET_PATH: 2.0,
        DetectorId.UNAS_ROUTE_PATTERN: 1.5,
        DetectorId.UNAS_DOM_MARKER: 2.0,
        DetectorId.UNAS_HTML_PATTERN: 2.5,
        DetectorId.SHOPRENTER_JS_GLOBAL: 4.0,
        DetectorId.SHOPRENTER_BACKEND_IDENTITY: 5.0,
        DetectorId.SHOPRENTER_ASSET_HOST: 4.0,
        DetectorId.SHOPRENTER_ASSET_PATH: 2.5,
        DetectorId.SHOPRENTER_HEADER: 3.0,
        DetectorId.SHOPRENTER_ROUTE_PATTERN: 1.5,
        DetectorId.SHOPRENTER_HTML_PATTERN: 2.0,
        DetectorId.SHOPIFY_BACKEND_IDENTITY: 5.0,
        DetectorId.SHOPIFY_META_TAG: 4.0,
        DetectorId.SHOPIFY_SCRIPT_TAG: 3.5,
        DetectorId.SHOPIFY_ASSET_PATH: 2.5,
        DetectorId.SHOPIFY_HEADER: 3.0,
        DetectorId.SHOPIFY_COOKIE: 2.5,
        DetectorId.SHOPIFY_HTML_PATTERN: 3.0,
        DetectorId.OPENCART_COOKIE: 2.5,
        DetectorId.OPENCART_ROUTE_PATTERN: 2.5,
        DetectorId.OPENCART_ASSET_PATH: 3.0,
        DetectorId.OPENCART_DOM_MARKER: 2.0,
        DetectorId.OPENCART_HTML_PATTERN: 3.0,
        DetectorId.WOOCOMMERCE_META_TAG: 4.0,
        DetectorId.WOOCOMMERCE_JS_GLOBAL: 4.0,
        DetectorId.WOOCOMMERCE_ASSET_PATH: 3.0,
        DetectorId.WOOCOMMERCE_DOM_MARKER: 2.5,
        DetectorId.WOOCOMMERCE_ROUTE_PATTERN: 1.5,
    },
    combo_bonuses={
        frozenset({DetectorId.UNAS_COOKIE, DetectorId.UNAS_JS_GLOBAL}): 2.0,
        frozenset({DetectorId.SHOPRENTER_BACKEND_IDENTITY, DetectorId.SHOPRENTER_ASSET_HOST}): 2.0,
        frozenset({DetectorId.SHOPRENTER_JS_GLOBAL, DetectorId.SHOPRENTER_ASSET_PATH}): 1.5,
        frozenset({DetectorId.SHOPIFY_BACKEND_IDENTITY, DetectorId.SHOPIFY_META_TAG}): 2.0,
        frozenset({DetectorId.SHOPIFY_META_TAG, DetectorId.SHOPIFY_SCRIPT_TAG}): 1.5,
        frozenset({DetectorId.SHOPIFY_COOKIE, DetectorId.SHOPIFY_HTML_PATTERN}): 1.0,
        frozenset({DetectorId.OPENCART_COOKIE, DetectorId.OPENCART_ROUTE_PATTERN}): 1.5,
        frozenset({DetectorId.OPENCART_ROUTE_PATTERN, DetectorId.OPENCART_ASSET_PATH}): 1.5,
        frozenset({DetectorId.WOOCOMMERCE_META_TAG, DetectorId.WOOCOMMERCE_JS_GLOBAL}): 2.5,
        frozenset({DetectorId.WOOCOMMERCE_JS_GLOBAL, DetectorId.WOOCOMMERCE_ASSET_PATH}): 2.0,
        frozenset({DetectorId.WOOCOMMERCE_DOM_MARKER, DetectorId.WOOCOMMERCE_ROUTE_PATTERN}): 1.0,
    },
    max_scores={
        Engine.UNAS: 17.0,
        Engine.SHOPRENTER: 25.5,
        Engine.SHOPIFY: 28.0,
        Engine.OPENCART: 16.0,
        Engine.WOOCOMMERCE: 20.0,
    },
)

DEFAULT_CLASSIFICATION_POLICY = ClassificationPolicy(threshold=0.55, min_margin=0.15)


__all__ = ["DEFAULT_CLASSIFICATION_POLICY", "DEFAULT_SCORING_POLICY"]
