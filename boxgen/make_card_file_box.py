"""Card file box: rows of upright cards, tabbed dividers, followers, lift-off lid.

    python -m boxgen.make_card_file_box --thickness 0.19in --kerf 0.2mm

Lengths take a unit suffix (``in`` or ``mm``); a bare number is mm.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .assemblies import card_file_box as asm
from .build import build
from .generators.card_file_box import CardFileBox
from .make_cardbox import IN, length


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--card-width", type=length, default=2.5 * IN, help="default 2.5in (Pokemon/poker)")
    ap.add_argument("--card-height", type=length, default=3.5 * IN, help="default 3.5in")
    ap.add_argument("--row-clearance", type=length, default=0.25 * IN,
                    help="row width minus card width (default 0.25in, room for sleeves)")
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--footprint", type=length, default=10 * IN,
                    help="longest outside side of the closed box, front to back (default 10in)")
    ap.add_argument("--wall-height", type=length, default=2.5 * IN, help="tray wall height (default 2.5in)")
    ap.add_argument("--tag-height", type=length, default=0.5 * IN, help="divider tag above the cards (default 0.5in)")
    ap.add_argument("--tag-width", type=length, default=1.1 * IN, help="default 1.1in")
    ap.add_argument("--lid-clearance", type=length, default=0.15 * IN, help="lid above the tag tops (default 0.15in)")
    ap.add_argument("--lid-play", type=length, default=0.75, help="tray-to-lid gap each side (default 0.75mm)")
    ap.add_argument("--dividers", type=int, default=3, help="dividers per row (default 3; cut more as needed)")
    ap.add_argument("--thickness", type=length, default=0.19 * IN, help="material thickness (default 0.19in)")
    ap.add_argument("--kerf", type=length, default=0.2, help="laser kerf width (default 0.2mm); burn = kerf/2")
    ap.add_argument("--finger", type=float, default=2.0, help="finger width, multiples of thickness")
    ap.add_argument("--name", default="card-file-box")
    ap.add_argument("--out", type=Path, default=Path("cut-files/card-file-box"))
    a = ap.parse_args(argv)

    t = a.thickness
    # Closed box front to back: lid wall, play, tray wall, rows, tray wall, play, lid wall.
    inner_len = a.footprint - 4 * t - 2 * a.lid_play
    args = [
        "--thickness", f"{t:.4f}",
        "--rows", str(a.rows),
        "--row_width", f"{a.card_width + a.row_clearance:.3f}",
        "--length", f"{inner_len:.3f}",
        "--wall_h", f"{a.wall_height:.3f}",
        "--card_h", f"{a.card_height:.3f}",
        "--tag_h", f"{a.tag_height:.3f}",
        "--tag_w", f"{a.tag_width:.3f}",
        "--lid_clear", f"{a.lid_clearance:.3f}",
        "--lid_play", f"{a.lid_play:.3f}",
        "--dividers", str(a.dividers),
        "--FingerJoint_finger", str(a.finger),
        "--labels", "1",
        "--reference", "0",
    ]
    meta = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in vars(a).items() if k != "out"}
    model = build(CardFileBox, args, a.kerf, a.out, a.name, asm, meta)
    print(json.dumps({"parts": len(model["parts"]), "dxf": model["dxf"],
                      "inner_mm": model["inner"], "out": str(a.out)}, indent=1))


if __name__ == "__main__":
    main()
