"""Small 2D helpers. All lengths are millimetres."""
from __future__ import annotations

import re
from fractions import Fraction

Point = tuple[float, float]

MM_PER_IN = 25.4


def parse_length(text: str) -> float:
    """Parse '4', '4mm', '0.157in', '0.25"' or '1/8in' into millimetres.

    A bare number is millimetres. Anything else raises ValueError.
    """
    m = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]*)?(?:/[0-9]+)?)\s*(mm|in|\")?\s*", str(text))
    if not m:
        raise ValueError(f"cannot read length {text!r}: use e.g. 4mm, 0.157in or 1/8in")
    value = float(Fraction(m.group(1)))
    return value * MM_PER_IN if m.group(2) in ("in", '"') else value


def polygon_area(poly: list[Point]) -> float:
    """Signed area (positive when counter-clockwise)."""
    s = 0.0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        s += x1 * y2 - x2 * y1
    return s / 2


def offset_rectilinear(poly: list[Point], d: float) -> list[Point]:
    """Offset a closed axis-aligned polygon outward by d (inward if d < 0).

    This is how a burn/kerf correction is applied to a part outline: every
    edge moves d away from the material. Only axis-aligned edges are
    accepted, which is all the test coupons use.
    """
    n = len(poly)
    if n < 4:
        raise ValueError("need a closed polygon of at least 4 points")
    ccw = polygon_area(poly) > 0
    normals = []
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        if (dx != 0) == (dy != 0):
            raise ValueError(f"edge {i} is not axis-aligned or has zero length")
        length = abs(dx) + abs(dy)
        nx, ny = dy / length, -dx / length  # outward for CCW
        if not ccw:
            nx, ny = -nx, -ny
        normals.append((nx, ny))
    out = []
    for i in range(n):
        ax, ay = normals[i - 1]  # edge arriving at vertex i
        bx, by = normals[i]  # edge leaving vertex i
        if (ax, ay) == (bx, by) or (ax, ay) == (-bx, -by):
            raise ValueError(f"vertex {i} joins collinear edges; remove it")
        x, y = poly[i]
        out.append((_clean(x + d * (ax + bx)), _clean(y + d * (ay + by))))
    return out


def _clean(v: float) -> float:
    r = round(v, 9)
    return 0.0 if r == 0 else r
