"""Physical checks on an assembled model: parts must not pass through each other.

    python -m boxgen.check cut-files/card-file-box/card-file-box.model.json
"""

from __future__ import annotations

import itertools
import json
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon


def part_mesh(part, t, offset=(0, 0, 0)):
    poly = Polygon(part["outer"], [h for h in part["holes"]]).buffer(0)
    m = trimesh.creation.extrude_polygon(poly, part.get("depth", t))
    M = np.array(part["matrix"], float).reshape(4, 4).T  # column-major -> row-major
    m.apply_transform(M)
    m.apply_translation(offset)
    return m


def meshes(model, lid_open=0.0):
    """Meshes by part name; lid_open 0..1 moves the lid group along its travel."""
    lid = model.get("lid") or {}
    off = np.array(lid.get("dir", [0, 0, 0]), float) * lid.get("travel", 0) * lid_open
    return {p["name"]: part_mesh(p, model["thickness"], off if p["group"] == lid.get("group") else (0, 0, 0))
            for p in model["parts"]}


def overlaps(model, tol_mm3=1.0, lid_open=0.0):
    """Pairs whose solids share more than tol_mm3 of volume. Card stacks count."""
    ms = meshes(model, lid_open)
    bad = []
    for (a, ma), (b, mb) in itertools.combinations(ms.items(), 2):
        lo = np.maximum(ma.bounds[0], mb.bounds[0])
        hi = np.minimum(ma.bounds[1], mb.bounds[1])
        if np.any(hi - lo <= 1e-6):
            continue
        inter = trimesh.boolean.intersection([ma, mb], engine="manifold")
        if inter.volume > tol_mm3:
            bad.append((a, b, round(float(inter.volume), 2)))
    return bad


def bounds(model):
    ms = [m for p, m in zip(model["parts"], meshes(model).values()) if not p.get("ghost")]
    lo = np.min([m.bounds[0] for m in ms], axis=0)
    hi = np.max([m.bounds[1] for m in ms], axis=0)
    return lo, hi


def main():
    model = json.load(open(sys.argv[1]))
    bad = []
    for f in (0.0, 0.25, 0.5, 1.0):  # closed, and the lid part-way open
        bad += [(f"lid {f:.0%}",) + b for b in overlaps(model, lid_open=f)]
    lo, hi = bounds(model)
    print("outer size mm:", np.round(hi - lo, 2).tolist())
    for b in bad:
        print("OVERLAP", *b)
    print("ok" if not bad else f"{len(bad)} overlapping pairs")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
