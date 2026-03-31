"""DOM-selector-based detector family."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, cast

from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.models import DetectionContext, DetectorType, Evidence, MatchScope


class _SelectableDom(Protocol):
    def select(self, selector: str) -> object:
        ...


@dataclass(slots=True, frozen=True)
class DomSelectorDetector(Detector):
    """Match configured CSS selectors against the parsed homepage DOM."""

    selectors: tuple[str, ...]
    summary_template: str

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(DetectorType.DOM_MARKER, DetectorType.SCRIPT_TAG)

        selectors = tuple(selector.strip() for selector in self.selectors if selector.strip())
        if not selectors:
            raise ValueError("DomSelectorDetector requires at least one CSS selector.")

        object.__setattr__(self, "selectors", selectors)
        object.__setattr__(self, "summary_template", self.summary_template.strip())

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        if ctx.dom is None or not hasattr(ctx.dom, "select"):
            return []

        dom = cast(_SelectableDom, ctx.dom)

        evidence: list[Evidence] = []
        for selector in self.selectors:
            if not dom.select(selector):
                continue

            evidence.append(
                self._evidence(
                    scope=MatchScope.DOM,
                    summary=self.summary_template.format(selector=selector),
                    value=selector,
                )
            )

        return evidence


__all__ = ["DomSelectorDetector"]
