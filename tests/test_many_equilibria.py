"""Theorem S3: one controller's equation, and the other equilibria where the controller wants a stronger target."""

import csv
import json
import random
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

from weaponized.game.one_controller import Neighbours, Reduced, analytic_family
from weaponized.game.weak_response import Weak, at, baseline, diff

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from run_many_equilibria import KEYS, TOP, games, levels  # noqa: E402

PAPER, SUPPLEMENT = ((ROOT / f"manuscript/{name}.tex").read_text() for name in ("revised_paper", "revised_supplement"))
GAMES = dict(games())
OUT = ROOT / "outputs/scenario/weak_response"


def plain(name):
    return {k: GAMES[name][k] for k in KEYS} | dict(b=GAMES[name]["b"][0])


def rows(name):
    return list(csv.DictReader((OUT / f"{name}.csv").open()))


def test_reduced_equation_is_the_controllers_value_equation():
    """Right side of country 1's equation from the payoffs, against the reduced form, and its derivative in p."""
    pick = random.Random(5)
    for _ in range(200):
        two = lambda a, b: (pick.uniform(a, b), pick.uniform(a, b))
        g = Reduced(a=two(.1, 1), damage=two(0, 5), q=two(0, .7), growth=two(.02, .5), delta=two(.02, .5), kappa=two(.2, 2), discount=two(.02, .5), cost=two(.8, 2), response=pick.uniform(0, 1))
        r, s, p, y = pick.random(), pick.random(), pick.uniform(-1, 1), pick.uniform(-3, 3)
        u, v = g.actions(r, p)
        assert g.cost[0] * u == pytest.approx(g.a[0] * (1 - r) + g.q[0] * v + g.kappa * p) and g.cost[1] * v == pytest.approx(g.a[1] * g.m2 + g.q[1] * u)
        assert g.hamiltonian(r, s, p, y) == pytest.approx(g.flow(r, u, v) + g.kappa * (u - s) * p + g.drift(r, s) * y)
        e = 1e-5
        slope = (g.hamiltonian(r, s, p + e, y) - g.hamiltonian(r, s, p - e, y)) / (2 * e)
        steer = u + g.q[1] * (g.q[0] * u - g.d * g.m2) / g.det
        assert slope == pytest.approx(g.kappa * (steer - s), abs=1e-8) and g.characteristic(0, [r, s, p, y])[1] == pytest.approx(slope, abs=1e-8)


def test_characteristics_keep_the_value_equation():
    """V obtained by integration along a characteristic equals the right side over rho."""
    m = analytic_family(plain("Example 1"), (0., .2, .4))[-1]
    g, n = m["game"], Neighbours(m)
    o = n.backward(m["capability"], -.5, 1.)
    value = float(n.value(m["capability"])) - .5
    w = o.y
    speed = [g.characteristic(0, x)[:2] for x in w.T]
    change = np.trapezoid([w[2, k] * v[1] + w[3, k] * v[0] for k, v in enumerate(speed)], o.t)
    assert value + change == pytest.approx(g.hamiltonian(*w[:, -1]) / g.rho, abs=2e-3)


def test_the_family_leaves_zero_with_the_slope_of_theorem_four():
    for name in GAMES:
        exact = baseline(**{k: tuple(Q(x).limit_denominator(1000) for x in GAMES[name][k]) for k in KEYS}, h=("0", "1/20"))
        step = .001
        change = analytic_family(plain(name), (0., step, 2 * step))
        slope = (4 * change[1]["change"] - change[2]["change"]) / (2 * step)
        assert slope == pytest.approx(float(Weak(exact).long_run(0, 0)), rel=2e-3)


def test_level_is_negative_exactly_if_the_controller_wants_a_stronger_target():
    pick, both = random.Random(9), [0, 0]
    for _ in range(300):
        f = lambda a, b: tuple(Q(pick.randint(a, b), 100) for _ in range(2))
        p = baseline(a=f(10, 100), damage=(Q(pick.randint(0, 4000), 100), Q(1, 2)), q=f(1, 80), growth=f(2, 40), delta=f(2, 40), kappa=f(20, 200), discount=f(2, 50), h=f(0, 20))
        w = Weak(p)
        if w.existence_gap() <= 0:
            continue
        level = levels({k: tuple(float(x) for x in v) for k, v in p.items()})[0]
        wants = at(diff(w.V[0], 0), w.rest) > 0
        assert wants == (level < 0)
        both[wants] += 1
    assert min(both) > 30, both


