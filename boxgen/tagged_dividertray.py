"""DividerTray with a label tag on each divider.

The one custom change to a stock generator, approved by the owner
(owner, 2026-12-21). Everything else is boxes.py's DividerTray unchanged.

DividerTray draws each divider's top edge with ``DividerNotchesEdge``: a flat
third, a finger notch, a flat third. ``TagNotchesEdge`` keeps one flat third
at full height as the tag and cuts the rest of the top (notch and other
third) down by ``tag_h``. The notch still bottoms out ``Notch_depth`` below
the wall top, level with the wall notches. The dividers stay as tall as the walls, so the lid
still rests on the walls, and the tag stands ``tag_h`` above the rest. Every
divider is drawn twice, tag on the left and tag on the right, so slots can
alternate and the tags don't hide each other.
"""

from __future__ import annotations

import boxes.generators.dividertray as dt


class TagNotchesEdge(dt.DividerNotchesEdge):
    def __init__(self, boxes, sx, side, tag_h, radius=3.0) -> None:
        super().__init__(boxes, sx)
        self.side, self.tag_h, self.radius = side, tag_h, radius

    def edge_with_notch(self, width):
        third = (width - 2 * self.Notch_upper_radius - 2 * self.Notch_lower_radius) / 3
        r = min(self.radius, third / 2, self.tag_h / 2)
        ur, lr = self.Notch_upper_radius, self.Notch_lower_radius
        # Notch_depth is measured from the wall top, as on the walls, so divider
        # and wall notches bottom out level; the cut-down top is tag_h of it.
        h = self.Notch_depth - self.tag_h - ur - lr
        if h <= 0:
            raise ValueError("Notch_depth must exceed tag height plus the notch radii")
        # polyline takes length, angle, length, angle, ...; this is the stock
        # notch from its first turn to its last.
        notch = ((90, ur), h, (-90, lr), third, (-90, lr), h, (90, ur))
        # Drawn with the part on the left: +90 turns down into the part, -90 up.
        if self.side == "left":
            self.polyline(third - r, (90, r), self.tag_h - r, -90, 0, *notch, third, -90, self.tag_h, 90)
        else:
            self.polyline(0, 90, self.tag_h, -90, third, *notch, 0, -90, self.tag_h - r, (90, r), third - r)


class TaggedDividerTray(dt.DividerTray):
    """Divider tray - rows and dividers, dividers with a label tag"""

    def __init__(self) -> None:
        super().__init__()
        self.argparser.add_argument("--tag_h", type=float, default=15.875,
                                    help="how far the tag stands above the rest of the divider top in mm")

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
