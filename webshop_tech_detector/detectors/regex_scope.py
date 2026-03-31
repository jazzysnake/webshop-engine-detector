"""Regex-based detectors for textual detection scopes."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Pattern

from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.models import DetectionContext, DetectorType, Evidence, MatchScope

_TEXT_SCOPES = {
    MatchScope.FINAL_URL,
    MatchScope.HTML_RAW,
    MatchScope.INLINE_JS,
    MatchScope.SCRIPT_SRCS,
    MatchScope.LINK_HREFS,
}


@dataclass(slots=True, frozen=True)
class RegexScopeDetector(Detector):
    """Match regex patterns against one normalized textual scope."""

    scope: MatchScope
    patterns: tuple[Pattern[str], ...]
    summary: str
    required_substrings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(
            DetectorType.JS_GLOBAL,
            DetectorType.BACKEND_IDENTITY,
            DetectorType.HTML_PATTERN,
            DetectorType.ROUTE_PATTERN,
        )

        if self.scope not in _TEXT_SCOPES:
            raise ValueError(f"RegexScopeDetector does not support scope {self.scope.value!r}.")
        if not self.patterns:
            raise ValueError("RegexScopeDetector requires at least one pattern.")

        required_substrings = tuple(value.strip() for value in self.required_substrings if value.strip())
        object.__setattr__(self, "summary", self.summary.strip())
        object.__setattr__(self, "required_substrings", required_substrings)

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        evidence: list[Evidence] = []
        seen_values: set[str] = set()

        for text in self._get_texts(ctx):
            if self.required_substrings and not all(value in text for value in self.required_substrings):
                continue

            for pattern in self.patterns:
                for match in pattern.finditer(text):
                    matched_value = match.group(0).strip()
                    if not matched_value or matched_value in seen_values:
                        continue

                    seen_values.add(matched_value)
                    evidence.append(
                        self._evidence(
                            scope=self.scope,
                            summary=self.summary,
                            value=matched_value,
                        )
                    )

        return evidence

    def _get_texts(self, ctx: DetectionContext) -> tuple[str, ...]:
        if self.scope is MatchScope.FINAL_URL:
            return (ctx.final_url,) if ctx.final_url else ()
        if self.scope is MatchScope.HTML_RAW:
            return (ctx.html_raw,) if ctx.html_raw else ()
        if self.scope is MatchScope.INLINE_JS:
            return tuple(text for text in ctx.inline_js if text)
        if self.scope is MatchScope.SCRIPT_SRCS:
            return tuple(text for text in ctx.script_srcs if text)
        if self.scope is MatchScope.LINK_HREFS:
            return tuple(text for text in ctx.link_hrefs if text)
        raise AssertionError(f"Unsupported regex scope: {self.scope.value}")


__all__ = ["RegexScopeDetector"]
