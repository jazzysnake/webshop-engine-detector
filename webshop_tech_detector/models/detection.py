"""Detection-layer models and enums."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Iterable, Mapping

from webshop_tech_detector.models.fetch import FetchResult


class Engine(StrEnum):
    """Supported webshop engines."""

    UNAS = "unas"
    SHOPRENTER = "shoprenter"
    SHOPIFY = "shopify"
    OPENCART = "opencart"
    WOOCOMMERCE = "woocommerce"


class DetectorType(StrEnum):
    """Stable detector families used across engines."""

    COOKIE = "cookie"
    HEADER = "header"
    JS_GLOBAL = "js_global"
    BACKEND_IDENTITY = "backend_identity"
    META_TAG = "meta_tag"
    SCRIPT_TAG = "script_tag"
    ASSET_HOST = "asset_host"
    ASSET_PATH = "asset_path"
    HTML_PATTERN = "html_pattern"
    DOM_MARKER = "dom_marker"
    ROUTE_PATTERN = "route_pattern"


class MatchScope(StrEnum):
    """Normalized scopes that detectors inspect."""

    HEADERS = "headers"
    COOKIES = "cookies"
    FINAL_URL = "final_url"
    HTML_RAW = "html_raw"
    INLINE_JS = "inline_js"
    META_TAGS = "meta_tags"
    SCRIPT_SRCS = "script_srcs"
    LINK_HREFS = "link_hrefs"
    DOM = "dom"


class DetectorId(StrEnum):
    """Coarse, stable detector identifiers used by detection and scoring."""

    UNAS_COOKIE = "unas.cookie"
    UNAS_JS_GLOBAL = "unas.js_global"
    UNAS_ASSET_PATH = "unas.asset_path"
    UNAS_ROUTE_PATTERN = "unas.route_pattern"
    UNAS_DOM_MARKER = "unas.dom_marker"
    UNAS_HTML_PATTERN = "unas.html_pattern"

    SHOPRENTER_JS_GLOBAL = "shoprenter.js_global"
    SHOPRENTER_BACKEND_IDENTITY = "shoprenter.backend_identity"
    SHOPRENTER_ASSET_HOST = "shoprenter.asset_host"
    SHOPRENTER_ASSET_PATH = "shoprenter.asset_path"
    SHOPRENTER_HEADER = "shoprenter.header"
    SHOPRENTER_ROUTE_PATTERN = "shoprenter.route_pattern"
    SHOPRENTER_HTML_PATTERN = "shoprenter.html_pattern"

    SHOPIFY_BACKEND_IDENTITY = "shopify.backend_identity"
    SHOPIFY_META_TAG = "shopify.meta_tag"
    SHOPIFY_SCRIPT_TAG = "shopify.script_tag"
    SHOPIFY_ASSET_PATH = "shopify.asset_path"
    SHOPIFY_HEADER = "shopify.header"
    SHOPIFY_COOKIE = "shopify.cookie"
    SHOPIFY_HTML_PATTERN = "shopify.html_pattern"

    OPENCART_COOKIE = "opencart.cookie"
    OPENCART_ROUTE_PATTERN = "opencart.route_pattern"
    OPENCART_ASSET_PATH = "opencart.asset_path"
    OPENCART_DOM_MARKER = "opencart.dom_marker"
    OPENCART_HTML_PATTERN = "opencart.html_pattern"

    WOOCOMMERCE_META_TAG = "woocommerce.meta_tag"
    WOOCOMMERCE_JS_GLOBAL = "woocommerce.js_global"
    WOOCOMMERCE_ASSET_PATH = "woocommerce.asset_path"
    WOOCOMMERCE_DOM_MARKER = "woocommerce.dom_marker"
    WOOCOMMERCE_ROUTE_PATTERN = "woocommerce.route_pattern"

    @property
    def engine(self) -> Engine:
        """Return the engine encoded in the detector identifier."""

        engine_name, _separator, _detector_type = self.value.partition(".")
        return Engine(engine_name)

    @property
    def detector_type(self) -> DetectorType:
        """Return the detector family encoded in the detector identifier."""

        _engine_name, _separator, detector_type = self.value.partition(".")
        return DetectorType(detector_type)


@dataclass(slots=True, frozen=True)
class DetectionContext:
    """Parsed and normalized fetch context consumed by detectors."""

    result: FetchResult
    headers: Mapping[str, str] = field(default_factory=dict)
    cookies: Mapping[str, str] = field(default_factory=dict)
    final_url: str | None = None
    html_raw: str | None = None
    inline_js: Iterable[str] = ()
    meta_tags: Iterable[Mapping[str, str]] = ()
    script_srcs: Iterable[str] = ()
    link_hrefs: Iterable[str] = ()
    dom: object | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "headers", MappingProxyType(dict(self.headers)))
        object.__setattr__(self, "cookies", MappingProxyType(dict(self.cookies)))
        object.__setattr__(self, "inline_js", tuple(self.inline_js))
        object.__setattr__(self, "script_srcs", tuple(self.script_srcs))
        object.__setattr__(self, "link_hrefs", tuple(self.link_hrefs))
        object.__setattr__(
            self,
            "meta_tags",
            tuple(MappingProxyType(dict(meta_tag)) for meta_tag in self.meta_tags),
        )

        if self.final_url is None:
            object.__setattr__(self, "final_url", self.result.final_url)

        if self.html_raw is None:
            object.__setattr__(self, "html_raw", self.result.body)


@dataclass(slots=True, frozen=True)
class Evidence:
    """Descriptive detector output without scoring information."""

    detector_id: DetectorId
    scope: MatchScope
    summary: str
    value: str | None = None

    def __post_init__(self) -> None:
        normalized_summary = self.summary.strip()
        if not normalized_summary:
            raise ValueError("Evidence summary must not be blank.")

        object.__setattr__(self, "summary", normalized_summary)

    @property
    def engine(self) -> Engine:
        """Return the engine implied by the detector identifier."""

        return self.detector_id.engine

    @property
    def detector_type(self) -> DetectorType:
        """Return the detector type implied by the detector identifier."""

        return self.detector_id.detector_type
