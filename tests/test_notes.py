"""Operator notes: purple, never burned, below the parts and inside their
left and right extents (owner, 2026-12-22)."""
import pytest

from lasertools import coupons
from lasertools.drawing import LAYER_COLOURS, NOTE, OUTER, Drawing
from lasertools.notes import flute_note


def _parts(w=100.0, h=40.0):
    d = Drawing()
    d.add(OUTER, [(0, 0), (w, 0), (w, h), (0, h)], closed=True)
    return d


def test_note_is_purple():
    assert LAYER_COLOURS[NOTE] == 6


@pytest.mark.parametrize("direction", ["horizontal", "vertical"])
def test_note_below_and_inside(direction):
    d = _parts()
    flute_note(d, direction)
    notes = [p for s in d.shapes if s.layer == NOTE for p in s.points]
    assert notes
    assert min(x for x, _ in notes) >= 0 and max(x for x, _ in notes) <= 100
    assert max(y for _, y in notes) < 0
    assert d.cut_bounds() == (0, 0, 100, 40)


def test_note_shrinks_to_fit_narrow_parts():
    d = _parts(w=20)
    flute_note(d, "horizontal")
    xs = [x for s in d.shapes if s.layer == NOTE for x, _ in s.points]
    assert min(xs) >= 0 and max(xs) <= 20


def test_unknown_direction_fails():
    with pytest.raises(ValueError):
        flute_note(_parts(), "diagonal")


@pytest.mark.parametrize("sheet", [coupons.kerf_sheet, lambda: coupons.fit_sheet(4.19, [0.1, 0.13])])
def test_sheets_carry_a_note_inside_the_cut_extents(sheet):
    d = sheet()
    x0, y0, x1, _ = d.cut_bounds()
    notes = [p for s in d.shapes if s.layer == NOTE for p in s.points]
    assert notes
    assert all(x0 <= x <= x1 and y < y0 for x, y in notes)
