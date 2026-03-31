"""Common detector interface and helpers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from webshop_tech_detector.detectors.metadata import DETECTOR_METADATA
from webshop_tech_detector.models import (
    DetectionContext,
    DetectorId,
    DetectorType,
    Engine,
    Evidence,
    MatchScope,
)


@dataclass(slots=True, frozen=True)
class Detector(ABC):
    """Common detector contract implemented by configured detector families."""

    detector_id: DetectorId

    def __post_init__(self) -> None:
        if self.detector_id not in DETECTOR_METADATA:
            raise ValueError(f"Unknown detector metadata for {self.detector_id!r}.")

    @property
    def engine(self) -> Engine:
        """Return the engine that owns this detector identifier."""

        return DETECTOR_METADATA[self.detector_id].engine

    @property
    def detector_type(self) -> DetectorType:
        """Return the stable detector family for this detector identifier."""

        return DETECTOR_METADATA[self.detector_id].detector_type

    @abstractmethod
    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        """Emit descriptive evidence for this detector when matches are present."""

    def _validate_allowed_types(self, *allowed_types: DetectorType) -> None:
        if self.detector_type not in allowed_types:
            allowed = ", ".join(detector_type.value for detector_type in allowed_types)
            raise ValueError(
                f"{type(self).__name__} cannot be configured with {self.detector_id.value}; "
                f"allowed detector types: {allowed}."
            )

    def _evidence(self, *, scope: MatchScope, summary: str, value: str | None = None) -> Evidence:
        return Evidence(
            detector_id=self.detector_id,
            scope=scope,
            summary=summary,
            value=value,
        )


__all__ = ["Detector"]
