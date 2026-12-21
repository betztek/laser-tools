"""Committed box designs match what boxgen writes today."""
from boxgen.regen import DESIGNS, ROOT, regenerate


def test_box_designs_up_to_date(tmp_path):
    regenerate(tmp_path)
    stale = []
    for rel in DESIGNS:
        new_dir, old_dir = tmp_path / rel, ROOT / rel
        names = {p.name for p in new_dir.iterdir()} | {p.name for p in old_dir.glob("*")}
        for n in sorted(names):
            a, b = new_dir / n, old_dir / n
            if not (a.exists() and b.exists() and a.read_bytes() == b.read_bytes()):
                stale.append(f"{rel}/{n}")
    assert not stale, f"run python -m boxgen.regen; stale: {stale}"
