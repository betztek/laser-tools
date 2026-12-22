"""Kerf and fit test coupons. See docs/kerf-and-fit-tests.md for how to cut
and read them. All lengths are millimetres."""
from __future__ import annotations

from .drawing import INNER, OUTER, Drawing
from .font import text, text_width
from .geometry import Point, offset_rectilinear
from .notes import flute_note

# Boss LS1420 bed: 14 x 20 in (355.6 x 508 mm).
BED_MM = (508.0, 355.6)
SPACING = 4.0

COMB_BARS = 10
COMB_BAR_W = 10.0
COMB_H = 30.0
SQUARE = 25.4  # 1.000 in


def _rect(x0: float, y0: float, x1: float, y1: float) -> list[Point]:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _simplify(poly: list[Point]) -> list[Point]:
    """Drop repeated points and vertices that sit on a straight run."""
    pts: list[Point] = []
    for p in poly:
        if not pts or p != pts[-1]:
            pts.append(p)
    if pts[0] == pts[-1]:
        pts.pop()
    changed = True
    while changed:
        changed = False
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[(i + 1) % n]
            if (ax == bx == cx) or (ay == by == cy):
                del pts[i]
                changed = True
                break
    return pts


def comb() -> Drawing:
    """Frame with a cavity split into bars. Bars pushed together leave a gap
    of (bars + 1) kerfs: 9 inner lines plus the two cavity walls."""
    d = Drawing()
    cav_w = COMB_BARS * COMB_BAR_W
    x0, y0 = 5.0, 13.0
    for i in range(1, COMB_BARS):
        x = x0 + i * COMB_BAR_W
        d.add(INNER, [(x, y0), (x, y0 + COMB_H)])
    d.add(INNER, _rect(x0, y0, x0 + cav_w, y0 + COMB_H), closed=True)
    d.add(OUTER, _rect(0, 0, cav_w + 10, y0 + COMB_H + 5), closed=True)
    d.extend(text("KERF COMB", 5, 3.5, 6))
    return d


def square() -> Drawing:
    """1.000 in (25.4 mm) square cut from a plate. Part = 25.4 - kerf, hole = 25.4 + kerf."""
    d = Drawing()
    m = 10.0
    sx0, sy0 = m, 20.0
    d.extend(text("25.40", m, 6, 6))
    d.add(INNER, _rect(sx0, sy0, sx0 + SQUARE, sy0 + SQUARE), closed=True)
    d.add(OUTER, _rect(0, 0, SQUARE + 2 * m, sy0 + SQUARE + m), closed=True)
    return d


def kerf_sheet() -> Drawing:
    d = Drawing()
    c = comb()
    d.extend(c)
    cw, _ = c.size()
    d.extend(square(), cw + SPACING, 0)
    # Flutes across the comb's cut lines (assumed better: the 2026-12-22 comb
    # was cut the other way and read poorly).
    flute_note(d, "horizontal")
    _check_bed(d)
    return d


def finger_plate(burn: float, thickness: float, finger: float, fingers: int, odd: bool) -> list[Point]:
    """A plate whose top edge is a finger joint, outline offset by burn.

    The edge is split into 2*fingers+1 segments of width `finger`. The plate
    with odd=True has fingers on segments 1, 3, ...; odd=False on 0, 2, ...
    so the two plates mate at a corner. Fingers stand `thickness` tall.
    """
    n_seg = 2 * fingers + 1
    length = n_seg * finger
    h = 16.0
    pts: list[Point] = [(0, 0), (length, 0), (length, h)]
    for i in reversed(range(n_seg)):
        xr, xl = (i + 1) * finger, i * finger
        if (i % 2 == 1) == odd:
            pts += [(xr, h), (xr, h + thickness), (xl, h + thickness), (xl, h)]
        else:
            pts += [(xr, h), (xl, h)]
    pts.append((0, h))
    return offset_rectilinear(_simplify(pts), burn)


def _fmt(b: float) -> str:
    return f"{b:.2f}"


def finger_pair(burn: float, thickness: float, finger: float = 8.0, fingers: int = 2) -> Drawing:
    d = Drawing()
    length = (2 * fingers + 1) * finger
    label = "B" + _fmt(burn)
    lx = (length - text_width(label, 5)) / 2
    a = Drawing()
    a.extend(text(label, lx, 5.5, 5))
    a.add(OUTER, finger_plate(burn, thickness, finger, fingers, odd=True), closed=True)
    b = Drawing()
    b.extend(text(label, lx, 5.5, 5))
    b.add(OUTER, finger_plate(burn, thickness, finger, fingers, odd=False), closed=True)
    d.extend(a)
    d.extend(b, length + 2 * burn + SPACING, 0)
    return d


def slot_plate(burns: list[float], thickness: float, slot_len: float = 20.0) -> Drawing:
    """Through slots of nominal width = thickness, each shrunk by burn on every side.
    Push the edge of any coupon (the material itself) into each slot."""
    d = Drawing()
    row = max(thickness, 5.0) + 6.0
    width = 56.0
    sx0 = 28.0
    y = 5.0
    for b in burns:
        d.extend(text(_fmt(b), 4, y + (max(thickness, 5.0) - 5) / 2, 5))
        ys = y + (max(thickness, 5.0) - thickness) / 2
        slot = _rect(sx0, ys, sx0 + slot_len, ys + thickness)
        d.add(INNER, offset_rectilinear(slot, -b), closed=True)
        y += row
    d.extend(text("SLOT T" + _fmt(thickness), 4, y, 5))
    d.add(OUTER, _rect(0, 0, width, y + 9), closed=True)
    return d


def fit_sheet(thickness: float, burns: list[float], finger: float = 8.0) -> Drawing:
    if thickness <= 0:
        raise ValueError("thickness must be positive")
    if not burns:
        raise ValueError("give at least one burn value")
    for b in burns:
        if not -thickness / 4 < b < min(finger, thickness) / 4:
            raise ValueError(f"burn {b} mm is out of the range this coupon can show")
    d = Drawing()
    y = 0.0
    pairs_w = 0.0
    for b in burns:
        p = finger_pair(b, thickness, finger).normalized()
        d.extend(p, 0, y)
        w, h = p.size()
        pairs_w = max(pairs_w, w)
        y += h + SPACING
    d.extend(slot_plate(burns, thickness), pairs_w + SPACING, 0)
    # Flutes left to right with the labels upright (told to the owner 2026-12-22).
    flute_note(d, "horizontal")
    _check_bed(d)
    return d


def _check_bed(d: Drawing) -> None:
    w, h = d.size()
    if w > BED_MM[0] or h > BED_MM[1]:
        raise ValueError(f"sheet is {w:.1f} x {h:.1f} mm, larger than the bed")
