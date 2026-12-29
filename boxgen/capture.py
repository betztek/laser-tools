"""Run a boxes.py generator and capture each wall as its own 2D part.

boxes.py draws every part onto one sheet. To place parts in 3D we need each
wall's outline in the wall's own frame, so this module wraps
``Boxes.rectangularWall``: at the start of each wall it records the drawing
matrix and the boxes.py ``Part`` that receives the wall's paths. After
``render()`` the sheet-space paths of that part are mapped back through the
inverse matrix, so (0, 0) is the corner of the wall's nominal inner rectangle
(the ``x`` by ``y`` the generator asked for; finger joints stick out past it).

The same sheet-space paths are what ``dxf.py`` writes, so the DXF and the 3D
model come from one render pass.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from affine import Affine

import boxes
from boxes import Boxes

CURVE_STEPS = 12  # segments per cubic Bezier when flattening


@dataclass
class Wall:
    label: str
    x: float
    y: float
    edges: str
    matrix: Affine  # wall-local (inner-rect origin) -> sheet
    part: Any = None
    # wall-local (points, closed, kind) for every non-annotation path
    paths: list[tuple[list[tuple[float, float]], bool, str]] = field(default_factory=list)

    @property
    def loops(self):
        """Closed cut loops (outline and holes), without the repeated end point."""
        return [pts[:-1] for pts, closed, k in self.paths if closed and k in ("outer", "inner")]


def _flatten(path) -> list[tuple[float, float]]:
    """boxes.py path commands (M, L, C) -> polyline points in sheet space."""
    pts: list[tuple[float, float]] = []
    for cmd in path:
        c = cmd[0]
        if c in ("M", "L"):
            pts.append((cmd[1], cmd[2]))
        elif c == "C":
            x0, y0 = pts[-1] if pts else (cmd[1], cmd[2])
            # boxes.py stores C as (end, ctrl1, ctrl2)
            x3, y3, x1, y1, x2, y2 = cmd[1:7]
            for i in range(1, CURVE_STEPS + 1):
                t = i / CURVE_STEPS
                u = 1 - t
                pts.append((
                    u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3,
                    u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3,
                ))
    return pts


def _split_subpaths(path):
    """A boxes.py Path may hold several M-started subpaths."""
    sub = []
    for cmd in path:
        if cmd[0] == "T":
            continue
        if cmd[0] == "M" and sub:
            yield sub
            sub = []
        sub.append(cmd)
    if sub:
        yield sub


# boxes.py Color.ColorMode: black outer cut, blue inner cut, red annotation,
# green etch, cyan deep etch.
KINDS = {(0, 0, 0): "outer", (0, 0, 255): "inner", (0, 255, 0): "etch", (0, 255, 255): "etch_deep"}


def kind(params) -> str | None:
    """'outer', 'inner', 'etch', 'etch_deep', or None for annotations."""
    rgb = params.get("rgb")
    if rgb is None:
        return "outer"
    return KINDS.get((rgb.red, rgb.green, rgb.blue))


def is_cut(params) -> bool:
    return kind(params) in ("outer", "inner")


def sheet_polylines(surface):
    """Every non-annotation polyline on the sheet: [(points, closed, kind)]."""
    out = []
    for part in surface.parts:
        for p in part.pathes:
            k = kind(p.params)
            if k is None:
                continue
            for sub in _split_subpaths(p.path):
                pts = _flatten(sub)
                if len(pts) < 2:
                    continue
                closed = math.dist(pts[0], pts[-1]) < 1e-3
                out.append((pts, closed, k))
    return out


def run(generator_cls: type[Boxes], args: list[str]):
    """Render a generator. Returns (generator, walls, sheet_polylines, svg_bytes).

    Every part placed with ``Boxes.move`` is captured, not only walls: a
    ``rectangularWall`` gets its inner-rect frame, any other part (such as
    DividerTray's dividers) the frame of its move box.
    """
    walls: list[Wall] = []
    orig_wall = Boxes.rectangularWall
    orig_move = Boxes.move
    stack: list[dict] = []  # open parts, innermost last
    wall_calls: list[dict] = []

    def move(self, x, y, where, before=False, label=""):
        if before:
            r = orig_move(self, x, y, where, before=True, label=label)
            if not r:
                stack.append({"matrix": self.ctx._m, "part": self.surface._p, "size": (x, y),
                              "wall": wall_calls[-1] if wall_calls and wall_calls[-1].get("rec") is None else None})
                if stack[-1]["wall"] is not None:
                    stack[-1]["wall"]["rec"] = stack[-1]
            return r
        terms = (where or "").split()
        rec = stack.pop() if stack and "only" not in terms else None
        r = orig_move(self, x, y, where, before=False, label=label)
        if rec is not None:
            w = rec["wall"]
            if w is not None:
                origin = Affine.translation(w["es"][3].spacing(), w["es"][0].spacing() + self.burn)
                walls.append(Wall(label or w["label"] or f"part{len(walls)}", w["x"], w["y"], w["edges"],
                                  rec["matrix"] @ origin, rec["part"]))
            else:
                walls.append(Wall(label or f"part{len(walls)}", rec["size"][0], rec["size"][1], "",
                                  rec["matrix"], rec["part"]))
        return r

    def rectangularWall(self, x, y, edges="eeee", *a, move=None, label="", **kw):
        es = [self.edges.get(e, e) for e in edges]
        wall_calls.append({"es": es, "x": x, "y": y, "label": label, "rec": None,
                           "edges": "".join(e if isinstance(e, str) else (getattr(e, "char", None) or "?") for e in edges)})
        try:
            return orig_wall(self, x, y, edges, *a, move=move, label=label, **kw)
        finally:
            wall_calls.pop()

    Boxes.rectangularWall = rectangularWall
    Boxes.move = move
    try:
        gen = generator_cls()
        gen.parseArgs(args)
        gen.open()
        gen.render()
        gen.ctx.stroke()
        # Capture before close(): finish() re-maps every coordinate onto the page.
        sheet = sheet_polylines(gen.surface)
        walls = [w for w in walls if any(kind(p.params) for p in w.part.pathes)]
        for w in walls:
            inv = ~w.matrix
            for p in w.part.pathes:
                k = kind(p.params)
                if k is None:
                    continue
                for sub in _split_subpaths(p.path):
                    pts = [inv @ pt for pt in _flatten(sub)]
                    if len(pts) < 2:
                        continue
                    w.paths.append((pts, math.dist(pts[0], pts[-1]) < 1e-3, k))
        svg = gen.close()
    finally:
        Boxes.rectangularWall = orig_wall
        Boxes.move = orig_move
    return gen, walls, sheet, svg


def boxes_version() -> str:
    return getattr(boxes, "__version__", "unknown")
