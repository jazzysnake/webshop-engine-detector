import pytest

from webshop_tech_detector.input.csv_reader import (
    CSVInputError,
    CSVIssueCode,
    read_scan_targets_csv,
)


def test_read_scan_targets_csv_returns_scan_targets_for_valid_rows(tmp_path) -> None:
    csv_path = tmp_path / "targets.csv"
    csv_path.write_text(
        "\ufeffDomain,name\n Example.COM ,Alpha\nshop.example.hu:8443,Beta\n",
        encoding="utf-8",
    )

    targets = read_scan_targets_csv(csv_path)

    assert [target.domain for target in targets] == [
        "example.com",
        "shop.example.hu:8443",
    ]


def test_read_scan_targets_csv_requires_domain_header(tmp_path) -> None:
    csv_path = tmp_path / "targets.csv"
    csv_path.write_text("url\nexample.com\n", encoding="utf-8")

    with pytest.raises(CSVInputError) as exc_info:
        read_scan_targets_csv(csv_path)

    assert len(exc_info.value.issues) == 1
    issue = exc_info.value.issues[0]
    assert issue.code is CSVIssueCode.MISSING_DOMAIN_COLUMN
    assert issue.row_number == 1
    assert issue.message == "CSV file must contain a 'domain' header column."
    assert issue.value is None


def test_read_scan_targets_csv_rejects_empty_csv(tmp_path) -> None:
    csv_path = tmp_path / "targets.csv"
    csv_path.write_text("", encoding="utf-8")

    with pytest.raises(CSVInputError) as exc_info:
        read_scan_targets_csv(csv_path)

    assert exc_info.value.issues[0].code is CSVIssueCode.MISSING_DOMAIN_COLUMN


def test_read_scan_targets_csv_aggregates_blank_and_invalid_rows(tmp_path) -> None:
    csv_path = tmp_path / "targets.csv"
    csv_path.write_text(
        "domain\n\n   \nhttps://example.com\nbad domain\nvalid.example\n",
        encoding="utf-8",
    )

    with pytest.raises(CSVInputError) as exc_info:
        read_scan_targets_csv(csv_path)

    issues = exc_info.value.issues
    assert len(issues) == 4
    assert [(issue.code, issue.row_number) for issue in issues] == [
        (CSVIssueCode.BLANK_DOMAIN, 2),
        (CSVIssueCode.BLANK_DOMAIN, 3),
        (CSVIssueCode.INVALID_DOMAIN, 4),
        (CSVIssueCode.INVALID_DOMAIN, 5),
    ]
    assert "bare domain" in issues[2].message
    assert "whitespace" in issues[3].message
