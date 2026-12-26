"""The exact zero-response derivative: against the closed form, against certified cells, and where a sign claim fails."""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest
from numpy.linalg import solve

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_certificate as base  # noqa: E402

from weaponized.game import response_design as rd  # noqa: E402
from weaponized.game.weak_response import MONOMIALS as MON, Weak, baseline  # noqa: E402

OUT = ROOT / "outputs/scenario"


@pytest.mark.parametrize("change", [{}, dict(q=("0", "0")), dict(q=("2/5", "1/10"), damage=("5", "1/3")), dict(cost=("3/2", "2"), discount=("1/20", "1/2"), kappa=("1/4", "1"))])
def test_closed_form_equals_the_linear_solve(change):
    w = Weak(baseline(**change))
    for i in range(2):
        assert w.formula(i) == w.parts(i)[2]                       # exact rationals
    if change == dict(q=("0", "0")):
        p, m = w.p, 1 - w.rest[0]
        simple = -p["a"][0] * m / p["cost"][0] * (2 * w.rest[0] + p["kappa"][0] * p["growth"][0] / ((p["discount"][0] + p["kappa"][0]) * (p["discount"][0] + p["growth"][0] + p["delta"][0])))
        assert w.long_run(0, 0) == simple


COUPLED = dict(h=("3/5", "9/10"), q=("3/10", "1/2"), kappa=("1/5", "9/10"), discount=("1/10", "3/10"))


@pytest.mark.parametrize("change", [{}, COUPLED])
def test_first_order_solution_satisfies_the_full_linearized_game(change):
    """Written from the value equations alone. The old closed form and the old linear solve both dropped the rival's
    policy change and so agreed with each other. This check does not use either."""
    from weaponized.game.weak_response import ONE, UNIT, add, at, diff, mul, scale
    w = Weak(baseline(**change))
    p = w.p
    for i in range(2):
        j = 1 - i
        P, R = w.push[i], w.cross[i]
        # invert the two first-order conditions k u - q u_rival = a m + kappa dV/ds for the policy changes
        own, rival = w._policy(i, P, R)
        assert add(scale(own, p["cost"][i]), scale(rival, -p["q"][i])) == scale(P, p["kappa"][i])
        assert add(scale(rival, p["cost"][j]), scale(own, -p["q"][j])) == scale(R, p["kappa"][j])
        # derivative in s_i (or s_j) of rho W = pi_u(rival) du_rival + F.grad W + g m_i s_i dV/dr_i
        for x, y, shift in ((i, P, rival), (j, R, own)):
            z = 1 - x
            gain = add(scale(w.u[x], p["q"][x]), scale(w.m[z], -p["damage"][x]), scale(diff(w.V[x], 2 + z), p["kappa"][z]))
            assert not diff(gain, 2 + x)
            push = {UNIT[2 + i]: Q(1)}
            source = add(mul(gain, shift), scale(mul(mul(w.m[i], push), diff(w.V[x], i)), p["growth"][i]))
            right = add(diff(source, 2 + x), *[scale(mul(w.drift[l], diff(y, l)), Q(1)) for l in range(4)], scale(y, -p["kappa"][x]))
            assert add(scale(y, p["discount"][x]), scale(right, Q(-1))) == {}
        assert ONE in MON and at(P, w.rest)
        assert (w.formula(i) == w.superseded_formula(i)) == (p["q"][j] * p["h"][i] == 0)


@pytest.mark.parametrize("change, expected", [({}, (-0.48867809581347, -0.48638513540217))])
def test_total_matches_a_nonlinear_solution_of_the_game(change, expected):
    """Values from an independent high-order solution of the full value equations, differentiated numerically in the response."""
    w = Weak(baseline(**change))
    assert [float(w.long_run(i, i)) for i in range(2)] == pytest.approx(expected, abs=1e-12)


