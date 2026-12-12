"""Execute regime geometry and fixed-policy paths in the original four-state model."""

import csv
import json
import os
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", "/tmp/weaponized-matplotlib")

import matplotlib.pyplot as plt
import numpy as np
import yaml
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from weaponized.game.leverage_reversals import long_run_leverage, own_parameters
from weaponized.game.primitives import GameParameters, dynamics
from weaponized.game.strategic_regimes import FixedRestrictionPair, fixed_pair_trajectory, reversal_times

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/strategic_regimes"
HORIZON_YEARS = 60
LOW, HIGH = .4, .6


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def format_value(value):
    return "" if value is None else f"{value:.10g}"


def geometry():
    table, checks = [], []
    for beta in np.linspace(-1., 5., 121):
        pair = FixedRestrictionPair(LOW, HIGH, .8, .12, .08, .5, float(beta))
        row = {
            "response": format_value(beta),
            "stationary_tie_depreciation_over_growth": format_value(pair.tie_depreciation_growth_ratio),
            "sufficient_persistence_depreciation_over_growth": format_value(pair.sufficient_no_crossing_ratio),
        }
        table.append(row)
        for ratio in (.1, .3, .7, 1.5, 2.5):
            p = replace(pair, depreciation=pair.growth * ratio)
            expected = int(np.sign(ratio - p.tie_depreciation_growth_ratio))
            observed = int(np.sign(p.stationary_gap))
            levels = np.r_[np.linspace(0., 1., 101), p.stationary_peak]
            peak_leverage = long_run_leverage(p.stationary_peak, a=p.loading, g=p.growth,
                                              delta=p.depreciation, beta=p.response)
            gap_from_best_sample = peak_leverage - max(
                long_run_leverage(v, a=p.loading, g=p.growth, delta=p.depreciation, beta=p.response)
                for v in levels
            )
            if expected != observed or gap_from_best_sample < -1e-13:
                raise ArithmeticError("Stationary order or Lambert-W optimum does not agree with original formula")
            checks.append({"response": format_value(beta), "depreciation_over_growth": format_value(ratio),
                           "boundary_sign": expected, "stationary_gap_sign": observed,
                           "stationary_peak": format_value(p.stationary_peak)})
    return table, checks


def check_four_state(pair, p, actor, initial_vulnerability, times, values):
    if actor == "US":
        p = p.with_updates(beta_c=pair.response, kappa_c=pair.adjustment)
        target, pipe = 0, 2
    else:
        p = p.with_updates(beta_u=pair.response, kappa_u=pair.adjustment)
        target, pipe = 1, 3
    initial = np.full(4, .5)
    initial[target] = 1 - initial_vulnerability
    initial[pipe] = pair.lower
    errors = []
    for index, level in enumerate((pair.lower, pair.higher)):
        u, c = (level, .55) if actor == "US" else (.55, level)
        original = solve_ivp(lambda _t, state: dynamics(state, u, c, p), (0, times[-1]), initial,
                             method="DOP853", t_eval=times, rtol=2e-11, atol=1e-13)
        if not original.success:
            raise RuntimeError(original.message)
        error = float(np.max(abs(1 - original.y[target] - values[index])))
        errors.append(error)
    return max(errors)


def timing(p):
    times = np.linspace(0., HORIZON_YEARS, 1201)
    rows, path_table, by_actor = [], [], {}
    max_error = 0.
    for actor in ("US", "China"):
        a, _, _, _, g, delta, _ = own_parameters(actor, p)
        anchor = FixedRestrictionPair(LOW, HIGH, a, g, delta, .5, 0.)
        tie = anchor.response_tie
        cases = (
            ("negative_stationary", -.5, .5, "stationary"),
            ("zero_stationary", 0., .5, "stationary"),
            ("below_tie_slow_full", .97 * tie, .15, "full"),
            ("below_tie_base_full", .97 * tie, .5, "full"),
            ("below_tie_fast_full", .97 * tie, 1.5, "full"),
            ("below_tie_base_stationary", .97 * tie, .5, "stationary"),
            ("above_tie_slow_stationary", 1.1 * tie, .15, "stationary"),
            ("above_tie_base_stationary", 1.1 * tie, .5, "stationary"),
            ("above_tie_fast_stationary", 1.1 * tie, 1.5, "stationary"),
        )
        by_actor[actor] = {}
        for name, beta, kappa, initial in cases:
            pair = replace(anchor, adjustment=kappa, response=beta)
            w0 = 1. if initial == "full" else pair.steady_vulnerability(pair.lower)
            solution = fixed_pair_trajectory(pair, initial_pipeline=pair.lower, initial_vulnerability=w0,
                                             horizon=HORIZON_YEARS)
            values = solution(times)
            gap = pair.loading * (pair.higher * values[1] - pair.lower * values[0])
            highest = float(np.max(abs(gap)))
            error = check_four_state(pair, p, actor, w0, times, values)
            max_error = max(max_error, error)
            roots = reversal_times(pair, solution, times)
            floor = None
            if beta > 0 and values[2, -1] > pair.onset_log_ratio:
                floor = float(brentq(lambda t: solution(t)[2] - pair.onset_log_ratio, 0, HORIZON_YEARS))
                if roots and roots[0] < floor - 1e-8:
                    raise ArithmeticError("A verified crossing precedes the analytical onset floor")
            theorem = pair.crossing_bound(pair.lower, w0)
            if error > 3e-9 or (theorem == "exactly_one_crossing" and len(roots) != 1) or (
                    theorem == "no_crossing" and roots):
                raise ArithmeticError("Four-state trajectory disagrees with the exact timing comparison")
            rows.append({
                "actor": actor, "scenario": name, "beta": format_value(beta), "beta_at_tie": format_value(tie),
                "kappa": format_value(kappa), "initial_vulnerability": format_value(w0),
                "initial_pipeline": format_value(pair.lower), "common_control_pair": "0.4|0.6",
                "stationary_gap": format_value(pair.stationary_gap), "theorem": theorem or "unresolved",
                "onset_floor_years": format_value(floor), "observed_crossings": len(roots),
                "crossing_years": "|".join(format_value(value) for value in roots),
                "max_absolute_gross_leverage_gap": format_value(highest), "horizon_years": HORIZON_YEARS,
            })
            by_actor[actor][name] = gap
            for time, difference, cumulative in zip(times[::4], gap[::4], values[2, ::4]):
                path_table.append({"actor": actor, "scenario": name, "year": format_value(time),
                                   "gross_leverage_gap_high_minus_low": format_value(difference),
                                   "cumulative_rate_gap": format_value(cumulative)})
        # With initial pipeline at the lower action, higher kappa lowers the high-policy gross flow.
        slow = by_actor[actor]["above_tie_slow_stationary"]
        base = by_actor[actor]["above_tie_base_stationary"]
        fast = by_actor[actor]["above_tie_fast_stationary"]
        if np.min(slow - base) < -1e-8 or np.min(base - fast) < -1e-8:
            raise ArithmeticError("Registration did not preserve the analytical speed ordering")
    return rows, path_table, times, by_actor, max_error


