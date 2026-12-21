"""DividerTray with a raised label tag on each divider.

The one custom change to a stock generator, approved by the owner
(owner, 2026-12-21). Everything else is boxes.py's DividerTray unchanged.

DividerTray draws each divider's top edge with ``DividerNotchesEdge``: a flat
third, a finger notch, a flat third. ``TagNotchesEdge`` draws the same edge
but raises one flat third into a round-cornered tag. Every divider is drawn
twice, tag on the left and tag on the right, so neighbouring slots can
alternate and the tags don't hide each other.
"""

from __future__ import annotations

import boxes.generators.dividertray as dt


class TagNotchesEdge(dt.DividerNotchesEdge):
    def __init__(self, boxes, sx, side, tag_h, inset=1.0, radius=3.0) -> None:
        super().__init__(boxes, sx)
        self.side, self.tag_h, self.inset, self.radius = side, tag_h, inset, radius

    def _tag(self, third):
        tw = third - 2 * self.inset
        r = min(self.radius, tw / 2, self.tag_h)
        # Drawn with the part on the left, so -90 turns outward (up).
        self.polyline(self.inset, -90, self.tag_h - r, (90, r), tw - 2 * r, (90, r),
                      self.tag_h - r, -90, self.inset)

    def edge_with_notch(self, width):
        third = (width - 2 * self.Notch_upper_radius - 2 * self.Notch_lower_radius) / 3
        if third <= 2 * self.inset:
            raise ValueError("no room for a tag beside the finger notch")
        h = self.Notch_depth - self.Notch_upper_radius - self.Notch_lower_radius
        first = self._tag if self.side == "left" else self.edge
        last = self._tag if self.side == "right" else self.edge
        first(third)
        self.polyline(0, (90, self.Notch_upper_radius), h, (-90, self.Notch_lower_radius), third,
                      (-90, self.Notch_lower_radius), h, (90, self.Notch_upper_radius), 0)
        last(third)


class TaggedDividerTray(dt.DividerTray):
    """Divider tray - rows and dividers, dividers with a raised label tag"""

    def __init__(self) -> None:
        super().__init__()
        self.argparser.add_argument("--tag_h", type=float, default=12.7,
                                    help="height of the label tag above the divider top in mm")

    def generate_divider(self, widths, height, move, **kw):
        if "only" in move.split():
            return super().generate_divider(widths, height, move, **kw)
        orig = dt.DividerNotchesEdge
        try:
            for side in ("left", "right"):
                dt.DividerNotchesEdge = lambda b, sx, side=side: TagNotchesEdge(b, sx, side, self.tag_h)
                super().generate_divider(widths, height, move, **kw)
        finally:
            dt.DividerNotchesEdge = orig
