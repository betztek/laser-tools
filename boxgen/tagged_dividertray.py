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

A one-row divider (the full and half styles) has its side tab on the
cut-down side clipped to the cut-down level (owner, 2026-12-21): with the
slots 0.75 in deeper, that tab still reaches well into its slot, and no thin
post is left standing beside the cut. Each row also gets a stock divider with
no tag, so the two can be tried side by side. Order per row: stock, tagged
(tag left), tagged (tag right).
"""

from __future__ import annotations

import boxes.generators.dividertray as dt


class TagNotchesEdge(dt.DividerNotchesEdge):
    def __init__(self, boxes, sx, side, tag_h, radius=3.0, clip=False) -> None:
        super().__init__(boxes, sx)
        self.side, self.tag_h, self.radius, self.clip = side, tag_h, radius, clip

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
        # Clipped: the edge starts or ends at the cut-down level, where the
        # clipped side tab carries on, instead of rising back to the wall top.
        if self.side == "left":
            rise = () if self.clip else (-90, self.tag_h, 90)
            self.polyline(third - r, (90, r), self.tag_h - r, -90, 0, *notch, third, *rise)
        else:
            drop = () if self.clip else (0, 90, self.tag_h, -90)
            self.polyline(*drop, third, *notch, 0, -90, self.tag_h - r, (90, r), third - r)


class TaggedDividerTray(dt.DividerTray):
    """Divider tray - rows and dividers, dividers with a label tag"""

    # Set by boxes.py from the command line.
    tag_h: float
    Divider_play: float
    Slot_depth: float

    def __init__(self) -> None:
        super().__init__()
        self.argparser.add_argument("--tag_h", type=float, default=15.875,
                                    help="how far the tag stands above the rest of the divider top in mm")

    def generate_divider(self, widths, height, move, **kw):
        if "only" in move.split():
            return super().generate_divider(widths, height, move, **kw)
        if len(widths) == 1 and not kw.get("asymmetric_tabs"):
            # One-row divider: stock (no tag), then tagged with the cut-side
            # tab clipped, tag left and tag right (owner, 2026-12-21).
            super().generate_divider(widths, height, move, **kw)
            for side in ("left", "right"):
                self.clipped_divider(widths[0], height, move, side,
                                     kw.get("first_tab_width", 0), kw.get("second_tab_width", 0))
            return
        # Multi-row and staggered dividers: tag cut from the top, tabs stock.
        orig = dt.DividerNotchesEdge
        try:
            for side in ("left", "right"):
                dt.DividerNotchesEdge = lambda b, sx, side=side: TagNotchesEdge(b, sx, side, self.tag_h)
                super().generate_divider(widths, height, move, **kw)
        finally:
            dt.DividerNotchesEdge = orig

    def clipped_divider(self, width, height, move, side, a, b):
        """Stock one-row divider outline, with the tab on the cut-down side
        starting tag_h below the top. Same path as DividerTray.generate_divider."""
        total = width + a + b
        if self.move(total, height, move, True):
            return
        p, d, c = self.Divider_play, self.Slot_depth, self.tag_h
        if d <= c:
            raise ValueError("Slot_depth must exceed tag_h to clip a side tab")
        edge = TagNotchesEdge(self, [width], side, c, clip=True)
        # Drawn top down (+90 turns into the part); the outline starts at the
        # first tab's top, which is c lower when that tab is the clipped one.
        first, second = (d, d - c) if side == "left" else (d - c, d)
        if side == "right":
            self.moveTo(0, c)
        self.edge(a - p)
        edge(width)
        self.polyline(b - p, 90, second, 90, b, -90, height - d, 90)
        self.polyline(width - 2 * p, 90, height - d, -90, a, 90, first, 90)
        self.move(total, height, move, label="Divider")
