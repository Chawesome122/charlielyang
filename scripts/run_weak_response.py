"""Exact weak-response decomposition at the baseline, its sensitivity to primitives, and backfire thresholds."""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from weaponized.game import response_design as rd  # noqa: E402
from weaponized.game.weak_response import Weak, at, baseline, diff  # noqa: E402

OUT = ROOT / "outputs/scenario/weak_response"
CHANGES = [("baseline", {}), ("cost 1.5", dict(cost=("3/2",) * 2)), ("harm 0", dict(damage=("0",) * 2)), ("harm 1", dict(damage=("1",) * 2)),
           ("complementarity 0", dict(q=("0",) * 2)), ("complementarity 0.4", dict(q=("2/5",) * 2)), ("discount .05", dict(discount=("1/20",) * 2)),
           ("discount .5", dict(discount=("1/2",) * 2)), ("adjustment .25", dict(kappa=("1/4",) * 2)), ("adjustment 1", dict(kappa=("1",) * 2)),
           ("depreciation halved", dict(delta=("1/25", "7/200"))), ("depreciation x1.5", dict(delta=("3/25", "21/200"))),
           ("counterexample: complementarity .4, harm 5, cost 1.5", dict(q=("2/5",) * 2, damage=("5",) * 2, cost=("3/2",) * 2))]


HALF, SMALL = Q(1, 2), Q(1, 20)
# Parameters at which the sign turns: Examples 1 to 4 of the paper after the first two rows. Names match certificates/reversal.json.
TURNS = [("baseline", {}), ("complementarity .4", dict(q=("2/5",) * 2)),
         ("harm twice the gain", dict(a=(HALF, HALF), damage=("1", HALF), q=(SMALL, "4/5"), growth=("3/10", SMALL), delta=("3/50", "3/20"), kappa=("1", "1"), discount=(SMALL, "1/5"))),
         ("baseline pipeline speeds", dict(a=("3/5", "2/5"), damage=("2", HALF), q=(SMALL, "3/4"), growth=("6/25", SMALL), delta=("3/50", "1/10"), discount=("1/10", "1/5"))),
         ("baseline with complementarity .4 and harm 30", dict(q=("2/5", "2/5"), damage=("30", HALF))),
         ("little gain and strong retaliation", dict(a=("1/5", "3/10"), damage=("4/5", "1/10"), q=("0", "3/5"), growth=("3/10", SMALL), delta=(SMALL, "1/10"), discount=(SMALL, "3/10")))]


def own_shift(w):
    """Change of the first restriction at rest per unit of its target's response."""
    return w.action_slope(0, 0, w.rest) + at(diff(w.u[0], 0), w.rest) * w.rest[0] * (1 - w.rest[0]) * w.rest[2]


