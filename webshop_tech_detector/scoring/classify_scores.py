"""Convert engine scores into a final classification result."""

from __future__ import annotations

from collections.abc import Iterable

from webshop_tech_detector.models import ClassificationPolicy, ClassificationResult, EngineScore
from webshop_tech_detector.scoring.policy import DEFAULT_CLASSIFICATION_POLICY


def classify_scores(
    scores: Iterable[EngineScore],
    classification_policy: ClassificationPolicy = DEFAULT_CLASSIFICATION_POLICY,
) -> ClassificationResult:
    """Classify a sorted engine score table into a valid or invalid result."""

    sorted_scores = tuple(
        sorted(
            scores,
            key=lambda score: (score.normalized_score, score.raw_score, score.engine.value),
            reverse=True,
        )
    )
    if not sorted_scores:
        return ClassificationResult(engine=None, is_valid=False, scores=())

    best_score = sorted_scores[0]
    runner_up_score = sorted_scores[1] if len(sorted_scores) > 1 else None
    runner_up_normalized = runner_up_score.normalized_score if runner_up_score is not None else 0.0

    is_valid = (
        best_score.normalized_score >= classification_policy.threshold
        and (best_score.normalized_score - runner_up_normalized) >= classification_policy.min_margin
    )

    return ClassificationResult(
        engine=best_score.engine if is_valid else None,
        is_valid=is_valid,
        scores=sorted_scores,
    )


__all__ = ["classify_scores"]
