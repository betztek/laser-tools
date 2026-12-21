"""Card file box: rows of upright cards, loose tabbed dividers, a lift-off lid.

Written as a boxes.py generator so it uses boxes.py's finger joints, burn
(kerf) handling and output. Every part is a ``rectangularWall`` so
``boxgen.capture`` can place it in 3D. All lengths are mm, as in boxes.py.

Frame (see ``boxgen.assemblies.card_file_box``): X across the rows, Y front
to back along a row, Z up. Cards stand on the tray floor facing front.
"""

from __future__ import annotations

from boxes import Boxes, edges


class TagEdge(edges.BaseEdge):
    """Straight top edge with one raised, round-cornered label tag.

    Walls are drawn counter-clockwise, so the top edge runs right to left:
    ``start`` is measured from the part's right end.
    """

    char = None

    def __init__(self, boxes, start, tag_w, tag_h, radius) -> None:
        super().__init__(boxes, None)
        self.start, self.tag_w, self.tag_h = start, tag_w, tag_h
        self.r = min(radius, tag_w / 2, tag_h)

    def __call__(self, length, **kw):
        r = self.r
        self.polyline(self.start, -90, self.tag_h - r, (90, r), self.tag_w - 2 * r,
                      (90, r), self.tag_h - r, -90, length - self.start - self.tag_w)

    def margin(self) -> float:
        return self.tag_h


class CardFileBox(Boxes):
    """Rows of upright cards with loose tabbed dividers, followers and a full-cover lid"""

    ui_group = "Box"

    def __init__(self) -> None:
        Boxes.__init__(self)
        self.addSettingsArgs(edges.FingerJointSettings)
        a = self.argparser.add_argument
        a("--rows", type=int, default=3, help="number of card rows")
        a("--row_width", type=float, default=69.85, help="inner width of each row in mm")
        a("--length", type=float, default=233.0, help="inner front-to-back length of the rows in mm")
        a("--wall_h", type=float, default=63.5, help="tray wall height above the floor in mm")
        a("--card_h", type=float, default=88.9, help="card height in mm; divider body height")
        a("--tag_h", type=float, default=12.7, help="divider tag height above the card tops in mm")
        a("--tag_w", type=float, default=28.0, help="divider tag width in mm")
        a("--lid_clear", type=float, default=3.8, help="space between tag tops and the lid in mm")
        a("--lid_play", type=float, default=0.75, help="gap between tray and lid walls, each side, in mm")
        a("--dividers", type=int, default=3, help="dividers per row")
        a("--divider_play", type=float, default=0.75, help="gap between a divider and each row wall in mm")
        a("--follower_h", type=float, default=76.2, help="follower upright height in mm")
        a("--follower_foot", type=float, default=38.1, help="follower foot depth in mm")

    # Derived sizes, used by the 3D assembly too.
    @property
    def tray_x(self):
        return self.rows * self.row_width + (self.rows - 1) * self.thickness

    @property
    def lid_inner_h(self):
        """Lid top's underside, measured from the tray floor."""
        return self.card_h + self.tag_h + self.lid_clear

    @property
    def lid_dims(self):
        t, c = self.thickness, self.lid_play
        return (self.tray_x + 2 * t + 2 * c, self.length + 2 * t + 2 * c, self.lid_inner_h + t)

    @property
    def part_width(self):
        """Width of dividers and followers."""
        return self.row_width - 2 * self.divider_play

    def row_wall_positions(self):
        """Centre of each wall between rows, from the tray's inner left side."""
        t, w = self.thickness, self.row_width
        return [k * (w + t) + w + t / 2 for k in range(self.rows - 1)]

    def tag_starts(self):
        """Tag offsets (from the part's right end) for left, centre and right tags."""
        wd, tw = self.part_width, self.tag_w
        return {"left": wd - tw, "center": (wd - tw) / 2, "right": 0.0}

    def _holes(self, length):
        for pos in self.row_wall_positions():
            self.fingerHolesAt(pos, 0, length, 90)

    def render(self):
        t = self.thickness
        x, y, h = self.tray_x, self.length, self.wall_h
        if self.rows < 1 or self.dividers < 0:
            raise ValueError("rows must be at least 1")
        if self.tag_w > self.part_width:
            raise ValueError("tag is wider than the divider")

        # Tray: bottom fingers go into the walls; the row walls sit in finger holes.
        self.rectangularWall(x, y, "ffff", callback=[lambda: self._holes(y)], move="up", label="Tray bottom")
        for name in ("Tray front", "Tray back"):
            self.rectangularWall(x, h, "FFeF", callback=[lambda: self._holes(h)], move="up", label=name)
        for name in ("Tray side left", "Tray side right"):
            self.rectangularWall(y, h, "Ffef", move="up", label=name)
        for k in range(self.rows - 1):
            self.rectangularWall(y, h, "ffef", move="up", label=f"Row wall {k + 1}")

        # Lid: an open box turned over, big enough to slide over the tray.
        lx, ly, lh = self.lid_dims
        self.rectangularWall(lx, ly, "ffff", move="up", label="Lid top")
        for name in ("Lid front", "Lid back"):
            self.rectangularWall(lx, lh, "FFeF", move="up", label=name)
        for name in ("Lid side left", "Lid side right"):
            self.rectangularWall(ly, lh, "Ffef", move="up", label=name)

        # Loose dividers, tags stepping left, centre, right.
        wd = self.part_width
        r = min(3.0, self.tag_h / 2)
        order = ["left", "center", "right"]
        starts = self.tag_starts()
        for row in range(self.rows):
            for d in range(self.dividers):
                pos = order[d % 3]
                edge = TagEdge(self, starts[pos], self.tag_w, self.tag_h, r)
                self.rectangularWall(wd, self.card_h, ["e", "e", edge, "e"], move="up",
                                     label=f"Row {row + 1} divider {d + 1} ({pos} tag)")
            # Follower: upright on a foot, slid behind the last card.
            self.rectangularWall(wd, self.follower_h, "Feee", move="up", label=f"Row {row + 1} follower")
            self.rectangularWall(wd, self.follower_foot, "feee", move="up", label=f"Row {row + 1} follower foot")
