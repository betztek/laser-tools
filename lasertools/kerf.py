"""Turn caliper readings from the kerf test into a kerf and a boxes.py burn value.

Definitions (see docs/kerf-and-fit-tests.md):
- kerf: width of material the beam removes along a cut line.
- burn: boxes.py's correction, half the kerf.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class KerfResult:
    kerf: float  # mm
    spread: float = 0.0  # mm, disagreement between the readings used

    @property
    def burn(self) -> float:
        return self.kerf / 2


def from_square(nominal: float, part: float | None = None, hole: float | None = None) -> KerfResult:
    """Square coupon: the part shrinks by one kerf, the hole grows by one kerf."""
    estimates = []
    if part is not None:
        estimates.append(nominal - part)
    if hole is not None:
        estimates.append(hole - nominal)
    if not estimates:
        raise ValueError("give the part size, the hole size, or both")
    for e in estimates:
        if e < 0:
            raise ValueError(
                f"reading implies a negative kerf ({e:.3f} mm): check the reading and that "
                "the file imported at 100% scale"
            )
    kerf = sum(estimates) / len(estimates)
    return KerfResult(kerf=kerf, spread=max(estimates) - min(estimates))


def from_comb_gap(gap: float, bars: int = 10) -> KerfResult:
    """Comb coupon: bars pushed together leave a gap of (bars + 1) kerfs."""
    if gap < 0 or bars < 1:
        raise ValueError("gap must be >= 0 and bars >= 1")
    return KerfResult(kerf=gap / (bars + 1))
