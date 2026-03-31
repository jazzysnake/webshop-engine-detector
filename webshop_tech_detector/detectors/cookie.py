"""Cookie-based detector family."""

from __future__ import annotations

from dataclasses import dataclass

from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.models import DetectionContext, DetectorType, Evidence, MatchScope


@dataclass(slots=True, frozen=True)
class CookieNameDetector(Detector):
    """Match configured cookie names exactly."""

    cookie_names: frozenset[str]
    summary_template: str

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(DetectorType.COOKIE)

        normalized_cookie_names = frozenset(name.strip() for name in self.cookie_names if name.strip())
        if not normalized_cookie_names:
            raise ValueError("CookieNameDetector requires at least one cookie name.")

        object.__setattr__(self, "cookie_names", normalized_cookie_names)
        object.__setattr__(self, "summary_template", self.summary_template.strip())

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        matches = sorted(self.cookie_names.intersection(ctx.cookies))
        return [
            self._evidence(
                scope=MatchScope.COOKIES,
                summary=self.summary_template.format(cookie=cookie_name),
                value=cookie_name,
            )
            for cookie_name in matches
        ]


__all__ = ["CookieNameDetector"]
