"""CLI entrypoint for the webshop tech detector."""

from __future__ import annotations

import asyncio
import csv
from pathlib import Path

import typer

from webshop_tech_detector.input.csv_reader import CSVInputError
from webshop_tech_detector.models import Engine
from webshop_tech_detector.scanner.scan_targets import TargetScanResult, scan_targets_from_csv


app = typer.Typer(
    help="Detect likely webshop engines from homepage signals.",
    no_args_is_help=True,
)


@app.callback()
def cli() -> None:
    """Root command group for future CLI commands."""


@app.command()
def scan(
    input_csv: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True, resolve_path=True),
    csv_out: Path | None = typer.Option(
        None,
        "--csv-out",
        dir_okay=False,
        writable=True,
        resolve_path=True,
        help="Write scan results to a CSV file.",
    ),
) -> None:
    """Scan webshop targets from a CSV file."""

    try:
        results = asyncio.run(scan_targets_from_csv(input_csv))
    except CSVInputError as exc:
        typer.echo(str(exc))
        for issue in exc.issues:
            typer.echo(f"row {issue.row_number}: {issue.code.value}: {issue.message}")
        raise typer.Exit(code=1)

    if csv_out is not None:
        _write_results_csv(results, csv_out)

    for index, result in enumerate(results):
        if index:
            typer.echo("")
        _render_scan_result(result)


def main() -> None:
    """Run the console application."""
    app()


if __name__ == "__main__":
    main()


def _render_scan_result(result: TargetScanResult) -> None:
    classification = result.classification
    engine_label = _classification_label(result)
    fired_detector_ids = _fired_detectors_text(result)
    score_table = _scores_text(result)

    typer.echo(result.target.domain)
    typer.echo(f"  fetch: {_format_fetch_summary(result)}")
    typer.echo(f"  classification: {engine_label}")
    typer.echo(f"  valid: {'yes' if classification.is_valid else 'no'}")
    typer.echo(f"  fired detectors: {fired_detector_ids}")
    typer.echo(f"  scores: {score_table}")


def _format_fetch_summary(result: TargetScanResult) -> str:
    fetch_result = result.fetch_result
    if fetch_result.error_kind is not None:
        error_text = fetch_result.error or "unknown error"
        return f"error {fetch_result.error_kind.value} {error_text}"

    status_code = fetch_result.status_code if fetch_result.status_code is not None else "unknown"
    return f"{status_code} {fetch_result.effective_url}"


def _write_results_csv(results: list[TargetScanResult], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "domain",
        "fetch",
        "classification",
        "valid",
        "fired_detectors",
        *[engine.value for engine in Engine],
    ]

    with output_path.open("w", encoding="utf-8", newline="") as file_handle:
        writer = csv.DictWriter(
            file_handle,
            fieldnames=fieldnames,
        )
        writer.writeheader()

        for result in results:
            row = {
                "domain": result.target.domain,
                "fetch": _format_fetch_summary(result),
                "classification": _classification_label(result),
                "valid": "yes" if result.classification.is_valid else "no",
                "fired_detectors": _fired_detectors_text(result),
            }
            row.update(_score_columns(result))
            writer.writerow(row)


def _classification_label(result: TargetScanResult) -> str:
    classification = result.classification
    return classification.engine.value if classification.engine is not None else "invalid"


def _fired_detectors_text(result: TargetScanResult) -> str:
    return ", ".join(sorted(detector_id.value for detector_id in result.fired_detector_ids)) or "-"


def _scores_text(result: TargetScanResult) -> str:
    return ", ".join(f"{score.engine.value}={score.normalized_score:.3f}" for score in result.classification.scores)


def _score_columns(result: TargetScanResult) -> dict[str, str]:
    scores_by_engine = {score.engine: score.normalized_score for score in result.classification.scores}
    return {engine.value: f"{scores_by_engine.get(engine, 0.0):.3f}" for engine in Engine}
