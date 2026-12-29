"""Geometry tests. Expected values are worked by hand from the definitions in
docs/kerf-and-fit-tests.md, not from the code's output."""
import pytest

from lasertools.geometry import Point, offset_rectilinear, parse_length, polygon_area


def test_offset_square_grows_by_burn_each_side():
    sq: list[Point] = [(0, 0), (10, 0), (10, 10), (0, 10)]
    out = offset_rectilinear(sq, 0.5)
    assert out == [(-0.5, -0.5), (10.5, -0.5), (10.5, 10.5), (-0.5, 10.5)]


def test_offset_concave_notch_narrows():
    # 30 wide plate, 10 tall, with a 10 wide x 4 deep notch in the top middle.
    poly: list[Point] = [(0, 0), (30, 0), (30, 10), (20, 10), (20, 6), (10, 6), (10, 10), (0, 10)]
    out = offset_rectilinear(poly, 1)
    # Notch walls move inward by 1 each: notch is 8 wide, floor drops by 1 to y=7? no:
    # the floor is an outward-facing (upward) edge, so it moves up to y=7, and
    # the notch walls at x=10 and x=20 move to 11 and 19.
    assert out == [(-1, -1), (31, -1), (31, 11), (19, 11), (19, 7), (11, 7), (11, 11), (-1, 11)]


def test_offset_clockwise_input_is_handled():
    sq_cw: list[Point] = [(0, 0), (0, 10), (10, 10), (10, 0)]
    out = offset_rectilinear(sq_cw, 1)
    assert sorted(out) == sorted([(-1, -1), (-1, 11), (11, 11), (11, -1)])


def test_offset_rejects_non_rectilinear():
    with pytest.raises(ValueError):
        offset_rectilinear([(0, 0), (10, 0), (5, 5)], 0.1)


def test_area():
    assert polygon_area([(0, 0), (4, 0), (4, 3), (0, 3)]) == 12


@pytest.mark.parametrize(
    "text,mm",
    [("4", 4.0), ("4mm", 4.0), ("0.157in", 3.9878), ('0.25"', 6.35), ("1/8in", 3.175)],
)
def test_parse_length(text, mm):
    assert parse_length(text) == pytest.approx(mm)


def test_parse_length_rejects_garbage():
    with pytest.raises(ValueError):
        parse_length("thick")
