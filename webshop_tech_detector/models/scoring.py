"""Scoring and classification models."""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping, TypeAlias

from webshop_tech_detector.models.detection import DetectorId, Engine


DetectorWeightMap: TypeAlias = Mapping[DetectorId | str, float]
ComboBonusMap: TypeAlias = Mapping[frozenset[DetectorId | str], float]
MaxScoreMap: TypeAlias = Mapping[Engine | str, float]


@dataclass(slots=True, frozen=True)
class ScoringPolicy:
    """Configuration for converting fired detector IDs into engine scores."""

    detector_weights: DetectorWeightMap = field(default_factory=dict)
    combo_bonuses: ComboBonusMap = field(default_factory=dict)
    max_scores: MaxScoreMap = field(default_factory=dict)

    def __post_init__(self) -> None:
        normalized_weights = {DetectorId(key): float(value) for key, value in self.detector_weights.items()}
        normalized_combos = {
            frozenset(DetectorId(detector_id) for detector_id in combo): float(bonus)
            for combo, bonus in self.combo_bonuses.items()
        }
        normalized_max_scores = {Engine(key): float(value) for key, value in self.max_scores.items()}

        if any(weight < 0 for weight in normalized_weights.values()):
            raise ValueError("ScoringPolicy detector weights must be non-negative.")

        if any(bonus < 0 for bonus in normalized_combos.values()):
            raise ValueError("ScoringPolicy combo bonuses must be non-negative.")

        if any(max_score <= 0 for max_score in normalized_max_scores.values()):
            raise ValueError("ScoringPolicy max_scores must be greater than zero.")

        object.__setattr__(self, "detector_weights", MappingProxyType(normalized_weights))
        object.__setattr__(self, "combo_bonuses", MappingProxyType(normalized_combos))
        object.__setattr__(self, "max_scores", MappingProxyType(normalized_max_scores))


@dataclass(slots=True, frozen=True)
class ClassificationPolicy:
    """Threshold and separation rules for final classification validity."""

    threshold: float
    min_margin: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError("ClassificationPolicy threshold must be between 0.0 and 1.0.")

        if not 0.0 <= self.min_margin <= 1.0:
            raise ValueError("ClassificationPolicy min_margin must be between 0.0 and 1.0.")


@dataclass(slots=True, frozen=True)
class EngineScore:
    """Score details for one engine."""

    engine: Engine
    fired_detector_ids: frozenset[DetectorId] | set[DetectorId | str] | tuple[DetectorId | str, ...] = field(
        default_factory=frozenset
    )
    raw_score: float = 0.0
    normalized_score: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "fired_detector_ids",
            frozenset(DetectorId(detector_id) for detector_id in self.fired_detector_ids),
        )

        if self.raw_score < 0:
            raise ValueError("EngineScore raw_score must be non-negative.")

        if self.normalized_score < 0:
            raise ValueError("EngineScore normalized_score must be non-negative.")

    @property
    def matched(self) -> bool:
        """Return whether any detector fired for the engine."""

        return bool(self.fired_detector_ids)


@dataclass(slots=True, frozen=True)
class ClassificationResult:
    """Final classification output over a sorted list of engine scores."""

    engine: Engine | None
    is_valid: bool
    scores: tuple[EngineScore, ...] = ()

    def __post_init__(self) -> None:
        sorted_scores = tuple(
            sorted(
                self.scores,
                key=lambda score: (score.normalized_score, score.raw_score, score.engine.value),
                reverse=True,
            )
        )
        object.__setattr__(self, "scores", sorted_scores)

        if self.is_valid:
            if not sorted_scores:
                raise ValueError("ClassificationResult requires scores when is_valid is true.")

            expected_engine = sorted_scores[0].engine
            if self.engine != expected_engine:
                raise ValueError(
                    "ClassificationResult engine must match the top score when is_valid is true."
                )
        elif self.engine is not None:
            raise ValueError("ClassificationResult engine must be None when is_valid is false.")

    @property
    def top_score(self) -> EngineScore | None:
        """Return the highest ranked engine score when available."""

        return self.scores[0] if self.scores else None
