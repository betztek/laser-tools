"""Command line: python -m lasertools <command> ..."""
from __future__ import annotations

import argparse
from pathlib import Path

from . import coupons, presets
from .geometry import MM_PER_IN, parse_length
from .kerf import from_comb_gap, from_square

DEFAULT_BURNS = "0,0.05,0.10,0.15,0.20,0.25"
PRESETS = Path("rdworks/presets.yaml")
LIBRARY = Path("rdworks/Param.lib")


def _write(d, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    d = d.normalized()
    d.write_dxf(out)
    d.write_svg(out.with_suffix(".svg"))
    w, h = d.size()
    print(f"wrote {out} and {out.with_suffix('.svg').name}: {w / MM_PER_IN:.2f} x {h / MM_PER_IN:.2f} in "
          f"({w:.1f} x {h:.1f} mm)")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="lasertools")
    sub = p.add_subparsers(dest="cmd", required=True)

    k = sub.add_parser("kerf-test", help="write the kerf test sheet (comb + 1 in square)")
    k.add_argument("--out", type=Path, default=Path("cut-files/kerf-test.dxf"))

    f = sub.add_parser("fit-test", help="write the fit test sheet for one material thickness")
    f.add_argument("--thickness", required=True, help="measured thickness, e.g. 4mm or 0.157in")
    f.add_argument("--burns", default=DEFAULT_BURNS, help=f"boxes.py burn values in mm (default {DEFAULT_BURNS})")
    f.add_argument("--finger", default="8mm", help="finger width (default 8mm)")
    f.add_argument("--out", type=Path, required=True)

    c = sub.add_parser("kerf-calc", help="kerf and burn from caliper readings (mm unless suffixed)")
    c.add_argument("--part", help="square part size")
    c.add_argument("--hole", help="square hole size")
    c.add_argument("--nominal", default="25.4mm")
    c.add_argument("--gap", help="comb gap with bars pushed together")
    c.add_argument("--bars", type=int, default=coupons.COMB_BARS)

    sub.add_parser("presets-build", help=f"write {LIBRARY} (for RDWorks) from {PRESETS}")

    i = sub.add_parser("presets-import", help=f"replace the presets in {PRESETS} with those of a Param.lib")
    i.add_argument("lib", type=Path)

    x = sub.add_parser("presets-diff", help="list what differs between two Param.lib files")
    x.add_argument("old", type=Path)
    x.add_argument("new", type=Path, nargs="?", default=LIBRARY, help=f"default {LIBRARY}")

    a = p.parse_args(argv)
    if a.cmd == "kerf-test":
        _write(coupons.kerf_sheet(), a.out)
    elif a.cmd == "fit-test":
        burns = [float(x) for x in a.burns.split(",") if x.strip()]
        _write(coupons.fit_sheet(parse_length(a.thickness), burns, parse_length(a.finger)), a.out)
    elif a.cmd == "presets-build":
        LIBRARY.write_bytes(presets.build(PRESETS.read_text()))
        print(f"wrote {LIBRARY}")
    elif a.cmd == "presets-import":
        PRESETS.write_text(presets.import_lib(a.lib.read_bytes(), PRESETS.read_text()))
        print(f"wrote {PRESETS}; now run presets-build")
    elif a.cmd == "presets-diff":
        print("\n".join(presets.diff(a.old.read_bytes(), a.new.read_bytes())) or "no differences")
    else:
        results = []
        if a.part or a.hole:
            results.append(("square", from_square(
                parse_length(a.nominal),
                parse_length(a.part) if a.part else None,
                parse_length(a.hole) if a.hole else None)))
        if a.gap:
            results.append(("comb", from_comb_gap(parse_length(a.gap), a.bars)))
        if not results:
            p.error("give --part/--hole and/or --gap")
        for name, r in results:
            extra = f", readings disagree by {r.spread:.3f} mm" if r.spread else ""
            print(f"{name}: kerf {r.kerf / MM_PER_IN:.4f} in ({r.kerf:.3f} mm), "
                  f"boxes.py burn {r.burn:.3f} mm{extra}")
    return 0
