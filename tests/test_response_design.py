"""Identification results: observational equivalence, sharp sets, and the bias when policy reacts to capability."""

import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from weaponized.game import response_design as rd

ROOT = Path(__file__).resolve().parents[1]
END = [(0, .66), (10, 0.)]


def test_free_growth_reproduces_any_response():
    """A different response with ln g shifted by the difference gives the same capability path."""
    t = np.linspace(0, 20, 41)
    true = rd.capability(t, .5, np.log(.12), .08, .25, END)
    f = lambda x, r: .12 * np.exp(1.1 * rd.pipeline([x], END)) * np.exp(-.6 * rd.pipeline([x], END)) * (1 - r) - .08 * r
    fake = solve_ivp(f, (0, 20), [.25], t_eval=t, rtol=1e-10, atol=1e-12, max_step=.5).y[0]
    assert fake == pytest.approx(true, abs=1e-6)


def test_identified_set_is_sharp():
    s = rd.pipeline(np.linspace(0, 20, 201), END)
    rng = np.random.default_rng(1)
    x = np.log(.12) + .4 * s + rng.uniform(-.05, .05, len(s))
    lo, hi = rd.identified_set(x, s, .1)
    spread = lambda b: np.ptp(x - b * s)
    assert lo < .4 < hi and spread(lo + 1e-6) <= .1 + 1e-6 and spread(lo - 1e-3) > .1 and spread(hi + 1e-3) > .1
    assert hi - lo <= 2 * .1 / np.ptp(s) + 1e-9
    assert rd.identified_set(x, s, .01) is None                       # the drift needs more room
    assert rd.identified_set(np.zeros(5), np.ones(5), 0.) == (-np.inf, np.inf)


def test_the_sign_is_revealed_exactly_when_the_index_moves_more_than_growth_can():
    s = rd.pipeline(np.linspace(0, 20, 201), END)
    x = .3 * s
    for eta in (.9 * np.ptp(x), 1.1 * np.ptp(x)):
        lo, _ = rd.identified_set(x, s, eta)
        assert (lo > 0) == (eta < np.ptp(x))


def test_order_of_intensities_gives_the_sign():
    lo, hi = rd.settled_set((.1, .2), (.5, .9), (.1, .4), .05)
    assert 0 < lo < hi and lo == pytest.approx(.05 / .8) and hi == pytest.approx(.25 / .1)
    assert rd.settled_set((.1, .2), (.5, .9), (.1, .6), .05) == (-np.inf, np.inf)
    rng = np.random.default_rng(2)
    for _ in range(200):
        beta, a, b, e = rng.uniform(-1, 1), rng.uniform(.5, .9), rng.uniform(.1, .4), rng.uniform(-.05, .05)
        lo, hi = rd.settled_set((beta * (a - b) + e,) * 2, (.5, .9), (.1, .4), .05)
        assert lo - 1e-12 <= beta <= hi + 1e-12


def test_reacting_policy_hides_the_response_completely():
    """Growth shocks alone: two responses, one set of observations."""
    r = np.linspace(.3, .8, 20)
    u = .8 * (1 - r)
    for beta in (-.5, 0., .7):
        growth = np.log(r / (1 - r)) - beta * u
        assert 1 / (1 + np.exp(-growth - beta * u)) == pytest.approx(r)
    slope = np.gradient(np.log(r / (1 - r)), u)
    assert (slope <= -4 / .8 + 1e-6).all()


def test_first_order_bias_formula():
    rng, beta, c, se, sv = np.random.default_rng(4), .3, .2, .3, .1
    e, v = se * rng.standard_normal(400000), sv * rng.standard_normal(400000)
    u = (v - c * e) / (1 + c * beta)
    w = sv**2 / (sv**2 + c**2 * se**2)
    assert np.polyfit(u, e + beta * u, 1)[0] == pytest.approx(w * beta - (1 - w) / c, abs=.02)


def test_smooth_drift_hides_a_smooth_pipeline_and_a_comparison_helps():
    t = np.arange(0, 21.)
    assert rd.trend_order(np.full(21, .5), t) == 0 and rd.trend_order(rd.pipeline(t, END), t) > 5
    alone, helped = (rd.largest_noise(.7, END, 20, 2, control=c) for c in (False, True))
    assert helped > 3 * alone > 0
    a = json.loads((ROOT / "outputs/scenario/response_design/analysis.json").read_text())
    assert a["passed"] and not a["empirical_response_estimated"]
