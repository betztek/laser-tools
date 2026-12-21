"""Single-stroke label font, so labels are plain lines a laser can score.

Glyphs live on a grid 6 units tall; most are 4 units wide.
"""
from __future__ import annotations

from .drawing import SCORE, Drawing

_BOX = [(0, 0), (4, 0), (4, 6), (0, 6), (0, 0)]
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
    ".": (1, [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]]),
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
    "W": (4, [[(0, 6), (1, 0), (2, 3), (3, 0), (4, 6)]]),
    "X": (4, [[(0, 0), (4, 6)], [(0, 6), (4, 0)]]),
}
_GAP = 1.5


def text_width(text: str, height: float) -> float:
    u = height / 6
    widths = [GLYPHS[c][0] for c in text.upper()]
    return (sum(widths) + _GAP * (len(widths) - 1)) * u if widths else 0.0


def text(s: str, x: float, y: float, height: float) -> Drawing:
    """Label with its lower-left corner at x, y. Unknown characters raise KeyError."""
    d = Drawing()
    u = height / 6
    cx = x
    for c in s.upper():
        if c not in GLYPHS:
            raise KeyError(f"no glyph for {c!r}; add one to lasertools/font.py")
        w, strokes = GLYPHS[c]
        for stroke in strokes:
            d.add(SCORE, [(cx + px * u, y + py * u) for px, py in stroke])
        cx += (w + _GAP) * u
    return d
