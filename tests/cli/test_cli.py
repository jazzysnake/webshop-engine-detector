import importlib
import csv

from webshop_tech_detector.models import FetchResult, ScanTarget
from typer.testing import CliRunner

from webshop_tech_detector.cli import app


runner = CliRunner()


def test_root_cli_shows_help_with_no_arguments() -> None:
    result = runner.invoke(app, [])

    assert result.exit_code == 2
    assert "Usage:" in result.stdout
    assert "Detect likely webshop engines" in result.stdout
    assert "scan" in result.stdout


def test_scan_command_runs_real_pipeline_and_renders_results(tmp_path, monkeypatch) -> None:
    input_csv = tmp_path / "targets.csv"
    input_csv.write_text("domain\nexample.com\n", encoding="utf-8")

    html = """
    <html>
      <head>
        <meta id="shopify-digital-wallet" />
        <script id="shopify-features" type="application/json">{"shop":"demo"}</script>
        <script src="/cdn/shopifycloud/app.js"></script>
        <script>
          Shopify.shop = "demo-store.myshopify.com";
          var __st = { page_type: "index" };
        </script>
      </head>
      <body></body>
    </html>
    """

    class FakeFetchClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def fetch_homepage(self, target: ScanTarget) -> FetchResult:
            return FetchResult(
                target=target,
                requested_url="https://example.com",
                final_url="https://example.com/",
                status_code=200,
                headers={"powered-by": "Shopify"},
                cookies={"_shopify_y": "cookie-value"},
                body=html,
            )

    scan_targets_module = importlib.import_module("webshop_tech_detector.scanner.scan_targets")
    monkeypatch.setattr(scan_targets_module, "FetchClient", FakeFetchClient)

    result = runner.invoke(app, ["scan", str(input_csv)])

    assert result.exit_code == 0
    assert "example.com" in result.stdout
    assert "fetch: 200 https://example.com/" in result.stdout
    assert "classification: shopify" in result.stdout
    assert "valid: yes" in result.stdout
    assert "shopify.meta_tag" in result.stdout
    assert "scores: shopify=" in result.stdout


def test_scan_command_writes_csv_output_with_engine_columns(tmp_path, monkeypatch) -> None:
    input_csv = tmp_path / "targets.csv"
    output_csv = tmp_path / "results.csv"
    input_csv.write_text("domain\nexample.com\n", encoding="utf-8")

    html = """
    <html>
      <head>
        <meta id="shopify-digital-wallet" />
        <script id="shopify-features" type="application/json">{"shop":"demo"}</script>
        <script src="/cdn/shopifycloud/app.js"></script>
        <script>
          Shopify.shop = "demo-store.myshopify.com";
          var __st = { page_type: "index" };
        </script>
      </head>
      <body></body>
    </html>
    """

    class FakeFetchClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def fetch_homepage(self, target: ScanTarget) -> FetchResult:
            return FetchResult(
                target=target,
                requested_url="https://example.com",
                final_url="https://example.com/",
                status_code=200,
                headers={"powered-by": "Shopify"},
                cookies={"_shopify_y": "cookie-value"},
                body=html,
            )

    scan_targets_module = importlib.import_module("webshop_tech_detector.scanner.scan_targets")
    monkeypatch.setattr(scan_targets_module, "FetchClient", FakeFetchClient)

    result = runner.invoke(app, ["scan", str(input_csv), "--csv-out", str(output_csv)])

    assert result.exit_code == 0
    with output_csv.open("r", encoding="utf-8", newline="") as file_handle:
        rows = list(csv.DictReader(file_handle))

    assert rows == [
        {
            "domain": "example.com",
            "fetch": "200 https://example.com/",
            "classification": "shopify",
            "valid": "yes",
            "fired_detectors": (
                "shopify.asset_path, shopify.backend_identity, shopify.cookie, "
                "shopify.header, shopify.html_pattern, shopify.meta_tag, shopify.script_tag"
            ),
            "unas": "0.000",
            "shoprenter": "0.000",
            "shopify": "1.000",
            "opencart": "0.000",
            "woocommerce": "0.000",
        }
    ]


def test_scan_command_reports_csv_validation_errors(tmp_path) -> None:
    input_csv = tmp_path / "targets.csv"
    input_csv.write_text("domain\n\n", encoding="utf-8")

    result = runner.invoke(app, ["scan", str(input_csv)])

    assert result.exit_code == 1
    assert "CSV input validation failed" in result.stdout
    assert "blank_domain" in result.stdout
