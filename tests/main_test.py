import runpy
import sys
from importlib.metadata import Distribution
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.get_dist_info.main import export_package_metadata, get_dist


def test_standard():
    assert get_dist("datetime").model_dump() == {
        "package": "datetime",
        "error_message": 'Package "datetime" is standard or builtin library. No '
        "distribution information available.",
        "dist": None,
        "success": False,
    }


def test_not_found():
    assert get_dist("oi").model_dump() == {
        "package": "oi",
        "error_message": "No distribution information was found for oi",
        "dist": None,
        "success": False,
    }


def test_ok():
    result = get_dist("pytest").model_dump()
    assert result["package"] == "pytest"
    assert result["error_message"] is None
    assert isinstance(result["dist"], Distribution)
    assert result["dist"].metadata["Name"] == "pytest"


def test_cli_prints_error_when_query_fails(capsys):
    failed_result = SimpleNamespace(
        success=False,
        error_message="No distribution information was found for does-not-exist",
        dist=None,
    )

    with (
        patch("sys.argv", ["prog", "does-not-exist"]),
        patch("src.get_dist_info.main.get_dist", return_value=failed_result),
    ):
        export_package_metadata()

    captured = capsys.readouterr()
    assert (
        captured.out.strip()
        == "No distribution information was found for does-not-exist"
    )


def test_cli_prints_metadata_when_query_succeeds(
    capsys, tmp_path: Path, mocks_folder: Path
):
    fake_dist = SimpleNamespace(
        metadata={
            "Name": "demo-pkg",
            "Version": "1.2.3",
            "Description": "A demo package",
            "other": None,
        },
        version="1.2.3",
        origin="https://example.invalid/demo-pkg",
        entry_points=["demo = demo_pkg:export_package_metadata"],
    )
    ok_result = SimpleNamespace(
        success=True, error_message=None, dist=fake_dist, package="demo-pkg"
    )
    file = tmp_path / "output.md"
    assert not file.exists()
    with (
        patch(
            "sys.argv",
            ["prog", "demo-pkg", "-p", "-f", str(file)],
        ),
        patch("src.get_dist_info.main.get_dist", return_value=ok_result),
    ):
        export_package_metadata()
    out = capsys.readouterr().out
    assert "Name: demo-pkg" in out
    assert "Version: 1.2.3" in out
    assert "origin: https://example.invalid/demo-pkg" in out
    assert "entry_points: ['demo = demo_pkg:export_package_metadata']" in out
    assert file.exists()
    with open(mocks_folder / "export.md", "r") as f:
        expected_content = f.read()
    assert file.read_text() == expected_content


def test_cli_no_prints_metadata_when_query_succeeds(
    capsys, tmp_path: Path, mocks_folder: Path
):
    fake_dist = SimpleNamespace(
        metadata={
            "Name": "demo-pkg",
            "Version": "1.2.3",
            "Description": "A demo package",
            "other": None,
        },
        version="1.2.3",
        origin="https://example.invalid/demo-pkg",
        entry_points=["demo = demo_pkg:export_package_metadata"],
    )
    ok_result = SimpleNamespace(
        success=True, error_message=None, dist=fake_dist, package="demo-pkg"
    )
    file = tmp_path / "output.md"
    assert not file.exists()
    with (
        patch(
            "sys.argv",
            ["prog", "demo-pkg", "-f", str(file)],
        ),
        patch("src.get_dist_info.main.get_dist", return_value=ok_result),
    ):
        export_package_metadata()
    out = capsys.readouterr().out
    assert out.strip() == ""
    assert file.exists()
    with open(mocks_folder / "export.md", "r") as f:
        expected_content = f.read()
    assert file.read_text() == expected_content


def test_get_dist_guard_runs_cli_path():
    module_name = "src.get_dist_info.main"
    existing_module = sys.modules.pop(module_name, None)

    try:
        with (
            patch("sys.argv", ["main.py", "datetime"]),
            patch("builtins.print") as mock_print,
        ):
            runpy.run_module(module_name, run_name="__main__")
    finally:
        if existing_module is not None:
            sys.modules[module_name] = existing_module

    mock_print.assert_any_call(
        'Package "datetime" is standard or builtin library. No '
        "distribution information available."
    )
