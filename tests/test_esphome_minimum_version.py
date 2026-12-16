"""Tests for the CI helper that reads the minimum ESPHome version."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / ".github" / "scripts" / "esphome_minimum_version.py"


def run_script(pyproject: Path) -> subprocess.CompletedProcess[str]:
    """Run the helper the way CI does.

    Args:
        pyproject: pyproject.toml path to read.

    Returns:
        The completed process with captured text output.
    """

    return subprocess.run(
        [sys.executable, str(SCRIPT), str(pyproject)],
        capture_output=True,
        check=False,
        text=True,
    )


def write_pyproject(tmp_path: Path, dev: str) -> Path:
    """Write a pyproject.toml with the given dev dependency group body.

    Args:
        tmp_path: Directory for the file.
        dev: TOML array contents for the dev group.

    Returns:
        Path to the written file.
    """

    path = tmp_path / "pyproject.toml"
    path.write_text(f"[dependency-groups]\ndev = [{dev}]\n", encoding="utf-8")
    return path


def test_reads_repository_lower_bound() -> None:
    """The repository's declared esphome lower bound is printed for CI."""

    result = run_script(REPO_ROOT / "pyproject.toml")

    assert result.returncode == 0, result.stderr
    version = result.stdout.strip()
    pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert re.search(rf'"esphome>={re.escape(version)}[",]', pyproject)


@pytest.mark.parametrize(
    ("dev", "expected"),
    [
        ('"esphome>=2026.11.0,<2027.0.0", "mypy"', "2026.11.0"),
        ('"mypy", "ESPHome <2027, >= 2026.5.1"', "2026.5.1"),
    ],
)
def test_prints_lower_bound(tmp_path: Path, dev: str, expected: str) -> None:
    """The lower bound is found regardless of specifier order, spacing or case."""

    result = run_script(write_pyproject(tmp_path, dev))

    assert result.returncode == 0, result.stderr
    assert result.stdout == f"{expected}\n"


@pytest.mark.parametrize(
    ("dev", "message"),
    [
        ('"mypy"', "exactly one esphome requirement"),
        ('"esphome>=1", "esphome<2"', "exactly one esphome requirement"),
        ('"esphome<2027"', "exactly one '>=' lower bound"),
        ('"esphome==2026.11.0"', "exactly one '>=' lower bound"),
    ],
)
def test_rejects_missing_or_ambiguous_bound(tmp_path: Path, dev: str, message: str) -> None:
    """CI fails clearly instead of testing an unintended ESPHome version."""

    result = run_script(write_pyproject(tmp_path, dev))

    assert result.returncode == 1
    assert result.stdout == ""
    assert message in result.stderr
