# Implementation Plan

## Goal

Build a Python CLI that accepts a CSV with a required `domain` column, fetches each webshop homepage asynchronously, evaluates configured detectors against the fetched homepage, scores the supported engines, and returns either a valid engine classification or an invalid result.

This plan is intended to direct implementation work by engineers or agents.

## Constraints And Ground Rules

- Use a package at repo root named `webshop_tech_detector`
- Do not use a `src/` layout
- Build the CLI with `typer`
- Use async homepage fetching
- Keep detector execution sequential per fetched homepage for now
- Keep detectors reusable and configuration-driven where possible
- Keep scoring and classification as separate steps
- Treat `unknown` as an invalid classification outcome, not as an engine
- Every significant functionality must include meaningful unit tests in the same implementation phase
- Prefer deterministic tests using fixtures, fakes, and mocks over fragile live-network tests

## Testing Expectations

Testing is not a separate phase in this project.

Each implementation phase must include tests for the functionality introduced in that phase.

Testing guidance:

- add unit tests for every significant behavior introduced
- test both expected and failure paths
- prefer small deterministic fixtures over large opaque samples
- keep network behavior mocked or faked by default
- ensure tests verify meaningful outcomes rather than only checking that code executes
- when functionality is orchestration-heavy, add focused unit tests around boundaries and one small integration-style test around the orchestration path

## Target Repository Shape

```text
docs/
  high-level-architecture.md
  webshop-characteristics.md
  detectors-architecture.md
  detectors-implementation.md
  aggregator-architecture.md
  aggregator-implementation.md
  implementation-plan.md

webshop_tech_detector/
  __init__.py
  cli.py
  models/
    __init__.py
    input.py
    fetch.py
    detection.py
    scoring.py
  input/
    __init__.py
    csv_reader.py
  fetch/
    __init__.py
    client.py
    context_builder.py
  detectors/
    __init__.py
    base.py
    registry.py
    metadata.py
    cookie.py
    header.py
    regex_scope.py
    meta_tag.py
    asset.py
    dom.py
  scoring/
    __init__.py
    policy.py
    score_engines.py
    classify_scores.py
  scanner/
    __init__.py
    scan_targets.py

tests/
  input/
  fetch/
  detectors/
  scoring/
  scanner/
  cli/
```

## Phase 1: Package And Tooling Setup

### Objective

Reshape the generated `uv init` layout into the intended package structure and establish the CLI entrypoint.

### Tasks

1. Create the `webshop_tech_detector/` package hierarchy at repo root.
2. Add all planned package subdirectories with `__init__.py` files.
3. Replace the temporary generated `main.py` entrypoint with a package-based CLI entrypoint.
4. Update `pyproject.toml` to:
   - add runtime dependencies
   - define the console script entrypoint
   - improve project metadata
5. Add an initial `README.md` summary describing the project purpose.

### Testing Requirements

1. Add a basic CLI smoke test proving the package entrypoint can be imported and invoked.
2. Add a packaging-level test or equivalent verification for the console entrypoint if practical.
3. Keep these tests minimal but meaningful: validate the intended package structure and entry wiring, not just arbitrary imports.

### Deliverables

- importable `webshop_tech_detector` package
- executable CLI entrypoint
- updated project metadata
- basic tests for package and entry wiring

## Phase 2: Core Models

### Objective

Create the shared data model used across input parsing, fetching, detection, scoring, and classification.

### Tasks

1. Define input models:
   - `ScanTarget`
2. Define fetch models:
   - `FetchResult`
3. Define detection models and enums:
   - `Engine`
   - `DetectorType`
   - `MatchScope`
   - `DetectorId`
   - `DetectionContext`
   - `Evidence`
4. Define scoring and classification models:
   - `ScoringPolicy`
   - `ClassificationPolicy`
   - `EngineScore`
   - `ClassificationResult`

### Testing Requirements

1. Add unit tests for each significant dataclass and enum behavior.
2. Validate default values, immutability expectations where relevant, and simple construction invariants.
3. Add tests for any helper methods or validation logic added to model types.
4. Keep tests focused on semantic behavior, not just object instantiation.

### Deliverables

- stable model layer used by all other modules
- model-level unit tests

## Phase 3: CSV Input Layer

### Objective

Read and validate the input CSV and produce `ScanTarget` instances.

### Tasks

1. Implement CSV reading from file path.
2. Validate that the CSV contains a `domain` column.
3. Normalize row access through the `ScanTarget` dataclass.
4. Decide how to handle invalid or empty domain values.
5. Return a structured list of scan targets.

### Testing Requirements

1. Add tests for successful parsing of valid CSV input.
2. Add tests for missing `domain` column.
3. Add tests for empty or invalid domain rows.
4. Add tests for any chosen normalization behavior.
5. Use small explicit CSV fixtures so the expected outcomes remain easy to inspect.