@pytest.mark.parametrize("name, response", [("Example 1", 0.), ("Example 1", .4), ("Example 4", .7)])
def test_no_deviation_pays_in_another_equilibrium(name, response):
    """Play a different member of the continuum and simulate deviations by country 1. Country 2's problem is static."""
    m = analytic_family(plain(name), sorted({0., response / 2, response}))[-1]
    g, n, shift = m["game"], Neighbours(m), -.4 if name == "Example 1" else -.02
    assert n.admissible(shift)
    paths = [n.backward(r, shift, 200., stop_at_full=True).y for r in np.linspace(n.box[0] - .015, min(n.box[1] + .015, .995), 25)]
    s = np.linspace(0, 1, 101)
    r_at, p_at = (np.array([np.interp(s, y[1], y[k]) for y in paths]) for k in (0, 2))            # start index by pipeline

    def rule(r, x):
        k = min(int(x * 100), 99)
        t = x * 100 - k
        one = [np.interp(r, r_at[:, j], p_at[:, j]) for j in (k, k + 1)]
        return g.actions(r, (1 - t) * one[0] + t * one[1])

    def payoff(deviate, r, x, dt=.02, end=120.):
        total, t = 0., 0.
        while t < end:
            u, v = rule(r, x)
            u = u if deviate is None else min(1., max(0., deviate(t, u)))
            total += dt * np.exp(-g.rho * t) * g.flow(r, u, v)
            r, x, t = r + dt * g.drift(r, x), x + dt * g.kappa * (u - x), t + dt
        u, v = rule(r, x)
        return total + np.exp(-g.rho * t) * g.flow(r, u, v) / g.rho
    r0, s0 = n.box[0], .1
    own = payoff(None, r0, s0)
    others = [payoff(d, r0, s0) for d in (lambda t, u: 0., lambda t, u: 1., lambda t, u: u + .05, lambda t, u: u - .02, lambda t, u: g.static(g.r0)[0], lambda t, u: u + .1 * (t < 1), lambda t, u: 1. * (t < 3))]
    assert max(others) < own


def test_other_analytic_families_through_the_static_equilibrium_have_other_slopes():
    """Data c * beta_1 at an empty pipeline: analytic in the response, static at zero, any slope."""
    start = analytic_family(plain("Example 1"), (0.,))[0]
    zero = start["game"].log_leverage(start["capability"], start["restriction"])
    member = Neighbours(analytic_family(plain("Example 1"), (0., .005))[-1])
    slope = [(member.sweep([c * .005])[0]["log_leverage"] - zero) / .005 for c in (-1, 0, 1)]
    assert slope[0] > .8 and slope[1] == pytest.approx(.131, abs=.01) and slope[2] < -.5


def jump(game, gap):
    """The value W of the supplement as a function of the distance from the jump: W and W' on a grid, by its closed form."""
    g, c = game, game.c / game.kappa
    share = g.kappa / (g.rho + g.kappa)
    first = np.sqrt(2 * g.rho * gap / (g.kappa * c))
    x = first * np.geomspace(1, 1e-5, 4000)
    # sigma = A x^-share + share c x / (1 + share) for W' = x > 0, mirrored for W' = -x < 0
    lead = -share * c * first / (1 + share) * first ** share
    left = lead * x ** -share + share * c * x / (1 + share)
    sigma, slope = np.r_[left[::-1], -left], np.r_[x[::-1], -x]
    return sigma, slope, (-g.kappa * sigma * slope + g.kappa * c * slope ** 2 / 2) / g.rho


