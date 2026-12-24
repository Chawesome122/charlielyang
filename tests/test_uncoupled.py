"""The theorem without complementarity: closed form, monotonicity, contraction bound and wording."""

import csv
import re
from pathlib import Path

import numpy as np
import pytest

from weaponized.game.uncoupled import Side, contraction_constant, optimality_map, rest_state, side, solve_path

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
    for phrase in ("Nobody else has", "What is not claimed", "The rest state can lose stability", "not a claim of priority", "The baseline has $q=.15$"):
        assert phrase in note
    assert not re.search(r"above 30|Correction made while writing", note)