### Deliverables

- CSV reader that reliably produces scan targets from the required `domain` column
- CSV parsing and validation tests

## Phase 4: Homepage Fetching

### Objective

Fetch homepage content asynchronously and capture the raw response data needed to build detection context.

### Tasks

1. Implement domain-to-URL normalization for homepage fetches.
2. Implement async homepage fetching using `httpx`.
3. Follow redirects and record both requested and final URL.
4. Capture status code, headers, body, and error state.
5. Decide timeout and redirect limits appropriate for a CLI batch scan.
6. Ensure fetch failures are returned as structured results instead of crashing the pipeline.

### Testing Requirements

1. Add unit tests for domain-to-URL normalization.
2. Add mocked async fetch tests for:
   - successful homepage fetch
   - redirects
   - timeout behavior
   - connection failure behavior
   - non-200 responses
3. Verify that failures are represented as structured `FetchResult` values rather than unexpected escaping exceptions.
4. Avoid live HTTP requests in the default test suite.

### Deliverables

- async homepage fetch client returning `FetchResult`
- fetch-layer tests with mocked network behavior

## Phase 5: Detection Context Builder

### Objective

Transform raw fetch data into a reusable parsed context consumed by detectors.

### Tasks

1. Extract cookies into a normalized mapping.
2. Normalize headers for lookup.
3. Extract inline JavaScript blocks.
4. Extract script source URLs.
5. Extract link hrefs.
6. Extract meta tags.
7. Parse the DOM using the selected HTML parser.
8. Package all derived data into `DetectionContext`.

### Testing Requirements

1. Add focused fixture-based tests for cookie extraction and normalization.
2. Add tests for header normalization.
3. Add tests for inline JS extraction.
4. Add tests for script source and link href extraction.
5. Add tests for meta tag extraction.
6. Add tests that the DOM parser output is usable for downstream detectors.
7. Use compact HTML fixtures that isolate one behavior at a time.

### Deliverables

- single context-building step shared by all detectors
- context-builder unit tests

## Phase 6: Detector Framework

### Objective

Implement the reusable detector system and the stable detector registry.

### Tasks

1. Implement the base `Detector` interface.
2. Implement reusable detector families such as:
   - cookie-name detector
   - header-value detector
   - regex scope detector
   - meta-tag detector
   - asset host detector
   - asset path detector
   - DOM marker detector
3. Ensure detector instances carry:
   - `detector_id`
   - `engine`
   - `detector_type`
   - detector-specific config
4. Create a stable detector metadata mapping such as `DetectorId -> Engine`.
5. Build the detector registry as explicit configured detector instances.

### Testing Requirements

1. Add unit tests for each reusable detector family.
2. For each family, cover:
   - positive match case
   - negative case
   - multiple-match case where relevant
   - empty-input case
3. Add tests for the detector metadata mapping.
4. Add tests for the detector registry to ensure configured IDs remain unique and stable.
5. Ensure tests verify emitted `Evidence` content, not just match counts.

### Deliverables

- reusable detector framework
- explicit detector registry
- explicit detector metadata mapping
- framework and registry tests

## Phase 7: Initial Detector Set

### Objective

Translate the researched homepage characteristics into the first coarse detector set.

### Tasks

1. Implement the initial coarse detectors for UNAS.
2. Implement the initial coarse detectors for Shoprenter.
3. Implement the initial coarse detectors for Shopify.
4. Implement the initial coarse detectors for OpenCart.
5. Implement the initial coarse detectors for WooCommerce.
6. Verify that detector IDs remain coarse and stable.
7. Confirm that detectors emit descriptive evidence without scoring logic.

### Testing Requirements

1. Add detector-specific tests for each configured coarse detector.
2. Use representative fixtures derived from the researched homepage characteristics.
3. Verify both positive and negative cases for each engine signal.
4. Add overlap tests for risky signals, especially where engines can resemble each other.
5. Ensure tests validate the correct `DetectorId` and evidence summary output.

### Deliverables

- first usable detector registry covering all supported engines
- detector-specific signal tests

## Phase 8: Scoring Layer

### Objective

Implement the first aggregation step: per-engine scoring.

### Tasks

1. Implement `ScoringPolicy`.
2. Define initial detector weights keyed by coarse `DetectorId`.
3. Define initial positive combo bonuses keyed by detector ID sets.
4. Define initial per-engine `max_scores` for normalization.
5. Implement score calculation from fired detector IDs to `EngineScore` instances.
6. Ensure repeated evidence from one detector does not inflate scoring.

### Testing Requirements

