"""3D placement of boxes.py DividerTray parts (with an ``overthetop`` lid).

Frame: X across the rows (``sx``), Y front to back along the slots (``sy``),
Z up. The tray's inner space is X 0..x, Y 0..y, Z 0..h; the floor is Z -t..0.
Placement maths as in ``cardbox.py``: P = origin + u*U + v*V + w*W, W = U x V.

DividerTray draws four divider styles, one of each per row (TaggedDividerTray
draws each twice: tag left, tag right). ``select`` keeps the chosen style and
repeats it for the slots that get a divider, tags alternating, so the DXF
holds what gets cut.
"""

from __future__ import annotations

from .cardbox import matrix  # noqa: F401

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
nZ = (0, 0, -1)
TRAY, LID, DIV, CARDS = "Tray", "Lid", "Dividers", "Cards (not cut)"
STYLES = ("onepiece", "full", "half", "staggered")  # DividerTray render order

# Set by the maker before build(); module-level so build() stays generic.
options = {"divider_style": "full", "dividers_per_row": 3, "mix": "half", "card_w": 63.5, "card_h": 88.9, "fill": 0.7}


def divider_slots(gen, row):
    """Slot indices that get a divider in this row (the rest stay free for moving them).

    Spread evenly; with full-thickness tabs, neighbouring rows are offset by
    one slot because two full tabs can't share a slot in a middle wall.
    """
    n_slots = len(slot_centres(gen))
    c = options["dividers_per_row"]
    if c is None or c >= n_slots:
        return list(range(n_slots))
    idx = [round((j + 1) * n_slots / (c + 1)) - 1 for j in range(c)]
    if options["divider_style"] == "full" and row % 2:
        idx = [min(i + 1, n_slots - 1) for i in idx]
    return idx


def _p(group, origin, U, V):
    return {"group": group, "origin": origin, "U": U, "V": V}


def dims(gen):
    t = gen.thickness
    x = sum(gen.sx) + t * (len(gen.sx) - 1)
    sw = t + gen.Slot_extra_slack  # slot width at burn 0
    y = sum(gen.sy) + sw * (len(gen.sy) - 1)
    return t, x, y, gen.h, sw


def slot_centres(gen):
    """Y of each slot centre, front to back: slots sit between the sy sections."""
    t, x, y, h, sw = dims(gen)
    out, pos = [], 0.0
    for s in gen.sy[:-1]:
        pos += s
        out.append(pos + sw / 2)
        pos += sw
    return out


def row_starts(gen):
    t = gen.thickness
    out, pos = [], 0.0
    for s in gen.sx:
        out.append(pos)
        pos += s + t
    return out


def _divider_label(row, slot):
    return f"Row {row + 1} divider {slot + 1}"


def select(gen, walls):
    """Keep the tray, lid and one divider style, repeated for every slot."""
    from ..build import default_names

    others = [w for w in walls if w.label != "Divider"]
    divs = [w for w in walls if w.label == "Divider"]
    n = len(gen.sx)
    # tagged: stock divider, then tagged with clipped tab (tag left, tag right)
    tagged = hasattr(gen, "tag_h")
    per = 3 if tagged else 1
    style = options["divider_style"]
    i = STYLES.index(style)
    # Drawings per divider: a one-row one-piece divider is drawn like the
    # others; otherwise one-piece and staggered draw tag left, tag right.
    counts = {"onepiece": (3 if n == 1 else 2) if tagged else 1,
              "full": per * n, "half": per * n, "staggered": (2 if tagged else 1) * n}
    start = sum(counts[st] for st in STYLES[:i])
    out = default_names(others)
    if style == "onepiece":
        for j, k in enumerate(divider_slots(gen, 0)):
            v = (j % 2 + (n == 1)) if tagged else 0
            out.append((f"Divider {k + 1}", divs[start + v]))
        return out
    if style == "staggered":
        per = 2 if tagged else 1
        for r in range(n):
            for j, k in enumerate(divider_slots(gen, r)):
                out.append((_divider_label(r, k), divs[start + per * r + j % per]))
        return out
    for r in range(n):
        for j, k in enumerate(divider_slots(gen, r)):  # tags alternate left, right
            v = (1 + j % 2 if tagged_here(r, j) else 0) if tagged else 0
            out.append((_divider_label(r, k), divs[start + per * r + v]))
    return out