def test_small_jumps_give_equilibria_at_the_baseline_without_pipeline_damage():
    g, gap, pick = Reduced(**plain("Baseline")), 1e-5, np.random.default_rng(3)
    speed = g.g + g.delta
    # zeta = z0 + z1 r solves zeta' = kappa (S0(r) - zeta) along the drift g - speed r
    z1 = g.kappa * g.level_slope / (g.kappa - speed)
    z0 = g.level(0.) - z1 * g.g / g.kappa
    sigma, slope, W = jump(g, gap)
    for part in (slice(0, 4000), slice(4000, 8000)):                 # W' is the derivative of W on both sides
        assert np.allclose(np.diff(W[part]) / np.diff(sigma[part]), (slope[part][1:] + slope[part][:-1]) / 2, atol=1e-4)
    assert sigma[0] < -1 and sigma[-1] > 1
    assert W[4000] == pytest.approx(gap) and np.all(np.diff(sigma)[:3999] > 0)

    def values(r, s, side=None):
        """V, V_s, V_r. V0 is the quadratic static value."""
        d = s - z0 - z1 * r
        part = slice(0, 4000) if (d < 0 if side is None else side < 0) else slice(4000, 8000)
        p, w = np.interp(d, sigma[part], slope[part]), np.interp(d, sigma[part], W[part])
        c0, c1, c2 = g.flow_terms
        two = c2 / (g.rho + 2 * speed)
        one = (c1 + 2 * g.g * two) / (g.rho + speed)
        return (c0 + g.g * one) / g.rho + one * r + two * r * r + w, p, one + 2 * two * r - z1 * p
    static = values(g.r0, .2)[2]
    assert np.isfinite(static)
    for _ in range(4000):
        r, s, own = pick.uniform(.4, .8), pick.uniform(0, 1), pick.uniform(0, 1)
        for side in ((None,) if abs(s - z0 - z1 * r) > 1e-9 else (-1, 1)):
            V, p, y = values(r, s, side)
            u, v = g.actions(r, p)
            assert 0 < u < 1 and 0 < v < 1 and abs(g.rho * V - g.hamiltonian(r, s, p, y)) < 2e-6
            assert g.rho * V >= g.flow(r, own, v) + g.kappa * (own - s) * p + g.drift(r, s) * y - 2e-6
        s = z0 + z1 * r                                             # at the jump: any own action, both one-sided equations
        for side in (-1, 1):
            V, p, y = values(r, s, side)
            u, v = g.actions(r, p)
            assert g.kappa * (u - s) - z1 * g.drift(r, s) > .004     # play passes from below
            assert g.rho * V >= g.flow(r, own, v) + g.kappa * (own - s) * p + g.drift(r, s) * y - 2e-6
    before, after = (g.actions(g.r0, values(g.r0, z0 + z1 * g.r0, side)[1]) for side in (-1, 1))
    assert all(0 < x - y < .02 for x, y in zip(before, after))
    s = g.static(g.r0)[0]
    for _ in range(200):
        s = g.actions(g.r0, values(g.r0, s)[1])[0]
    assert -.01 < np.log(s / g.static(g.r0)[0]) < 0                # slightly less long-run leverage


def test_a_level_above_one_leaves_equilibrium_open_too():
    """Capability at rest and zero response: slopes p with rho V = H, for data at a full pipeline."""
    g = Reduced(a=(.3, .3), damage=(.1, .5), q=(.8, .8), growth=(.1, .1), delta=(.1, .1), kappa=(1., 1.), discount=(.2, .2))
    level, (u0, _) = g.level(g.r0), g.static(g.r0)
    assert level > 1 > u0 and g.q[1] * (g.q[0] * u0 - g.d * g.m2) > 0
    from scipy.integrate import solve_ivp
    found = []
    for first in (-.02, 0., .02):
        o = solve_ivp(lambda s, p: (g.rho + g.kappa) * p / (g.kappa * (level - s) + g.c * p), (1, 0), [first], rtol=1e-10, atol=1e-13, dense_output=True)
        s = np.linspace(0, 1, 50)
        u, v = g.actions(g.r0, o.sol(s)[0])
        assert o.success and (u > 0).all() and (u < 1).all() and (v > 0).all() and (v < 1).all() and (g.kappa * (level - s) + g.c * o.sol(s)[0] > 0).all()
        x = u0
        for _ in range(300):
            x = g.actions(g.r0, o.sol(x)[0])[0]
        found.append(x)
    assert found[0] < found[1] - 1e-3 and found[1] == pytest.approx(u0) and found[2] > found[1] + 1e-3


