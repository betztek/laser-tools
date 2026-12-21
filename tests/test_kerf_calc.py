"""Kerf maths. Cases worked by hand from the definitions in docs/kerf-and-fit-tests.md."""
import pytest

from lasertools.kerf import KerfResult, from_comb_gap, from_square


def test_square_part_and_hole():
    # Nominal 25.4. Part 25.2 (lost 0.2 = one kerf), hole 25.6 (gained 0.2).
    r = from_square(nominal=25.4, part=25.2, hole=25.6)
    assert isinstance(r, KerfResult)
    assert r.kerf == pytest.approx(0.2)
    assert r.burn == pytest.approx(0.1)


def test_square_part_only():
    r = from_square(nominal=25.4, part=25.1)
    assert r.kerf == pytest.approx(0.3)


def test_square_disagreement_is_reported():
    # part says 0.2, hole says 0.4: spread 0.2
    r = from_square(nominal=25.4, part=25.2, hole=25.8)
    assert r.kerf == pytest.approx(0.3)
    assert r.spread == pytest.approx(0.2)


def test_comb_gap():
    # 10 bars, 11 cut lines across the cavity: gap = 11 * kerf.
    r = from_comb_gap(gap=2.2, bars=10)
    assert r.kerf == pytest.approx(0.2)


def test_negative_kerf_fails_closed():
    with pytest.raises(ValueError):
        from_square(nominal=25.4, part=25.6)
