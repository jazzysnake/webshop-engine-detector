"""Fetch-layer models."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Mapping

from webshop_tech_detector.models.input import ScanTarget


class FetchErrorKind(StrEnum):
    """Expected homepage fetch failure categories."""

    INVALID_TARGET = "invalid_target"
    NETWORK = "network"
    TIMEOUT = "timeout"


@dataclass(slots=True, frozen=True)
class FetchResult:
    """Normalized homepage fetch output for one target."""

    target: ScanTarget
    requested_url: str
    final_url: str | None = None
    status_code: int | None = None
    headers: Mapping[str, str] = field(default_factory=dict)
    cookies: Mapping[str, str] = field(default_factory=dict)
    body: str | None = None
    error_kind: FetchErrorKind | None = None
    error: str | None = None

    def __post_init__(self) -> None:
        requested_url = self.requested_url.strip()
        if not requested_url:
            raise ValueError("FetchResult requested_url must not be blank.")

        object.__setattr__(self, "requested_url", requested_url)
        object.__setattr__(self, "headers", MappingProxyType(dict(self.headers)))
        object.__setattr__(self, "cookies", MappingProxyType(dict(self.cookies)))

    @property
    def effective_url(self) -> str:
        """Return the final URL when available, otherwise the requested URL."""

        return self.final_url or self.requested_url

    @property
    def is_success(self) -> bool:
        """Return whether the fetch completed without an explicit error."""

        return self.error is None and self.status_code is not None and 200 <= self.status_code < 400
