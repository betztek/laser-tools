"""Card box: boxes.py CardBox sized from card dimensions.

    python -m boxgen.make_cardbox --thickness 4mm --kerf 0.2mm

Lengths take a unit suffix (``in`` or ``mm``); a bare number is mm.
Cards stand upright: card width across the box (X), card height up (Z), the
stack of cards front to back (Y).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from boxes.generators.cardbox import CardBox

from .assemblies import cardbox as asm
from .build import build

IN = 25.4


def length(s: str) -> float:
    s = s.strip().lower()
    if s.endswith("in"):
        return float(s[:-2]) * IN
    if s.endswith('"'):
        return float(s[:-1]) * IN
    if s.endswith("mm"):
        return float(s[:-2])
    return float(s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    # Standard poker card, 2.5 x 3.5 in.
    ap.add_argument("--card-width", type=length, default=2.5 * IN)
    ap.add_argument("--card-height", type=length, default=3.5 * IN)
    ap.add_argument("--stack", type=length, default=0.75 * IN,
                    help="depth of cards in each slot, front to back (default 0.75in, about one 54-card deck)")
    ap.add_argument("--slots", type=int, default=2, help="side-by-side card slots (default 2)")
    ap.add_argument("--clearance", type=length, default=1.5,
                    help="free space added to each card dimension (default 1.5mm)")
    ap.add_argument("--thickness", type=length, default=4.0, help="material thickness (default 4mm)")
    ap.add_argument("--kerf", type=length, default=0.2, help="laser kerf width (default 0.2mm); burn = kerf/2")
    ap.add_argument("--opening", choices=["front", "right"], default="right",
                    help="lid slide direction (default right: along the long side)")
    ap.add_argument("--fingerhole", choices=["regular", "deep"], default="regular")
    ap.add_argument("--finger", type=float, default=2.0, help="finger width, multiples of thickness (boxes.py default 2)")
    ap.add_argument("--lid-topper", action="store_true")
    ap.add_argument("--name", default="card-box")
    ap.add_argument("--out", type=Path, default=Path("cut-files/card-box"))
    a = ap.parse_args(argv)

    sx = a.card_width + a.clearance
    args = [
        "--thickness", f"{a.thickness:.4f}",
        "--sx", f"{sx:.3f}*{a.slots}",
        "--y", f"{a.stack + a.clearance:.3f}",
        "--h", f"{a.card_height + a.clearance:.3f}",
        "--openingdirection", a.opening,
        "--fingerhole", a.fingerhole,
        "--add_lidtopper", "1" if a.lid_topper else "0",
        "--FingerJoint_finger", str(a.finger),
        "--labels", "1",
        "--reference", "0",
    ]
    meta = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in vars(a).items() if k not in ("out",)}
    model = build(CardBox, args, a.kerf, a.out, a.name, asm, meta)
    print(json.dumps({"parts": len(model["parts"]), "dxf": model["dxf"],
                      "inner_mm": model["inner"], "out": str(a.out)}, indent=1))


if __name__ == "__main__":
    main()
