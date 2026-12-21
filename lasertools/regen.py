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
    # 0.19 in is the owner's placeholder until the stock is measured (owner, 2026-12-21).
    "cut-files/cardboard/fit-test-t4.83.dxf": ["fit-test", "--thickness", "0.19in"],
}


def regenerate(root: Path = ROOT) -> None:
    for rel, args in COMMANDS.items():
        main(args + ["--out", str(root / rel)])


if __name__ == "__main__":
    regenerate()
