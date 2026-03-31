"""Input-facing models."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlsplit


def normalize_scan_domain(domain: str) -> str:
    """Normalize a user-provided domain or host:port value."""

    normalized_domain = domain.strip()
    if not normalized_domain:
        raise ValueError("ScanTarget domain must not be blank.")

    if any(character.isspace() for character in normalized_domain):
        raise ValueError("ScanTarget domain must not contain whitespace.")

    parsed = urlsplit(f"//{normalized_domain}")
    if parsed.scheme or parsed.path or parsed.query or parsed.fragment:
        raise ValueError("ScanTarget domain must be a bare domain or host:port value.")

    try:
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("ScanTarget domain contains an invalid port.") from exc

    if hostname is None:
        raise ValueError("ScanTarget domain must include a hostname.")

    if ":" in hostname and not hostname.startswith("["):
        normalized_host = f"[{hostname.lower()}]"
    else:
        normalized_host = hostname.lower()

    if port is None:
        return normalized_host

    return f"{normalized_host}:{port}"


@dataclass(slots=True, frozen=True)
class ScanTarget:
    """Represents one webshop target from the input source."""

    domain: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "domain", normalize_scan_domain(self.domain))
