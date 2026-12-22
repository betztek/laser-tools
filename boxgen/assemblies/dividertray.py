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


IN = 25.4
MARGIN, GAP = 5.0, 3.0  # mm from the piece edge, and between parts

# The owner's pieces cut from a 32 x 36 in sheet, (w, h) as they lie on the
# bed, with the flute direction on the bed (owner, 2026-12-22). Front and lid
# top share a piece because both get graphics; the dividers get their own.
PIECES = {
    "graphics": ((19.5 * IN, 14 * IN), "vertical"),
    "plain": ((19.5 * IN, 14 * IN), "vertical"),
    "dividers": ((17 * IN, 12.5 * IN), "horizontal"),
}


def layout(gen, chosen):
    """Fixed placement onto PIECES, or None to let build() pack sheets itself.

    Returns [{"name", "size", "flutes", "parts": [(wall, x, y, turned)], "note"}],
    x, y the lower left of each part's cut outline in piece mm; "note" is
    "below" or a free box (x0, y0, x1, y1) for the purple FLUTES note.
    Graphics: lid sides stacked under the lid top, Front and Back beside the
    lid sides, one sidepiece beside the lid top. Plain: lid front and back
    under the Bottom, three sidepieces beside them. Dividers: a grid.
    """
    from ..build import part_size, turned_for

    if options.get("layout") != "pieces":
        return None
    flute_axis = flutes
    w = dict(chosen)
    g = GAP

    def sheet(name, items, note):
        (pw, ph), flutes = PIECES[name]
        parts = []
        for label, x, y in items:
            parts.append((w[label], MARGIN + x, MARGIN + y, turned_for(flute_axis(label), flutes)))
        for (wall, x, y, t), (label, _, _) in zip(parts, items):
            sw, sh = part_size(wall, t)
            if x + sw > pw - MARGIN + 1e-6 or y + sh > ph - MARGIN + 1e-6:
                raise ValueError(f"{label} doesn't fit the {name} piece")
        if note != "below":
            note = tuple(v + MARGIN for v in note)
        return {"name": name, "size": (pw, ph), "flutes": flutes, "parts": parts, "note": note,
                "labels": [label for label, _, _ in items]}

    def size(label, flutes):
        return part_size(w[label], turned_for(flute_axis(label), flutes))

    sides = sorted((l for l in w if l.startswith("Sidepiece")), key=lambda l: int(l.split()[-1]))
    out = []
    # graphics
    lw, lh = size("lid left", "vertical")
    tw, th = size("lid top", "vertical")
    fw, fh = size("Front", "vertical")
    items = [("lid left", 0, 0), ("lid right", 0, lh + g), ("lid top", 0, 2 * (lh + g)),
             ("Front", lw + g, 0), ("Back", lw + g, fh + g)]
    if len(sides) > 3:
        items.append((sides[3], tw + g, 2 * (fh + g)))
    # free strip between the lid top and Back, above the lid sides
    out.append(sheet("graphics", items, (tw + g, 2 * (lh + g) + g, lw, 2 * (fh + g) - g)))
    # plain
    bw, bh = size("Bottom", "vertical")
    fw2, fh2 = size("lid front", "vertical")
    col = max(bw, fw2) + g
    items = [("lid front", 0, 0), ("lid back", 0, fh2 + g), ("Bottom", 0, 2 * (fh2 + g))]
    sh = size(sides[0], "vertical")[1] if sides else 0
    items += [(s_, col, i * (sh + g)) for i, s_ in enumerate(sides[:3])]
    # free strip between the Bottom and the sidepieces
    out.append(sheet("plain", items, (bw + g, 2 * (fh2 + g) + g, col - g, 2 * (fh2 + g) + bh - g)))
    # dividers: rows of as many as fit, lifted to leave room for the note below
    divs = [l for l in w if "ivider" in l]
    if divs:
        dw, dh = size(divs[0], "horizontal")
        (pw, _), _ = PIECES["dividers"]
        per = max(1, int((pw - 2 * MARGIN + g) // (dw + g)))
        lift = 13.0
        items = [(l, (i % per) * (dw + g), lift + (i // per) * (dh + g)) for i, l in enumerate(divs)]
        out.append(sheet("dividers", items, "below"))
    return out
