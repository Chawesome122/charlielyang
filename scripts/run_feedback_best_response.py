"""Execute signed-case, fixed-opponent deviations and register their evidence."""

import csv
import json
from pathlib import Path

import numpy as np
import yaml

from weaponized.game.feedback_best_response import InteriorProblem
from weaponized.game.feedback_regret import feedback_regret_bound
from weaponized.game.primitives import GameParameters

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/feedback_best_response"
ACTORS = ("US", "China")
INITIAL = (.25, .25, 0., 0.)
PAIRS = ((0, 0), (-.025, -.025), (.025, .025), (-.05, -.05), (.05, .05), (-.1, -.1), (.1, .1),
         (-.7, -.7), (.7, .7), (0, .05), (-.05, 0), (.05, -.05), (-.05, .05))
BINS = (3, 6, 12)
SEARCH_YEARS, CHECK_YEARS = 96., 144.
CROSS_TOLERANCE = 1e-8


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        out = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def fixed_opponent_cases(base, pairs=PAIRS):
    searches, corrections, controls, multistarts = [], [], [], []
    differences = []
    for beta_c, beta_u in pairs:
        p = base.with_updates(beta_c=beta_c, beta_u=beta_u)
        for actor in ACTORS:
            problem = InteriorProblem(p, INITIAL, actor)
            erased = bool(problem.beta[problem.actor] == 0)
            bounds = feedback_regret_bound(p, actor)
            key = dict(beta_c=beta_c, beta_u=beta_u, actor=actor)
            baseline = problem.evaluate([0], [0, 24], CHECK_YEARS)[0]
            independent_base = problem.evaluate([0], [0, 24], CHECK_YEARS, independent=True)[0]
            tail = problem.tail_difference(CHECK_YEARS)
            earlier = None
            for n in BINS:
                edges = np.linspace(0, 24, n + 1)
                first, constant = problem.first_order_seed(edges)
                inherited = np.zeros(n) if earlier is None else np.repeat(earlier, 2)
                starts = (inherited, first, -first) if n == BINS[0] else (inherited, first)
                candidates = [] if erased else problem.search(edges, starts, SEARCH_YEARS)
                for start_id, (_, searched, converged, iterations) in enumerate(candidates):
                    multistarts.append(dict(**key, bins=n, start_id=start_id, optimizer_returned_success=converged,
                                            iterations=iterations, search_horizon_gain=f"{searched:.8g}"))
                # Keep the previous nested path and no deviation as feasible choices.
                candidates += [(inherited, 0., True, 0), (np.zeros(n), 0., True, 0)]

                def gain(sequence):
                    return problem.evaluate(sequence, edges, CHECK_YEARS)[0] - baseline

                checked = [(gain(item[0]), *item) for item in candidates]
                winner = max(checked, key=lambda item: item[0])
                numerical_gain, selected, _, converged, iterations = winner
                if erased:
                    selected, numerical_gain = np.zeros(n), 0.
                if numerical_gain > bounds.upper_discounted_gain + CROSS_TOLERANCE:
                    raise ArithmeticError("A numerical path exceeds the analytic regret ceiling")
                if searches and earlier is not None and numerical_gain + CROSS_TOLERANCE < float(searches[-1]["achieved_gain"]):
                    raise ArithmeticError("A refined basis lost the inherited feasible path")
                searches.append(dict(**key, bins=n, optimization_starts=0 if erased else len(starts),
                                     optimizer_successes=sum(item[2] for item in candidates[:-2]),
                                     winner_optimization_converged=converged, winner_iterations=iterations,
                                     achieved_gain=f"{numerical_gain:.8g}",
                                     analytic_upper_gain=f"{bounds.upper_discounted_gain:.10g}",
                                     analytic_omitted_payoff_tail_bound=f"{tail:.6g}",
                                     baseline_discounted_payoff=f"{baseline:.8g}",
                                     upper_gain_to_abs_baseline=f"{bounds.upper_discounted_gain / abs(baseline):.8g}",
                                     achieved_gain_to_abs_baseline=f"{numerical_gain / abs(baseline):.8g}",
                                     guaranteed_action_margin=f"{problem.interior_margin:.8g}",
                                     exact_erased_channel=erased))
                for idx, offset in enumerate(selected):
                    controls.append(dict(**key, bins=n, start_year=edges[idx], end_year=edges[idx + 1],
                                         selected_residual=f"{offset:.11g}"))
                earlier = selected
            independent_gain = (problem.evaluate(selected, edges, CHECK_YEARS, independent=True)[0] - independent_base)
            first_gain = gain(first)
            independent_first = (problem.evaluate(first, edges, CHECK_YEARS, independent=True)[0] - independent_base)
            difference = max(abs(numerical_gain - independent_gain), abs(first_gain - independent_first))
            if difference > CROSS_TOLERANCE:
                raise ArithmeticError(f"Independent ODE rechecks disagree: {key}, {difference}")
            differences.append(difference)
            first_gain = 0 if erased else first_gain
            corrections.append(dict(**key, bins=BINS[-1], achieved_first_order_gain=f"{first_gain:.8g}",
                                    achieved_optimized_gain=f"{numerical_gain:.8g}",
                                    first_order_gain_fraction="" if erased or not numerical_gain else f"{first_gain / numerical_gain:.8g}",
                                    continuous_quadratic_coefficient=f"{constant:.8g}",
                                    independent_rk45_agrees_with_dop853_within="1e-8",
                                    correction_is_clock_dependent=True,
                                    exact_nonzero_feedback_claim=False))
            print(f"{beta_c:+.3f} {beta_u:+.3f} {actor}: achieved={numerical_gain:.8g}, "
                  f"first-order={first_gain:.8g}, upper={bounds.upper_discounted_gain:.8g}", flush=True)
    analysis = dict(passed=True, classification="hypothetical_fixed_opponent_path_optimization",
                    signed_beta_pairs=len(pairs), actor_cases=len(corrections),
                    nested_searches=len(searches),
                    optimizer_starts=sum(r["optimization_starts"] for r in searches),
                    optimizer_converged=sum(r["optimizer_successes"] for r in searches),
                    independently_checked_path_gains=2 * len(corrections),
                    cross_solver_difference_bounded_by=CROSS_TOLERANCE,
                    max_cross_solver_difference_upward_rounded=f"{np.ceil(max(differences) * 1e10) / 1e10:.2g}",
                    analytic_truncation_bound=f"{max(float(r['analytic_omitted_payoff_tail_bound']) for r in searches):.6g}",
                    exact_unilateral_zero_cases=sum(r["exact_erased_channel"] for r in searches if r["bins"] == BINS[-1]),
                    ordinary_integration_only=True, verified_infinite_horizon_numerical_lower_bound=False,
                    nonzero_exact_MPE_claim=False, empirical_calibration=False)
    return analysis, searches, corrections, controls, multistarts


def main():
    base = GameParameters(**yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"])
    analysis, searches, corrections, controls, multistarts = fixed_opponent_cases(base)
    OUT.mkdir(parents=True, exist_ok=True)
    write("nested_search", searches)
    write("first_order_correction", corrections)
    write("direct_control_offsets", controls)
    write("optimizer_multistarts", multistarts)
    (OUT / "analysis.json").write_text(json.dumps(analysis, indent=2) + "\n")


if __name__ == "__main__":
    main()
