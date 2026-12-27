"""Theorem S4: the game with short periods and a last date."""

import csv
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from weaponized.game.last_date import LastDate, curvature_from_a_kink, first_order, static
from weaponized.game.weak_response import Weak

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from run_many_equilibria import games  # noqa: E402

OUT = ROOT / "outputs/scenario/weak_response"
GAMES = dict(games())
PAPER, SUPPLEMENT = ((ROOT / f"manuscript/{name}.tex").read_text() for name in ("revised_paper", "revised_supplement"))


def calm(name):
    return {**GAMES[name], "h": (0., GAMES[name]["h"][1])}


@pytest.mark.parametrize("name", sorted(GAMES))
def test_the_slope_tends_to_theorem_4(name):
    game = calm(name)
    exact = float(Weak({k: tuple(Fraction(str(x)) for x in v) for k, v in game.items()}).long_run(0, 0))
    far = [first_order(game, round(400/tau), tau) for tau in (.004, .002)]
    assert abs(2*far[1] - far[0] - exact) < 1e-4 < abs(first_order(game, 1, .002) - exact)
    assert abs(far[1] - exact) < abs(far[0] - exact)


def test_the_slope_formula_needs_a_controller_without_pipeline_damage():
    with pytest.raises(ValueError):
        first_order(GAMES["Example 1"], 10, .1)


@pytest.mark.parametrize("name", sorted(GAMES))
def test_the_full_solution_has_the_slope_of_the_recursion(name):
    game, step = calm(name), 1e-4
    up, down = (LastDate(game, b, degree=(4, 8, 2)).back(150).rest()["log_leverage"] for b in (step, -step))
    assert (up - down)/2/step == pytest.approx(first_order(game, 150, .1), abs=2e-5)


def test_at_zero_response_play_is_static_in_every_period():
    game = LastDate(GAMES["Example 3"], 0.)
    for periods in (0, 1, 1, 98):
        game.back(periods)
        expected = static(GAMES["Example 3"], game.z[:, 0], 1 - game.m2)
        assert np.abs(game.actions - np.array(expected)).max() < 1e-9


def test_one_period_by_hand():
    """Two periods left: each side weighs what a fuller pipeline does to the last period's payoff."""
    p, tau, b = GAMES["Example 1"], .1, .4
    game = LastDate(p, b, tau, degree=(6, 8, 3)).back(2)
    r, s1, s2 = z = np.array([(game.low[0] + game.high[0])/2, .3, .6])
    a, d, q, g, de, ka, rho, h = (np.array(p[x]) for x in ("a", "damage", "q", "growth", "delta", "kappa", "discount", "h"))

    def last(i, state):
        u = static(p, state[0], 1 - game.m2)
        m, s = (1 - state[0], game.m2), (state[1], state[2])
        return a[i]*u[i]*m[i] - d[i]*u[1 - i]*m[1 - i] - u[i]**2/2 - h[i]*s[1 - i]**2/2 + q[i]*u[0]*u[1] + p["b"][i]*(1 - m[1 - i])

    def total(i, u):
        m, s = (1 - r, game.m2), (s1, s2)
        there = r + tau*(g[0]*(1 - r)*np.exp(b*s1) - de[0]*r), s1 + tau*ka[0]*(u[0] - s1), s2 + tau*ka[1]*(u[1] - s2)
        return a[i]*u[i]*m[i] - d[i]*u[1 - i]*m[1 - i] - u[i]**2/2 - h[i]*s[1 - i]**2/2 + q[i]*u[0]*u[1] + (1 - rho[i]*tau)*last(i, there)
    u = (game.basis(z[None])@game.fit@game.actions.T)[0]
    for i in (0, 1):
        for change in (-.05, -.01, .01, .05):
            other = u.copy()
            other[i] += change
            assert total(i, other) < total(i, u)


def test_what_is_left_at_the_end_is_forgotten_if_it_is_simple():
    ends = None, (lambda r, s1, s2: .1*s1, lambda r, s1, s2: 0.), (lambda r, s1, s2: -.05*s1**2, lambda r, s1, s2: .05*s2)
    found = [LastDate(GAMES["Example 1"], .4, end=end).back(400).rest()["log_leverage"] for end in ends]
    assert max(found) - min(found) < 1e-7


def test_polynomials_must_reach_the_far_rest_point():
    """Theorem S4 needs values that converge beyond S_1. Fitted on actual pipelines alone they magnify rounding errors."""
    good, bad = (LastDate(GAMES["Example 3"], 0., lowest_pipeline=low).back(400).rest()["log_leverage"] for low in (None, 0.))
    exact = math.log(static(GAMES["Example 3"], .6, 10/17)[0]*.4)
    assert abs(good - exact) < 1e-9 < 1e-4 < abs(bad - exact)


