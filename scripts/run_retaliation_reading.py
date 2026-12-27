"""Exact first-order effects when retaliation is the cost of a disproportionate answer, the worked example, and how far
trade would have to be promoted for the family of Theorem 4 to be the only smooth one nearby. Hypothetical parameters."""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from run_weak_response import TURNS, own_shift  # noqa: E402
from weaponized.game.retaliation_reading import Proportional, steered_to  # noqa: E402
from weaponized.game.weak_response import Weak, at, baseline, diff  # noqa: E402

OUT = ROOT / "outputs/scenario/retaliation_reading"
NAMES = dict(zip([name for name, _ in TURNS], ("Baseline", None, "Example 1", "Example 2", "Example 3", "Example 4")))
HALF = ("1/2", "1/2")
WORKED = dict(a=("1", "1"), damage=("20", "1"), q=("0", "1/2"), growth=HALF, delta=HALF, kappa=("1", "1"), discount=("1", "1"), h=("0", "0"))


def loss_over_gain(w, lam=0):
    p, (r1, r2, u1, u2) = w.p, w.rest
    return (p["damage"][0] * u2 * (1 - r2) + (p["h"][0] + lam) * u2**2) / (p["a"][0] * u1 * (1 - r1))


def describe(name, reading, w, lam=(0, 0)):
    r, u = w.rest[:2], w.rest[2:]
    moved = [w.action_slope(i, 0, w.rest) + at(diff(w.u[i], 0), w.rest) * r[0] * (1 - r[0]) * u[0] for i in (0, 1)]
    return dict(example=name, reading=reading, lam_1=Q(lam[0]), lam_2=Q(lam[1]), loss_over_gain=loss_over_gain(w, lam[0]), effect_on_log_leverage=w.long_run(0, 0), effect_on_own_restriction=moved[0],
                effect_on_rival_restriction=moved[1], own_value_slope_in_target_capability=at(diff(w.V[0], 0), w.rest), effect_of_rival_restriction_on_1=at(w.G[0], w.rest),
                effect_of_rival_restriction_on_2=at(w.G[1], w.rest), restriction_1=u[0], steered_to=steered_to(w, 0), steered_to_over_restriction=steered_to(w, 0) / u[0])


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{float(v):.8g}" if isinstance(v, (float, Q)) else v for k, v in r.items()} for r in rows)


def thresholds(change):
    """Harm d_1 at which each slope is zero. All three are affine in it."""
    p = baseline(**change)
    ends = [Weak(p | dict(damage=(Q(x), p["damage"][1]))) for x in (0, 1)]
    zero = lambda f: f(ends[0]) / (f(ends[0]) - f(ends[1]))
    return dict(wants_a_stronger_target=zero(lambda w: at(diff(w.V[0], 0), w.rest)), restricts_more=zero(own_shift), has_more_leverage=zero(lambda w: w.long_run(0, 0)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, agree = [], True
    for name, change in [*((NAMES[n], c) for n, c in TURNS if NAMES[n]), ("Worked example", WORKED)]:
        p = baseline(**change)
        lam = tuple(p["q"][i] ** 2 / p["cost"][i] for i in range(2))          # the whole cost is that of departing from proportion
        full = Proportional(p, lam)
        agree &= all(full.formula(i) == full.parts(i)[2] for i in range(2)) and Weak(p).long_run(0, 0) == Proportional(p, (0, 0)).long_run(0, 0)
        agree &= full.sign_rule(0)["total"] == full.long_run(0, 0)
        rows += [describe(name, "printed payoff", Weak(p)), describe(name, "all cost is that of departing from proportion", full, lam)]
    write("readings", rows)
    # Theorem S3 needs h_1 = 0. How far below zero a restriction must be able to go before part (c) selects one equilibrium.
    room = []
    for name, change in [*((NAMES[n], c) for n, c in TURNS if NAMES[n]), ("Worked example", WORKED)]:
        w = Weak(baseline(**(change | dict(h=("0", baseline(**change)["h"][1])))))
        room.append(dict(example=name, steered_to=steered_to(w, 0), over_restriction_in_use=steered_to(w, 0) / w.rest[2], promotion_needed=max(Q(0), -steered_to(w, 0)), effect_on_log_leverage=w.long_run(0, 0)))
    write("promotion", room)
    w = Weak(baseline(**WORKED))
    direct, reaction, restraint = w.parts(0)
    worked = dict(direct=direct, reaction=reaction, restraint=restraint, total=direct + reaction + restraint, **{f"harm_at_which_it_{k}": v for k, v in thresholds(WORKED).items()})
    write("worked_example", [dict(quantity=k, exact=str(v), value=v) for k, v in worked.items()])
    result = dict(classification="hypothetical_scenario", passed=bool(agree and all((r["steered_to"] < 0) == (r["own_value_slope_in_target_capability"] > 0) for r in rows)),
                  closed_form_equals_linear_solution=agree, sign_of_the_effect_is_the_same_under_both_readings=all((a["effect_on_log_leverage"] > 0) == (b["effect_on_log_leverage"] > 0) for a, b in zip(rows[::2], rows[1::2])),
                  promotion_needed_without_pipeline_damage={r["example"]: round(float(r["promotion_needed"]), 4) for r in room}, worked_example={k: str(v) for k, v in worked.items()}, parameters_empirical=False, other_forms_of_retaliation_covered=False, selection_covers_strategies_that_jump=False, specialist_review=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
