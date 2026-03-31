"""Async homepage fetching with structured results."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol
from urllib.parse import urlsplit, urlunsplit

import httpx

from webshop_tech_detector.models.fetch import FetchErrorKind, FetchResult
from webshop_tech_detector.models.input import ScanTarget, normalize_scan_domain


DEFAULT_REQUEST_HEADERS = {
    "user-agent": "webshop-tech-detector/0.1 (+https://example.invalid)",
    "accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
}


class ResponseLike(Protocol):
    """Minimal response interface needed by the fetch client."""

    status_code: int
    headers: Mapping[str, str]
    text: str
    url: Any
    cookies: Any


class AsyncHTTPClient(Protocol):
    """Minimal async HTTP client interface needed by the fetch client."""

    async def get(
        self,
        url: str,
        *,
        headers: Mapping[str, str],
        timeout: float,
        follow_redirects: bool,
    ) -> ResponseLike: ...

    async def aclose(self) -> None: ...


def normalize_target_url(domain: str) -> str:
    """Normalize a scan target domain into a homepage URL."""

    normalized_domain = normalize_scan_domain(domain)
    parsed = urlsplit(f"//{normalized_domain}")

    hostname = parsed.hostname
    if hostname is None:
        raise ValueError("Scan target domain must include a hostname.")

    if ":" in hostname and not hostname.startswith("["):
        host = f"[{hostname}]"
    else:
        host = hostname

    if parsed.port is None:
        netloc = host
    else:
        netloc = f"{host}:{parsed.port}"

    return urlunsplit(("https", netloc, "", "", ""))


class FetchClient:
    """Fetch homepage HTML using an injected async HTTP client."""

    def __init__(
        self,
        http_client: AsyncHTTPClient | None = None,
        *,
        timeout: float = 10.0,
        request_headers: Mapping[str, str] | None = None,
    ) -> None:
        self._owns_client = http_client is None
        self._http_client = http_client or httpx.AsyncClient()
        self._timeout = timeout
        self._request_headers = dict(DEFAULT_REQUEST_HEADERS)
        if request_headers is not None:
            self._request_headers.update(dict(request_headers))

    async def __aenter__(self) -> FetchClient:
        return self

    async def __aexit__(self, *_args: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        """Close the owned HTTP client when needed."""

        if self._owns_client and hasattr(self._http_client, "aclose"):
            await self._http_client.aclose()

    async def fetch_homepage(self, target: ScanTarget) -> FetchResult:
        """Fetch one target homepage and convert expected failures to FetchResult."""

        try:
            requested_url = normalize_target_url(target.domain)
        except ValueError as exc:
            return FetchResult(
                target=target,
                requested_url=f"https://{target.domain}",
                error_kind=FetchErrorKind.INVALID_TARGET,
                error=str(exc),
            )

        try:
            response = await self._http_client.get(
                requested_url,
                headers=self._request_headers,
                timeout=self._timeout,
                follow_redirects=True,
            )
        except httpx.InvalidURL as exc:
            return FetchResult(
                target=target,
                requested_url=requested_url,
                error_kind=FetchErrorKind.INVALID_TARGET,
                error=str(exc),
            )
        except (httpx.TimeoutException, TimeoutError) as exc:
            return FetchResult(
                target=target,
                requested_url=requested_url,
                error_kind=FetchErrorKind.TIMEOUT,
                error=str(exc),
            )
        except (httpx.RequestError, OSError) as exc:
            return FetchResult(
                target=target,
                requested_url=requested_url,
                error_kind=FetchErrorKind.NETWORK,
                error=str(exc),
            )

        return FetchResult(
            target=target,
            requested_url=requested_url,
            final_url=str(response.url).strip() or requested_url,
            status_code=response.status_code,
            headers=_mapping_to_dict(response.headers),
            cookies=_cookies_to_dict(getattr(response, "cookies", {})),
            body=response.text,
        )


def _mapping_to_dict(values: Mapping[str, str]) -> dict[str, str]:
    return {str(key): str(value) for key, value in values.items()}


def _cookies_to_dict(cookie_source: Any) -> dict[str, str]:
    if hasattr(cookie_source, "items"):
        return {str(name): str(value) for name, value in cookie_source.items()}

    return {}
