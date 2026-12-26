"""The theorem without complementarity: closed form, monotonicity, contraction bound and wording."""

import csv
import re
from pathlib import Path

import numpy as np
import pytest

from weaponized.game.uncoupled import Side, comparison, contraction_constant, leaving_response, optimality_map, payoff, rest_state, side, solve_path

ROOT = Path(__file__).resolve().parents[1]
GAME = [dict(a=.8, k=1., g=.12, delta=.08, kappa=.5, rho=.2), dict(a=.8, k=1., g=.10, delta=.07, kappa=.5, rho=.2)]


def draws(count, seed=11):
    rng = np.random.default_rng(seed)
    for _ in range(count):
        a, g, d, kap, rho = np.exp(rng.uniform(np.log(.02), np.log(5), 5))
        yield Side(a, a*np.exp(rng.uniform(-1, 3)), g, d, kap, rho), rng


def test_leverage_falls_and_withdrawal_is_more_than_half_for_random_primitives():
    for p, rng in draws(300):
        low, high = np.sort(rng.uniform(0, 6, 2))
        a, b = rest_state(p.at(low)), rest_state(p.at(high))
        assert b["leverage"] < a["leverage"] and b["action"] <= a["action"] + 1e-12
        if not a["at_upper_limit"] and high - low > 1e-3:
            assert np.log(a["action"]/b["action"]) > .5*np.log(a["leverage"]/b["leverage"])


def test_share_at_zero_lies_between_half_and_two_thirds_and_matches_exact_program():
    for p, _ in draws(300, 5):
        r = rest_state(p)
        if not r["at_upper_limit"]:
            assert .5 < r["marginal_withdrawal_share"] < 2/3
    rows = {r["actor"]: r for r in csv.DictReader((ROOT/"outputs/scenario/weak_response/decomposition.csv").open()) if r["case"] == "complementarity 0"}
    for i, actor in enumerate(("us", "china")):
        assert rest_state(side(GAME, i))["marginal_withdrawal_share"] == pytest.approx(float(rows[actor]["own_withdrawal_share"]), abs=1e-7)


def test_marginal_share_equals_finite_difference():
    p, h = side(GAME, 0, .6), 1e-5
    a, b = rest_state(p.at(.6 - h)), rest_state(p.at(.6 + h))
    share = np.log(a["action"]/b["action"])/np.log(a["leverage"]/b["leverage"])
    assert rest_state(p)["marginal_withdrawal_share"] == pytest.approx(share, abs=1e-6)


@pytest.mark.parametrize("player", [0, 1])
@pytest.mark.parametrize("response", [-.7, .7])
def test_contraction_holds_at_the_baseline_ends_and_bounds_observed_changes(player, response):
    p = side(GAME, player, response)
    bound = float(contraction_constant(p).b)
    assert bound < 1
    rng = np.random.default_rng(3)
    top = min(1, p.gain/p.cost) if response >= 0 else 1
    for capability in (0., .5, 1.):
        u, v = (rng.uniform(0, top, 801) for _ in range(2))
        gap = np.abs(optimality_map(p, u, .1, capability)[0] - optimality_map(p, v, .1, capability)[0]).max()
        assert gap <= bound*np.abs(u - v).max()


def test_constant_rises_with_the_size_of_the_response():
    for player in (0, 1):
        for sign in (-1, 1):
            values = [float(contraction_constant(side(GAME, player, sign*b)).b) for b in np.linspace(.05, .7, 14)]
            assert values == sorted(values)


def test_paths_from_different_starts_reach_the_closed_form():
    p = side(GAME, 1, .7)
    for capability, start in ((0., 0.), (.95, .8)):
        path = solve_path(p, capability=capability, start=start, dt=.1)
        assert path["converged"] and path["action"][-1] == pytest.approx(rest_state(p)["action"], abs=1e-7)


def test_patience_lowers_the_action_and_can_raise_leverage_only_past_the_backfire_point():
    for p, rng in draws(200, 8):
        b = rng.uniform(.1, 6)
        patient, hasty = (rest_state(Side(p.gain, p.cost, p.growth, p.depreciation, p.pipeline, rho, b)) for rho in (.05, 1.))
        assert patient["action"] <= hasty["action"] + 1e-12
        if hasty["response_times_action"]*hasty["capability"] < 1:
            assert patient["leverage"] <= hasty["leverage"] + 1e-12


