"""Corollary 2, the worked example of Section 6, the part of Theorem S3 that allows promotion, and the split at an upper limit."""

import csv
import random
import re
import sys
from fractions import Fraction as Q
from math import log
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from run_retaliation_reading import WORKED  # noqa: E402
from weaponized.game.retaliation_reading import Proportional, payoff, payoff_with_a_norm, steered_to  # noqa: E402
from weaponized.game.uncoupled import Side, leaving_response, rest_state  # noqa: E402
from weaponized.game.weak_response import Weak, at, baseline, diff  # noqa: E402

PAPER = (ROOT / "manuscript/revised_paper.tex").read_text()
SUPPLEMENT = (ROOT / "manuscript/revised_supplement.tex").read_text()
rnd = random.Random(27)


def pick(low, high):
    return Q(rnd.randint(round(100 * low), round(100 * high)), 100)


def game(q0=None, h0=None):
    while True:
        two = lambda low, high: (pick(low, high), pick(low, high))
        p = dict(growth=two(.05, .6), delta=two(.05, .6), kappa=two(.2, 2), discount=two(.02, 1), a=two(.05, 1), damage=two(0, 30), cost=two(.6, 2), h=two(0, .5), b=two(0, 1), q=two(.05, .8))
        if q0 is not None:
            p["q"] = (Q(q0), p["q"][1])
        if h0 is not None:
            p["h"] = (Q(h0), p["h"][1])
        if p["cost"][0] * p["cost"][1] > p["q"][0] * p["q"][1]:
            w = Weak(p)
            if max(w.rest[2:]) < 1 and w.existence_gap() > 0:
                return p


def rows(name):
    return list(csv.DictReader((ROOT / f"outputs/scenario/retaliation_reading/{name}.csv").open()))


def test_the_two_ways_to_write_the_payoff_agree():
    for _ in range(200):
        c, t, theta, u, v, m, n, s, r = (pick(0, 2) for _ in range(9))
        p = game() | dict(cost=(c + t, Q(1)), q=(t * theta, Q(0)))
        assert payoff(p, 0, u, v, m, n, s, r, lam=t * theta**2) == payoff_with_a_norm(p, 0, c, t, theta, u, v, m, n, s, r)
        assert t * theta**2 * (c + t) >= (t * theta) ** 2                                   # lam >= q^2 / k


def test_values_at_zero_response_solve_the_changed_game():
    """Checked against the payoff itself and not against the program that solved for the values."""
    for _ in range(12):
        p, lam = game(), (pick(0, 1), pick(0, 1))
        w = Proportional(p, lam)
        for _ in range(3):
            z = [pick(0, 1) for _ in range(4)]
            u, m = [at(x, z) for x in w.u], [1 - z[0], 1 - z[1]]
            for i in range(2):
                j, k = 1 - i, [Q(0)] * 4
                flow = lambda x, y: payoff(p, i, x, y, m[i], m[j], z[2 + j], z[j], lam[i])
                drift = [p["growth"][x] * m[x] - p["delta"][x] * z[x] for x in range(2)] + [p["kappa"][x] * (u[x] - z[2 + x]) for x in range(2)]
                slope = [at(diff(w.V[i], x), z) for x in range(4)]
                assert p["discount"][i] * at(w.V[i], z) == flow(u[i], u[j]) + sum(a * b for a, b in zip(drift, slope))
                assert slope[2 + i] == 0
                h = Q(1, 7)                                                                 # the payoff is quadratic, so central differences are exact
                assert flow(u[i] + h, u[j]) == flow(u[i] - h, u[j])
                assert at(w.G[i], z) == (flow(u[i], u[j] + h) - flow(u[i], u[j] - h)) / (2 * h) + p["kappa"][j] * slope[2 + j]


def test_the_formula_holds_with_the_changed_marginal_effect_and_moves_as_stated():
    for _ in range(15):
        p, lam = game(), (pick(.05, 1), pick(.05, 1))
        plain, both = Weak(p), Proportional(p, lam)
        assert all(both.formula(i) == both.parts(i)[2] for i in range(2)) and both.sign_rule(0)["total"] == both.long_run(0, 0)
        assert Proportional(p, (lam[0], 0)).long_run(0, 0) > plain.long_run(0, 0) >= Proportional(p, (0, lam[1])).long_run(0, 0)
        assert both.rest == plain.rest and both.existence_gap() == plain.existence_gap()
        assert (at(diff(both.V[0], 0), both.rest) > 0) == (both.steered_to(0) < 0)


