# Detectors Implementation

## Goal

Define the refined implementation model for homepage detectors.

This document builds on the detector taxonomy and focuses on how detectors should actually be represented in code, how evidence should be emitted, and how aggregation should consume detector output.

## Core Principles

1. Detectors own matching behavior through a `detect()` method.
2. Detector configuration lives on detector instances, not in free-standing pattern definitions.
3. `Evidence` is descriptive only and does not carry weight.
4. Aggregation owns all scoring and weighting decisions.
5. Detection hands off through a predefined list of coarse `DetectorId` values.
6. Reusable detector classes should be preferred over engine-specific subclasses when the only difference is configuration.

## High-Level Shape

The detector system should be split into three concerns:

1. Detection context preparation
2. Detector execution
3. Handoff of fired detector IDs to the scoring/classification pipeline

The detector layer should answer only this question:

- what evidence was observed on the homepage?

The downstream aggregation pipeline should answer:

- what do these observed detector hits mean for engine selection?

## Core Enums

Suggested enums:

```python
class Engine(StrEnum):
    UNAS = "unas"
    SHOPRENTER = "shoprenter"
    SHOPIFY = "shopify"
    OPENCART = "opencart"
    WOOCOMMERCE = "woocommerce"
```

```python
class DetectorType(StrEnum):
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
```

```python
class MatchScope(StrEnum):
    HEADERS = "headers"
    COOKIES = "cookies"
    FINAL_URL = "final_url"
    HTML_RAW = "html_raw"
    INLINE_JS = "inline_js"
    META_TAGS = "meta_tags"
    SCRIPT_SRCS = "script_srcs"
    LINK_HREFS = "link_hrefs"
    DOM = "dom"
```

## Detector IDs

Detector IDs should be predefined, stable, and intentionally coarse.

They are the contract between detection and aggregation.

Suggested shape:

```python
class DetectorId(StrEnum):
    UNAS_COOKIE = "unas.cookie"
    UNAS_JS_GLOBAL = "unas.js_global"
    UNAS_ASSET_PATH = "unas.asset_path"
    UNAS_ROUTE_PATTERN = "unas.route_pattern"

    SHOPRENTER_JS_GLOBAL = "shoprenter.js_global"
    SHOPRENTER_BACKEND_IDENTITY = "shoprenter.backend_identity"
    SHOPRENTER_ASSET_HOST = "shoprenter.asset_host"
    SHOPRENTER_ASSET_PATH = "shoprenter.asset_path"

    SHOPIFY_BACKEND_IDENTITY = "shopify.backend_identity"
    SHOPIFY_META_TAG = "shopify.meta_tag"
    SHOPIFY_SCRIPT_TAG = "shopify.script_tag"
    SHOPIFY_ASSET_PATH = "shopify.asset_path"
    SHOPIFY_HEADER = "shopify.header"

    OPENCART_COOKIE = "opencart.cookie"
    OPENCART_ROUTE_PATTERN = "opencart.route_pattern"
    OPENCART_ASSET_PATH = "opencart.asset_path"
    OPENCART_DOM_MARKER = "opencart.dom_marker"

    WOOCOMMERCE_META_TAG = "woocommerce.meta_tag"
    WOOCOMMERCE_JS_GLOBAL = "woocommerce.js_global"
    WOOCOMMERCE_ASSET_PATH = "woocommerce.asset_path"
    WOOCOMMERCE_DOM_MARKER = "woocommerce.dom_marker"
    WOOCOMMERCE_ROUTE_PATTERN = "woocommerce.route_pattern"
```

Rules:

1. One `DetectorId` maps to exactly one engine.
2. The initial detector IDs should remain coarse.
3. A detector may emit multiple evidence rows, but aggregation should usually count the detector as fired only once.

## Detection Context

Detectors should work on a prepared context instead of repeatedly parsing raw HTML.

Suggested shape:

```python
@dataclass(slots=True)
class DetectionContext:
    fetch_result: FetchResult
    cookies: dict[str, str]
    headers: dict[str, str]
    html: str
    final_url: str | None
    inline_js_blocks: list[str]
    meta_tags: list[MetaTag]
    script_srcs: list[str]
    link_hrefs: list[str]
    dom: ParsedHtml | None
```
```

This context should be produced once per homepage and then shared across all detectors.

## Evidence Model

Evidence should record what was observed, not how much it should score.

Suggested shape:

```python
@dataclass(slots=True, frozen=True)
class Evidence:
    detector_id: DetectorId
    scope: MatchScope
    summary: str
    value: str | None = None
```
```

Optional future fields could include:

- `snippet`
- `url`
- `note`

