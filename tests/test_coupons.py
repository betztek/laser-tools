"""Coupon geometry, read back from the written DXF. Expected sizes come from
the coupon definitions in docs/kerf-and-fit-tests.md, worked by hand."""
import ezdxf
import pytest
from ezdxf.entities import Polyline

from lasertools import coupons


def _polys(path, layer="CUT"):
    doc = ezdxf.readfile(path)
    out = []
    for e in doc.modelspace().query("POLYLINE"):
        assert isinstance(e, Polyline)
        if e.dxf.layer in ((layer,) if layer != "CUT" else ("CUT_INNER", "CUT_OUTER")):
            out.append(([(round(v.dxf.location.x, 6), round(v.dxf.location.y, 6)) for v in e.vertices], e.is_closed))
    return out


def _bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return round(max(xs) - min(xs), 6), round(max(ys) - min(ys), 6)


def test_kerf_sheet(tmp_path):
    f = tmp_path / "k.dxf"
    coupons.kerf_sheet().normalized().write_dxf(f)
    polys = _polys(f)
    closed = sorted(_bbox(p) for p, c in polys if c)
    # square part 25.4, comb cavity 100 x 30, comb frame 110 x 48, square plate 45.4 x 55.4
    assert closed == sorted([(25.4, 25.4), (100.0, 30.0), (110.0, 48.0), (45.4, 55.4)])
    inner_lines = [p for p, c in polys if not c]
    assert len(inner_lines) == 9
    assert all(_bbox(p) == (0.0, 30.0) for p in inner_lines)


@pytest.mark.parametrize("t,b", [(4.0, 0.1), (3.0, 0.0), (6.35, 0.2)])
def test_fit_sheet_dimensions(tmp_path, t, b):
    f = tmp_path / "fit.dxf"
    coupons.fit_sheet(t, [b]).normalized().write_dxf(f)
    polys = [p for p, c in _polys(f) if c]
    # Finger plates: 40 nominal wide, 16 + t tall, grown by b on every side.
    plates = [p for p in polys if _bbox(p) == pytest.approx((40 + 2 * b, 16 + t + 2 * b))]
    assert len(plates) == 2
    # Fingers on the 2-finger plate are 8 + 2b wide; the notches on the
    # 3-finger plate are 8 - 2b wide. Check via the x-coordinates at the top.
    for p in plates:
        top = max(y for _, y in p)
        xs = sorted({x for x, y in p if y == pytest.approx(top)})
        widths = [round(xs[i + 1] - xs[i], 6) for i in range(0, len(xs), 2)]
        if len(xs) == 4:  # two fingers
            assert widths == pytest.approx([8 + 2 * b] * 2)
        else:  # three fingers: outer ones lose b only on their inner side
            assert len(xs) == 6
            gaps = [round(xs[i + 1] - xs[i], 6) for i in (1, 3)]
            assert gaps == pytest.approx([8 - 2 * b] * 2)
    # Slot: 20 x t nominal, shrunk by b on every side.
    slots = [p for p in polys if _bbox(p) == pytest.approx((20 - 2 * b, t - 2 * b))]
    assert len(slots) == 1


def test_fit_sheet_default_fits_bed():
    d = coupons.fit_sheet(4.0, [0, 0.05, 0.1, 0.15, 0.2, 0.25])
    w, h = d.size()
    assert w <= 508 and h <= 355.6


def test_fit_sheet_rejects_silly_burn():
    with pytest.raises(ValueError):
        coupons.fit_sheet(4.0, [2.0])
