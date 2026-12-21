"""Labels are filled outlines on the engrave layer. Sizes worked by hand:
height 6 mm gives a 1 mm grid unit and a 0.84 mm stroke (STROKE 0.14)."""
import pytest

from lasertools.drawing import ETCH, LAYER_COLOURS
from lasertools.font import text


def _size(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4)


def test_engrave_is_red():
    assert LAYER_COLOURS[ETCH] == 1


def test_dash_is_one_filled_bar():
    d = text("-", 0, 0, 6)
    assert len(d.shapes) == 1
    s = d.shapes[0]
    assert s.layer == ETCH and s.closed
    # 4 mm stroke plus a 0.42 mm round cap at each end; 0.84 mm thick.
    assert _size(s.points) == pytest.approx((4.84, 0.84))


def test_counters_stay_open():
    # A plain box O: one outer ring and one hole.
    d = text("O", 0, 0, 6)
    assert len(d.shapes) == 2
    sizes = sorted(_size(s.points) for s in d.shapes)
    assert sizes == pytest.approx([(4 - 0.84, 6 - 0.84), (4 + 0.84, 6 + 0.84)])


def test_every_label_shape_is_closed():
    d = text("KERF COMB 25.40 B0.15 SLOT T4.83", 0, 0, 5)
    assert d.shapes and all(s.closed and s.layer == ETCH for s in d.shapes)