@pytest.mark.parametrize("name, response", [("Example 1", .4), ("Example 3", .3), ("Baseline", .7)])
def test_one_bound_serves_every_horizon(name, response):
    """The slope of the value in the own pipeline settles as periods are added and does not grow."""
    game, sizes = LastDate(calm(name), response), []
    for _ in range(6):
        game.back(100)
        sizes.append(np.abs(game.basis(game.z[game.actual], 1)@game.values[0]).max())
    assert max(sizes) < 1.02*sizes[-1] or max(sizes) < 1.02*sizes[0]
    assert abs(sizes[-1] - sizes[-2]) < 1e-6


def test_a_small_kink_grows_on_the_way_back():
    """The exact recursion against finite differences of one period, and the numbers in Supplement S4."""
    game, tau, width = calm("Example 1"), .1, .03
    (a, d, q, g, de, ka, rho), step = (np.array(game[x]) for x in ("a", "damage", "q", "growth", "delta", "kappa", "discount")), .002
    m, u = de/(g + de), static(game, *(g/(g + de)))
    b = ka[0]*q[1]*(q[0]*u[0] - d[0]*m[1])/(1 - q[0]*q[1])

    def left(y, n):
        if n == 0:
            return math.sqrt(y*y + width**2), y/math.sqrt(y*y + width**2)
        there = (1 - ka[0]*tau)*y
        slope = (left(there + 1e-5, n - 1)[1] - left(there - 1e-5, n - 1)[1])/2e-5
        value, first = left(there, n - 1)
        return (1 - rho[0]*tau)*(value + tau*b*first), (1 - rho[0]*tau)*(1 - ka[0]*tau)*(first + tau*b*slope)
    for n in (1, 2, 3):
        numerical = (left(step, n)[1] - left(-step, n)[1])/2/step
        assert curvature_from_a_kink(game, n, tau, width) == pytest.approx(numerical, rel=.05)
    first = {}
    for name in GAMES:
        p = calm(name)
        bound = 1/((1 - p["discount"][0]*tau)*tau*p["kappa"][0]**2)
        sizes = [curvature_from_a_kink(p, n, tau, width) for n in range(1, 41)]
        first[name] = next((n for n, x in enumerate(sizes, 1) if 1e-6*x > bound), None)
    assert first.pop("Baseline") is None and max(first.values()) == 17                  # seen by the 18th period from the end
    assert "within 18 periods in Examples 1 to 4" in SUPPLEMENT and "but one with .002 in place of .03 does not" in SUPPLEMENT
    with (OUT / "last_kink.csv").open() as f:
        table = {r["example"]: r for r in csv.DictReader(f)}
    assert table["Baseline"]["first_period_beyond_the_bound"] == "" and table["Baseline"]["same_for_a_sharper_kink"] == "14"
    assert {name: str(n) for name, n in first.items()} == {name: table[name]["first_period_beyond_the_bound"] for name in first}


def test_the_tables_say_what_the_text_says():
    with (OUT / "last_date.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert {(r["example"], r["response"]) for r in rows if r["pipeline_damage_to_country_1"] == "none"} == {(name, b) for name in GAMES for b in ("0.1", "0.3", "0.5", "0.7")}
    raw = [abs(float(r[f"change_in_log_leverage_period_{p}"]) - float(r["same_change_in_the_family"])) for r in rows for p in ("tenth", "twentieth")]
    assert .0013 < max(raw) <= .0014 + 1e-9 and SUPPLEMENT.count("Before extrapolation the gap is at most .0014") == 1
    for r in rows:
        gap = abs(float(r["extrapolated_to_short_periods"]) - float(r["same_change_in_the_family"]))
        assert gap <= (1.01e-4 if r["pipeline_damage_to_country_1"] == "none" else 1e-9)
        assert 0 < float(r["least_restriction_on_the_way"]) < float(r["largest_restriction_on_the_way"]) < 1
    assert {r["example"] for r in rows if r["pipeline_damage_to_country_1"] == "printed"} == {"Baseline", "Example 1", "Example 2", "Example 4"}
    assert "come within .0001 of our family" in PAPER and "agree to four digits with our solutions at the end of the certified ranges" in PAPER
    with (OUT / "last_slope.csv").open() as f:
        for r in csv.DictReader(f):
            assert abs(float(r["extrapolated"]) - float(r["theorem_4"])) < 2e-5
    summary = json.loads((OUT / "last_date.json").read_text())
    assert summary["largest_gap_without_pipeline_damage_to_country_1"] == 1e-4 and summary["largest_gap_at_the_end_of_the_certified_ranges"] == 0
    assert summary["other_end_values_move_example_1_by_less_than"] == 1e-6 and summary["years_to_the_end"] == 40


def test_the_selection_is_never_stated_without_its_limits():
    for text in (PAPER, SUPPLEMENT):
        assert "fragile" in text and "continuous time" in text and "kink" in text
    abstract = PAPER.split("\\begin{abstract}")[1].split("\\end{abstract}")[0]
    assert "select" not in abstract and "the model alone need not fix the sign" in abstract      # it mentions no selection, only that the sign depends on the equilibrium
