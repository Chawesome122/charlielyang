"""Exact weak-response decomposition at the baseline, its sensitivity to primitives, and backfire thresholds."""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from weaponized.game import response_design as rd  # noqa: E402
from weaponized.game.weak_response import Weak, baseline  # noqa: E402

OUT = ROOT / "outputs/scenario/weak_response"
CHANGES = [("baseline", {}), ("cost 1.5", dict(cost=("3/2",) * 2)), ("harm 0", dict(damage=("0",) * 2)), ("harm 1", dict(damage=("1",) * 2)),
           ("complementarity 0", dict(q=("0",) * 2)), ("complementarity 0.4", dict(q=("2/5",) * 2)), ("discount .05", dict(discount=("1/20",) * 2)),
           ("discount .5", dict(discount=("1/2",) * 2)), ("adjustment .25", dict(kappa=("1/4",) * 2)), ("adjustment 1", dict(kappa=("1",) * 2)),
           ("depreciation halved", dict(delta=("1/25", "7/200"))), ("depreciation x1.5", dict(delta=("3/25", "21/200"))),
           ("counterexample: complementarity .4, harm 5, cost 1.5", dict(q=("2/5",) * 2, damage=("5",) * 2, cost=("3/2",) * 2))]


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
    b = [r for r in rows if r["case"] == "baseline"]
    result = dict(classification="hypothetical_scenario", passed=agree and all(r["total"] < 0 for r in rows), closed_form_equals_linear_solution=agree, order="first order in the responses, exact rationals",
                  baseline_total=[float(r["total"]) for r in b], largest_change_from_the_superseded_formula=max(abs(float(r["restraint_in_advance"] - r["superseded_restraint"])) for r in rows),
                  baseline_own_withdrawal_share=[float(r["own_withdrawal_share"]) for r in b], tie_slope_at_zero=float(b[0]["slope_of_tie_line"]),
                  restraint_positive_cases=[[r["case"], r["actor"]] for r in rows if r["restraint_in_advance"] > 0], parameters_empirical=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in rows:
        print([v if isinstance(v, (str, bool)) else round(float(v), 4) for v in r.values()])


if __name__ == "__main__":
    main()
