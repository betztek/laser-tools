"""3D placement of boxes.py CardBox walls.

Frame: X across the box (left to right, the ``sx`` sections), Y front to back,
Z up. The inner cavity is X 0..x, Y 0..y, Z 0..h, with x, y, h as boxes.py
computes them (``boxwidth``, ``boxdepth``, ``boxhight``). The floor is Z -t..0.

Each placement maps a wall's local (u, v) inner-rect frame to the world:
P = origin + u*U + v*V + w*W, with W = U x V and w in 0..t (the material).
The edge conventions behind the numbers (boxes.py ``edges.py``): an ``f`` edge
puts fingers t outside the inner rect, an ``F`` edge has its outer line t
outside with slots back to the inner line, ``E`` is straight t outside, ``e``
is straight on it.
"""

from __future__ import annotations

import numpy as np


def _p(group, origin, U, V):
    return {"group": group, "origin": origin, "U": U, "V": V}


def placements(gen) -> dict[str, dict]:
    t = gen.thickness
    x, y, h = gen.boxwidth, gen.boxdepth, gen.boxhight
    sx = gen.sx
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    nX, nY, nZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
    body, rails, lid, inner = "Box body", "Rails", "Lid assembly", "Inner walls"

    pl = {
        "Bottom": _p(body, (0, 0, -t), X, Y),
        "Inner Side Left": _p(rails, (t, 0, h), Y, nZ),   # cutout edge up
        "Inner Side Right": _p(rails, (x, 0, h), Y, nZ),
    }
    dividers = []
    pos = 0.5 * t
    for s in sx[:-1]:
        pos += s + t
        dividers.append(_p(inner, (pos + t / 2, 0, 0), Z, Y))

    if gen.openingdirection == "front":
        pl.update({
            "Front": _p(body, (0, 0, 0), X, Z),
            "Back": _p(body, (0, y + t, 0), X, Z),
            "Outer Side Left": _p(body, (-t, 0, 0), Y, Z),
            "Outer Side Right": _p(body, (x, 0, 0), Y, Z),
            "Lip Left": _p(rails, (t, 0, h + t), Y, nX),
            "Lip Right": _p(rails, (x, 0, h + t), Y, nX),
            "Lid": _p(lid, (0.1 * t, y, h + t), X, nY),
            "Lid Lip": _p(lid, (0.1 * t, 0, h + t), X, Z),
            "Lid topper (optional)": _p(lid, (1.1 * t, 0, h + t), X, Y),
        })
    else:  # right
        pl.update({
            "Front": _p(body, (0, 0, 0), X, Z),
            "Back": _p(body, (0, y + t, 0), X, Z),
            "Outer Side Left": _p(body, (-t, 0, 0), Y, Z),
            "Outer Side Right": _p(body, (x, 0, 0), Y, Z),
            "Lip Front": _p(rails, (0, 0, h + t), X, Y),
            "Lip Back": _p(rails, (0, y - t, h + t), X, Y),
            "Lid": _p(lid, (0, 0.1 * t, h), X, Y),
            "Lid Lip": _p(lid, (x, 0.1 * t, h + t), Y, Z),
            "Lid topper": _p(lid, (0, 1.1 * t, h + t), X, Y),
        })
        start = t
        fronts, backs = [], []
        for s in sx:
            fronts.append(_p(rails, (start, t, 0), X, Z))
            backs.append(_p(rails, (start, y, 0), X, Z))
            start += s + t
        pl.update(_numbered("Front inlay", fronts))
        pl.update(_numbered("Back inlay", backs))
    pl.update(_numbered("Divider", dividers))
    return pl


def _numbered(label, entries):
    """Same naming as build.default_names: a repeated label gets a number."""
    if len(entries) == 1:
        return {label: entries[0]}
    return {f"{label} {i + 1}": e for i, e in enumerate(entries)}


def lid_motion(gen) -> dict:
    """The lid assembly slides out of its rails."""
    if gen.openingdirection == "front":
        return {"group": "Lid assembly", "dir": [0, -1, 0], "travel": gen.boxdepth}
    return {"group": "Lid assembly", "dir": [1, 0, 0], "travel": gen.boxwidth}


def extras(gen) -> list[dict]:
    return []


def inner(gen) -> dict:
    return {"x": gen.boxwidth, "y": gen.boxdepth, "h": gen.boxhight}


def matrix(p) -> list[float]:
    """4x4 column-major matrix (three.js order) for a placement."""
    U, V = np.array(p["U"], float), np.array(p["V"], float)
    W = np.cross(U, V)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = U, V, W, p["origin"]
    return [float(v) for v in m.T.flatten()]
