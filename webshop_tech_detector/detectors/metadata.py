"""Stable detector metadata used across detection and scoring boundaries."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping

from webshop_tech_detector.models import DetectorId, DetectorType, Engine


@dataclass(slots=True, frozen=True)
class DetectorMetadata:
    """Explicit metadata describing one stable detector identifier."""

    engine: Engine
    detector_type: DetectorType


DETECTOR_METADATA: Mapping[DetectorId, DetectorMetadata] = MappingProxyType(
    {
        DetectorId.UNAS_COOKIE: DetectorMetadata(Engine.UNAS, DetectorType.COOKIE),
        DetectorId.UNAS_JS_GLOBAL: DetectorMetadata(Engine.UNAS, DetectorType.JS_GLOBAL),
        DetectorId.UNAS_ASSET_PATH: DetectorMetadata(Engine.UNAS, DetectorType.ASSET_PATH),
        DetectorId.UNAS_ROUTE_PATTERN: DetectorMetadata(Engine.UNAS, DetectorType.ROUTE_PATTERN),
        DetectorId.UNAS_DOM_MARKER: DetectorMetadata(Engine.UNAS, DetectorType.DOM_MARKER),
        DetectorId.UNAS_HTML_PATTERN: DetectorMetadata(Engine.UNAS, DetectorType.HTML_PATTERN),
        DetectorId.SHOPRENTER_JS_GLOBAL: DetectorMetadata(
            Engine.SHOPRENTER,
            DetectorType.JS_GLOBAL,
        ),
        DetectorId.SHOPRENTER_BACKEND_IDENTITY: DetectorMetadata(
            Engine.SHOPRENTER,
            DetectorType.BACKEND_IDENTITY,
        ),
        DetectorId.SHOPRENTER_ASSET_HOST: DetectorMetadata(
            Engine.SHOPRENTER,
            DetectorType.ASSET_HOST,
        ),
        DetectorId.SHOPRENTER_ASSET_PATH: DetectorMetadata(
            Engine.SHOPRENTER,
            DetectorType.ASSET_PATH,
        ),
        DetectorId.SHOPRENTER_HEADER: DetectorMetadata(Engine.SHOPRENTER, DetectorType.HEADER),
        DetectorId.SHOPRENTER_ROUTE_PATTERN: DetectorMetadata(
            Engine.SHOPRENTER,
            DetectorType.ROUTE_PATTERN,
        ),
        DetectorId.SHOPRENTER_HTML_PATTERN: DetectorMetadata(
            Engine.SHOPRENTER,
            DetectorType.HTML_PATTERN,
        ),
        DetectorId.SHOPIFY_BACKEND_IDENTITY: DetectorMetadata(
            Engine.SHOPIFY,
            DetectorType.BACKEND_IDENTITY,
        ),
        DetectorId.SHOPIFY_META_TAG: DetectorMetadata(Engine.SHOPIFY, DetectorType.META_TAG),
        DetectorId.SHOPIFY_SCRIPT_TAG: DetectorMetadata(Engine.SHOPIFY, DetectorType.SCRIPT_TAG),
        DetectorId.SHOPIFY_ASSET_PATH: DetectorMetadata(Engine.SHOPIFY, DetectorType.ASSET_PATH),
        DetectorId.SHOPIFY_HEADER: DetectorMetadata(Engine.SHOPIFY, DetectorType.HEADER),
        DetectorId.SHOPIFY_COOKIE: DetectorMetadata(Engine.SHOPIFY, DetectorType.COOKIE),
        DetectorId.SHOPIFY_HTML_PATTERN: DetectorMetadata(Engine.SHOPIFY, DetectorType.HTML_PATTERN),
        DetectorId.OPENCART_COOKIE: DetectorMetadata(Engine.OPENCART, DetectorType.COOKIE),
        DetectorId.OPENCART_ROUTE_PATTERN: DetectorMetadata(
            Engine.OPENCART,
            DetectorType.ROUTE_PATTERN,
        ),
        DetectorId.OPENCART_ASSET_PATH: DetectorMetadata(Engine.OPENCART, DetectorType.ASSET_PATH),
        DetectorId.OPENCART_DOM_MARKER: DetectorMetadata(Engine.OPENCART, DetectorType.DOM_MARKER),
        DetectorId.OPENCART_HTML_PATTERN: DetectorMetadata(
            Engine.OPENCART,
            DetectorType.HTML_PATTERN,
        ),
        DetectorId.WOOCOMMERCE_META_TAG: DetectorMetadata(
            Engine.WOOCOMMERCE,
            DetectorType.META_TAG,
        ),
        DetectorId.WOOCOMMERCE_JS_GLOBAL: DetectorMetadata(
            Engine.WOOCOMMERCE,
            DetectorType.JS_GLOBAL,
        ),
        DetectorId.WOOCOMMERCE_ASSET_PATH: DetectorMetadata(
            Engine.WOOCOMMERCE,
            DetectorType.ASSET_PATH,
        ),
        DetectorId.WOOCOMMERCE_DOM_MARKER: DetectorMetadata(
            Engine.WOOCOMMERCE,
            DetectorType.DOM_MARKER,
        ),
        DetectorId.WOOCOMMERCE_ROUTE_PATTERN: DetectorMetadata(
            Engine.WOOCOMMERCE,
            DetectorType.ROUTE_PATTERN,
        ),
    }
)

DETECTOR_ENGINES: Mapping[DetectorId, Engine] = MappingProxyType(
    {detector_id: metadata.engine for detector_id, metadata in DETECTOR_METADATA.items()}
)

DETECTOR_TYPES: Mapping[DetectorId, DetectorType] = MappingProxyType(
    {detector_id: metadata.detector_type for detector_id, metadata in DETECTOR_METADATA.items()}
)


__all__ = [
    "DETECTOR_ENGINES",
    "DETECTOR_METADATA",
    "DETECTOR_TYPES",
    "DetectorMetadata",
]
