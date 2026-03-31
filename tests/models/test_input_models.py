import pytest

from webshop_tech_detector.models import ScanTarget


def test_scan_target_strips_surrounding_whitespace() -> None:
    target = ScanTarget("  example.com  ")

    assert target.domain == "example.com"


def test_scan_target_rejects_blank_domain() -> None:
    with pytest.raises(ValueError, match="domain"):
        ScanTarget("   ")


def test_scan_target_normalizes_case_and_rejects_url_like_values() -> None:
    assert ScanTarget("WWW.Example.COM").domain == "www.example.com"

    with pytest.raises(ValueError, match="bare domain"):
        ScanTarget("https://example.com")
