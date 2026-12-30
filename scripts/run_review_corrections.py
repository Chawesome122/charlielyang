"""Two constructions that an outside AI review refuted on December 28, 2026, their repairs, and the step behind Theorem S4(b).

restraint_failure.csv   the refuted rule for mutual restraint: gain of the deviation at the reviewer's state, by period length
restraint_states.csv    the corrected rule: largest gain on a grid of states of the whole square of capabilities, by period length
restraint_edge.csv      states just outside the set where one target lacks nothing: changing the inequality alone is not enough at a given period
affine.csv              the affine function behind the small jumps: coefficients, or the equation without a solution
small_jumps.csv         excess of one period's best deviation over the value, divided by the period squared
backward_step.csv       how one backward period of a game with a last date acts on values (power series)

Hypothetical parameters. The proofs are written, in Appendix A of the paper and Supplement S4. Nothing here is a certificate.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from run_many_equilibria import games  # noqa: E402
from run_retaliation_reading import WORKED  # noqa: E402
from weaponized.game.backward_step import Step  # noqa: E402
from weaponized.game.mutual_restraint import Restraint, boundary_state  # noqa: E402
from weaponized.game.small_jumps import Jump, Resonance, affine  # noqa: E402

OUT = ROOT / "outputs/scenario/review_corrections"
SIDES = ("us", "china")
BASE = dict(a=(Q(4, 5),) * 2, d=(Q(1, 2),) * 2, k=(Q(1),) * 2, q=(Q(3, 20),) * 2, g=(Q(3, 25), Q(1, 10)), delta=(Q(2, 25), Q(7, 100)), kappa=(Q(1, 2),) * 2, rho=(Q(1, 5),) * 2)
HAND = dict(a=(Q(1),) * 2, d=(Q(20), Q(1)), k=(Q(1),) * 2, q=(Q(0), Q(1, 2)), g=(Q(1, 2),) * 2, delta=(Q(1, 2),) * 2, kappa=(Q(1),) * 2, rho=(Q(1),) * 2)
STEP = dict(damage_to_controller=0., response=.002, capability_radius=.02)
RADII = {"Baseline": 2., "Example 1": 3., "Example 2": 4., "Example 4": 3.}


def failure(tau):
    game = Restraint()
    state = (boundary_state(game)[1], Q(0))
    return dict(period=tau, target_lacks_us=float(state[0]), target_lacks_china=0., in_refuted_set=game.in_set(state, "original"), in_refuted_set_a_moment_later=game.in_set(game.later([float(x) for x in state], tau), "original"),
                gain_of_us_under_refuted_rule=game.best_gain(0, state, "original", tau), in_corrected_set=game.in_set(state, "corrected"), gain_of_us_under_corrected_rule=game.best_gain(0, state, "corrected", tau))


def states(job):
    rule, tau, cells = job
    game, rows = Restraint(), []
    grid = [n / cells for n in range(cells + 1)]
    for one in grid:
        for two in grid:
            rows.append((game.in_set((one, two), rule), max(game.best_gain(i, (one, two), rule, tau) for i in (0, 1)), one, two))
    inside, outside = [r for r in rows if r[0]], [r for r in rows if not r[0]]
    return dict(rule=rule, period=tau, states=len(rows), states_with_restraint=len(inside), largest_gain_where_both_refrain=max(r[1] for r in inside), largest_gain_elsewhere=max(r[1] for r in outside))


def edge(job):
    rule, beyond, tau = job
    game, value = Restraint(), None
    value = game.gap if rule == "corrected" else game.margin
    low, high = 0., 1.
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if value(0, (mid, 0.)) > 0 else (low, mid)
    state = high + beyond, 0.
    return dict(rule=rule, distance_outside_the_set=beyond, period=tau, in_set=game.in_set(state, rule), gain_of_us=game.best_gain(0, state, rule, tau))


def solvable():
    rows = []
    cases = [("Baseline", BASE), ("Hand example, harm 20", HAND)]
    names = dict(damage="d", cost="k", growth="g", discount="rho")
    for name, game in games():
        if name != "Baseline":
            cases.append((name, {names.get(k, k): tuple(Q(str(x)) for x in v) for k, v in game.items() if k not in ("h", "b")}))
    for name, p in cases:
        try:
            S, b, c = affine(p)
            rows.append(dict(case=name, solvable=True, level=float(S), slope_1=float(b[0]), slope_2=float(b[1]), c_1=float(c[0]), c_2=float(c[1]), without_solution=""))
        except Resonance as why:
            rows.append(dict(case=name, solvable=False, level="", slope_1="", slope_2="", c_1="", c_2="", without_solution=str(why)))
    return rows


def jump(eps):
    J, rows = Jump(BASE, eps), []
    for tau in (.2, .1, .05, .025):
        above, _ = J.one_period(tau)
        rows.append(dict(size_at_the_jump=eps, period=tau, largest_excess=above, excess_over_period_squared=above / tau ** 2, drop_of_us_restriction=float(J.rule(J.S - 1e-9)[0] - J.rule(J.S + 1e-9)[0]),
                         rule_at_rest_us=float(J.rule(J.u[0])[0]), static_us=float(J.u[0])))
    return rows


def step(job):
    name, tau = job
    game = {**dict(games())[name]}
    game["h"] = (0., game["h"][1])
    s = Step(game, STEP["response"], tau, radius=(STEP["capability_radius"], RADII[name]))
    rng, worst, wrong = np.random.default_rng(20261228), 0., 0.
    zero = np.zeros(s.shape)
    for _ in range(4):
        def draw():
            f = np.zeros(s.shape)
            f[:4, :8] = rng.normal(size=(4, 8)) / s.weight[:4, :8]
            return f * .01 / s.norm(s.dy(f))
        w, v = draw(), draw()
        worst = max(worst, s.norm(s.back(w, zero) - s.back(v, zero)) / s.norm(w - v))
        line = s.linear(w, w - v)
        wrong = max(wrong, s.norm((s.back(w + 1e-4 * (w - v), zero) - s.back(w - 1e-4 * (w - v), zero)) / 2e-4 - line) / s.norm(line))
    room = s.room(w)
    _, rows = s.run(round(30 / tau))
    r = np.array(rows)
    half = len(r) // 2
    return dict(case=name, period=tau, one_minus_discounting=1 - s.rho * tau, largest_ratio_of_differences=worst, error_of_the_linear_step=float(f"{wrong:.0e}"), pipeline_room=float(room["pipeline_room"]), room_needed=float(room["needed"]),
                largest_slope_in_pipeline=r[:, 0].max(), largest_slope_in_capability=r[:, 1].max(), change_by_one_more_period_at_15_years=r[half, 2] / tau, change_by_one_more_period_at_30_years=r[-1, 2] / tau,
                rate_per_period=(r[-1, 2] / r[half, 2]) ** (1 / (len(r) - 1 - half)))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    game = Restraint()
    with ProcessPoolExecutor(4) as pool:
        steps = pool.map(step, [(n, t) for n in RADII for t in (.1, .05)])
        grids = pool.map(states, [(rule, t, 20) for rule in ("original", "inclusive", "corrected") for t in (.2, .1, .05)])
        edges = pool.map(edge, [(rule, d, t) for rule in ("inclusive", "corrected") for d in (1e-3, 1e-4, 1e-5, 1e-6) for t in (.1, .01, .001)])
        jumps = pool.map(jump, (1e-4, 1e-3))
        failed = list(pool.map(failure, (.2, .1, .05, .025)))
        steps, grids, edges, jumps = list(steps), list(grids), list(edges), [r for rows in jumps for r in rows]
    solved = solvable()
    for name, rows in dict(restraint_failure=failed, restraint_states=grids, restraint_edge=edges, affine=solved, small_jumps=jumps, backward_step=steps).items():
        write(name, rows)
    state = (boundary_state(game)[1], Q(0))
    exact = game.damage(0, state)
    weak = [r for r in grids if r["rule"] == "corrected"]
    checks = dict(
        refuted_rule_fails=exact == Q(679, 260739) and min(r["gain_of_us_under_refuted_rule"] for r in failed) > .001 and abs(failed[-1]["gain_of_us_under_refuted_rule"] - float(exact)) < 2e-4,
        corrected_rule_holds_there=max(r["gain_of_us_under_corrected_rule"] for r in failed) < 1e-9,
        corrected_rule_gains_vanish_with_the_period=all(max(r["largest_gain_where_both_refrain"], r["largest_gain_elsewhere"]) < r["period"] for r in weak),
        inclusive_inequality_alone_fails_at_a_given_period=all(any(r["gain_of_us"] > .001 for r in edges if r["rule"] == "inclusive" and r["period"] == t) for t in (.1, .01)) and all(r["gain_of_us"] < 1e-9 for r in edges if r["rule"] == "inclusive" and r["period"] == .001 and r["distance_outside_the_set"] >= 1e-4),
        full_gap_repairs_it=all(not r["in_set"] and r["gain_of_us"] < 1e-9 for r in edges if r["rule"] == "corrected"),
        idle_side_always_prefers_restraint=all(game.gap(i, (Q(0), Q(0))) > 0 for i in (0, 1)),
        affine_function_missing_in_the_hand_example=[r["without_solution"] for r in solved if not r["solvable"]] == ["0 * c_1 = -1"],
        jumps_pay_no_deviation=max(r["excess_over_period_squared"] for r in jumps) < .1,
        differences_shrink=all(r["largest_ratio_of_differences"] <= r["one_minus_discounting"] + 1e-12 and r["pipeline_room"] > r["room_needed"] and r["error_of_the_linear_step"] < 1e-8 for r in steps))
    lowest = {SIDES[i]: str(game.gap(i, (Q(0), Q(0)))) for i in (0, 1)}
    result = dict(classification="hypothetical_scenario", parameters_empirical=False, computer_assisted_proof=False, specialist_review=False, passed=all(checks.values()), checks=checks,
                  limiting_gain_under_the_refuted_rule=str(exact), refuted_state_capability_us_target=float(1 - state[0]), values_at_capability_one_quarter=[float(game.gap(i, (Q(3, 4),) * 2)) for i in (0, 1)],
                  found_by="outside AI review of December 28, 2026, as reported by the user", least_gap_of_a_side_whose_target_lacks_nothing=lowest, backward_step=STEP | dict(pipeline_radii=RADII),
                  general_selection_among_equilibria_resolved=False,
                  not_claimed=["an exact equilibrium at a fixed period length: gains are at most of the order of the period", "small jumps at positive responses", "that double precision proves Theorem S4(b)"])
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in failed + grids + edges + solved + jumps + steps:
        print({k: round(v, 6) if isinstance(v, float) else v for k, v in r.items()})
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
