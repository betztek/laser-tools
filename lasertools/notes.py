"""Operator notes on the purple NOTE layer (never burned).

A note goes below the parts and inside their left and right extents, so it
never moves the job origin when that is set at an upper corner
(owner, 2026-12-22).
"""
from __future__ import annotations

from .drawing import NOTE, Drawing
from .font import STROKE, text, text_width, thick

GAP = 5.0  # mm between the lowest part and the top of the note
HEIGHT = 6.0  # text height in mm, before any shrink to fit
LABEL = "FLUTES"


def _arrow(x0: float, y0: float, x1: float, y1: float, head: float) -> list[list[tuple[float, float]]]:
    """Double-headed arrow from (x0, y0) to (x1, y1) as strokes."""
    if y0 == y1:  # horizontal
        return [[(x0, y0), (x1, y1)],
                [(x0 + head, y0 + head), (x0, y0), (x0 + head, y0 - head)],
                [(x1 - head, y1 + head), (x1, y1), (x1 - head, y1 - head)]]
    return [[(x0, y0), (x1, y1)],
            [(x0 - head, y0 + head), (x0, y0), (x0 + head, y0 + head)],
            [(x1 - head, y1 - head), (x1, y1), (x1 + head, y1 - head)]]


def flute_note(d: Drawing, direction: str) -> None:
    """Add 'FLUTES' and an arrow for the flute direction below the parts.

    direction is as the sheet lies on the bed in RDWorks: 'horizontal' (left
    to right) or 'vertical' (front to back).
    """
    if direction not in ("horizontal", "vertical"):
        raise ValueError("direction must be 'horizontal' or 'vertical'")
    x0, y0, x1, _ = d.cut_bounds()
    avail = x1 - x0
    h = HEIGHT
    pad = STROKE * h  # outline reaches half a stroke past the centre lines
    gap = h
    arrow_len = 5 * h if direction == "horizontal" else 2 * h

    def width(h: float) -> float:
        arrow_w = arrow_len if direction == "horizontal" else h
        return text_width(LABEL, h) + h + arrow_w + 2 * STROKE * h

    scale = min(1.0, avail / width(h))
    h, gap, arrow_len, pad = h * scale, gap * scale, arrow_len * scale, pad * scale
    total = width(h)
    left = x0 + (avail - total) / 2 + pad / 2
    tw = text_width(LABEL, h)
    if direction == "horizontal":
        top = y0 - GAP - pad
        base = top - h
        d.extend(text(LABEL, left, base, h, layer=NOTE))
        ay = base + h / 2
        ax = left + tw + gap
        d.extend(thick(_arrow(ax, ay, ax + arrow_len, ay, h / 3), STROKE * h, NOTE))
    else:
        top = y0 - GAP - pad
        bottom = top - arrow_len
        base = bottom + (arrow_len - h) / 2
        d.extend(text(LABEL, left, base, h, layer=NOTE))
        ax = left + tw + gap + h / 2
        d.extend(thick(_arrow(ax, top, ax, bottom, h / 3), STROKE * h, NOTE))