def test_a_reversal_needs_more_than_three_times_the_harm_over_the_norm():
    seen = 0
    for _ in range(400):
        p = game(q0=0, h0=0)
        theta = p["q"][1] / p["cost"][1]                                                     # smallest norm that gives this q_2: no other cost
        w = Weak(p)
        up = w.long_run(0, 0) > 0
        m = [1 - x for x in w.rest[:2]]
        seen += up
        assert not up or p["damage"][0] * m[1] > 3 / theta * p["a"][0] * m[0]
        phi = p["kappa"][0] * (p["growth"][0] + p["delta"][0]) / ((p["discount"][0] + p["kappa"][0]) * (p["discount"][0] + p["growth"][0] + p["delta"][0]))
        assert up == (steered_to(w, 0) < -2 * w.rest[2] / phi)                                # Supplement S4: room for promotion
    assert seen > 20


def test_worked_example():
    for d in (0, 2, 5, 10, 18, 20, 40):
        w = Weak(baseline(**(WORKED | dict(damage=(d, 1)))))
        direct, reaction, restraint = w.parts(0)
        assert (direct, reaction, restraint) == (Q(-1, 4), Q(-1, 4), Q(d - 2, 32)) and w.rest == [Q(1, 2), Q(1, 2), Q(1, 2), Q(3, 4)] and at(w.G[0], w.rest) == Q(-d, 2)
        assert (at(diff(w.V[0], 0), w.rest) > 0) == (d > 2) and (restraint + reaction > 0) == (d > 10) and (w.long_run(0, 0) > 0) == (d > 18)
    assert at(Weak(baseline(**WORKED)).G[1], w.rest) < 0
    assert {r["quantity"]: r["exact"] for r in rows("worked_example")} == {"direct": "-1/4", "reaction": "-1/4", "restraint": "9/16", "total": "1/16", "harm_at_which_it_wants_a_stronger_target": "2",
                                                                           "harm_at_which_it_restricts_more": "10", "harm_at_which_it_has_more_leverage": "18"}
    assert "wants a stronger target if $d_1>2$, restricts more in response if $d_1>10$, and has more leverage if $d_1>18$" in PAPER and "\\frac{d_1-2}{32}" in PAPER


def test_printed_effects_under_the_reading_by_proportion():
    full = [r for r in rows("readings") if r["reading"] != "printed payoff" and r["example"] != "Worked example"]
    text = [f"${float(r['effect_on_log_leverage']):+.3f}$".replace("0.", ".") for r in full]
    assert ", ".join(text[:4]) + " and " + text[4] in PAPER


def test_printed_room_for_promotion():
    room = {r["example"]: r for r in rows("promotion")}
    s = [float(room[f"Example {k}"]["steered_to"]) for k in (1, 2, 3, 4)]
    assert [f"{s[0]:.2f}", f"{s[1]:.2f}", f"{s[2]:.1f}", f"{s[3]:.2f}"] == ["-0.51", "-0.90", "-5.2", "-0.29"]
    assert "$-.51$, $-.90$, $-5.2$ and $-.29$ in Examples 1 to 4" in SUPPLEMENT and "above .51, .90 and .29 in Examples 1, 2 and 4" in PAPER and "above 5.2 in Example 3" in PAPER
    ratio = [-float(room[f"Example {k}"]["over_restriction_in_use"]) for k in (1, 2, 3, 4)]
    assert 4.8 < min(ratio) and max(ratio) < 10.3 and "5 to 10 times the restriction in use" in SUPPLEMENT


def test_two_solutions_that_steer_inward_steer_inward_on_average():
    """The step that Theorem S3(a) rests on: the right side is quadratic in p, and its difference is the derivative at the mean."""
    for _ in range(50):
        c, base, s, p, q = (pick(-2, 2) for _ in range(5))
        f = lambda x: (base - s) * x + c * x * x / 2
        level = lambda x: base + c * x
        assert f(q) - f(p) == (level((p + q) / 2) - s) * (q - p) and level((p + q) / 2) == (level(p) + level(q)) / 2


