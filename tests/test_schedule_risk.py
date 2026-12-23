"""Schedule bounds: exact limits, sharp joint bounds and consistency with the archived calibration."""

import csv
import itertools
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_schedule_risk as sr  # noqa: E402

OUT = ROOT / "outputs/empirical/schedule_risk"


def test_exact_interval_matches_the_binomial_tails():
    from scipy.stats import binom
    low, high = sr.exact_interval(14, 54)
    assert binom.sf(13, 54, low) == pytest.approx(.025) and binom.cdf(14, 54, high) == pytest.approx(.025)
    assert sr.exact_interval(0, 2)[0] == 0 and sr.exact_interval(2, 2)[1] == 1


@pytest.mark.parametrize("n", [1, 2, 3])
def test_joint_bounds_are_attained_and_never_exceeded(n):
    """Linear programs over every joint distribution with one common probability."""
    import numpy as np
    from scipy.optimize import linprog
    points = list(itertools.product((0, 1), repeat=n))
    b = sr.joint(.26, .33, n)
    found = dict(all=[], any=[])
    for p in np.linspace(.26, .33, 3):
        equal = [[1.] * len(points)] + [[float(x[i]) for x in points] for i in range(n)]
        for name, event in (("all", min), ("any", max)):
            c = np.array([float(event(x)) for x in points])
            found[name] += [linprog(s * c, A_eq=equal, b_eq=[1] + [p] * n).fun * s for s in (1, -1)]
    assert (min(found["all"]), max(found["all"])) == pytest.approx((b["all_low"], b["all_high"]))
    assert (min(found["any"]), max(found["any"])) == pytest.approx((b["any_low"], b["any_high"]))


def test_saved_bounds_agree_with_the_calibration_and_claim_no_commissioning():
    rows = {r["group"]: r for r in csv.DictReader((OUT / "completion_bounds.csv").open())}
    past = next(r for r in csv.DictReader((ROOT / "outputs/empirical/australian_calibration/schedule_outcomes.csv").open()) if r["printed_target_in_2024"] == "all due by 2025")
    assert [rows["all"][k] for k in ("projects", "completed", "unlinked")] == [past[k] for k in ("projects", "completed", "unlinked")]
    a = json.loads((OUT / "analysis.json").read_text())
    assert not a["physical_commissioning_verified"] and not a["transfers_to_rare_earths_shown"] and not a["next_roster_opened"]
