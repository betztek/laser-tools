"""3D placement of CardFileBox parts.

Frame: X across the rows, Y front to back, Z up. The tray's inner space is
X 0..tray_x, Y 0..length, Z 0..wall_h; the floor is Z -t..0. The lid sits over
the tray, resting on the table at Z -t.

A placement maps a wall's local (u, v) inner-rect frame to the world:
P = origin + u*U + v*V + w*W, W = U x V, w in 0..t. Edge conventions as in
``cardbox.py``: ``f`` fingers stick out t past the inner rect, ``F`` has its
outer line t past it.
"""

from __future__ import annotations

from .cardbox import matrix  # noqa: F401  (same 4x4 builder)

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
nZ = (0, 0, -1)
TRAY, LID, DIV, FOL, CARDS = "Tray", "Lid", "Dividers", "Followers", "Cards (not cut)"
LID_GROUP = LID


def _p(group, origin, U, V):
    return {"group": group, "origin": origin, "U": U, "V": V}


def layout(gen):
    """Where dividers, followers and card stacks sit in each row (display only).

    Cards fill 70% of each row; dividers are spread through the stack and the
    follower sits right behind it.
    """
    t, L = gen.thickness, gen.length
    stack_end = 0.7 * L
    n = gen.dividers
    divs = [stack_end * (i + 1) / (n + 1) for i in range(n)]
    return stack_end, divs


def placements(gen) -> dict:
    t = gen.thickness
    x, y = gen.tray_x, gen.length
    pl = {
        "Tray bottom": _p(TRAY, (0, 0, -t), X, Y),
        "Tray front": _p(TRAY, (0, 0, 0), X, Z),
        "Tray back": _p(TRAY, (0, y + t, 0), X, Z),
        "Tray side left": _p(TRAY, (-t, 0, 0), Y, Z),
        "Tray side right": _p(TRAY, (x, 0, 0), Y, Z),
    }
    for k, pos in enumerate(gen.row_wall_positions()):
        pl[f"Row wall {k + 1}"] = _p(TRAY, (pos - t / 2, 0, 0), Y, Z)

    # Lid: open box upside down. Inner corner (ax, ay), top underside at zt.
    c = gen.lid_play
    lx, ly, _ = gen.lid_dims
    ax, ay, zt = -t - c, -t - c, gen.lid_inner_h
    pl.update({
        "Lid top": _p(LID, (ax, ay, zt), X, Y),
        "Lid front": _p(LID, (ax, ay - t, zt), X, nZ),
        "Lid back": _p(LID, (ax, ay + ly, zt), X, nZ),
        "Lid side left": _p(LID, (ax, ay, zt), Y, nZ),
        "Lid side right": _p(LID, (ax + lx + t, ay, zt), Y, nZ),
    })

    stack_end, divs = layout(gen)
    order = ["left", "center", "right"]
    for row in range(gen.rows):
        x0 = row * (gen.row_width + t) + gen.divider_play
        for d, yd in enumerate(divs):
            pl[f"Row {row + 1} divider {d + 1} ({order[d % 3]} tag)"] = _p(DIV, (x0, yd + t, 0), X, Z)
        yf = stack_end + t
        pl[f"Row {row + 1} follower"] = _p(FOL, (x0, yf, t), X, Z)
        pl[f"Row {row + 1} follower foot"] = _p(FOL, (x0, yf, 0), X, Y)
    return pl


def extras(gen) -> list[dict]:
    """Card stacks as see-through blocks between the dividers. Not cut."""
    t = gen.thickness
    card_w = gen.row_width - 6.35  # cards are 1/4 in narrower than the row by default
    stack_end, divs = layout(gen)
    edges_y = [0.0] + [d + t for d in divs]
    ends = divs + [stack_end]
    out = []
    for row in range(gen.rows):
        x0 = row * (gen.row_width + t) + (gen.row_width - card_w) / 2
        for i, (a, b) in enumerate(zip(edges_y, ends)):
            if b - a < 1:
                continue
            out.append({
                "name": f"Row {row + 1} cards {i + 1}",
                "group": CARDS,
                "ghost": True,
                "depth": round(b - a, 3),
                "matrix": matrix(_p(CARDS, (x0, b, 0), X, Z)),
                "outer": [[0, 0], [card_w, 0], [card_w, gen.card_h], [0, gen.card_h]],
                "holes": [],
            })
    return out


def lid_motion(gen) -> dict:
    """The lid lifts straight up, clear of the tag tops."""
    return {"group": LID, "dir": [0, 0, 1], "travel": round(gen.lid_dims[2] * 1.5, 2)}


def inner(gen) -> dict:
    return {"x": gen.tray_x, "y": gen.length, "h": gen.lid_inner_h}
