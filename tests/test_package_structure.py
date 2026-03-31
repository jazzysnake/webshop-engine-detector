import importlib.util
import tomllib
from pathlib import Path


def test_expected_package_scaffolding_is_importable() -> None:
    package_names = [
        "webshop_tech_detector",
        "webshop_tech_detector.cli",
        "webshop_tech_detector.models",
        "webshop_tech_detector.input",
        "webshop_tech_detector.fetch",
        "webshop_tech_detector.detectors",
        "webshop_tech_detector.scoring",
        "webshop_tech_detector.scanner",
    ]

    for package_name in package_names:
        assert importlib.util.find_spec(package_name) is not None


def test_console_entrypoint_targets_package_cli_main() -> None:
    pyproject_path = Path(__file__).resolve().parents[1] / "pyproject.toml"
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))

    assert pyproject["project"]["scripts"]["webshop-detector"] == "webshop_tech_detector.cli:main"
