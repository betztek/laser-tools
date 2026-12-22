"""A tiny drawing model with DXF and SVG writers.

Colours follow the repo convention (owner, 2026-12-21), because RDWorks
makes one layer per colour on DXF import:
- black (ACI 7): cut. Inner cuts and outlines share the colour; inner cuts
  come first in the file.
- red (ACI 1): engrave. Labels as filled outlines, for a scan layer.
- blue (ACI 5): score (light cut). Reserved; nothing here uses it yet.
- purple (ACI 6, magenta): notes for the operator, such as flute or grain
  direction. Never burned: set its output off in RDWorks. Notes sit below the
  parts and inside their left and right extents, so they never move the
  origin when it is set at an upper corner (owner, 2026-12-22).
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

import ezdxf

from .geometry import Point

INNER = "CUT_INNER"
OUTER = "CUT_OUTER"
ETCH = "ENGRAVE"
NOTE = "NOTE"
LAYER_COLOURS = {INNER: 7, OUTER: 7, ETCH: 1, NOTE: 6}
SVG_COLOURS = {INNER: "#000", OUTER: "#000", ETCH: "#d00", NOTE: "#a0a"}
LAYER_ORDER = {ETCH: 0, INNER: 1, OUTER: 2, NOTE: 3}
FILLED = (ETCH, NOTE)


@dataclass
class Shape:
    layer: str
    points: list[Point]
    closed: bool


@dataclass
class Drawing:
    shapes: list[Shape] = field(default_factory=list)

    def add(self, layer: str, points: list[Point], closed: bool = False) -> None:
        if layer not in LAYER_COLOURS:
            raise ValueError(f"unknown layer {layer!r}")
        self.shapes.append(Shape(layer, list(points), closed))

    def extend(self, other: "Drawing", dx: float = 0.0, dy: float = 0.0) -> None:
        for s in other.shapes:
            self.shapes.append(Shape(s.layer, [(x + dx, y + dy) for x, y in s.points], s.closed))

    def bounds(self) -> tuple[float, float, float, float]:
        xs = [x for s in self.shapes for x, _ in s.points]
        ys = [y for s in self.shapes for _, y in s.points]
        return min(xs), min(ys), max(xs), max(ys)

    def cut_bounds(self) -> tuple[float, float, float, float]:
        """Bounds of everything except notes: what RDWorks would burn."""
        pts = [p for s in self.shapes if s.layer != NOTE for p in s.points]
        xs, ys = [x for x, _ in pts], [y for _, y in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def size(self) -> tuple[float, float]:
        x0, y0, x1, y1 = self.bounds()
        return x1 - x0, y1 - y0

    def normalized(self) -> "Drawing":
        """Copy moved so the lower-left corner of the bounds is at 0,0."""
        x0, y0, _, _ = self.bounds()
        d = Drawing()
        d.extend(self, -x0, -y0)
        return d

    def write_dxf(self, path: Path) -> None:
        """Write DXF R12 in millimetres. R12 has no units header, so readers assume mm."""
        # ezdxf warns that R12 has no units header; that is known (see docstring).
        log = logging.getLogger("ezdxf")
        level = log.level
        log.setLevel(logging.ERROR)
        # Fixed timestamps so the same input gives the same bytes, which lets
        # a test check that the committed cut files are up to date.
        fixed = ezdxf.options.write_fixed_meta_data_for_testing
        ezdxf.options.write_fixed_meta_data_for_testing = True
        try:
            self._write_r12(path)
        finally:
            log.setLevel(level)
            ezdxf.options.write_fixed_meta_data_for_testing = fixed

    def _write_r12(self, path: Path) -> None:
        doc = ezdxf.new("R12")
        for name, colour in LAYER_COLOURS.items():
            doc.layers.add(name, color=colour)
        msp = doc.modelspace()
        # Etch, then inner cuts, then outlines, so a reader working in file
        # order frees each part last. Colour is set on each entity too, since
        # some importers ignore layer colours.
        for s in sorted(self.shapes, key=lambda s: LAYER_ORDER[s.layer]):
            msp.add_polyline2d(s.points, close=s.closed, dxfattribs={"layer": s.layer, "color": LAYER_COLOURS[s.layer]})
        doc.saveas(path)

    def write_svg(self, path: Path) -> None:
        """Preview at true size (mm), y up like the DXF."""
        x0, y0, x1, y1 = self.bounds()
        pad = 2
        w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" '
            f'viewBox="0 0 {w:.3f} {h:.3f}">',
            f'<rect width="{w:.3f}" height="{h:.3f}" fill="#fff"/>',
            f'<g transform="translate({pad - x0:.3f},{h - pad + y0:.3f}) scale(1,-1)" fill="none" '
            'stroke-width="0.25" stroke-linejoin="round" stroke-linecap="round">',
        ]
        for layer in FILLED:
            filled = [s for s in self.shapes if s.layer == layer]
            if not filled:
                continue
            # One even-odd path, so letter counters (the hole in an O) stay open.
            dpath = " ".join(
                "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in s.points) + " Z" for s in filled
            )
            lines.append(f'<path fill="{SVG_COLOURS[layer]}" fill-rule="evenodd" stroke="none" d="{dpath}"/>')
        for s in self.shapes:
            if s.layer in FILLED:
                continue
            pts = " ".join(f"{x:.3f},{y:.3f}" for x, y in s.points)
            tag = "polygon" if s.closed else "polyline"
            lines.append(f'<{tag} stroke="{SVG_COLOURS[s.layer]}" points="{pts}"/>')
        lines += ["</g>", "</svg>", ""]
        Path(path).write_text("\n".join(lines))
