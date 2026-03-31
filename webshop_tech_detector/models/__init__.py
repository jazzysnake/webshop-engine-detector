"""Shared model exports."""

from webshop_tech_detector.models.detection import (
    DetectionContext,
    DetectorId,
    DetectorType,
    Engine,
    Evidence,
    MatchScope,
)
from webshop_tech_detector.models.fetch import FetchErrorKind, FetchResult
from webshop_tech_detector.models.input import ScanTarget
from webshop_tech_detector.models.scoring import (
    ClassificationPolicy,
    ClassificationResult,
    EngineScore,
    ScoringPolicy,
)

__all__ = [
    "ClassificationPolicy",
    "ClassificationResult",
    "DetectionContext",
    "DetectorId",
    "DetectorType",
    "Engine",
    "EngineScore",
    "Evidence",
    "FetchErrorKind",
    "FetchResult",
    "MatchScope",
    "ScanTarget",
    "ScoringPolicy",
]
