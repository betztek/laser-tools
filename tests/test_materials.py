"""Every material record parses and has the sections the docs promise."""
from pathlib import Path

import pytest
import yaml

MATERIALS = sorted(Path(__file__).parent.parent.joinpath("materials").glob("*.yaml"))


@pytest.mark.parametrize("path", MATERIALS, ids=[p.name for p in MATERIALS])
def test_material_record(path):
    data = yaml.safe_load(path.read_text())
    for key in ("material", "thickness", "settings", "kerf_tests", "fit_tests", "boxes_py"):
        assert key in data, f"{path.name} is missing {key}"
    assert isinstance(data["kerf_tests"], list)
    assert isinstance(data["fit_tests"], list)


def test_there_is_at_least_one_material():
    assert len(MATERIALS) >= 2  # the template plus one real material