def turning():
    """Exact sign rule in the first country's leverage, and the certificate for exact equilibria on the other side."""
    sys.path.insert(0, str(ROOT / "certificates"))
    from verify_reversal import NAMES as KEYS, certify
    cases = {c["name"]: c for c in json.loads((ROOT / "certificates/reversal.json").read_text())["cases"]}
    names = dict(d="damage", k="cost", g="growth", delta="delta", kappa="kappa", rho="discount")
    rows = []
    for name, change in TURNS:
        p = baseline(**change)
        w = Weak(p)
        rule, gap = w.sign_rule(0), w.existence_gap()
        if rule["total"] != sum(w.parts(0)) or gap <= 0:
            raise ValueError("the sign rule disagrees with the linear solution")
        r, u = w.rest[:2], w.rest[2:]
        flows = lambda harm: (harm * u[1] * (1 - r[1]) + p["h"][0] * u[1] ** 2) / rule["gain_flow"]      # left side of Corollary 1 over the gain
        ends = [Weak(p | dict(damage=(Q(x), p["damage"][1]))) for x in (0, 1)]                            # all three slopes are affine in the harm
        zero = lambda f: f(ends[0]) / (f(ends[0]) - f(ends[1]))
        wants, more = zero(lambda e: at(diff(e.V[0], 0), e.rest)), zero(lambda e: own_shift(e))
        moved = [w.action_slope(i, 0, w.rest) + at(diff(w.u[i], 0), w.rest) * r[0] * (1 - r[0]) * u[0] for i in (0, 1)]      # at the new rest state
        row = dict(case=name, effect_on_own_leverage=rule["total"], harm=p["damage"][0], gain=p["a"][0], harm_at_which_the_sign_turns=rule["turning_damage"], turning_harm_over_gain=rule["turning_damage"] / p["a"][0],
                   harm_flow_over_gain_flow=rule["harm_flow"] / rule["gain_flow"], loss_over_gain=flows(p["damage"][0]), loss_over_gain_where_the_sign_turns=flows(rule["turning_damage"]), loss_over_gain_where_a_stronger_target_is_wanted=flows(wants), loss_over_gain_where_own_restriction_rises=flows(more), own_value_slope_in_target_capability=at(diff(w.V[0], 0), w.rest), effect_on_own_restriction=moved[0], effect_on_rival_restriction=moved[1], marginal_effect_of_own_restriction_on_rival=at(w.G[1], w.rest), existence_gap=gap, certified_up_to_response="", certified_rise_per_unit_at_least="", certified_least_action="", certified_largest_action="")
        if name in cases:
            c = cases[name]
            if any(tuple(Q(x) for x in c["primitives"][x_]) != tuple(p[names.get(x_, x_)]) for x_ in KEYS):
                raise ValueError("the certificate is for other parameters")
            found = certify(c)
            row |= dict(certified_up_to_response=Q(c["top_response"]), certified_rise_per_unit_at_least=found["slope_at_least"], certified_least_action=found["least_action"], certified_largest_action=found["largest_action"])
        rows.append(row)
    write("turning", rows)
    return rows


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{float(v):.8g}" if isinstance(v, (float, Q)) else v for k, v in r.items()} for r in rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, agree = [], True
    for name, change in CHANGES:
        w = Weak(baseline(**change))
        gap = [w.kept(0, j) - w.kept(1, j) for j in range(2)]
        for i, actor in enumerate(("us", "china")):
            direct, reaction, restraint = w.parts(i)
            agree &= restraint == w.formula(i)
            total = direct + reaction + restraint
            foresight, reply, passed = w.formula_parts(i)
            rows.append(dict(case=name, actor=actor, interior_on_box=w.interior(((Q(1, 4), Q(3, 4)),) * 2), direct=direct, reaction=reaction, restraint_in_advance=restraint, total=total,
                             own_withdrawal_share=(reaction + restraint) / total, start_action_slope=w.action_slope(i, i, (Q(1, 4), Q(1, 4), Q(0), Q(0))), effect_of_rival_target_response=w.long_run(i, 1 - i), share_kept=w.kept(i, i), slope_of_tie_line=-gap[0] / gap[1],
                             foresight_about_target=foresight, rival_reply_to_pipeline=reply, rival_change_passed_on=passed, superseded_restraint=w.superseded_formula(i)))
    write("decomposition", rows)
    p, limits = baseline(), []
    for i, actor in enumerate(("us", "china")):
        g, d, rho = (float(p[k][i]) for k in ("growth", "delta", "discount"))
        limits.append(dict(actor=actor, long_run_threshold=rd.threshold(g, d), discounted_threshold_lower_bound=rd.threshold(g, d, rho), undone_long_run=rd.undone(.7, g, d), undone_discounted_most=rd.undone(.7, g, d, rho)))
    write("backfire", limits)
    turns = turning()
    b = [r for r in rows if r["case"] == "baseline"]
    result = dict(classification="hypothetical_scenario", passed=agree and all(r["total"] < 0 for r in rows) and all((r["effect_on_own_leverage"] > 0) == (r["harm"] > r["harm_at_which_the_sign_turns"]) == (r["own_value_slope_in_target_capability"] > 0) == (r["effect_on_own_restriction"] > 0) == (r["effect_on_rival_restriction"] > 0) for r in turns), closed_form_equals_linear_solution=agree, order="first order in the responses, exact rationals",
                  baseline_total=[float(r["total"]) for r in b], largest_change_from_the_superseded_formula=max(abs(float(r["restraint_in_advance"] - r["superseded_restraint"])) for r in rows),
                  baseline_own_withdrawal_share=[float(r["own_withdrawal_share"]) for r in b], tie_slope_at_zero=float(b[0]["slope_of_tie_line"]),
                  restraint_positive_cases=[[r["case"], r["actor"]] for r in rows if r["restraint_in_advance"] > 0], exact_equilibria_in_which_a_stronger_response_raises_leverage=[r["case"] for r in turns if r["certified_up_to_response"] != ""], parameters_empirical=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in rows:
        print([v if isinstance(v, (str, bool)) else round(float(v), 4) for v in r.values()])


if __name__ == "__main__":
    main()
