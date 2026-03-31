# High Level Architecture

## Goal

Build a Python CLI that accepts a CSV file containing a `domain` column and attempts to detect whether each webshop is powered by one of the configured engines:

- `unas`
- `shoprenter`
- `shopify`
- `opencart`
- `woocommerce`

If there is not enough evidence for any configured engine, the result should be `unknown`.

## Current Scope

- Python project managed with `uv`
- CLI built with `typer`
- Input is a CSV with a required `domain` column
- Fetching is homepage-only for the first iteration
- Homepage fetches should run asynchronously
- Detectors evaluate a fetched result sequentially for now
- Detector definitions are code-based only

## Architectural Overview

The system is split into five main parts:

1. CLI layer
2. CSV input parsing
3. Homepage fetching
4. Characteristic detection
5. Aggregation and final decision

## CLI Layer

The CLI will be responsible for:

- accepting the input CSV path
- validating required inputs
- orchestrating the scan pipeline
- printing or exporting results later

Suggested command shape:

```bash
webshop-detector scan domains.csv
```

`typer` will be used instead of `argparse` for cleaner command definitions and future extensibility.

## CSV Input Model

The input CSV will contain a `domain` column.

We should represent each row as a dedicated dataclass so the input model can grow later without changing the pipeline shape.

Suggested model:

```python
@dataclass(slots=True)
class ScanTarget:
    domain: str
```
```

Possible future fields:

- `id`
- `country`
- `notes`
- `source_file`

## Fetching Layer

The fetching layer is responsible only for retrieving and normalizing homepage data.

Responsibilities:

- normalize bare domains into URLs
- fetch the homepage asynchronously
- follow redirects
- collect response metadata
- surface network or parsing errors in a structured way

Suggested fetch result model:

```python
@dataclass(slots=True)
class FetchResult:
    target: ScanTarget
    requested_url: str
    final_url: str | None
    status_code: int | None
    headers: dict[str, str]
    body: str | None
    error: str | None = None
```
```

Fetches should be concurrent across domains using `asyncio` and `httpx`.

Within a single fetched homepage result, detectors can run sequentially for now.

## Detection Layer

The first detection layer is built from small detectors that identify specific characteristics.

Each detector should:

- inspect one `FetchResult`
- detect one characteristic or a small related set of characteristics
- return structured evidence
- avoid making the final engine decision

Detectors may be either:

- generic, such as checking HTML, headers, or asset URLs
- engine-specific, when that is the most practical way to encode the signal

Suggested detector interface:

```python
class Detector(Protocol):
    id: str

    def detect(self, result: FetchResult) -> list[Evidence]:
        ...
```
```

## Evidence Model

Detectors return evidence instead of verdicts.

Suggested model:

```python
@dataclass(slots=True)
class Evidence:
    detector_id: str
    engine: Engine
    weight: float
    reason: str
    location: str
    matched_value: str | None = None
```
```

Example evidence sources:

- final URL hostname or path
- response headers
- meta generator tags
- asset URLs in script and link tags
- inline JavaScript globals
- raw HTML markers

## Supported Engines

The configured engines should be represented explicitly.

Suggested enum:

```python
class Engine(str, Enum):
    UNAS = "unas"
    SHOPRENTER = "shoprenter"
    SHOPIFY = "shopify"
    OPENCART = "opencart"
    WOOCOMMERCE = "woocommerce"
```
```

`unknown` should not be part of the engine enum. It is a final decision state produced by the aggregation layer when no configured engine has sufficient evidence.

## Aggregation Layer

The second layer combines all evidence into per-engine scores and produces the final detection result.

For the first iteration, a weighted scoring model is sufficient.

Responsibilities:

- group evidence by engine
- sum or otherwise combine evidence weights
- compare top candidates
- apply threshold and separation rules
- return either a detected engine or `unknown`

Suggested approach:

- each evidence item contributes a numeric weight
- the top engine must pass a minimum score threshold
- the top engine should also exceed the runner-up by a minimum margin
- if not, return `unknown`

Suggested output model:

```python
@dataclass(slots=True)
class DetectionResult:
    target: ScanTarget
    engine: Engine | None
    is_unknown: bool
    scores: dict[Engine, float]
    evidence: list[Evidence]
    fetch_error: str | None = None
```
```

## Detection Flow

The end-to-end processing flow should be:

1. Read CSV rows into `ScanTarget` instances
2. Fetch all homepages asynchronously
3. For each `FetchResult`, run detectors sequentially
4. Collect evidence
5. Aggregate evidence into scores
6. Produce a `DetectionResult`

## Detector Strategy for MVP

Start with high-confidence homepage-only signals.

Examples:

- Shopify
  - `cdn.shopify.com`
  - `/cdn/shop/`
  - `Shopify.shop` or similar JavaScript globals

- WooCommerce
  - `/wp-content/`
  - `woocommerce` asset or body markers
  - WordPress generator plus Woo-specific signals

- OpenCart
  - `index.php?route=`
  - `catalog/view/theme/`

- Shoprenter
  - platform-specific assets, scripts, or meta markers

- Unas
  - platform-specific assets, scripts, or meta markers

The quality of `shoprenter` and `unas` detection will depend heavily on collecting a good sample of known storefronts.

## Proposed Package Layout

```text
src/webshop_detector/
  __init__.py
  cli.py
  models.py
  csv_input.py
  fetch.py
  scanner.py
  aggregation.py
  detectors/
    __init__.py
    base.py
    common.py
    shopify.py
    woocommerce.py
    opencart.py
    shoprenter.py
    unas.py
```
```

## Testing Strategy

Testing should be split into two levels:

1. Unit tests
   - detector behavior against fixed HTML/header fixtures
   - aggregation behavior with mocked evidence

2. Optional integration tests
   - live homepage fetches against known stores
   - not required for the default fast test suite

## Initial Implementation Priorities

1. Project skeleton with `uv` and `typer`
2. Core dataclasses and enums
3. CSV reader for the `domain` column
4. Async homepage fetcher with `httpx`
5. Detector interface and initial detector set
6. Weighted aggregator with threshold and margin rules
7. Minimal `scan` command
8. Unit tests with saved fixtures

## Non-Goals for the First Iteration

- multi-page probing
- YAML or JSON detector definitions
- advanced output format planning
- ML-based classification
- browser automation

## Summary

The first version should be a small but extensible CLI with a homepage-only async fetch pipeline, code-based characteristic detectors, and a separate aggregation layer that produces either a configured engine or `unknown`.
