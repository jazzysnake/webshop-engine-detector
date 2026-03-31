"""CLI entrypoint for the webshop tech detector."""

from __future__ import annotations

import asyncio
from pathlib import Path

import typer

from webshop_tech_detector.input.csv_reader import CSVInputError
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
    input_csv: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True, resolve_path=True)
) -> None:
    """Scan webshop targets from a CSV file."""

    try:
        results = asyncio.run(scan_targets_from_csv(input_csv))
    except CSVInputError as exc:
        typer.echo(str(exc))
        for issue in exc.issues:
            typer.echo(f"row {issue.row_number}: {issue.code.value}: {issue.message}")
        raise typer.Exit(code=1)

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
    engine_label = classification.engine.value if classification.engine is not None else "invalid"
    fired_detector_ids = ", ".join(sorted(detector_id.value for detector_id in result.fired_detector_ids)) or "-"
    score_table = ", ".join(
        f"{score.engine.value}={score.normalized_score:.3f}" for score in classification.scores
    )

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
