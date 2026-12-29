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
from ezdxf.entities import Polyline
from shapely.geometry import LineString, Polygon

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
        assert isinstance(e, Polyline)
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
        assert {layer for layer, _, _ in ents} <= {"CUT_INNER", "CUT_OUTER", "NOTE"}
        allpts = np.vstack([p for _, _, p in ents])
        assert allpts.min() >= 0
        assert allpts[:, 0].max() <= TABLE_MM[0] and allpts[:, 1].max() <= TABLE_MM[1]


def _outlines(f):
    return [pts for layer, _, pts in _dxf_parts(f) if layer == "CUT_OUTER"]


@pytest.mark.parametrize("layout", ["pieces", "auto"])
def test_flutes_locked_per_sheet_with_a_purple_note(tmp_path, layout):
    # Walls and lid sides: flutes vertical (along the wall height); dividers:
    # tab to tab (owner thread, 2026-12-22). Every one of those parts has its
    # short side along that axis, so on each sheet every elongated outline's
    # short side must lie along the sheet's flute direction. Bottom and lid
    # top are nearly square and free.
    m = make_divider_tray.main(["--out", str(tmp_path), "--layout", layout])
    m = json.loads((tmp_path / "card-tray.model.json").read_text())
    for sheet in m["sheets"]:
        f = tmp_path / sheet["file"]
        axis = {"horizontal": 0, "vertical": 1}[sheet["flutes"]]
        outer = _outlines(f)
        for pts in outer:
            span = pts.max(0) - pts.min(0)
            if max(span) / min(span) > 1.15:
                assert span[axis] < span[1 - axis], f.name
        # Purple note: NOTE layer, colour 6, inside the parts' left and right
        # extents and never above them (origin at an upper corner, owner 2026-12-22).
        doc = ezdxf.readfile(f)
        notes = [e for e in doc.modelspace() if isinstance(e, Polyline) and e.dxf.layer == "NOTE"]
        assert notes and all(e.dxf.color == 6 for e in notes)
        npts = np.vstack([[(v.dxf.location.x, v.dxf.location.y) for v in e.vertices] for e in notes])
        cut = np.vstack(outer)
        assert npts[:, 0].min() >= cut[:, 0].min() and npts[:, 0].max() <= cut[:, 0].max()
        assert npts[:, 1].max() <= cut[:, 1].max() and npts[:, 1].min() >= 0
        # The note crosses no part.
        for e in notes:
            q = Polygon([(v.dxf.location.x, v.dxf.location.y) for v in e.vertices])
            assert not any(q.intersects(Polygon(p)) for p in outer)


def test_parts_on_the_owners_pieces(tray, tmp_path):
    # Pieces from the owner's 32 x 36 in sheet (owner, 2026-12-22): graphics and
    # plain 19.5 x 14 in, flutes front to back; dividers on a 12.5 in strip,
    # flutes left to right: stock ones on 17 x 12.5 in, tagged on 19 x 12.5 in.
    # Front and lid top together (both get graphics).
    sheets = {s["file"]: s for s in tray["sheets"]}
    names = ("graphics", "plain", "dividers-stock", "dividers-tagged")
    assert set(sheets) == {f"card-tray-{n}.dxf" for n in names}
    g, p, ds, dt = (sheets[f"card-tray-{n}.dxf"] for n in names)
    assert g["size"] == pytest.approx([19.5 * IN, 14 * IN]) and g["flutes"] == "vertical"
    assert p["size"] == pytest.approx([19.5 * IN, 14 * IN]) and p["flutes"] == "vertical"
    assert ds["size"] == pytest.approx([17 * IN, 12.5 * IN]) and ds["flutes"] == "horizontal"
    assert dt["size"] == pytest.approx([19 * IN, 12.5 * IN]) and dt["flutes"] == "horizontal"
    assert {"Front", "lid top"} <= set(g["parts"])
    assert sorted(g["parts"] + p["parts"]) == sorted(
        q["name"] for q in tray["parts"] if not q.get("ghost") and q["group"] != "Dividers")
    # Two rows of five plain 2.75 in dividers fit 17 in; flipping every other
    # one tucks each side tab beside its neighbour's body, so six fit 19 in.
    assert len(ds["parts"]) == 10 and len(dt["parts"]) == 12
    # The box needs 4 stock and 5 tagged; tagged are cut down, so smaller.
    make_divider_tray.main(["--out", str(tmp_path)])
    area = lambda f: [Polygon(q).area for q in _outlines(tmp_path / f)]
    stock, tagged = area(ds["file"]), area(dt["file"])
    assert max(stock) - min(stock) < 1 and max(tagged) - min(tagged) < 1
    # cut-down strip: 0.625 in x (a third + notch radius + tab), about 400 mm2 (corner radii add a little)
    assert min(stock) - max(tagged) == pytest.approx(0.625 * IN * ((2.75 * IN - 10) / 3 + 1 + 4.19), rel=0.1)


