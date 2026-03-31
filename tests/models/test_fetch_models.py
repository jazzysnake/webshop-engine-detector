import pytest

from webshop_tech_detector.models import FetchErrorKind, FetchResult, ScanTarget


def test_fetch_result_uses_final_url_as_effective_url_and_detects_success() -> None:
    result = FetchResult(
        target=ScanTarget("example.com"),
        requested_url="https://example.com",
        final_url="https://www.example.com",
        status_code=200,
        headers={"server": "cloudflare"},
        body="ok",
    )

    assert result.effective_url == "https://www.example.com"
    assert result.is_success is True


def test_fetch_result_copies_headers_and_treats_errors_as_unsuccessful() -> None:
    headers = {"server": "cloudflare"}
    cookies = {"session": "abc123"}
    result = FetchResult(
        target=ScanTarget("example.com"),
        requested_url="https://example.com",
        status_code=None,
        headers=headers,
        cookies=cookies,
        error_kind=FetchErrorKind.TIMEOUT,
        error="timeout",
    )

    headers["server"] = "nginx"
    cookies["session"] = "mutated"

    assert result.headers["server"] == "cloudflare"
    assert result.cookies["session"] == "abc123"
    assert result.error_kind is FetchErrorKind.TIMEOUT
    assert result.effective_url == "https://example.com"
    assert result.is_success is False


def test_fetch_result_rejects_blank_requested_url() -> None:
    with pytest.raises(ValueError, match="requested_url"):
        FetchResult(target=ScanTarget("example.com"), requested_url="   ")
