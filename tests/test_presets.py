"""RDWorks preset library: presets.yaml <-> Param.lib."""
from pathlib import Path

import pytest
import yaml

from lasertools import presets

RDWORKS = Path(__file__).parent.parent / "rdworks"
ORIGINAL = (RDWORKS / "Param.original.lib").read_bytes()
SOURCE = (RDWORKS / "presets.yaml").read_text()


def section(data: bytes, name: str) -> dict:
    return dict(presets.parse_lib(data))[name]


def small(**fields):
    doc = yaml.safe_load(SOURCE)
    doc["presets"] = [{"name": "X", "kind": "cut", "speed_mm_s": 12.5, "power_pct": 50, **fields}]
    return yaml.safe_dump(doc, sort_keys=False)


def test_committed_library_matches_presets():
    assert (RDWORKS / "Param.lib").read_bytes() == presets.build(SOURCE), \
        "run: python -m lasertools presets-build"


def test_original_library_survives_import_and_build_byte_for_byte():
    assert presets.build(presets.import_lib(ORIGINAL, SOURCE)) == ORIGINAL


def test_independent_output_is_off_everywhere():
    # Owner, 2026-12-22: independent output off on every preset.
    for name, keys in presets.parse_lib((RDWORKS / "Param.lib").read_bytes()):
        assert keys.get("Eng_OptMode", "No") == "No", name


def test_field_formats():
    x = section(presets.build(small(power_pct=[20, 45], air=False, through_mode=1)), "X")
    assert (x["COM_Speed"], x["COM_Pmin1"], x["COM_Pmax1"]) == ("12.500000", "20.000000", "45.000000")
    assert (x["COM_Blow"], x["Cut_ThroughMode"], x["COM_WorkType"]) == ("No", "1", "Cut")


def test_raw_key_override():
    assert section(presets.build(small(raw={"Cut_Close": 1})), "X")["Cut_Close"] == "1.000000"


@pytest.mark.parametrize("bad", [
    {"speed": 10},                      # misspelled field
    {"interval_mm": 0.1},               # scan field on a cut preset
    {"raw": {"Cut_Nope": 1}},
    {"power_pct": 101},
    {"power_pct": [50, 40]},            # min above max
    {"speed_mm_s": 0},
    {"air": 1},                         # needs true/false
    {"through_mode": True},             # needs a number
    {"kind": "engrave"},
    {"name": "a]b"},
    {"note": "two\nlines"},
])
def test_bad_presets_are_refused(bad):
    with pytest.raises(presets.PresetError):
        presets.build(small(**bad))


def test_duplicate_names_are_refused():
    doc = yaml.safe_load(small())
    doc["presets"] *= 2
    with pytest.raises(presets.PresetError, match="twice"):
        presets.build(yaml.safe_dump(doc, sort_keys=False))


def test_import_refuses_unknown_keys():
    with pytest.raises(presets.PresetError, match="COM_New"):
        presets.import_lib(ORIGINAL.replace(b"COM_DotInterval", b"COM_New", 1), SOURCE)


def test_diff_lists_changed_added_and_removed():
    old = ORIGINAL
    new = old.replace(b"[Glass]", b"[Mirror]").replace(b"COM_Speed=40.000000", b"COM_Speed=45.000000", 1)
    assert presets.diff(old, new) == [
        "Cardboard Cut: COM_Speed 40.000000 -> 45.000000",
        "Glass: removed",
        "Mirror: added",
    ]


def test_material_records_name_real_presets():
    names = {p["name"] for p in yaml.safe_load(SOURCE)["presets"]}
    for path in (RDWORKS.parent / "materials").glob("*.yaml"):
        for op, s in yaml.safe_load(path.read_text())["settings"].items():
            assert s["preset"] is None or s["preset"] in names, f"{path.name} {op}"
