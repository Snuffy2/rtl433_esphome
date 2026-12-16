"""Print the minimum ESPHome version declared in pyproject.toml.

CI uses this to test the lowest supported ESPHome release without repeating the version.
Only the standard library is used, so it runs before the project environment exists.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys
import tomllib

ESPHOME_REQUIREMENT = re.compile(r"^esphome\s*(?P<specifiers>[^;\[]*)$", re.IGNORECASE)
LOWER_BOUND = re.compile(r"^>=\s*(?P<version>\S+)$")


def parse_args() -> argparse.Namespace:
    """Parse the pyproject path argument.

    Returns:
        Parsed command-line arguments.
    """

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pyproject", type=Path)
    return parser.parse_args()


def minimum_esphome_version(pyproject: Path) -> str:
    """Read the ESPHome lower bound from the dev dependency group.

    Args:
        pyproject: Path to the project's pyproject.toml.

    Returns:
        The version from the single ``>=`` specifier on the esphome requirement.

    Raises:
        ValueError: If there is not exactly one esphome requirement with exactly one
            ``>=`` lower bound.
    """

    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    requirements = data.get("dependency-groups", {}).get("dev", [])
    matches = [
        match
        for requirement in requirements
        if isinstance(requirement, str)
        and (match := ESPHOME_REQUIREMENT.match(requirement.strip()))
    ]
    if len(matches) != 1:
        raise ValueError("Expected exactly one esphome requirement in the dev dependency group")
    bounds = [
        bound.group("version")
        for specifier in matches[0].group("specifiers").split(",")
        if (bound := LOWER_BOUND.match(specifier.strip()))
    ]
    if len(bounds) != 1:
        raise ValueError("Expected exactly one '>=' lower bound on the esphome requirement")
    return bounds[0]


def main() -> None:
    """Print the declared minimum ESPHome version, or exit with an error."""

    args = parse_args()
    try:
        print(minimum_esphome_version(args.pyproject))
    except (OSError, tomllib.TOMLDecodeError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        raise SystemExit(1) from err


if __name__ == "__main__":
    main()
