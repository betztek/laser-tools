"""Box generator checks: the assembled parts fit together and the cut files are sane.

Expected sizes come from the design rules, not from the code's output:
- card file box: Jeremy's spec (owner, 2026-12-21): 10 in footprint, rows of
  card width + clearance, lid clearing the divider tags;
- CardBox: boxes.py's own ``outside`` conversion in cardbox.py
  (inner y = outside y - 2t, inner h = outside h - 3t);
- kerf: boxes.py usermanual, "burn": burn is half the kerf, every cut edge
  moves out by burn.
"""

import json

import ezdxf
import numpy as np
import pytest

from boxgen import check, make_card_file_box, make_cardbox
from boxgen.build import TABLE_MM

IN = 25.4


def _model(tmp_path, maker, *args):
    maker.main([*args, "--out", str(tmp_path)])
    return json.loads(next(tmp_path.glob("*.model.json")).read_text())


@pytest.fixture(scope="module")
def cfb(tmp_path_factory):
    return _model(tmp_path_factory.mktemp("cfb"), make_card_file_box)


def test_card_file_box_parts_do_not_collide(cfb):
    for f in (0.0, 0.5, 1.0):  # lid on, half lifted, off
        assert check.overlaps(cfb, lid_open=f) == []


def test_card_file_box_outside_size(cfb):
    t, play = 0.19 * IN, 0.75
    lo, hi = check.bounds(cfb)
    rows_x = 3 * 2.75 * IN + 4 * t  # three 2.75 in rows, two outer and two inner walls
    expect = [rows_x + 2 * (play + t), 10 * IN, 3.5 * IN + 0.5 * IN + 0.15 * IN + 2 * t]
    assert np.allclose(hi - lo, expect, atol=0.01)


def test_dividers_and_tags(cfb):
    t = 0.19 * IN
    divs = [p for p in cfb["parts"] if "divider" in p["name"]]
    assert len(divs) == 9
    for p in divs:
        xs = [a for a, _ in p["outer"]]
        ys = [b for _, b in p["outer"]]
        assert max(xs) - min(xs) == pytest.approx(2.75 * IN - 1.5, abs=0.01)  # 0.75 mm play per side
        assert max(ys) - min(ys) == pytest.approx(3.5 * IN + 0.5 * IN, abs=0.01)  # card + tag
    tags = {p["name"].split("(")[1].split()[0] for p in divs}
    assert tags == {"left", "center", "right"}


def test_overlap_check_catches_a_misplaced_wall(cfb):
    bad = json.loads(json.dumps(cfb))
    wall = next(p for p in bad["parts"] if p["name"] == "Row wall 1")
    wall["matrix"][12] += 0.19 * IN  # push it one thickness into the row next door
    assert check.overlaps(bad) != []


@pytest.mark.parametrize("opening", ["front", "right"])
def test_cardbox_assembles(tmp_path, opening):
    m = _model(tmp_path, make_cardbox, "--opening", opening, "--slots", "3", "--lid-topper")
    for f in (0.0, 0.5):  # closed and lid half out of its rails
        assert check.overlaps(m, lid_open=f) == []
    t = m["thickness"]
    lo, hi = check.bounds(m)
    assert np.allclose(hi - lo, [m["inner"]["x"] + 2 * t, m["inner"]["y"] + 2 * t, m["inner"]["h"] + 3 * t], atol=0.01)


def _dxf_parts(path):
    doc = ezdxf.readfile(path)
    out = []
    for e in doc.modelspace():
        pts = np.array([(v.dxf.location.x, v.dxf.location.y) for v in e.vertices])
        out.append((e.dxf.layer, e.is_closed, pts))
    return out


def test_dxf_sheets_fit_the_table(tmp_path):
    make_card_file_box.main(["--out", str(tmp_path)])
    files = sorted(tmp_path.glob("*.dxf"))
    assert files
    for f in files:
        ents = _dxf_parts(f)
        assert all(closed for _, closed, _ in ents)
        assert {layer for layer, _, _ in ents} <= {"CUT_INNER", "CUT_OUTER"}
        allpts = np.vstack([p for _, _, p in ents])
        assert allpts.min() >= 0
        assert allpts[:, 0].max() <= TABLE_MM[0] and allpts[:, 1].max() <= TABLE_MM[1]


def test_kerf_grows_each_outline_by_the_kerf(tmp_path):
    # One-row box so the outline is easy to find: the largest outline is the lid top.
    sizes = {}
    for kerf in (0.0, 0.4):
        d = tmp_path / str(kerf)
        make_card_file_box.main(["--rows", "1", "--dividers", "0", "--kerf", str(kerf), "--out", str(d)])
        best = None
        for f in d.glob("*.dxf"):
            for layer, _, p in _dxf_parts(f):
                if layer == "CUT_OUTER":
                    span = np.sort(p.max(0) - p.min(0))
                    if best is None or span.prod() > best.prod():
                        best = span
        sizes[kerf] = best
    assert np.allclose(sizes[0.4] - sizes[0.0], [0.4, 0.4], atol=0.01)