But the core evidence model should stay small.

## Detector Interface

Suggested base protocol or abstract base class:

```python
class Detector(ABC):
    detector_id: DetectorId
    engine: Engine
    detector_type: DetectorType

    @abstractmethod
    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        ...
```
```

The key point is that behavior lives in `detect()`, while detector-specific configuration lives on the detector instance.

## Reusable Detector Families

The default approach should be reusable detector classes configured with instance attributes.

### Cookie name detector

```python
@dataclass(slots=True, frozen=True)
class CookieNameDetector(Detector):
    detector_id: DetectorId
    engine: Engine
    cookie_names: frozenset[str]
    summary_template: str
    detector_type: DetectorType = DetectorType.COOKIE

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        matches = self.cookie_names & ctx.cookies.keys()
        return [
            Evidence(
                detector_id=self.detector_id,
                scope=MatchScope.COOKIES,
                summary=self.summary_template.format(cookie=name),
                value=name,
            )
            for name in sorted(matches)
        ]
```

Configured example:

```python
UNAS_COOKIE_DETECTOR = CookieNameDetector(
    detector_id=DetectorId.UNAS_COOKIE,
    engine=Engine.UNAS,
    cookie_names=frozenset({"UnasID", "UnasServiceProxyID"}),
    summary_template="UNAS cookie present: {cookie}",
)
```

### Regex scope detector

```python
@dataclass(slots=True, frozen=True)
class RegexScopeDetector(Detector):
    detector_id: DetectorId
    engine: Engine
    detector_type: DetectorType
    scope: MatchScope
    patterns: tuple[Pattern[str], ...]
    summary: str

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        haystacks = self._get_haystacks(ctx)
        evidence: list[Evidence] = []

        for text in haystacks:
            for pattern in self.patterns:
                for match in pattern.finditer(text):
                    evidence.append(
                        Evidence(
                            detector_id=self.detector_id,
                            scope=self.scope,
                            summary=self.summary,
                            value=match.group(0),
                        )
                    )

        return evidence
```

Configured example:

```python
SHOPIFY_BACKEND_IDENTITY_DETECTOR = RegexScopeDetector(
    detector_id=DetectorId.SHOPIFY_BACKEND_IDENTITY,
    engine=Engine.SHOPIFY,
    detector_type=DetectorType.BACKEND_IDENTITY,
    scope=MatchScope.INLINE_JS,
    patterns=(
        re.compile(r'Shopify\.shop\s*=\s*"[^"]+\.myshopify\.com"'),
    ),
    summary="Shopify backend identity exposed in homepage JS",
)
```

### Other reusable families

The initial reusable detector set should likely include:

1. `CookieNameDetector`
2. `HeaderContainsDetector`
3. `RegexScopeDetector`
4. `MetaTagDetector`
5. `AssetHostDetector`
6. `AssetPathDetector`
7. `DomMarkerDetector`

If a future detector truly requires custom logic, it can still implement the same `Detector` interface directly.

## No Weights In Detectors

Detector definitions and evidence should not contain weights.

Reason:

- the meaning of a detector hit depends on what other detectors were available and what other detectors fired
- scoring belongs to the aggregation layer, where detector combinations can be evaluated consistently

## Detector Registry

The registry should consist of explicit configured detector instances.

Example:

```python
DETECTORS: tuple[Detector, ...] = (
    UNAS_COOKIE_DETECTOR,
    UNAS_JS_GLOBAL_DETECTOR,
    SHOPRENTER_BACKEND_IDENTITY_DETECTOR,
    SHOPIFY_BACKEND_IDENTITY_DETECTOR,
    OPENCART_COOKIE_DETECTOR,
    WOOCOMMERCE_META_TAG_DETECTOR,
)
```
```

This keeps detector registration explicit and stable.

## Aggregation Contract

The detector layer should hand off evidence through detector IDs, not through raw match counts or embedded detector weights.

Default behavior should be:

```python
fired_detector_ids = {e.detector_id for e in evidence}
```
```

That means:

- one detector can emit many evidence rows
- aggregation still counts that detector as a single fired signal by default

This prevents repeated matches from one noisy detector from dominating the outcome.

## Metadata Index

The scoring layer should not need to inspect detector objects to determine ownership.

A small explicit metadata index is useful:

```python
DETECTOR_ENGINES: dict[DetectorId, Engine]
```
```

This keeps scoring logic simple and makes the contract between detection and aggregation explicit.

## Practical Takeaway

The implementation should be built around configured reusable detector instances with a `detect()` method, a small descriptive `Evidence` model, a stable coarse `DetectorId` enum, and a clean handoff into a separate scoring and classification pipeline.