def test_note_states_scope():
    note = (ROOT/"docs/uncoupled_theorem.md").read_text()
    for phrase in ("No specialist has read it", "What is not claimed", "The rest state can lose stability", "not a claim of priority", "The baseline has $q=.15$"):
        assert phrase in note
    assert not re.search(r"above 30|Correction made while writing", note)


def limited(count, seed=21):
    """Controllers whose action is at its limit without a response."""
    rng = np.random.default_rng(seed)
    while count:
        g, d, kap, rho = np.exp(rng.uniform(np.log(.02), np.log(5), 4))
        p = Side((g + d)/d*np.exp(rng.uniform(.05, 1.5)), 1., g, d, kap, rho)
        assert rest_state(p)["at_upper_limit"]
        count -= 1
        yield p, rng


def test_supervisor_counterexample_has_no_withdrawal_and_a_settling_path():
    p = Side(3., 1., 1., 1., 1., 1.)
    c = comparison(p, .05, .10)
    assert c["case"] == "limit at both" and c["withdrawal_share"] == 0 and c["log_fall"] > .025
    assert c["leverage_low"] == pytest.approx(.4875026, abs=1e-7) and c["leverage_high"] == pytest.approx(.4750208, abs=1e-7)
    assert float(contraction_constant(p.at(.10)).b) < .23
    path = solve_path(p.at(.10), start=.3)
    assert path["converged"] and path["action"][-1] == 1 and path["lack"][-1] == pytest.approx(c["leverage_high"], abs=1e-9)


def test_four_cases_of_the_withdrawal_share():
    for p, rng in limited(200):
        leave = leaving_response(p)
        before, near, after = leave*rng.uniform(.1, .9), leave*(1 + 1e-6), leave*(1 + rng.uniform(.01, 3))
        assert comparison(p, 0, before)["withdrawal_share"] == 0
        assert 0 <= comparison(p, before/2, near)["withdrawal_share"] < 1e-2                          # as small as one likes
        assert rest_state(p.at(before))["at_upper_limit"] and not rest_state(p.at(after))["at_upper_limit"]
        whole, tail = comparison(p, before, after), comparison(p, leave*(1 + 1e-9), after)
        assert tail["withdrawal_share"] > .5 and 0 < whole["withdrawal_share"] <= tail["withdrawal_share"] + 1e-9


def test_optimal_value_falls_with_the_response_without_any_settling():
    """Part 6 needs only this: the same control is worth strictly less at a stronger response."""
    rng = np.random.default_rng(4)
    for p, _ in draws(12, 13):
        level, period = rng.uniform(.1, 1, 3), rng.uniform(.5, 4)
        control = lambda t: level[int(t/period) % 3]
        start = (rng.uniform(.05, 1), rng.uniform(0, 1))
        low, high = np.sort(rng.uniform(0, 3, 2))
        assert payoff(p.at(high), control, 10, period, 60, start) < payoff(p.at(low), control, 10, period, 60, start)


def test_a_rest_state_can_fail_to_be_optimal_from_itself():
    rows = list(csv.DictReader((ROOT/"outputs/scenario/uncoupled/unsettled.csv").open()))
    gains = [float(r["gain_from_oscillating"]) for r in rows]
    assert len(gains) == 2 and min(gains) > .016 and abs(gains[0] - gains[1]) < 1e-5 and all(float(r["largest_action"]) < 1 for r in rows)


def test_the_range_for_negative_responses_cannot_be_enlarged():
    import mpmath as mp
    mp.mp.dps = 40
    def leverage(b):
        a, g, d, kap, rho = map(mp.mpf, (".1", ".001", "1", "100", ".001"))
        f = lambda u: a*d/(d + g*mp.exp(b*u))*(1 - b*u*kap/(rho + kap)*g*mp.exp(b*u)/(rho + d + g*mp.exp(b*u))) - u
        u = mp.findroot(f, (mp.mpf(".05"), mp.mpf(".2")), solver="anderson")
        return u*d/(d + g*mp.exp(b*u))
    assert leverage(-60) < leverage(-40) and mp.nstr(leverage(-60), 8) == "0.10000099" and mp.nstr(leverage(-40), 8) == "0.10000366"


def test_whole_box_bound_stays_below_one_at_the_baseline():
    for player in (0, 1):
        for b in (-.7, .7):
            assert float(contraction_constant(side(GAME, player, b)).b) <= float(contraction_constant(side(GAME, player, b), whole_box=True).b) < .97
