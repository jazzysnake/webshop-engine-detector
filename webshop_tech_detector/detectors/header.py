"""Header-based detector family."""

from __future__ import annotations

from dataclasses import dataclass

from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.models import DetectionContext, DetectorType, Evidence, MatchScope


@dataclass(slots=True, frozen=True)
class HeaderContainsDetector(Detector):
    """Match one header when its value contains configured fragments."""

    header_name: str
    value_fragments: tuple[str, ...]
    summary: str
    match_all_fragments: bool = False
    case_sensitive: bool = False

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(DetectorType.HEADER)

        header_name = self.header_name.strip().lower()
        fragments = tuple(fragment.strip() for fragment in self.value_fragments if fragment.strip())
        if not header_name:
            raise ValueError("HeaderContainsDetector requires a header name.")
        if not fragments:
            raise ValueError("HeaderContainsDetector requires at least one value fragment.")

        object.__setattr__(self, "header_name", header_name)
        object.__setattr__(self, "value_fragments", fragments)
        object.__setattr__(self, "summary", self.summary.strip())

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        header_value = ctx.headers.get(self.header_name)
        if header_value is None:
            return []

        candidate = header_value if self.case_sensitive else header_value.lower()
        fragments = self.value_fragments
        if not self.case_sensitive:
            fragments = tuple(fragment.lower() for fragment in fragments)

        matched = all(fragment in candidate for fragment in fragments)
        if not self.match_all_fragments:
            matched = any(fragment in candidate for fragment in fragments)

        if not matched:
            return []

        return [
            self._evidence(
                scope=MatchScope.HEADERS,
                summary=self.summary,
                value=header_value,
            )
        ]


__all__ = ["HeaderContainsDetector"]
