"""The exact rest-state program: enclosures against floating point, refusals, and complete coverage of the square."""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_certificate as base  # noqa: E402
import verify_rest as vr  # noqa: E402

from weaponized.game.weak_response import Weak, baseline  # noqa: E402

OUT = ROOT / "outputs/scenario/rest_state"


def test_polynomial_enclosure_contains_the_values_and_derivatives():
    rng = np.random.default_rng(5)
    c = rng.integers(-2**40, 2**40, (4, 3, 3, 2, 3, 2))
    P, box = vr.Poly(c), [(Q(-1, 3), Q(1, 5)), (Q(1, 4), Q(1, 2)), (Q(0), Q(1, 7)), (Q(-1), Q(-1, 2)), (Q(1, 9), Q(1, 9)), (Q(-1, 8), Q(1, 8))]
    lo, hi = map(float, P(box))
    dlo, dhi = map(float, P.diff(0)(box))
    grids = np.indices(c.shape)
    for _ in range(300):
        x = np.array([rng.uniform(float(a), float(b)) for a, b in box])
        powers = np.prod([x[v]**grids[v] for v in range(6)], axis=0)
        assert lo <= (c * powers).sum() / base.UNIT <= hi
        slope = np.where(grids[0] > 0, grids[0] * x[0]**np.maximum(grids[0] - 1, 0), 0) * np.prod([x[v]**grids[v] for v in range(1, 6)], axis=0)
        assert dlo <= (c * slope).sum() / base.UNIT <= dhi


def test_derivative_bound_of_the_unknown_remainder():
    for t in (Q(0), Q(1, 3), Q(9, 10), Q(97, 100)):
        assert vr.steepest(t) >= max(n * t**(n - 1) for n in range(1, 400))
    with pytest.raises(base.Refused):
        vr.steepest(Q(1))


def tiles():
    return json.loads((OUT / "tiles.json").read_text())


def test_tiles_cover_the_square_and_have_one_rest_state():
    found = tiles()
    assert not any("refused" in t for t in found)
    boxes = [[[Q(x) for x in b] for b in t["beta"]] for t in found]
    assert sum((b[0][1] - b[0][0]) * (b[1][1] - b[1][0]) for b in boxes) >= Q(7, 5)**2
    rng = np.random.default_rng(6)
    for x, y in rng.uniform(-.7, .7, (4000, 2)):
        assert any(b[0][0] <= x <= b[0][1] and b[1][0] <= y <= b[1][1] for b in boxes)


def test_signs_and_agreement_with_the_exact_derivative_at_zero():
    a = json.loads((OUT / "analysis.json").read_text())
    rows = {r["quantity"]: r for r in csv.DictReader((OUT / "signs.csv").open())}
    assert a["passed"] and not a["global_equilibrium_uniqueness"] and not a["parameters_empirical"]
    for key in ("dL_0_0", "dL_1_1", "dKept_0_0", "dKept_1_1", "dGap_0", "dGap_1"):
        assert float(rows[key]["decided_area_share"]) == 1
    w = Weak(baseline())
    for t in tiles():
        if all(Q(b[0]) <= 0 <= Q(b[1]) for b in t["beta"]):
            for i in range(2):
                for j in range(2):
                    assert Q(t[f"dL_{i}_{j}"][0]) <= w.long_run(i, j) <= Q(t[f"dL_{i}_{j}"][1])
                    assert Q(t[f"dKept_{i}_{j}"][0]) <= w.kept(i, j) <= Q(t[f"dKept_{i}_{j}"][1])


def test_tie_brackets_lie_on_the_certified_curve():
    """At each bracket of the third iteration the gap is negative below and positive above. No tile may contradict that."""
    found = tiles()
    brackets = list(csv.DictReader((ROOT / "outputs/scenario/feedback_certificates/tie_brackets.csv").open()))
    assert len(brackets) == 13
    for r in brackets:
        for y, end, sign in ((r["us_response_low"], 0, -1), (r["us_response_high"], 1, 1)):
            x, y = Q(r["response_of_china"]), Q(y)
            here = [t for t in found if Q(t["beta"][0][0]) <= x <= Q(t["beta"][0][1]) and Q(t["beta"][1][0]) <= y <= Q(t["beta"][1][1])]
            assert here and all(sign * Q(t["gap"][end]) > 0 for t in here)
