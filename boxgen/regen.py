"""Rewrite the committed box designs: cut files, 3D model and standalone viewer.

`python -m boxgen.regen`; tests/test_boxgen_files.py fails when one is out of date.
"""
from __future__ import annotations

import sys
from pathlib import Path

from . import make_divider_tray, standalone

ROOT = Path(__file__).resolve().parent.parent

# Defaults = the owner's spec: Pokemon cards 2.5 x 3.5 in, about 10 x 10 in,
# full-thickness divider tabs, 3 dividers per row (owner, 2026-12-21); measured
# cardboard 0.165 in, burn 0.13 mm (owner, 2026-12-22).
DESIGNS = {
    "cut-files/card-tray": (make_divider_tray, "card-tray", []),
}


def regenerate(root: Path = ROOT) -> None:
    for rel, (maker, name, args) in DESIGNS.items():
        out = root / rel
        maker.main([*args, "--name", name, "--out", str(out)])
        standalone.write(out / f"{name}.model.json", out / "viewer.html")


if __name__ == "__main__":
    regenerate(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT)
