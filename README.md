# webshop-tech-detector

`webshop-tech-detector` is a Python CLI for identifying the likely webshop engine behind a storefront homepage.

It currently supports homepage-only detection for these engines:

- UNAS
- Shoprenter
- Shopify
- OpenCart
- WooCommerce

The detector is intentionally conservative. If the homepage does not provide enough high-confidence evidence, the result is reported as invalid instead of forcing a guess.

## How It Works

The CLI processes a CSV of webshop domains and runs a homepage-only detection pipeline:

1. read domains from CSV
2. fetch each homepage asynchronously
3. extract structured homepage context
4. run configured detectors sequentially against that context
5. collapse matches into fired detector IDs
6. score each supported engine
7. classify the best result if it passes threshold and margin rules

The current design separates:

- detection
- scoring
- classification

This keeps the detector outputs inspectable and the scoring logic tunable.

## Installation

This project uses `uv`.

### Install dependencies

```bash
uv sync --dev
```

### Run the CLI without installing globally

```bash
uv run webshop-detector --help
```

## Usage

### Input format

The input must be a CSV file with a required `domain` column.

Example `domains.csv`:

```csv
domain
offermanwoodshop.com
www.goodeeworld.com
homeandstyle.hu
```

Domains should be plain hostnames. The fetch layer normalizes them to homepage URLs.

### Scan a CSV

```bash
uv run webshop-detector scan domains.csv
```

### Write results to CSV

```bash
uv run webshop-detector scan domains.csv --csv-out results.csv
```

The CSV output contains:

- `domain`
- `fetch`
- `classification`
- `valid`
- `fired_detectors`
- one score column per supported engine:
  - `unas`
  - `shoprenter`
  - `shopify`
  - `opencart`
  - `woocommerce`

### CLI help

```bash
uv run webshop-detector --help
uv run webshop-detector scan --help
```

## Example Output

```text
offermanwoodshop.com
  fetch: 200 https://offermanwoodshop.com
  classification: woocommerce
  valid: yes
  fired detectors: woocommerce.asset_path, woocommerce.dom_marker, woocommerce.js_global, woocommerce.route_pattern
  scores: woocommerce=0.700, unas=0.000, shoprenter=0.000, shopify=0.000, opencart=0.000
```

The output is grouped per domain and currently includes:

- fetch summary
- final classification
- validity flag
- fired detector IDs
- normalized per-engine score table

When `--csv-out` is used, one CSV row is written per domain with the classification and normalized score columns for each supported engine.

## Classification Model

The classifier is intentionally two-step:

1. scoring
2. classification

### Scoring

Scoring works from fired detector IDs, not raw match counts.

- each detector can fire at most once per homepage for scoring purposes
- detector weights are configured per coarse detector ID
- positive combo bonuses are applied before normalization
- scores are normalized per engine to make engines comparable even when they have different detector inventories

### Classification

Classification then:

- sorts engine scores descending
- picks the top engine
- validates it using threshold and minimum margin rules

If the top result is not strong enough or is too close to the runner-up, the classification is marked invalid.

## Supported Signals

The detector set is homepage-only in the current version.

It looks for signals such as:

- platform-specific JavaScript globals
- backend identity markers
- meta tags
- asset hosts and asset paths
- response cookies and headers
- DOM markers
- route patterns

The strongest current signal families are usually:

- backend identity
- JavaScript globals
- meta tags
- platform-specific asset paths or hosts

## Project Structure

```text
docs/
webshop_tech_detector/
tests/
domain.csv
```

Main package areas:

- `webshop_tech_detector/input/`
- `webshop_tech_detector/fetch/`
- `webshop_tech_detector/detectors/`
- `webshop_tech_detector/scoring/`
- `webshop_tech_detector/scanner/`
- `webshop_tech_detector/models/`

Architecture notes and design docs live under `docs/`.

## Development

### Run tests

```bash
uv run pytest
```

### Current test coverage focus

The test suite includes meaningful coverage for:

- models
- CSV parsing and validation
- fetch behavior
- context extraction
- detector families
- configured detectors
- scoring
- classification
- scanner orchestration
- CLI behavior

## Limitations

Current limitations are intentional:

- homepage-only detection
- no browser automation
- no secondary-page probing
- no export formats beyond terminal output
- CSV export is currently simple and optimized for inspectability rather than a richer analytics schema
- scoring values are still an initial baseline and will improve with more real-world tuning

This means some stores will correctly return an invalid result if the homepage does not expose enough evidence.

## Roadmap Ideas

Natural next improvements include:

1. tuning weights and thresholds against a larger real sample set
2. adding verbose output with evidence summaries
3. richer export formats such as JSON or more detailed evidence exports
4. optional multi-page probing for ambiguous sites
5. broader engine coverage

## Notes

The current implementation is designed for interpretability first. It is easier to inspect and tune a detector/scoring pipeline than a black-box classifier, especially while the engine signal set is still evolving.
