# Aggregator Implementation

## Goal

Define the refined implementation model for the two-step aggregation flow:

1. scoring
2. classification

This document focuses on the code-level shapes and boundaries between these two responsibilities.

## Core Principles

1. Scoring and classification are separate steps.
2. Scoring operates on fired detector IDs.
3. Classification operates on per-engine scores.
4. Detector weights are keyed by coarse `DetectorId` values.
5. Combo bonuses are positive-only in the first version.
6. Combo bonuses are applied to raw scores before normalization.
7. The final result should expose all sorted engine scores.

## Step 1: Scoring

Scoring transforms detector output into one score per engine.

Input:

- `fired_detector_ids: frozenset[DetectorId]`

Output:

- `list[EngineScore]`

Responsibilities:

- map detector IDs to engines
- group fired detector IDs by engine
- sum base detector weights
- apply positive combo bonuses
- normalize raw scores using per-engine maximum score

## Scoring Policy

```python
@dataclass(slots=True, frozen=True)
class ScoringPolicy:
    detector_weights: dict[DetectorId, float]
    combo_bonuses: dict[frozenset[DetectorId], float]
    max_scores: dict[Engine, float]
```
```

Notes:

- `detector_weights` contains base signal contributions
- `combo_bonuses` contains synergy bonuses for meaningful detector combinations
- `max_scores` is used for per-engine normalization

## Engine Score Shape

```python
@dataclass(slots=True, frozen=True)
class EngineScore:
    engine: Engine
    fired_detector_ids: frozenset[DetectorId]
    raw_score: float
    normalized_score: float
```
```

This object should represent the scoring state for a single engine after all scoring rules have been applied.

## Scoring Flow

Conceptually:

```python
def score_engines(
    fired_detector_ids: frozenset[DetectorId],
    scoring_policy: ScoringPolicy,
) -> list[EngineScore]:
    ...
```
```

Suggested internal flow:

1. partition `fired_detector_ids` by engine
2. for each engine:
   - sum detector weights for that engine's fired IDs
   - add any applicable combo bonuses
   - normalize using `max_scores[engine]`
3. return one `EngineScore` per engine

Conceptual formula:

```python
raw_score = sum(detector_weights[id] for id in fired_ids_for_engine)
raw_score += sum(bonus for combo, bonus in combo_bonuses.items() if combo <= fired_ids_for_engine)
normalized_score = raw_score / max_scores[engine]
```
```

## Step 2: Classification

Classification transforms the per-engine score list into a final decision.

Input:

- `list[EngineScore]`

Output:

- `ClassificationResult`

Responsibilities:

- sort scores descending
- identify the best score and second-best score
- decide whether the best score is valid
- expose the sorted score list regardless of validity

## Classification Policy

```python
@dataclass(slots=True, frozen=True)
class ClassificationPolicy:
    threshold: float
    min_margin: float
```
```

Notes:

- `threshold` is the minimum normalized score required for a valid classification
- `min_margin` is the minimum lead over the runner-up required for a valid classification

## Classification Result Shape

```python
@dataclass(slots=True, frozen=True)
class ClassificationResult:
    engine: Engine | None
    is_valid: bool
    scores: list[EngineScore]
```
```

Rules:

- `scores` must be sorted descending by `normalized_score`
- `engine` is the first engine in that sorted list when the result is valid
- `engine` is `None` when the result is not valid
- `is_valid` is the primary validity signal

## Classification Flow

Conceptually:

```python
def classify_scores(
    scores: list[EngineScore],
    classification_policy: ClassificationPolicy,
) -> ClassificationResult:
    ...
```
```

Suggested internal flow:

1. sort `scores` descending by `normalized_score`
2. select best and runner-up
3. compute validity:
   - `best.normalized_score >= threshold`
   - `(best.normalized_score - runner_up.normalized_score) >= min_margin`
4. return `ClassificationResult`

## Why This Split Matters

Separating scoring from classification provides:

- easier tuning of weights without changing final decision rules
- easier tuning of threshold and margin without touching scoring
- simpler tests for both stages
- better debuggability because the ranked score table is always available

## Recommended Boundary With Detection

The detector layer should stop at evidence emission.

The minimal contract from detection into scoring should be:

```python
fired_detector_ids = frozenset(e.detector_id for e in evidence)
```
```

This keeps repeated evidence from one detector from inflating engine scores.

## Practical Takeaway

The implementation should have a dedicated scoring step that turns fired detector IDs into normalized `EngineScore` objects, and a separate classification step that turns sorted engine scores into a `ClassificationResult` with `engine`, `is_valid`, and the full descending score list.