1. Add unit tests for base detector weighting.
2. Add unit tests for combo bonus application.
3. Add unit tests for per-engine normalization.
4. Add tests proving repeated hits of the same detector ID do not increase score.
5. Add tests covering engines with different maximum scores to verify fair normalization behavior.
6. Keep the score expectations explicit so tuning changes are visible in test diffs.

### Deliverables

- deterministic per-engine scoring based on fired detector IDs
- scoring tests

## Phase 9: Classification Layer

### Objective

Implement the second aggregation step: final validity decision.

### Tasks

1. Implement `ClassificationPolicy`.
2. Define initial threshold and minimum margin values.
3. Sort engine scores descending by normalized score.
4. Select the best score and runner-up.
5. Produce a `ClassificationResult` containing:
   - top engine when valid
   - `is_valid`
   - the full sorted score list

### Testing Requirements

1. Add unit tests for score sorting behavior.
2. Add tests for threshold pass and threshold fail cases.
3. Add tests for minimum margin pass and fail cases.
4. Add tests verifying that invalid classifications still expose the full sorted score list.
5. Add tests for tie and near-tie scenarios.

### Deliverables

- final decision step separated cleanly from scoring
- classification tests

## Phase 10: Scan Orchestration

### Objective

Connect input, fetching, context building, detectors, scoring, and classification into one scan pipeline.

### Tasks

1. Read scan targets from CSV.
2. Fetch homepages asynchronously.
3. Build detection contexts from fetch results.
4. Run detectors sequentially per context.
5. Collapse evidence into fired detector IDs.
6. Score engines.
7. Classify the result.
8. Define the per-target scan result shape exposed to the CLI.

### Testing Requirements

1. Add orchestration tests with mocked fetch results and controlled detector output.
2. Verify that the pipeline calls each stage in the expected order.
3. Verify that per-target results contain the expected classification and score artifacts.
4. Add failure-path tests for fetch errors and malformed pages.
5. Include at least one small end-to-end-style unit test covering a full per-target scan flow without live network calls.

### Deliverables

- end-to-end scanner pipeline for one batch of domains
- orchestration tests

## Phase 11: CLI Integration

### Objective

Expose the scan pipeline through a clean `typer` command.

### Tasks

1. Implement the `scan` command.
2. Accept the input CSV path.
3. Run the scan pipeline.
4. Print useful terminal output for the first version.
5. Decide how much detail to show by default versus later verbose modes.

### Testing Requirements

1. Add CLI tests for successful command execution.
2. Add CLI tests for invalid input path or malformed CSV handling.
3. Add tests verifying the most important default output behavior.
4. Keep CLI tests focused on user-visible behavior rather than internal implementation details.

### Deliverables

- usable CLI entrypoint for batch detection
- CLI behavior tests

## Phase 12: Tuning And Validation

### Objective

Tune the initial detector and scoring model against real-world examples.

### Tasks

1. Build a small curated sample set of known stores for each engine.
2. Run the CLI against that sample set.
3. Inspect score tables and evidence output.
4. Adjust detector config, weights, combo bonuses, threshold, and margin.
5. Prefer returning invalid results over introducing high-confidence false positives.

### Testing Requirements

1. Convert stable real-world learnings into fixture-based regression tests where possible.
2. Add or update tests when detector tuning changes expected behavior.
3. Keep live validation separate from the default unit test suite.

### Deliverables

- first practical scoring baseline with conservative behavior
- regression tests derived from tuning outcomes where stable

## Recommended Implementation Order

The recommended execution order is:

1. Phase 1: Package and tooling setup
2. Phase 2: Core models
3. Phase 3: CSV input layer
4. Phase 4: Homepage fetching
5. Phase 5: Detection context builder
6. Phase 6: Detector framework
7. Phase 7: Initial detector set
8. Phase 8: Scoring layer
9. Phase 9: Classification layer
10. Phase 10: Scan orchestration
11. Phase 11: CLI integration
12. Phase 12: Tuning and validation

## Notes For Implementers

- keep the first version conservative
- prefer `is_valid = false` over misclassification
- avoid introducing engine-specific detector classes if reusable detector instances are enough
- keep detector IDs coarse and stable
- keep scoring logic fully outside the detector layer
- keep classification logic fully outside the scoring step
- every significant functionality should land with meaningful tests in the same phase as the implementation

## Definition Of Done For MVP

The MVP is complete when:

1. the CLI can read a CSV with a `domain` column
2. homepage fetches run asynchronously
3. detectors run against prepared homepage contexts
4. evidence is collapsed into fired detector IDs
5. per-engine scores are computed and normalized
6. classification produces `engine`, `is_valid`, and sorted scores
7. the supported engines are UNAS, Shoprenter, Shopify, OpenCart, and WooCommerce
8. the CLI can process a small real sample set end-to-end
9. every significant implemented behavior is covered by meaningful automated tests
