"""Committed cut files match what the generator writes today."""
import pytest

from lasertools.regen import COMMANDS, ROOT, regenerate


def test_cut_files_up_to_date(tmp_path):
    regenerate(tmp_path)
    stale = []
    for rel in COMMANDS:
        for suffix in (".dxf", ".svg"):
            new = (tmp_path / rel).with_suffix(suffix).read_bytes()
            old_path = (ROOT / rel).with_suffix(suffix)
            if not old_path.exists() or old_path.read_bytes() != new:
                stale.append(str(old_path.relative_to(ROOT)))
    assert not stale, f"run python -m lasertools.regen; stale: {stale}"
