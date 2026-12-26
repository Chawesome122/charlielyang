"""Which equilibrium a long game with a last date leads to (Theorem S4). Hypothetical parameters and ordinary numerics.

last_date.csv    long-run leverage under the first rule of a game with short periods and a last date forty years on,
                 against the family of Theorem 4 (without pipeline damage to country 1) or our solutions at the end of the certified
                 ranges (with it). They are certified at the baseline and numerical in the examples
last_slope.csv   slope of log leverage at zero response in the same game, against the formula of Theorem 4
last_kink.csv    how a kink in what is left at the end grows on the way back, to first order at zero response
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from run_many_equilibria import games  # noqa: E402
from weaponized.game.last_date import LastDate, curvature_from_a_kink, first_order  # noqa: E402
from weaponized.game.weak_response import Weak  # noqa: E402

OUT = ROOT / "outputs/scenario/weak_response"
CASES = [("none", name, b) for name in ("Baseline", "Example 1", "Example 2", "Example 3", "Example 4") for b in (.1, .3, .5, .7)]
CASES += [("printed", "Baseline", .7), ("printed", "Example 1", .4), ("printed", "Example 2", .3), ("printed", "Example 4", .7)]
KINK = 1e-6, .03
SHARPER = .002
TAUS, YEARS = (.1, .05), 40
ENDS = {"zero": None, "+.02 s1": (lambda r, s1, s2: .02 * s1, lambda r, s1, s2: 0.), "-.02 s1": (lambda r, s1, s2: -.02 * s1, lambda r, s1, s2: 0.),
        "+.02 s1 squared": (lambda r, s1, s2: .02 * s1**2, lambda r, s1, s2: 0.)}


def parameters(name, damage):
    game = dict(games())[name]
    return game if damage == "printed" else {**game, "h": (0., game["h"][1])}


def solve(job):
    damage, name, response, tau, end = job
    game = LastDate(parameters(name, damage), response, tau, end=ENDS[end]).back(round(YEARS / tau))
    return job, dict(game.rest(), least=game.least, largest=game.largest)


def certified_baseline():
    """Change of log leverage at the baseline between responses (0, 0) and (.7, 0), from the certified equilibria."""
    rows = {r["name"]: r for r in csv.DictReader((ROOT / "outputs/scenario/feedback_certificates/equilibrium_points.csv").open())}

    def middle(row, what):
        return (float(row[f"steady_{what}_us_low"]) + float(row[f"steady_{what}_us_high"])) / 2
    level = [np.log(middle(rows[n], "action") * (1 - middle(rows[n], "target_capability"))) for n in ("unequal +0.70,+0.00", "common +0.00")]
    return f"{level[0] - level[1]:.4f}"


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    with (OUT / "one_controller.csv").open() as f:
        reference = {("none", r["example"], float(r["response"])): r["change_in_log_leverage"] for r in csv.DictReader(f)}
    with (OUT / "larger_responses.csv").open() as f:
        reference |= {("printed", r["example"], float(r["response"])): r["change_in_log_leverage"] for r in csv.DictReader(f)}
    reference["printed", "Baseline", .7] = certified_baseline()
    jobs = {(damage, name, b, tau, "zero") for damage, name, response in CASES for b in (0., response) for tau in TAUS}
    jobs |= {("printed", "Example 1", .4, TAUS[0], end) for end in ENDS}
    with ProcessPoolExecutor(4) as pool:
        found = dict(pool.map(solve, sorted(jobs)))
    rows = []
    for damage, name, b in CASES:
        ends, starts = ([found[damage, name, response, tau, "zero"] for tau in TAUS] for response in (b, 0.))
        x, y = (e["log_leverage"] - s["log_leverage"] for e, s in zip(ends, starts))
        rows.append(dict(example=name, pipeline_damage_to_country_1=damage, response=b, change_in_log_leverage_period_tenth=f"{x:.4f}", change_in_log_leverage_period_twentieth=f"{y:.4f}",
                         extrapolated_to_short_periods=f"{2*y - x:.4f}", same_change_in_the_family=reference[damage, name, b],
                         least_restriction_on_the_way=f"{min(e['least'] for e in ends):.2f}", largest_restriction_on_the_way=f"{max(e['largest'] for e in ends):.2f}"))
    write("last_date", rows)
    slopes, kinks = [], []
    for name, _ in games():
        calm = parameters(name, "none")
        x, y = (first_order(calm, round(400 / tau), tau) for tau in (.002, .001))
        exact = Weak({k: tuple(Fraction(str(x)) for x in v) for k, v in calm.items()}).long_run(0, 0)
        slopes.append(dict(example=name, period_of_a_five_hundredth=f"{x:.5f}", period_of_a_thousandth=f"{y:.5f}", extrapolated=f"{2*y - x:.5f}", theorem_4=f"{float(exact):.5f}"))
        curvature = [curvature_from_a_kink(calm, n, TAUS[0], KINK[1]) for n in range(1, 61)]
        bound = calm["cost"][0] / ((1 - calm["discount"][0]*TAUS[0]) * TAUS[0] * calm["kappa"][0]**2)      # above it the payoff in s_1 is not concave
        kinks.append(dict(example=name, curvature_after_10_periods_per_unit=f"{curvature[9]:.2e}", after_20=f"{curvature[19]:.2e}", largest_in_60=f"{max(map(abs, curvature)):.2e}", bound=f"{bound:.1f}",
                          first_period_beyond_the_bound=next((n for n, c in enumerate(curvature, 1) if KINK[0]*c > bound), ""),
                          same_for_a_sharper_kink=next((n for n in range(1, 61) if KINK[0]*curvature_from_a_kink(calm, n, TAUS[0], SHARPER) > bound), "")))
    write("last_slope", slopes)
    write("last_kink", kinks)
    base = found["printed", "Example 1", .4, TAUS[0], "zero"]["log_leverage"]

    def gap(damage):
        return max(round(abs(float(r["extrapolated_to_short_periods"]) - float(r["same_change_in_the_family"])), 4) for r in rows if r["pipeline_damage_to_country_1"] == damage)
    summary = dict(what="Games with short periods and a last date, solved backwards. Hypothetical parameters, ordinary numerics, no proof for responses of this size.",
                   years_to_the_end=YEARS, largest_gap_without_pipeline_damage_to_country_1=gap("none"), largest_gap_at_the_end_of_the_certified_ranges=gap("printed"),
                   other_end_values_move_example_1_by_less_than=1e-6 if all(abs(found["printed", "Example 1", .4, TAUS[0], e]["log_leverage"] - base) < 1e-6 for e in ENDS) else None,
                   kink=dict(size=KINK[0], width=KINK[1], sharper_width=SHARPER, period=TAUS[0]))
    (OUT / "last_date.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
