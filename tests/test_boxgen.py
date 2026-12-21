"""Box generator checks: the assembled parts fit together and the cut files are sane.

Expected sizes come from the design rules, not from the code's output:
- card tray: Jeremy's spec (owner, 2026-12-21): 10 in footprint, 3 rows of
  card width + 0.25 in, walls card height + 0.1 in; boxes.py lids.py
  "overthetop" (one more wall, 0.1 t play);
- CardBox: boxes.py's own ``outside`` conversion in cardbox.py
  (inner y = outside y - 2t, inner h = outside h - 3t);
- kerf: boxes.py usermanual, "burn": burn is half the kerf, every cut edge
  moves out by burn.
"""

import json

import ezdxf
import numpy as np
import pytest

from boxgen import check, make_cardbox, make_divider_tray
from boxgen.build import TABLE_MM

IN = 25.4


def _model(tmp_path, maker, *args):
    maker.main([*args, "--out", str(tmp_path)])
    return json.loads(next(tmp_path.glob("*.model.json")).read_text())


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
    make_divider_tray.main(["--out", str(tmp_path)])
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
    # One-row tray: the largest outline is the lid top.
    sizes = {}
    for kerf in (0.0, 0.4):
        d = tmp_path / str(kerf)
        make_divider_tray.main(["--rows", "1", "--kerf", str(kerf), "--out", str(d)])
        best = None
        for f in d.glob("*.dxf"):
            for layer, _, p in _dxf_parts(f):
                if layer == "CUT_OUTER":
                    span = np.sort(p.max(0) - p.min(0))
                    if best is None or span.prod() > best.prod():
                        best = span
        sizes[kerf] = best
    assert np.allclose(sizes[0.4] - sizes[0.0], [0.4, 0.4], atol=0.01)


@pytest.fixture(scope="module")
def tray(tmp_path_factory):
    return _model(tmp_path_factory.mktemp("tray"), make_divider_tray)


def test_divider_tray_parts_do_not_collide(tray):
    for f in (0.0, 1.0):
        assert check.overlaps(tray, lid_open=f) == []


def test_divider_tray_outside_size(tray):
    t = 0.19 * IN
    lo, hi = check.bounds(tray)
    tray_x = 3 * 2.75 * IN + 4 * t
    # overthetop lid adds a wall and DividerTray's default 0.1 t play; walls are
    # card + 0.1 in; the lid top clears the 0.5 in tags by 0.15 in.
    assert np.allclose(hi - lo, [tray_x + 2 * t + 0.1 * t, 10 * IN, (3.6 + 0.5 + 0.15) * IN + 2 * t], atol=0.01)


def test_tags_rise_above_the_dividers_and_alternate(tray):
    t = 0.19 * IN
    row1 = sorted((p for p in tray["parts"] if p["name"].startswith("Row 1 divider")),
                  key=lambda p: int(p["name"].split()[-1]))
    sides = []
    for p in row1:
        ys = [y for _, y in p["outer"]]
        # dividers are drawn top down: the tag is the part above v = 0
        assert -min(ys) == pytest.approx(0.5 * IN, abs=0.01)
        xs = [x for x, y in p["outer"] if y < -1]
        mid = (min(x for x, _ in p["outer"]) + max(x for x, _ in p["outer"])) / 2
        sides.append("left" if np.mean(xs) < mid else "right")
    assert sides == ["left", "right", "left"]


def test_stock_divider_tray_without_tags(tmp_path):
    m = _model(tmp_path, make_divider_tray, "--tag-height", "0")
    assert m["generator"] == "DividerTray"
    assert check.overlaps(m) == []


def test_divider_tabs_sit_in_wall_slots(tray):
    # Between two slots a divider's side tabs run into the walls, so moving one
    # half a slot pitch must collide. Proves the tabs reach into the walls.
    bad = json.loads(json.dumps(tray))
    d = next(p for p in bad["parts"] if p["name"] == "Row 2 divider 5")
    d["matrix"][13] += bad["meta"]["slot_pitch"] / 2
    assert any("Row 2 divider 5" in pair for pair in check.overlaps(bad))


def test_divider_tray_slots(tray):
    # 3 dividers per row (owner, 2026-12-21); 8 slots per row at about 1 in pitch over 9.2 in.
    divs = [p for p in tray["parts"] if p["group"] == "Dividers"]
    assert len(divs) == 3 * 3
    side = next(p for p in tray["parts"] if p["name"] == "Sidepiece 3")
    top = max(y for _, y in side["outer"])
    # slot bottoms sit 20 mm (Slot_depth) below the wall top
    xs = sorted(x for x, y in side["outer"] if abs(y - (top - 20)) < 0.01)
    clusters = 1 + sum(1 for a, b in zip(xs, xs[1:]) if b - a > 10)
    assert clusters == 8


def test_full_tabs_in_neighbouring_rows_use_different_slots(tray):
    rows = {r: {p["name"].split()[-1] for p in tray["parts"] if p["name"].startswith(f"Row {r} divider")}
            for r in (1, 2, 3)}
    assert not rows[1] & rows[2] and not rows[2] & rows[3]
