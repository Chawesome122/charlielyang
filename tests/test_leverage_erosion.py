import csv
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from weaponized.game import erosion as er

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/erosion_theorem"


def rows(name):
    return list(csv.DictReader((OUT / f"{name}.csv").open(encoding="utf-8")))


def rest(g, d, b, u):
    return g * np.exp(b * u) / (g * np.exp(b * u) + d)


@pytest.mark.parametrize("beta", [-.7, 0., .7, 1.8])
def test_three_parts_sum_to_the_direct_change(beta):
    p = er.decomposition(.25, rest(.12, .08, beta, .4), .7, .4, .12, .08, beta)
    assert p["total"] == pytest.approx(p["direct"], abs=1e-12)
    assert np.sign(round(p["adaptation"], 12)) == -np.sign(beta)
    # Above the unrestricted rest point catch-up reverses, so leverage can rise with a positive response
    q = er.decomposition(.95, rest(.12, .08, beta, .4), .4, .4, .12, .08, beta)
    assert q["catch_up"] > 0 and (beta <= 0 or q["direct"] > 0)


def test_backfire_threshold_separates_the_two_signs():
    x = er.backfire_threshold(.12, .08)
    lev = lambda u, b: u * (1 - rest(.12, .08, b, u))
    for b, sign in ((.98 * x, 1), (1.02 * x, -1)):
        assert np.sign(lev(1 + 1e-5, b) - lev(1 - 1e-5, b)) == sign


def test_equal_retention_line_and_cumulative_leverage():
    u, b_china = .38, .2         # China's capability (.12, .08) is what the U.S. targets
    b_us = b_china + np.log((.12 / .08) / (.10 / .07)) / u
    assert rest(.12, .08, b_china, u) == pytest.approx(rest(.10, .07, b_us, u))

    def cumulative(b):
        g = .12 * np.exp(b * u)
        r = lambda t: g / (g + .08) + (.25 - g / (g + .08)) * np.exp(-(g + .08) * t)
        return quad(lambda t: np.exp(-.2 * t) * u * (1 - r(t)), 0, 80)[0]
    assert np.all(np.diff([cumulative(b) for b in (-.7, 0, .7)]) < 0)


def test_rest_state_odds_recover_the_response_and_its_error_bound_is_sharp():
    a, b = rest(.12, .08, .7, .66), rest(.12, .08, .7, 0)
    assert er.response_from_odds(a, b, .66, 0) == pytest.approx(.7)
    e = er.largest_error(.7, .66, 0, .12, .08, .1)
    assert er.response_interval(a, b, .66, 0, .99 * e, .1)[0] > 0 > er.response_interval(a, b, .66, 0, 1.01 * e, .1)[0]
    assert er.largest_error(.2, .66, .33, .12, .08, .2) == 0


def test_precision_matches_a_direct_information_calculation_and_flags_nonidentification():
    path, years = (lambda t: .66 if t < 5 else 0.), np.arange(11.)
    args = (.7, .12, .08, .5, path, years, .25, .66)
    known = er.precision(*args, free=("beta",))
    f = lambda b: er.simulate([b, np.log(.12), np.log(.08), np.log(.5)], path, years, .25, .66)
    assert known == pytest.approx(1 / np.linalg.norm((f(.701) - f(.699)) / .002), rel=1e-3)
    assert er.precision(*args) > known
    assert er.precision(.7, .12, .08, .5, lambda t: .66, years, .25, .66) == np.inf


def test_saved_results_match_certified_points():
    points = {r["name"]: r for r in csv.DictReader((ROOT / "outputs/scenario/feedback_certificates/equilibrium_points.csv").open())}
    for r in rows("decomposition"):
        share = [np.log(float(points[r["name"]][f"long_run_share_{r['side']}_{e}"])) for e in ("low", "high")]
        assert float(r["total_low"]) <= share[1] + 1e-5 and share[0] - 1e-5 <= float(r["total_high"])
    a = json.loads((OUT / "analysis.json").read_text())
    assert a["passed"] and not a["parameters_empirical"] and not a["response_identified_from_data"]
