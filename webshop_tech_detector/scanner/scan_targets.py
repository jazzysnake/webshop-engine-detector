"""Scan orchestration across input, fetch, detection, scoring, and classification."""

from __future__ import annotations

import asyncio
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from webshop_tech_detector.detectors import DETECTORS
from webshop_tech_detector.fetch.client import FetchClient
from webshop_tech_detector.fetch.context_builder import build_detection_context
from webshop_tech_detector.input.csv_reader import read_scan_targets_csv
from webshop_tech_detector.models import (
    ClassificationPolicy,
    ClassificationResult,
    DetectionContext,
    DetectorId,
    EngineScore,
    Evidence,
    FetchResult,
    ScanTarget,
    ScoringPolicy,
)
from webshop_tech_detector.scoring import (
    DEFAULT_CLASSIFICATION_POLICY,
    DEFAULT_SCORING_POLICY,
    classify_scores,
    score_engines,
)


@dataclass(slots=True, frozen=True)
class TargetScanResult:
    """Inspectable scan output for one target."""

    target: ScanTarget
    fetch_result: FetchResult
    evidence: tuple[Evidence, ...]
    fired_detector_ids: frozenset[DetectorId]
    classification: ClassificationResult

    @property
    def scores(self) -> tuple[EngineScore, ...]:
        """Expose the sorted score table directly on the scan result."""

        return self.classification.scores


class FetchClientLike(Protocol):
    """Structural fetch client interface for scan orchestration."""

    async def fetch_homepage(self, target: ScanTarget) -> FetchResult: ...


class DetectorLike(Protocol):
    """Structural detector interface for scan orchestration."""

    @property
    def detector_id(self) -> DetectorId: ...

    def detect(self, ctx: DetectionContext) -> list[Evidence]: ...


async def scan_targets_from_csv(
    csv_path: str | Path,
    *,
    fetch_client: FetchClientLike | None = None,
    detectors: Sequence[DetectorLike] = DETECTORS,
    scoring_policy: ScoringPolicy = DEFAULT_SCORING_POLICY,
    classification_policy: ClassificationPolicy = DEFAULT_CLASSIFICATION_POLICY,
) -> list[TargetScanResult]:
    """Read targets from CSV and scan them."""

    targets = read_scan_targets_csv(csv_path)
    return await scan_targets(
        targets,
        fetch_client=fetch_client,
        detectors=detectors,
        scoring_policy=scoring_policy,
        classification_policy=classification_policy,
    )


async def scan_targets(
    targets: Iterable[ScanTarget],
    *,
    fetch_client: FetchClientLike | None = None,
    detectors: Sequence[DetectorLike] = DETECTORS,
    scoring_policy: ScoringPolicy = DEFAULT_SCORING_POLICY,
    classification_policy: ClassificationPolicy = DEFAULT_CLASSIFICATION_POLICY,
) -> list[TargetScanResult]:
    """Scan a batch of targets using the full detection pipeline."""

    normalized_targets = tuple(targets)
    if fetch_client is None:
        async with FetchClient() as owned_fetch_client:
            return await _scan_targets(
                normalized_targets,
                fetch_client=owned_fetch_client,
                detectors=detectors,
                scoring_policy=scoring_policy,
                classification_policy=classification_policy,
            )

    return await _scan_targets(
        normalized_targets,
        fetch_client=fetch_client,
        detectors=detectors,
        scoring_policy=scoring_policy,
        classification_policy=classification_policy,
    )


async def _scan_targets(
    targets: Sequence[ScanTarget],
    *,
    fetch_client: FetchClientLike,
    detectors: Sequence[DetectorLike],
    scoring_policy: ScoringPolicy,
    classification_policy: ClassificationPolicy,
) -> list[TargetScanResult]:
    fetch_results = await asyncio.gather(*(fetch_client.fetch_homepage(target) for target in targets))

    results: list[TargetScanResult] = []
    for fetch_result in fetch_results:
        context = build_detection_context(fetch_result)
        evidence = _run_detectors(context, detectors)
        fired_detector_ids = frozenset(item.detector_id for item in evidence)
        scores = score_engines(fired_detector_ids, scoring_policy)
        classification = classify_scores(scores, classification_policy)

        results.append(
            TargetScanResult(
                target=fetch_result.target,
                fetch_result=fetch_result,
                evidence=tuple(evidence),
                fired_detector_ids=fired_detector_ids,
                classification=classification,
            )
        )

    return results


def _run_detectors(fetch_context: DetectionContext, detectors: Sequence[DetectorLike]) -> list[Evidence]:
    evidence: list[Evidence] = []
    for detector in detectors:
        evidence.extend(detector.detect(fetch_context))

    return evidence


__all__ = ["TargetScanResult", "scan_targets", "scan_targets_from_csv"]
