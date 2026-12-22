"""Render a boxes.py generator into cut files plus a 3D model for the viewer."""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

import ezdxf

logging.getLogger("ezdxf").setLevel(logging.ERROR)

from . import capture

TABLE_MM = (508.0, 355.6)  # Boss LS1420 work area, 20 x 14 in


GAP_MM = 3.0  # space between packed parts
MARGIN_MM = 5.0  # keep-out from the table edge


# Kept free below the parts on each sheet for the purple flute note
# (lasertools.notes: 5 mm gap, 6 mm text; a vertical arrow is 12 mm tall).
NOTE_MM = {"horizontal": 13.0, "vertical": 20.0}


def _pack(boxes_, turn, W, H, gap, rotation):
    import rectpack

    pk = rectpack.newPacker(rotation=rotation, pack_algo=rectpack.MaxRectsBssf)
    for i, (_, _, bw, bh) in enumerate(boxes_):
        if turn[i]:
            bw, bh = bh, bw
        pk.add_rect(bw + gap, bh + gap, rid=i)
    pk.add_bin(W, H, count=float("inf"))
    pk.pack()
    return pk.rect_list()


def pack(walls, table=TABLE_MM, gap=GAP_MM, margin=MARGIN_MM, flutes=None):
    """Pack walls onto as few table-sized sheets as possible.

    Returns (sheets, direction): each sheet a list of (points, closed, kind)
    in sheet mm. Without ``flutes`` parts may be turned 90 degrees and
    direction is None. With ``flutes`` (per wall: "x" or "y", the part axis
    the corrugation flutes must run along, or None for either) every sheet
    gets one flute direction, "horizontal" (sheet X, left to right in RDWorks)
    or "vertical", whichever needs fewer sheets, and parts are turned to match.
    The bottom NOTE_MM of each sheet is then kept free for the flute note.
    """
    boxes_ = []
    for i, w in enumerate(walls):
        xs = [p[0] for pts, _, _ in w.paths for p in pts]
        ys = [p[1] for pts, _, _ in w.paths for p in pts]
        boxes_.append((min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
    W, H = table[0] - 2 * margin, table[1] - 2 * margin
    for i, (_, _, bw, bh) in enumerate(boxes_):
        if min(bw, bh) + gap > min(W, H) or max(bw, bh) + gap > max(W, H):
            raise ValueError(f"part {walls[i].label} ({bw:.0f} x {bh:.0f} mm) is larger than the table")
    if flutes is None:
        direction, base = None, 0.0
        rects = _pack(boxes_, [False] * len(walls), W, H, gap, True)
    else:
        best = None
        for direction_ in ("horizontal", "vertical"):
            want = "x" if direction_ == "horizontal" else "y"
            turn = [f is not None and f != want for f in flutes]
            rects_ = _pack(boxes_, turn, W, H - NOTE_MM[direction_], gap, False)
            n = len({r[0] for r in rects_})
            if len(rects_) == len(walls) and (best is None or n < best[0]):
                best = (n, direction_, rects_)
        if best is None:
            raise ValueError("parts don't fit the table with flute directions locked")
        _, direction, rects = best
        base = NOTE_MM[direction]
    sheets: dict[int, list] = {}
    for b, rx, ry, rw, rh, i in rects:
        x0, y0, bw, bh = boxes_[i]
        turned = abs((rw - gap) - bw) > 1e-6
        out = sheets.setdefault(b, [])
        for pts, closed, k in walls[i].paths:
            q = []
            for x, y in pts:
                lx, ly = x - x0, y - y0
                if turned:  # rotate 90 deg: (lx, ly) -> (bh - ly, lx)
                    lx, ly = bh - ly, lx
                q.append((margin + rx + lx, margin + base + ry + ly))
            out.append((q, closed, k))
    return [sheets[b] for b in sorted(sheets)], direction


def flute_note(sheet, direction):
    """Purple FLUTES arrow below the sheet's parts (lasertools.notes), as polylines."""
    from lasertools.drawing import NOTE, OUTER, Drawing
    from lasertools.notes import flute_note as add_note

    d = Drawing()
    for pts, closed, _ in sheet:
        d.add(OUTER, pts, closed)
    add_note(d, direction)
    return [(s.points + ([s.points[0]] if s.closed else []), s.closed, "note")
            for s in d.shapes if s.layer == NOTE]


def write_dxf(polylines, path: Path, origin=None) -> tuple[float, float]:
    """R12 DXF, mm, one layer. Returns the sheet size (w, h) in mm.

    R12 POLYLINE is the most widely readable flavour; RDWorks import of it is
    assumed, not yet confirmed on the owner's machine.
    """
    xs = [p[0] for pts, _, _ in polylines for p in pts]
    ys = [p[1] for pts, _, _ in polylines for p in pts]
    x0, y0 = origin if origin is not None else (min(xs), min(ys))
    # Fixed header timestamps (set before new(), which stamps CREATED_BY) so
    # regenerated files are byte-identical.
    fixed = ezdxf.options.write_fixed_meta_data_for_testing
    ezdxf.options.write_fixed_meta_data_for_testing = True
    try:
        doc = ezdxf.new("R12")
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = fixed
    # RDWorks makes one layer per colour. Repo convention (owner, 2026-12-21):
    # black cut, red engrave, blue score. Inner cuts share black with the
    # outlines; RDWorks' inner-first ordering runs them first. Deep etch keeps
    # cyan so it can take its own power.
    layers = {"inner": ("CUT_INNER", 7), "outer": ("CUT_OUTER", 7),
              "etch": ("ENGRAVE", 1), "etch_deep": ("ENGRAVE_DEEP", 4),
              # purple operator notes, never burned (owner, 2026-12-22)
              "note": ("NOTE", 6)}
    for name, color in layers.values():
        doc.layers.add(name, color=color)
    msp = doc.modelspace()
    for pts, closed, k in polylines:
        q = [(round(x - x0, 4), round(y - y0, 4)) for x, y in pts]
        if closed:
            q = q[:-1]
        layer, color = layers[k]
        msp.add_polyline2d(q, close=closed, dxfattribs={"layer": layer, "color": color})
    ezdxf.options.write_fixed_meta_data_for_testing = True
    try:
        doc.saveas(path)
    finally:
        ezdxf.options.write_fixed_meta_data_for_testing = fixed
    return max(xs) - x0, max(ys) - y0


def _area(loop):
    return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1]))