def tagged_here(row, j):
    """Whether this divider gets the label tag (with its clipped tab) or is
    stock: "all", or "half" alternating with stock ones so both can be
    tried (owner, 2026-12-21)."""
    mode = options["mix"]
    return mode == "all" or (mode == "half" and (row * options["dividers_per_row"] + j) % 2 == 0)


def placements(gen) -> dict:
    t, x, y, h, sw = dims(gen)
    pl = {
        "Bottom": _p(TRAY, (0, 0, -t), X, Y),
        "Front": _p(TRAY, (0, 0, 0), X, Z),
        "Back": _p(TRAY, (0, y + t, 0), X, Z),
    }
    # Sidepieces: outer ones first (left, right), then the walls between rows.
    sides = [(-t,), (x,)] + [(rs - t,) for rs in row_starts(gen)[1:]]
    for i, (ox,) in enumerate(sides):
        pl[f"Sidepiece {i + 1}"] = _p(TRAY, (ox, 0, 0), Y, Z)

    # overthetop lid: inner span = tray outside + play. Its top rests on the
    # walls, unless the skirt is taller than the tray: then it stands on the table.
    play = gen.Lid_play * t
    H = gen.Lid_height * t
    zt = max(h, H - t)
    x2, y2 = x + 2 * t + play, y + 2 * t + play
    ax, ay = -t - play / 2, -t - play / 2
    pl.update({
        "lid top": _p(LID, (ax, ay, zt), X, Y),
        "lid front": _p(LID, (ax, ay, zt - H), X, Z),
        "lid back": _p(LID, (ax, ay + y2 + t, zt - H), X, Z),
        "lid left": _p(LID, (ax - t, ay, zt - H), Y, Z),
        "lid right": _p(LID, (ax + x2, ay, zt - H), Y, Z),
    })

    # Dividers are drawn top edge down (v = 0 at the top, v grows downward),
    # centred on the row (or on the tray for the one-piece divider).
    # "fit" entries are finished by build() once the part's drawn width is known.
    def divider(cx, yc):
        def fit(w):
            xs = [p[0] for loop in w.loops for p in loop]
            return _p(DIV, (cx - (max(xs) + min(xs)) / 2, yc - t / 2, h), X, nZ)
        return {"group": DIV, "fit": fit}

    starts = row_starts(gen)
    yc = slot_centres(gen)
    if options["divider_style"] == "onepiece":
        for k in divider_slots(gen, 0):
            pl[f"Divider {k + 1}"] = divider(x / 2, yc[k])
    else:
        for r, rs in enumerate(starts):
            for k in divider_slots(gen, r):
                pl[_divider_label(r, k)] = divider(rs + gen.sx[r] / 2, yc[k])
    return pl


def extras(gen) -> list[dict]:
    """Card stacks filling the front sections of each row. Not cut."""
    t, x, y, h, sw = dims(gen)
    cw, ch = options["card_w"], min(options["card_h"], h)
    out = []
    pos = 0.0
    n_full = round(len(gen.sy) * options["fill"])
    for i, s in enumerate(gen.sy[:n_full]):
        for r, rs in enumerate(row_starts(gen)):
            x0 = rs + (gen.sx[r] - cw) / 2
            out.append({
                "name": f"Row {r + 1} cards {i + 1}", "group": CARDS, "ghost": True,
                "depth": round(s - 1.0, 3),
                "matrix": matrix(_p(CARDS, (x0, pos + s - 0.5, 0), X, Z)),
                "outer": [[0, 0], [cw, 0], [cw, ch], [0, ch]], "holes": [],
            })
        pos += s + sw
    return out


def lid_motion(gen) -> dict:
    return {"group": LID, "dir": [0, 0, 1], "travel": round(gen.Lid_height * gen.thickness + 40, 2)}


def inner(gen) -> dict:
    t, x, y, h, sw = dims(gen)
    return {"x": x, "y": y, "h": max(h, gen.Lid_height * t - t)}


def flutes(name: str):
    """Which part axis the cardboard flutes must run along, as drawn by
    boxes.py (x = wall length / divider width, y = wall height), or None.

    Walls and lid sides: vertical, against crushing and to stiffen the strips
    between slots. Dividers: across, tab to tab, to take the cards' push.
    Bottom and lid top: either (owner thread, 2026-12-22).
    """
    if name in ("Bottom", "lid top"):
        return None
    if "ivider" in name:
        return "x"
    return "y"
