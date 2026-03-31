import asyncio
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import httpx

from webshop_tech_detector.fetch.client import FetchClient, normalize_target_url
from webshop_tech_detector.models import FetchErrorKind, ScanTarget


@dataclass
class FakeResponse:
    status_code: int
    headers: dict[str, str]
    text: str
    url: str
    cookies: dict[str, str] = field(default_factory=dict)


class FakeAsyncClient:


    def __init__(self, response: FakeResponse | Exception) -> None:
        self._response = response
        self.calls: list[dict[str, object]] = []
        self.closed = False

    async def get(
        self,
        url: str,
        *,
        headers: Mapping[str, str],
        timeout: float,
        follow_redirects: bool,
    ) -> Any:
        self.calls.append(
            {
                "url": url,
                "headers": dict(headers),
                "timeout": timeout,
                "follow_redirects": follow_redirects,
            }
        )
        if isinstance(self._response, Exception):
            raise self._response

        return self._response

    async def aclose(self) -> None:
        self.closed = True


def test_normalize_target_url_prefers_https_and_preserves_port() -> None:
    assert normalize_target_url(" Example.COM:8443 ") == "https://example.com:8443"


def test_fetch_homepage_returns_structured_success_result() -> None:
    fake_client = FakeAsyncClient(
        FakeResponse(
            status_code=200,
            headers={"Server": "cloudflare"},
            text="<html>ok</html>",
            url="https://www.example.com/",
            cookies={"_shopify_y": "cookie-value"},
        )
    )
    fetch_client = FetchClient(fake_client, timeout=4.5)

    result = asyncio.run(fetch_client.fetch_homepage(ScanTarget("example.com")))

    assert result.requested_url == "https://example.com"
    assert result.final_url == "https://www.example.com/"
    assert result.status_code == 200
    assert result.headers["Server"] == "cloudflare"
    assert result.cookies == {"_shopify_y": "cookie-value"}
    assert result.body == "<html>ok</html>"
    assert result.error is None
    assert result.is_success is True
    assert fake_client.calls == [
        {
            "url": "https://example.com",
            "headers": {
                "user-agent": "webshop-tech-detector/0.1 (+https://example.invalid)",
                "accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
            },
            "timeout": 4.5,
            "follow_redirects": True,
        }
    ]


def test_fetch_homepage_returns_timeout_result_instead_of_raising() -> None:
    fake_client = FakeAsyncClient(httpx.ReadTimeout("timed out"))
    fetch_client = FetchClient(fake_client)

    result = asyncio.run(fetch_client.fetch_homepage(ScanTarget("example.com")))

    assert result.status_code is None
    assert result.error_kind is FetchErrorKind.TIMEOUT
    assert result.error == "timed out"
    assert result.is_success is False


def test_fetch_homepage_returns_network_result_instead_of_raising() -> None:
    fake_client = FakeAsyncClient(
        httpx.ConnectError("connection failed", request=httpx.Request("GET", "https://example.com"))
    )
    fetch_client = FetchClient(fake_client)

    result = asyncio.run(fetch_client.fetch_homepage(ScanTarget("example.com")))

    assert result.status_code is None
    assert result.error_kind is FetchErrorKind.NETWORK
    assert result.error is not None
    assert "connection failed" in result.error