def test_where_the_controller_is_better_off_its_leverage_is_lower():
    for name, response in ((n, b) for n in TOP for b in ("0.0", str(TOP[n]))):
        found = [r for r in rows("many_equilibria") if (r["example"], r["response"]) == (name, response)]
        value, leverage = ([float(r[k]) for r in found] for k in ("controllers_value_at_rest", "change_in_log_leverage"))
        assert len(found) > 10 and value == sorted(value) and leverage == sorted(leverage, reverse=True) and min(leverage) < 0 < max(leverage)


def test_printed_numbers():
    saved = json.loads((OUT / "many_equilibria.json").read_text())["games"]
    low, high = saved["Example 1"]["log_leverage_at_response_0"]
    low4, high4 = saved["Example 1"]["log_leverage_at_response_0.4"]
    family = {(r["example"], float(r["response"])): float(r["change_in_log_leverage"]) for r in rows("one_controller")}
    show = lambda x: f"{abs(x):.2f}".lstrip("0")
    assert f"from {show(low)} below to {show(high)} above" in SUPPLEMENT and f"from {show(low4)} below to {show(high4)} above" in SUPPLEMENT and f"{family['Example 1', .4]:.3f}".lstrip("0") + " above it" in SUPPLEMENT
    third = [family["Example 3", b] for b in (.1, .3, .6, .7)]
    assert "$\\ln L_1$ peaks near $\\beta_1=.1$, {:.3f} above".format(third[0]).replace("0.", ".") in SUPPLEMENT
    assert "is {:.3f} below it at .3, {:.3f} below it at .6 and {:.3f} below it at .7".format(*(-x for x in third[1:])).replace("0.", ".") in SUPPLEMENT
    assert saved["Example 3"]["highest_at"] == .1 and all(saved[f"Example {k}"]["highest_at"] == .7 for k in (1, 2, 4))
    level = [f"{x:.2f}".lstrip("0") for x in saved["Baseline"]["level_at_printed_damage"]]
    assert f"$S_1={level[0]}$ and $S_2={level[1]}$" in SUPPLEMENT and f"is {level[0]} for the U.S. and {level[1]} for China" in PAPER.replace("U.S.\\ ", "U.S. ")
    assert all(saved[n]["level_at_printed_damage"][0] < 0 for n in TOP)
    moved = {(r["example"], r["response"], r["start_moved_by"]): r for r in rows("printed_games")}
    at_ = lambda b: [float(r["change_in_log_leverage"]) for (e, x, _), r in moved.items() if (e, x) == ("Example 1", b)]
    assert f"from {show(min(at_('0.0')))} below to {show(max(at_('0.0')))} above at zero response and from {show(min(at_('0.4')))} below to {show(max(at_('0.4')))} above at .4" in SUPPLEMENT
    assert all(float(r["residual_below"]) <= 1e-6 and float(r["least_action"]) > 0 for r in moved.values())
    assert abs(float(moved["Baseline", "0.0", "0.03"]["change_in_log_leverage"])) < 1e-3
    square = {float(r["response"]): r for r in rows("larger_responses") if r["example"] == "Example 1"}
    assert square                                                                          # the collocation of the printed games


def test_collocation_with_the_printed_damage_stays_close_to_the_family_without_it():
    family = {(r["example"], float(r["response"])): float(r["change_in_log_leverage"]) for r in rows("one_controller")}
    gaps = [abs(float(r["change_in_log_leverage"]) - family[r["example"], float(r["response"])]) for r in rows("larger_responses") if r["solved"] == "True"]
    assert len(gaps) > 30 and max(gaps) < .007 and "within .007" in SUPPLEMENT