def figure(geometry_rows, times, paths):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.8), layout="constrained")
    x = np.array([float(row["response"]) for row in geometry_rows])
    tie = np.array([float(row["stationary_tie_depreciation_over_growth"]) for row in geometry_rows])
    safe = np.array([float(row["sufficient_persistence_depreciation_over_growth"]) for row in geometry_rows])
    ax = axes[0]
    ax.fill_between(x, 0, np.maximum(tie, 0), color="#e9b79b", label="Long-run reversal")
    ax.axhline(.08 / .12, color="#545454", linewidth=1, linestyle=":", label="U.S. illustration")
    ax.plot(x, np.where(tie > 0, tie, np.nan), color="#91381c", linewidth=1.75, label="Long-run tie")
    ax.plot(x, np.where(safe > 0, safe, np.nan), color="#217253", linewidth=1.5, linestyle="--",
            label="Sufficient persistence")
    ax.set(xlim=(-.5, 4.5), ylim=(0, 3), xlabel="Induced adaptation β", ylabel="Depreciation / growth")
    ax.legend(frameon=False, loc="upper left", fontsize=7.5)

    ax = axes[1]
    ax.axhline(0., color="#777777", linewidth=.75)
    for label, description, color in (
        ("below_tie_base_full", "Fully vulnerable, baseline lag", "#9b3c20"),
        ("below_tie_slow_full", "Fully vulnerable, slow lag", "#293765"),
        ("below_tie_base_stationary", "Lower-policy steady state", "#237552"),
    ):
        ax.plot(times, paths["US"][label], label=description, color=color, linewidth=1.55)
    ax.set(xlim=(0, 24), xlabel="Years after fixed policy change", ylabel="High − low gross leverage")
    ax.legend(frameon=False, fontsize=7.5)
    fig.savefig(OUT / "regime_geometry.pdf", metadata={"CreationDate": None})
    fig.savefig(OUT / "regime_geometry.png", dpi=180)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    p = GameParameters(**yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"])
    geometry_rows, checks = geometry()
    rows, paths, times, by_actor, max_error = timing(p)
    write("regime_boundaries", geometry_rows)
    write("geometry_checks", checks)
    write("timing_cases", rows)
    write("timing_paths", paths)
    figure(geometry_rows, times, by_actor)
    analysis = {
        "passed": True, "classification": "theoretical_and_hypothetical_scenario",
        "registered_policy_levels": [LOW, HIGH], "geometry_rows": len(geometry_rows),
        "geometry_formula_checks": len(checks), "timing_path_checks": len(rows),
        "double_crossing_counterexamples": sum(r["observed_crossings"] == 2 and
                                                 float(r["stationary_gap"]) > 0 for r in rows),
        "base_lag_double_crossing_counterexamples": sum(r["observed_crossings"] == 2 and
                                                            r["scenario"] == "below_tie_base_full" for r in rows),
        "max_original_four_state_error_below_3e_9": max_error < 3e-9,
        "crossing_count_is_numerically_observed_in_registered_horizon": True,
        "bifurcation_claimed": False, "strategic_equilibrium_claimed": False,
        "empirical_policy_or_probabilities_claimed": False,
    }
    (OUT / "analysis.json").write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(analysis, indent=2))
    print(f"Maximum absolute scalar vs original full-ODE gap: {max_error:.3g}")


if __name__ == "__main__":
    main()
