"""Asset URL detector families."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Pattern
from urllib.parse import urlparse

from webshop_tech_detector.detectors.base import Detector
from webshop_tech_detector.models import DetectionContext, DetectorType, Evidence, MatchScope


@dataclass(slots=True, frozen=True)
class AssetHostDetector(Detector):
    """Match asset hosts by configured suffixes."""

    host_suffixes: tuple[str, ...]
    summary: str

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(DetectorType.ASSET_HOST)

        host_suffixes = tuple(value.strip().lower() for value in self.host_suffixes if value.strip())
        if not host_suffixes:
            raise ValueError("AssetHostDetector requires at least one host suffix.")

        object.__setattr__(self, "host_suffixes", host_suffixes)
        object.__setattr__(self, "summary", self.summary.strip())

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        evidence: list[Evidence] = []
        seen_hosts: set[str] = set()

        for asset_url in _iter_asset_urls(ctx):
            hostname = (urlparse(asset_url).hostname or "").lower()
            if not hostname or hostname in seen_hosts:
                continue
            if not any(_host_matches(hostname, suffix) for suffix in self.host_suffixes):
                continue

            seen_hosts.add(hostname)
            evidence.append(
                self._evidence(
                    scope=MatchScope.SCRIPT_SRCS,
                    summary=self.summary,
                    value=hostname,
                )
            )

        return evidence


@dataclass(slots=True, frozen=True)
class AssetPathDetector(Detector):
    """Match asset path conventions across script and link URLs."""

    path_patterns: tuple[Pattern[str], ...]
    summary: str

    def __post_init__(self) -> None:
        Detector.__post_init__(self)
        self._validate_allowed_types(DetectorType.ASSET_PATH)

        if not self.path_patterns:
            raise ValueError("AssetPathDetector requires at least one path pattern.")

        object.__setattr__(self, "summary", self.summary.strip())

    def detect(self, ctx: DetectionContext) -> list[Evidence]:
        evidence: list[Evidence] = []
        seen_values: set[str] = set()

        for asset_url in _iter_asset_urls(ctx):
            path = urlparse(asset_url).path or asset_url
            for pattern in self.path_patterns:
                for match in pattern.finditer(path):
                    matched_value = match.group(0).strip()
                    if not matched_value or matched_value in seen_values:
                        continue

                    seen_values.add(matched_value)
                    scope = MatchScope.SCRIPT_SRCS if asset_url in ctx.script_srcs else MatchScope.LINK_HREFS
                    evidence.append(
                        self._evidence(
                            scope=scope,
                            summary=self.summary,
                            value=matched_value,
                        )
                    )

        return evidence


def _iter_asset_urls(ctx: DetectionContext) -> Iterator[str]:
    for asset_url in ctx.script_srcs:
        if asset_url:
            yield asset_url

    for asset_url in ctx.link_hrefs:
        if asset_url:
            yield asset_url


def _host_matches(hostname: str, suffix: str) -> bool:
    return hostname == suffix or hostname.endswith(f".{suffix}")


__all__ = ["AssetHostDetector", "AssetPathDetector"]