def wall_shapes(wall):
    """Split a wall's closed loops into one outline plus holes (largest loop = outline)."""
    loops = sorted(wall.loops, key=lambda l: -abs(_area(l)))
    if not loops:
        return None
    outer, holes = loops[0], loops[1:]
    r = lambda l: [[round(x, 4), round(y, 4)] for x, y in l]
    return {"outer": r(outer), "holes": [r(h) for h in holes]}


def default_names(walls):
    """(name, wall) pairs; repeated labels get a number."""
    counts: dict[str, int] = {}
    for w in walls:
        counts[w.label] = counts.get(w.label, 0) + 1
    seen: dict[str, int] = {}
    out = []
    for w in walls:
        seen[w.label] = seen.get(w.label, 0) + 1
        out.append((f"{w.label} {seen[w.label]}" if counts[w.label] > 1 else w.label, w))
    return out


def build(generator_cls, args, kerf_mm: float, out_dir: Path, name: str, asm, meta: dict) -> dict:
    """``asm`` is an assembly module: placements, extras, lid_motion, inner, matrix,
    and optionally select(gen, walls) -> [(name, wall)] to choose and repeat parts."""
    out_dir.mkdir(parents=True, exist_ok=True)
    burn = kerf_mm / 2  # boxes.py usermanual "burn": half the kerf width
    select = getattr(asm, "select", lambda g, ws: default_names(ws))

    # Pass 1: cut files, kerf-compensated.
    gen, walls, sheet, svg = capture.run(generator_cls, args + ["--burn", str(burn)])
    svg = svg.getvalue() if hasattr(svg, "getvalue") else svg
    # Drop boxes.py's creation timestamps so regenerated files are byte-identical.
    svg = re.sub(rb"Creation date: [^\n<]*", b"", svg)
    svg = re.sub(rb"<dc:date>[^<]*</dc:date>", b"", svg)
    (out_dir / f"{name}.svg").write_bytes(svg)
    in_walls = {id(w.part) for w in walls}
    stray = [p for p in gen.surface.parts if id(p) not in in_walls
             and any(capture.kind(q.params) for q in p.pathes)]
    if stray:
        raise ValueError("generator drew parts outside Boxes.move; packing would drop them")
    chosen = select(gen, walls)
    flute_of = getattr(asm, "flutes", None)
    flutes = [flute_of(label) for label, _ in chosen] if flute_of else None
    sheets, direction = pack([w for _, w in chosen], flutes=flutes)
    if direction is not None:
        sheets = [sh + flute_note(sh, direction) for sh in sheets]
    for old in out_dir.glob(f"{name}*.dxf"):
        old.unlink()
    dxf_files = []
    for i, sh in enumerate(sheets, 1):
        f = out_dir / (f"{name}.dxf" if len(sheets) == 1 else f"{name}-sheet{i}.dxf")
        write_dxf(sh, f, origin=(0, 0))
        dxf_files.append(f.name)

    # Pass 2: nominal geometry (burn 0) = the size of the part after cutting.
    gen0, walls0, _, _ = capture.run(generator_cls, args + ["--burn", "0"])
    pl = asm.placements(gen0)
    parts, unplaced = [], []
    for label, w in select(gen0, walls0):
        entry = pl.get(label)
        if entry is not None and "fit" in entry:
            entry = entry["fit"](w)
        shape = wall_shapes(w)
        if entry is None or shape is None:
            unplaced.append(label)
            continue
        parts.append({
            "name": label,
            "group": entry["group"],
            "matrix": asm.matrix(entry),
            "size": [round(w.x, 3), round(w.y, 3)],
            **shape,
        })
    parts += asm.extras(gen0)
    if unplaced:
        raise ValueError(f"no 3D placement for: {', '.join(unplaced)}")

    model = {
        "name": name,
        "units": "mm",
        "thickness": gen0.thickness,
        "kerf": kerf_mm,
        "lid": asm.lid_motion(gen0),
        "inner": asm.inner(gen0),
        "table": {"w": TABLE_MM[0], "h": TABLE_MM[1]},
        "dxf": dxf_files,
        "flutes": direction,
        "generator": generator_cls.__name__,
        "args": args,
        "meta": meta,
        "parts": parts,
    }
    (out_dir / f"{name}.model.json").write_text(json.dumps(model, separators=(",", ":")))
    return model
