"""Card tray from boxes.py's DividerTray: rows of upright cards in slotted
walls, slot-in dividers and an over-the-top lid. Dividers get a raised label
tag (``TaggedDividerTray``, the one owner-approved change); ``--tag-height 0``
gives the stock generator.

    python -m boxgen.make_divider_tray --thickness 0.19in --kerf 0.2mm

Lengths take a unit suffix (``in`` or ``mm``); a bare number is mm. Only
DividerTray's own options are used otherwise; this script sizes them from the
cards and the footprint.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from boxes.generators.dividertray import DividerTray

from .tagged_dividertray import TaggedDividerTray

from .assemblies import dividertray as asm
from .build import build
from .make_cardbox import IN, length


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--card-width", type=length, default=2.5 * IN)
    ap.add_argument("--card-height", type=length, default=3.5 * IN)
    ap.add_argument("--row-clearance", type=length, default=0.25 * IN, help="row width minus card width")
    ap.add_argument("--height-clearance", type=length, default=0.1 * IN, help="wall height minus card height")
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--footprint", type=length, default=10 * IN, help="outside front-to-back length with the lid on")
    ap.add_argument("--slot-pitch", type=length, default=1 * IN, help="target distance between divider slots")
    ap.add_argument("--slot-depth", type=length, default=20, help="DividerTray Slot_depth, whole mm (default 20mm)")
    ap.add_argument("--slot-slack", type=float, default=0.2, help="DividerTray Slot_extra_slack, mm (default 0.2)")
    ap.add_argument("--divider-style", choices=asm.STYLES, default="full",
                    help="which DividerTray divider to cut (default full: full-depth tabs for strength; "
                         "neighbouring rows can't use the same slot, which is fine, owner 2026-12-21)")
    ap.add_argument("--dividers", type=int, default=3,
                    help="dividers per row to cut (default 3); every slot is still cut so they can move")
    ap.add_argument("--tag-height", type=length, default=0.5 * IN, help="label tag above the dividers (default 0.5in; 0 = stock dividers)")
    ap.add_argument("--lid-clearance", type=length, default=0.15 * IN, help="space between tag tops and the lid (default 0.15in)")
    ap.add_argument("--thickness", type=length, default=0.19 * IN)
    ap.add_argument("--kerf", type=length, default=0.2)
    ap.add_argument("--name", default="card-tray")
    ap.add_argument("--out", type=Path, default=Path("cut-files/card-tray"))
    a = ap.parse_args(argv)

    t = a.thickness
    lid_play = 0.1 * t  # DividerTray's Lid_play default, 0.1 x thickness
    # Inner length: footprint minus tray walls, lid walls and lid play.
    inner_y = a.footprint - 4 * t - lid_play
    sw = t + a.slot_slack
    n = max(2, round((inner_y + sw) / a.slot_pitch))
    section = (inner_y + sw) / n - sw
    args = [
        "--thickness", f"{t:.4f}",
        "--sx", f"{a.card_width + a.row_clearance:.3f}*{a.rows}",
        "--sy", f"{section:.3f}*{n}",
        "--h", f"{a.card_height + a.height_clearance:.3f}",
        "--outside", "0", "--bottom", "1",
        "--Slot_depth", str(round(a.slot_depth)), "--Slot_extra_slack", str(a.slot_slack),
        "--Lid_style", "overthetop",
        "--labels", "1", "--reference", "0",
    ]
    h = a.card_height + a.height_clearance
    if a.tag_height > 0:
        # Full-depth lid: the skirt stands on the table and lifts the top clear of the tags.
        args += ["--Lid_height", f"{(t + h + a.tag_height + a.lid_clearance) / t:.4f}",
                 "--tag_h", f"{a.tag_height:.3f}"]
        gen_cls = TaggedDividerTray
    else:
        gen_cls = DividerTray
    asm.options.update(divider_style=a.divider_style, dividers_per_row=a.dividers, card_w=a.card_width, card_h=a.card_height)
    meta = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in vars(a).items() if k != "out"}
    model = build(gen_cls, args, a.kerf, a.out, a.name, asm, meta)
    print(json.dumps({"parts": len([p for p in model["parts"] if not p.get("ghost")]), "dxf": model["dxf"],
                      "inner_mm": model["inner"], "slots_per_row": n - 1,
                      "slot_pitch_mm": round(section + sw, 2), "out": str(a.out)}, indent=1))


if __name__ == "__main__":
    main()