def test_values_solve_the_zero_response_equation():
    """Independent check: discounted payoff along the explicit path."""
    w = Weak(baseline())
    g, d = np.array([.12, .10]), np.array([.08, .07])
    t = np.linspace(0, 80, 160001)
    z0 = np.array([.25, .4, .1, .3])
    r = [g[i] / (g[i] + d[i]) + (z0[i] - g[i] / (g[i] + d[i])) * np.exp(-(g[i] + d[i]) * t) for i in range(2)]
    u = [(.8 * (1 - r[i]) + .15 * .8 * (1 - r[1 - i])) / (1 - .15**2) for i in range(2)]
    s = np.empty((2, len(t)))
    s[:, 0] = z0[2:]
    h = t[1] - t[0]
    for i in range(2):
        for n in range(len(t) - 1):
            s[i, n + 1] = s[i, n] * np.exp(-.5 * h) + (u[i][n] + u[i][n + 1]) / 2 * (1 - np.exp(-.5 * h))
    from weaponized.game.weak_response import at
    for i in range(2):
        j = 1 - i
        flow = .8 * u[i] * (1 - r[i]) - .5 * u[j] * (1 - r[j]) - u[i]**2 / 2 - .025 * s[j]**2 + .2 * r[j] + .15 * u[i] * u[j]
        assert np.trapezoid(np.exp(-.2 * t) * flow, t) == pytest.approx(float(at(w.V[i], [Q(x) for x in z0])), abs=2e-6)


def test_derivative_agrees_with_the_certified_branch():
    """A certified cell near zero, by numerical differentiation of its policy in the response."""
    cells = base.load(ROOT / "certificates/response_square.json.gz")["certificates"]
    cell = next(c for c in cells if all(abs(Q(c["tile"][k])) <= Q(c["tile"][2]) for k in (0, 1)))
    w = Weak(baseline())
    A = np.array([float(x) for x in cell["center"]]) if not isinstance(cell["center"][0], str) else np.array([float(Q(x)) for x in cell["center"]])
    R, E = np.array([float(Q(x)) for x in cell["radii"]]), np.array(cell["exponents"])
    V = np.array([[int(x) for x in row] for row in cell["value"]], float) / base.UNIT
    mid, width = [float(Q(x)) for x in cell["parameters"]["beta"]], [float(Q(cell["moves"][j]["beta"][j])) for j in range(2)]
    z = np.array([float(x) for x in w.rest])

    def action(beta):
        x = np.r_[(z - A) / R, (np.array(beta) - mid) / width]
        dv = [sum(V[i] * E[:, 2 + i] * np.prod(np.where(E - np.eye(6, dtype=int)[2 + i] >= 0, x**np.maximum(E - np.eye(6, dtype=int)[2 + i], 0), 0), axis=1)) / R[2 + i] for i in range(2)]
        return solve([[1, -.15], [-.15, 1]], .8 * (1 - z[:2]) + .5 * np.array(dv))
    slope = (action([1e-3, 0]) - action([-1e-3, 0])) / 2e-3
    assert slope[0] == pytest.approx(float(w.action_slope(0, 0, w.rest)), abs=2e-4) and slope[1] == pytest.approx(float(w.action_slope(1, 0, w.rest)), abs=2e-4)


def test_restraint_can_reverse_but_total_leverage_still_falls():
    w = Weak(baseline(q=("2/5",) * 2, damage=("5",) * 2, cost=("3/2",) * 2))
    assert w.interior(((Q(1, 4), Q(3, 4)),) * 2)
    for i in range(2):
        assert w.parts(i)[2] > 0 > w.long_run(i, i)
        assert w.action_slope(i, i, (Q(1, 4), Q(1, 4), Q(0), Q(0))) > 0


def test_discounted_bound_holds_away_from_the_saved_cases():
    rng = np.random.default_rng(3)
    for _ in range(12):
        beta, u, g, delta, rho, r0 = rng.uniform([.1, .2, .05, .03, .05, .02], [3, 1, .3, .2, .4, .8])
        h = 1e-3
        up, down = (rd.discounted_leverage(u * np.exp(e), beta, g, delta, rho, r0) for e in (h, -h))
        assert 1 - np.log(up / down) / (2 * h) <= rd.undone(beta * u, g, delta, rho) + 1e-4


def test_registered_directions_are_all_reported():
    a = json.loads((OUT / "parameter_directions/analysis.json").read_text())
    rows = list(csv.DictReader((OUT / "parameter_directions/cases.csv").open()))
    assert len(rows) == 52 and max(float(r["residual"]) for r in rows) < 1e-8
    assert all(c["cases"] == 52 and c["holds"] + len(c["fails"]) == 52 for c in a["claims"].values())


