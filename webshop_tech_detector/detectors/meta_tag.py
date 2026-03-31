"""Meta-tag-based detector family."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping, Pattern

from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.models import DetectionContext, DetectorType, Evidence, MatchScope


@dataclass(slots=True, frozen=True)
class MetaTagRule:
    """One concrete meta-tag signature matched by a reusable detector."""

    summary: str
    attributes: Mapping[str, Pattern[str]]

    def __post_init__(self) -> None:
        normalized_attributes = {
            key.strip().lower(): value for key, value in self.attributes.items() if key.strip()
        }
        if not normalized_attributes:
            raise ValueError("MetaTagRule requires at least one attribute matcher.")

        object.__setattr__(self, "summary", self.summary.strip())
        object.__setattr__(self, "attributes", MappingProxyType(normalized_attributes))


@dataclass(slots=True, frozen=True)
class MetaTagDetector(Detector):
    """Match one of several configured meta-tag attribute rules."""

    rules: tuple[MetaTagRule, ...]

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(DetectorType.META_TAG)

        if not self.rules:
            raise ValueError("MetaTagDetector requires at least one rule.")

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        evidence: list[Evidence] = []
        seen_values: set[tuple[str, str]] = set()

        for meta_tag in ctx.meta_tags:
            for rule in self.rules:
                if not self._matches(rule, meta_tag):
                    continue

                value = ", ".join(
                    f"{attribute}={meta_tag[attribute]}" for attribute in rule.attributes if attribute in meta_tag
                )
                identity = (rule.summary, value)
                if identity in seen_values:
                    continue

                seen_values.add(identity)
                evidence.append(
                    self._evidence(
                        scope=MatchScope.META_TAGS,
                        summary=rule.summary,
                        value=value,
                    )
                )

        return evidence

    def _matches(self, rule: MetaTagRule, meta_tag: Mapping[str, str]) -> bool:
        for attribute, pattern in rule.attributes.items():
            value = meta_tag.get(attribute)
            if value is None or pattern.search(value) is None:
                return False

        return True


__all__ = ["MetaTagDetector", "MetaTagRule"]
