"""The committed cut files and the commands that make them.

`python -m lasertools.regen` rewrites them all; tests/test_cut_files.py
fails when one is out of date.
"""
from __future__ import annotations

from pathlib import Path

from .cli import main

ROOT = Path(__file__).resolve().parent.parent

COMMANDS: dict[str, list[str]] = {
    "cut-files/kerf-test.dxf": ["kerf-test"],
    # Measured 0.165 in (owner, 2026-12-22). Burns centred on kerf/2 = 0.13 mm
    # from the square readings of 2026-12-22.
    "cut-files/cardboard/fit-test-t4.20.dxf": [
        "fit-test", "--thickness", "0.165in", "--burns", "0.07,0.10,0.13,0.16,0.19,0.22"],
}


def regenerate(root: Path = ROOT) -> None:
    for rel, args in COMMANDS.items():
        main(args + ["--out", str(root / rel)])


if __name__ == "__main__":
    regenerate()
