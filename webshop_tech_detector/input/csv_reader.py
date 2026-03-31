"""CSV input parsing for scan targets."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from webshop_tech_detector.models.input import ScanTarget


class CSVIssueCode(StrEnum):
    """Structured CSV validation issue codes."""

    MISSING_DOMAIN_COLUMN = "missing_domain_column"
    BLANK_DOMAIN = "blank_domain"
    INVALID_DOMAIN = "invalid_domain"


@dataclass(slots=True, frozen=True)
class CSVRowIssue:
    """One structured CSV validation issue."""

    code: CSVIssueCode
    row_number: int
    message: str
    value: str | None = None


class CSVInputError(ValueError):
    """Raised when the input CSV cannot be converted into scan targets."""

    def __init__(self, issues: list[CSVRowIssue]):
        self.issues = tuple(issues)
        super().__init__(self._build_message())

    def _build_message(self) -> str:
        issue_count = len(self.issues)
        plural = "s" if issue_count != 1 else ""
        return f"CSV input validation failed with {issue_count} issue{plural}."


def read_scan_targets_csv(csv_path: str | Path) -> list[ScanTarget]:
    """Read scan targets from a CSV file with a required domain column."""

    path = Path(csv_path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise CSVInputError(
                [
                    CSVRowIssue(
                        code=CSVIssueCode.MISSING_DOMAIN_COLUMN,
                        row_number=1,
                        message="CSV file must contain a 'domain' header column.",
                    )
                ]
            )

        normalized_header = [column.strip().lower() for column in header]
        try:
            domain_index = normalized_header.index("domain")
        except ValueError as exc:
            raise CSVInputError(
                [
                    CSVRowIssue(
                        code=CSVIssueCode.MISSING_DOMAIN_COLUMN,
                        row_number=1,
                        message="CSV file must contain a 'domain' header column.",
                    )
                ]
            ) from exc

        issues: list[CSVRowIssue] = []
        targets: list[ScanTarget] = []

        for row_number, row in enumerate(reader, start=2):
            raw_domain = row[domain_index] if domain_index < len(row) else ""

            if not raw_domain.strip():
                issues.append(
                    CSVRowIssue(
                        code=CSVIssueCode.BLANK_DOMAIN,
                        row_number=row_number,
                        message="Domain value must not be blank.",
                        value=raw_domain or None,
                    )
                )
                continue

            try:
                targets.append(ScanTarget(raw_domain))
            except ValueError as exc:
                issues.append(
                    CSVRowIssue(
                        code=CSVIssueCode.INVALID_DOMAIN,
                        row_number=row_number,
                        message=str(exc),
                        value=raw_domain,
                    )
                )

    if issues:
        raise CSVInputError(issues)

    return targets
