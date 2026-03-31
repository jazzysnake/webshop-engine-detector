# Aggregator Architecture

## Goal

Define how detector output should be transformed into per-engine scores and then into a final webshop engine classification.

The aggregation layer should remain simple, interpretable, and conservative in the first version.

## Core Principles

1. Aggregation operates on fired detector IDs, not raw match counts.
2. The process is explicitly two-step: scoring, then classification.
3. Detector weights are keyed by predefined coarse `DetectorId` values.
4. Positive combo bonuses are applied to raw scores before normalization.
5. Final engine comparison should use normalized scores so engines with different detector coverage remain comparable.
6. If evidence is insufficient or ambiguous, the result should be invalid rather than forced into an engine prediction.

## Two-Step Model

The aggregation flow should be split into two distinct stages:

1. scoring
2. classification

### Step 1: Scoring

Input:

- fired detector IDs

Output:

- a score object for every supported engine

Responsibilities:

- group fired detector IDs by engine
- apply detector weights
- apply positive combo bonuses
- compute raw score
- compute normalized score

### Step 2: Classification

Input:

- sorted per-engine scores

Output:

- final classification result

Responsibilities:

- sort engine scores descending
- identify the best engine and runner-up
- decide whether the best score is valid using threshold and margin rules
- return a result object that exposes the full sorted score list

## Input To Scoring

The detector layer may emit multiple `Evidence` rows per detector, but scoring should usually collapse them into a set of fired detector IDs:

```python
fired_detector_ids = {e.detector_id for e in evidence}
```

This ensures that one noisy detector cannot dominate the score just because it matched many times on the same homepage.

## Why Normalization Is Needed

Different engines may have different numbers of configured detectors and different amounts of available homepage evidence.

Example:

- Shopify may have more strong homepage signals than UNAS
- WooCommerce may expose many partial markers on some homepages
- OpenCart may rely on fewer but more specific indicators

If aggregation uses only raw score totals, engines with larger detector sets may gain an unfair advantage.

To avoid this, the final comparison should use normalized scores.

## Recommended Scoring Model

For each engine:

1. Compute raw score from fired detector IDs using predefined detector weights
2. Add any positive combo bonuses for matching detector combinations
3. Compute a normalized score by dividing the raw score by the engine's configured maximum score

Conceptually:

```python
raw_score = sum(detector_weights[id] for id in fired_detector_ids_for_engine)
raw_score += sum(applicable_combo_bonuses)
normalized_score = raw_score / max_score_for_engine
```

## Detector Weighting

Weights should be keyed by coarse `DetectorId` values.

Examples:

- `shopify.backend_identity`
- `unas.cookie`
- `woocommerce.js_global`
- `opencart.route_pattern`

This keeps aggregation stable even if the internal matching logic of a detector evolves.

## Combo Bonuses

Combo bonuses should be small, positive, and only reward meaningful co-occurrence of signals.

Examples:

- Shopify
  - `backend_identity + meta_tag`
  - `meta_tag + script_tag`
- WooCommerce
  - `meta_tag + js_global`
  - `js_global + asset_path`
- OpenCart
  - `cookie + route_pattern`
  - `cookie + asset_path`
- Shoprenter
  - `backend_identity + asset_host`
- UNAS
  - `cookie + js_global`

Bonuses should be applied to the raw score first, then normalized.

This keeps the engine score scale internally consistent.

## Maximum Score Per Engine

Each engine should have a configured maximum score used for normalization.

This should reflect the total scoring capacity of that engine's configured detectors and relevant combo bonuses.

Conceptually:

```python
normalized_score = raw_score / max_score_for_engine
```

The exact configuration can evolve, but the intent is:

- engines remain comparable even with different detector inventories
- score tuning remains explicit and inspectable

## Classification Step

After normalized scores are computed for all engines, classification should:

1. sort the engine scores in descending order
2. identify the best score and the runner-up
3. mark the result as valid only if:
   - the best normalized score is at or above a configured threshold
   - and its lead over the runner-up is at or above a configured minimum margin

The result should still include the full sorted list of engine scores even when the classification is not valid.

## Invalid Result Handling

The classification should be invalid when any of the following apply:

1. no engine crosses the minimum normalized threshold
2. the top two engines are too close
3. only weak or low-confidence detectors fired
4. homepage fetch or parsing failed badly enough that evidence is incomplete

It is preferable to return an invalid classification rather than overpredict.

## Scoring Philosophy

The first version should be optimized for precision over recall.

That means:

- strong, platform-specific signals should matter most
- low-confidence route or DOM heuristics should contribute less
- repeated matches from a single detector should not inflate confidence
- borderline cases should fall back to `unknown`

## Policy Split

The policy model should also be split into scoring policy and classification policy.

### Scoring policy

```python
@dataclass(slots=True, frozen=True)
class ScoringPolicy:
    detector_weights: dict[DetectorId, float]
    combo_bonuses: dict[frozenset[DetectorId], float]
    max_scores: dict[Engine, float]
```
```

### Classification policy

```python
@dataclass(slots=True, frozen=True)
class ClassificationPolicy:
    threshold: float
    min_margin: float
```
```

This keeps scoring and final decision logic separate and independently tunable.

## Output Shapes

Suggested per-engine score shape:

```python
@dataclass(slots=True, frozen=True)
class EngineScore:
    engine: Engine
    fired_detector_ids: frozenset[DetectorId]
    raw_score: float
    normalized_score: float
```
```

Suggested classification result shape:

```python
@dataclass(slots=True, frozen=True)
class ClassificationResult:
    engine: Engine | None
    is_valid: bool
    scores: list[EngineScore]
```
```

Notes:

- `scores` should be sorted descending by `normalized_score`
- `engine` is the top engine when the result is valid
- `engine` is `None` when the result is not valid
- `is_valid` replaces `is_unknown` as the clearer state signal

## Practical Takeaway

The aggregation layer should be explicitly two-step. First, scoring computes normalized per-engine scores from fired coarse detector IDs using positive weights and combo bonuses. Second, classification sorts those scores and decides whether the best engine is valid based on threshold and margin rules. The result should always expose the sorted engine scores, even when no valid classification is possible.