def random_game(rng):
    f = lambda lo, hi: Q(int(rng.integers(1, 61)), 60) * (Q(hi) - Q(lo)) + Q(lo)
    return baseline(a=(f(0, 2), f(0, 2)), damage=(f(0, 12), f(0, 6)), cost=(f("1/2", 2), f("1/2", 2)), q=(f(0, 1), f(0, 1)), h=(f(0, 2), f(0, 2)), growth=(f(0, 1), f(0, 1)),
                    delta=(f(0, 1), f(0, 1)), kappa=(f(0, 2), f(0, 2)), discount=(f(0, 1), f(0, 1)))


def test_sign_rule_is_exact_and_a_turn_needs_harm_beyond_three_times_the_gain():
    rng, turned, seen = np.random.default_rng(5), 0, 0
    while seen < 250:
        p = random_game(rng)
        if p["cost"][0] * p["cost"][1] <= p["q"][0] * p["q"][1]:
            continue
        w = Weak(p)
        if w.existence_gap() <= 0:
            continue
        seen += 1
        rule = w.sign_rule(0)
        assert rule["total"] == sum(w.parts(0))                                                   # rational equality
        assert (rule["total"] > 0) == (p["damage"][0] > rule["turning_damage"]) and 0 <= rule["amplify"] < Q(1, 3) and rule["patience"] < 1
        u, m = w.rest[2:], [1 - x for x in w.rest[:2]]
        simple = p["damage"][0] * u[1] * m[1] + p["h"][0] * u[1]**2
        if rule["total"] > 0 and rule["net_cost_to_rival"] >= 0:
            turned += 1
            assert (1 + rule["amplify"]) * rule["harm_flow"] > 3 * rule["gain_flow"] and simple > Q(9, 4) * rule["gain_flow"]
    assert turned > 10


def test_turning_point_without_the_rivals_interaction_has_the_printed_form():
    p = baseline(q=("0", "4/5"), h=("0", "1/20"), growth=("3/10", "1/20"), delta=("3/50", "3/20"), damage=("1", "1/2"))
    w = Weak(p)
    m, rule = [1 - x for x in w.rest[:2]], w.sign_rule(0)
    assert rule["turning_damage"] / p["a"][0] == m[0] / m[1] * p["cost"][1] / p["q"][1] * (1 + 2 / rule["patience"])


def test_turning_table_and_paper_agree():
    table = {r["case"]: r for r in csv.DictReader((OUT / "weak_response/turning.csv").open())}
    tex, supplement = ((ROOT / f"manuscript/{name}.tex").read_text() for name in ("revised_paper", "revised_supplement"))
    value = lambda name, key: float(table[name][key])
    assert round(value("baseline", "turning_harm_over_gain")) == 53 and round(value("complementarity .4", "turning_harm_over_gain")) == 27
    printed = [value(n, "turning_harm_over_gain") for n in ("harm twice the gain", "baseline pipeline speeds", "baseline with complementarity .4 and harm 30", "little gain and strong retaliation")]
    show = lambda v: f"${v:.1f}$" if v < 10 else f"${v:.0f}$"
    assert "once $d_1/a_1$ exceeds " + ", ".join(map(show, printed[:3])) + f" and {show(printed[3])}. At the baseline that takes 53, and 27 with $q_i=.4$" in supplement
    name = "harm twice the gain"
    assert value(name, "harm") == 2 * value(name, "gain") and round(value(name, "turning_harm_over_gain"), 1) == 1.2 and f"$+{value(name, 'effect_on_own_leverage'):.3f}$".replace("0.", ".") in tex
    assert value(name, "certified_rise_per_unit_at_least") >= .074 and value(name, "certified_up_to_response") == .005
    w = Weak(baseline())
    for i, printed in enumerate((".72", ".65")):
        u, m = w.rest[2:], [1 - x for x in w.rest[:2]]
        assert f"{float((w.p['damage'][i] * u[1-i] * m[1-i] + w.p['h'][i] * u[1-i]**2) / (w.p['a'][i] * u[i] * m[i])):.2f}"[1:] == printed
    assert "At the baseline the ratio is .72 for the U.S. and .65 for China" in tex