def test_split_of_the_loss_when_the_restriction_leaves_its_limit():
    p = Side(gain=3., cost=1., growth=1., depreciation=1., pipeline=1., discount=1.)
    top = leaving_response(p)
    lacks = lambda b: 1 - float(rest_state(p.at(b))["capability"])
    acts = lambda b: float(rest_state(p.at(b))["action"])
    assert f"{top:.3f}" == "0.505"
    for low, high, share in ((.05, .10, 0.), (.05, .515, .024), (.05, 3., .53)):
        whole = log(lacks(low) * acts(low) / lacks(high) / acts(high))
        assert abs(-log(acts(high)) / whole - share) < .005
        if high > top:
            below = log(lacks(top) / lacks(high)) - log(acts(high))
            assert abs(log(lacks(low) / lacks(top)) + below - whole) < 1e-9 and -log(acts(high)) > below / 2
    assert "explains none of the loss, between .05 and .515 it explains 2.4\\%, and between .05 and 3 it explains 53\\%" in PAPER


def test_every_claim_of_reversal_is_tied_to_the_family():
    flat = re.sub(r"\s+", " ", PAPER)
    assert "every statement that leverage rises is conditional on the family that we follow" in flat
    assert "the result holds along one family of equilibria" in flat[flat.index("begin{abstract}"):flat.index("end{abstract}")]


def test_the_two_terms_together_can_undo_a_reversal():
    """Found by an internal checker. Their own term helps the controller's reversal, the rival's works against it."""
    f = lambda *x: tuple(Q(v) for v in x)
    p = dict(a=f(".0424", ".0285"), damage=f(".0162", "11.6505"), q=f(".094", "4.2558"), growth=f(".5863", ".4218"), delta=f("2.3045", "1.0176"), kappa=f(".5043", ".806"), discount=f(".1621", ".0135"),
             cost=f(".8649", ".6089"), h=f(".0523", ".0371"), b=f("0", "0"))
    lam = tuple(p["q"][i] ** 2 / p["cost"][i] for i in range(2))
    effect = [Proportional(p, x).long_run(0, 0) for x in ((0, 0), lam, (lam[0], 0), (0, lam[1]))]
    assert Weak(p).existence_gap() > 0 and effect[1] < 0 < effect[0] < effect[2] and effect[3] < effect[0]


def test_three_times_the_gain_is_the_least_loss_without_pipeline_damage():
    seen = 0
    for _ in range(400):
        p = game(h0=0)
        w = Weak(p)
        m, u = [1 - x for x in w.rest[:2]], w.rest[2:]
        if w.long_run(0, 0) > 0:
            seen += 1
            assert p["damage"][0] * u[1] * m[1] > 3 * p["a"][0] * u[0] * m[0]
    assert seen > 20
    near = lambda a, rho, kappa, d: dict(a=(Q(1), a), damage=(d, Q(3)), q=(Q(0), Q(95, 100)), growth=(Q(5), Q(1, 100)), delta=(Q(5), Q(1)), kappa=(kappa, Q(1)), discount=(rho, Q(1, 5)), cost=(Q(1), Q(1)), h=(Q(0), Q(0)), b=(Q(0), Q(0)))
    for p, bound in ((near(Q(1, 100), Q(1, 100), Q(200), Q(18, 10)), 3.46), (near(Q(1, 10**5), Q(1, 10**4), Q(10**5), Q(16, 10)), 3.08)):
        w = Weak(p)
        m, u = [1 - x for x in w.rest[:2]], w.rest[2:]
        ratio = p["damage"][0] * u[1] * m[1] / (p["a"][0] * u[0] * m[0])
        assert w.existence_gap() > 0 and max(u) < 1 and w.long_run(0, 0) > 0 and 3 < ratio < bound
    assert "the ratio is 3.46 and the derivative $+.096$" in PAPER and f"{float(Weak(near(Q(1, 100), Q(1, 100), Q(200), Q(18, 10))).long_run(0, 0)):.3f}" == "0.096"


def test_restraint_is_worth_more_in_every_year():
    """Why the second equilibrium survives a last date in continuous time. Pipeline damage would add to the gap."""
    from math import exp
    g, d = (.12, .10), (.08, .07)
    low = [9., 9.]
    for n in range(4001):
        m = [1 - g[i] / (g[i] + d[i]) - (.25 - g[i] / (g[i] + d[i])) * exp(-(g[i] + d[i]) * n / 20) for i in range(2)]
        low = [min(low[i], .5 * .8 * m[1 - i] ** 2 - .32 * m[i] ** 2) for i in range(2)]
    assert .016 < low[0] < .017 and .008 < low[1] < .009 and "at least .016 and .008" in PAPER
