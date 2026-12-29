"""Label font. Glyphs are drawn as strokes, then thickened into filled
outlines so RDWorks can scan-engrave them (a scan layer fills closed shapes;
open lines give it nothing to fill).

Glyphs live on a grid 6 units tall; most are 4 units wide.
"""
from __future__ import annotations

from shapely.geometry import MultiLineString, Polygon
from shapely.ops import unary_union

from .drawing import ETCH, Drawing

# Stroke width as a fraction of text height.
STROKE = 0.14

_BOX: list[tuple[float, float]] = [(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)]
GLYPHS: dict[str, tuple[float, list[list[tuple[float, float]]]]] = {
    "0": (4, [_BOX, [(0, 0), (4, 6)]]),
    "1": (4, [[(1, 5), (2, 6), (2, 0)], [(1, 0), (3, 0)]]),
    "2": (4, [[(0, 6), (4, 6), (4, 3), (0, 3), (0, 0), (4, 0)]]),
    "3": (4, [[(0, 6), (4, 6), (4, 0), (0, 0)], [(0, 3), (4, 3)]]),
    "4": (4, [[(0, 6), (0, 3), (4, 3)], [(4, 6), (4, 0)]]),
    "5": (4, [[(4, 6), (0, 6), (0, 3), (4, 3), (4, 0), (0, 0)]]),
    "6": (4, [[(4, 6), (0, 6), (0, 0), (4, 0), (4, 3), (0, 3)]]),
    "7": (4, [[(0, 6), (4, 6), (1, 0)]]),
    "8": (4, [_BOX, [(0, 3), (4, 3)]]),
    "9": (4, [[(0, 0), (4, 0), (4, 6), (0, 6), (0, 3), (4, 3)]]),
    ".": (1, [[(0.5, 0.3), (0.5, 0.7)]]),
    "-": (4, [[(0, 3), (4, 3)]]),
    "+": (4, [[(0, 3), (4, 3)], [(2, 1), (2, 5)]]),
    "/": (4, [[(0, 0), (4, 6)]]),
    " ": (3, []),
    "B": (4, [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 4), (3, 3), (0, 3)], [(3, 3), (4, 2), (4, 1), (3, 0), (0, 0)]]),
    "C": (4, [[(4, 6), (0, 6), (0, 0), (4, 0)]]),
    "E": (4, [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3), (3, 3)]]),
    "F": (4, [[(4, 6), (0, 6), (0, 0)], [(0, 3), (3, 3)]]),
    "I": (4, [[(2, 0), (2, 6)], [(1, 0), (3, 0)], [(1, 6), (3, 6)]]),
    "K": (4, [[(0, 0), (0, 6)], [(4, 6), (0, 3), (4, 0)]]),
    "L": (4, [[(0, 6), (0, 0), (4, 0)]]),
    "M": (4, [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]]),
    "N": (4, [[(0, 0), (0, 6), (4, 0), (4, 6)]]),
    "O": (4, [_BOX]),
    "R": (4, [[(0, 0), (0, 6), (4, 6), (4, 3), (0, 3), (4, 0)]]),
    "S": (4, [[(4, 6), (0, 6), (0, 3), (4, 3), (4, 0), (0, 0)]]),
    "T": (4, [[(0, 6), (4, 6)], [(2, 6), (2, 0)]]),
    "U": (4, [[(0, 6), (0, 0), (4, 0), (4, 6)]]),
    "W": (4, [[(0, 6), (1, 0), (2, 3), (3, 0), (4, 6)]]),
    "X": (4, [[(0, 0), (4, 6)], [(0, 6), (4, 0)]]),
}
_GAP = 1.5


def text_width(text: str, height: float) -> float:
    u = height / 6
    widths = [GLYPHS[c][0] for c in text.upper()]
    return (sum(widths) + _GAP * (len(widths) - 1)) * u if widths else 0.0


def text(s: str, x: float, y: float, height: float, layer: str = ETCH) -> Drawing:
    """Filled label with the centre lines of its strokes starting at x, y.

    The outline reaches STROKE * height / 2 beyond the stroke centre lines.
    Unknown characters raise KeyError.
    """
    u = height / 6
    cx = x
    strokes = []
    for c in s.upper():
        if c not in GLYPHS:
            raise KeyError(f"no glyph for {c!r}; add one to lasertools/font.py")
        w, glyph = GLYPHS[c]
        for stroke in glyph:
            strokes.append([(cx + px * u, y + py * u) for px, py in stroke])
        cx += (w + _GAP) * u
    return thick(strokes, STROKE * height, layer)


def thick(strokes: list[list[tuple[float, float]]], width: float, layer: str = ETCH) -> Drawing:
    """Strokes thickened to `width` and merged into filled outlines."""
    d = Drawing()
    if not strokes:
        return d
    # Round caps and joins: mitres spike at sharp angles (K, R, the slashed 0).
    # Three segments per quarter circle keeps the vertex count low.
    ink = MultiLineString(strokes).buffer(width / 2, quad_segs=3, cap_style="round", join_style="round")
    ink = unary_union(ink)
    polys = [ink] if isinstance(ink, Polygon) else list(ink.geoms)  # pyright: ignore[reportAttributeAccessIssue]
    for poly in sorted(polys, key=lambda p: p.bounds):
        for ring in [poly.exterior, *poly.interiors]:
            pts = [(round(px, 4), round(py, 4)) for px, py in ring.coords[:-1]]
            d.add(layer, pts, closed=True)
    return d