def test_parts_fit_their_piece_without_touching(tmp_path):
    make_divider_tray.main(["--out", str(tmp_path)])
    m = json.loads((tmp_path / "card-tray.model.json").read_text())
    for sheet in m["sheets"]:
        polys = [Polygon(p) for p in _outlines(tmp_path / sheet["file"])]
        assert len(polys) == len(sheet["parts"])
        w, h = sheet["size"]
        for i, a in enumerate(polys):
            x0, y0, x1, y1 = a.bounds
            # 5 mm (0.2 in) from the piece edges
            assert x0 >= 5 - 0.01 and y0 >= 5 - 0.01 and x1 <= w - 5 + 0.01 and y1 <= h - 5 + 0.01
            for b in polys[i + 1:]:
                assert a.distance(b) >= 3 - 0.01  # 3 mm between parts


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
    t = 4.19  # measured cardboard, 0.165 in (owner, 2026-12-22)
    lo, hi = check.bounds(tray)
    tray_x = 3 * 2.75 * IN + 4 * t
    # overthetop lid adds a wall and DividerTray's default 0.1 t play; walls are
    # card + 0.1 in + the 0.625 in tag, and the lid top rests on them.
    assert np.allclose(hi - lo, [tray_x + 2 * t + 0.1 * t, 10 * IN, (3.6 + 0.625) * IN + 2 * t], atol=0.01)


def _cut(pts, y):
    """Segments of the outline polygon along the horizontal line at depth y."""
    xs = [x for x, _ in pts]
    band = Polygon(pts).intersection(LineString([(min(xs) - 1, y), (max(xs) + 1, y)]))
    return sorted((g.bounds[0], g.bounds[2]) for g in getattr(band, "geoms", [band]))


def test_half_the_dividers_are_tagged_the_rest_stock(tray):
    t = 4.19  # measured cardboard, 0.165 in (owner, 2026-12-22)
    h = (3.6 + 0.625) * IN
    tag_h = 0.625 * IN
    third = (2.75 * IN - 10) / 3  # a third of (row - 2 x (4 + 1) mm notch radii), about 0.79 in
    row1 = sorted((p for p in tray["parts"] if p["name"].startswith("Row 1 divider")),
                  key=lambda p: int(p["name"].split()[-1]))
    kinds = []
    for p in row1:
        pts = p["outer"]
        ys = [y for _, y in pts]
        xs = [x for x, _ in pts]
        mid = (min(xs) + max(xs)) / 2
        # Drawn top down: nothing rises above the wall top (v = 0); dividers are wall height.
        assert min(ys) == pytest.approx(0, abs=0.01) and max(ys) == pytest.approx(h, abs=0.01)
        # Finger notch bottoms out 0.25 in below the card tops (owner, 2026-12-21):
        # card tops are 0.625 + 0.1 in below the wall top; boxes.py takes whole mm.
        across = Polygon(pts).intersection(LineString([(mid, -1), (mid, h + 1)]))
        assert across.bounds[1] == pytest.approx(round((0.725 + 0.25) * IN), abs=0.01)
        # Both side tabs reach 20 mm + 0.75 in = 39 mm (whole mm) into the slots.
        (a1, b1), = _cut(pts, 38)
        (a2, b2), = _cut(pts, 40)
        assert (b1 - a1) - (b2 - a2) == pytest.approx(2 * t, abs=0.01)
        segs = _cut(pts, 5)
        if len(segs) == 2:
            # Stock: both flat thirds at wall height, each with its side tab
            # (plus the notch's 1 mm upper radius, which starts at the top here).
            assert all(r - l == pytest.approx(third + 1 + t, abs=0.1) for l, r in segs)
            assert not any(abs(y - tag_h) < 0.01 for _, y in pts)
            kinds.append("stock")
            continue
        # Tagged: only the tag and its side tab stand across the tag band; the
        # rest of the top, with the other side tab, is cut 0.625 in lower.
        (a, b), = segs
        assert b - a == pytest.approx(third + t, abs=0.1)
        assert any(abs(y - tag_h) < 0.01 for _, y in pts)
        # just below the cut: both thirds with their tabs (plus the notch's 1 mm upper radius)
        segs = _cut(pts, tag_h + 2)
        assert len(segs) == 2 and all(r - l == pytest.approx(third + 1 + t, abs=0.1) for l, r in segs)
        kinds.append("tag " + ("left" if (a + b) / 2 < mid else "right"))
    # Alternate tagged and stock so both can be tried (owner, 2026-12-21).
    assert kinds == ["tag left", "stock", "tag left"]
    row2 = [p for p in tray["parts"] if p["name"].startswith("Row 2 divider")]
    assert sum(len(_cut(p["outer"], 5)) == 1 for p in row2) == 1


def test_lid_covers_the_finger_notches(tray):
    # The lid skirt reaches 0.25 in past the 25 mm finger notches (owner, 2026-12-21).
    wall_top = max(p["matrix"][14] + p["size"][1] for p in tray["parts"] if p["name"] == "Front")
    skirt = next(p for p in tray["parts"] if p["name"] == "lid front")
    assert wall_top - skirt["matrix"][14] == pytest.approx(25 + 0.25 * IN, abs=0.01)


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
    # slot bottoms sit 39 mm (Slot_depth, 20 mm + 0.75 in) below the wall top
    xs = sorted(x for x, y in side["outer"] if abs(y - (top - 39)) < 0.01)
    clusters = 1 + sum(1 for a, b in zip(xs, xs[1:]) if b - a > 10)
    assert clusters == 8


def test_full_tabs_in_neighbouring_rows_use_different_slots(tray):
    rows = {r: {p["name"].split()[-1] for p in tray["parts"] if p["name"].startswith(f"Row {r} divider")}
            for r in (1, 2, 3)}
    assert not rows[1] & rows[2] and not rows[2] & rows[3]
