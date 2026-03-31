"""Convert fired detector IDs into per-engine scores."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

from webshop_tech_detector.models import DetectorId, Engine, EngineScore, ScoringPolicy
from webshop_tech_detector.scoring.policy import DEFAULT_SCORING_POLICY


def score_engines(
    fired_detector_ids: Iterable[DetectorId | str],
    scoring_policy: ScoringPolicy = DEFAULT_SCORING_POLICY,
) -> tuple[EngineScore, ...]:
    """Score all supported engines from fired detector IDs."""

    normalized_ids = frozenset(DetectorId(detector_id) for detector_id in fired_detector_ids)
    fired_ids_by_engine: dict[Engine, set[DetectorId]] = defaultdict(set)

    for detector_id in normalized_ids:
        fired_ids_by_engine[detector_id.engine].add(detector_id)

    scores: list[EngineScore] = []
    for engine in Engine:
        engine_detector_ids = frozenset(fired_ids_by_engine.get(engine, set()))
        raw_score = sum(scoring_policy.detector_weights.get(detector_id, 0.0) for detector_id in engine_detector_ids)
        raw_score += _combo_bonus_total(engine_detector_ids, scoring_policy)

        max_score = scoring_policy.max_scores[engine]
        normalized_score = raw_score / max_score

        scores.append(
            EngineScore(
                engine=engine,
                fired_detector_ids=engine_detector_ids,
                raw_score=raw_score,
                normalized_score=normalized_score,
            )
        )

    return tuple(scores)


def _combo_bonus_total(engine_detector_ids: frozenset[DetectorId], scoring_policy: ScoringPolicy) -> float:
    total = 0.0
    for combo_detector_ids, bonus in scoring_policy.combo_bonuses.items():
        if combo_detector_ids <= engine_detector_ids:
            total += bonus

    return total


__all__ = ["score_engines"]
