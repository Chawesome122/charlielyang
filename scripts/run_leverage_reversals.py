"""Execute analytical leverage comparisons in the existing four-state game."""

import csv
import json
import math
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/weaponized-matplotlib")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import yaml

from weaponized.game.active_set import conditional_best_responses, solve_stage_nash
from weaponized.game.constant_controls import constant_path_payoffs, solve_constant_path_nash
from weaponized.game.feedback_regret import feedback_regret_bound
from weaponized.game.leverage_reversals import (
    after_pulse_state_gap_bound,
    long_run_leverage,
    own_parameters,
    permanent_increase_reversal_beta,
    zero_adaptation_constant_deviation,
    zero_adaptation_feedback,
    zero_adaptation_limits,
)
from weaponized.game.primitives import GameParameters, dynamics, payoffs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/leverage_reversals"
ACTORS = ("US", "China")
TOLERANCE = 1e-8


def write_csv(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def integrate(field, t0, t1, initial):
    solved = solve_ivp(field, (t0, t1), initial, method="DOP853", dense_output=True, rtol=2e-11, atol=2e-13)
    if not solved.success:
        raise RuntimeError(solved.message)
    return solved


def zero_constant_actions(p, initial):
    steady, rate = zero_adaptation_limits(p)
    discount = np.array([p.rho_u, p.rho_c])
    vulnerability = 1 - steady + discount * (steady - initial[:2]) / (discount + rate)
    solution = solve_stage_nash(p.a_u * vulnerability[0], p.a_c * vulnerability[1],
                               p.k_u, p.k_c, p.q_u, p.q_c)[0]
    return np.array([solution.u, solution.c])


def exact_zero_beta_outputs(p, initial, coupling):
    policy = zero_adaptation_feedback(p)
    steady, rate = zero_adaptation_limits(p)
    stationary = np.r_[steady, policy(np.r_[steady, 0, 0])]
    horizon = 40.
    result = integrate(lambda _, state: dynamics(state, *policy(state), p), 0, horizon, initial)
    times = np.linspace(0, horizon, 161)
    states = result.sol(times).T
    analytical_states = steady + (initial[:2] - steady) * np.exp(-times[:, None] * rate)
    max_state_error = float(np.max(abs(states[:, :2] - analytical_states)))
    stationarity_error = float(np.max(abs(dynamics(stationary, *policy(stationary), p))))
    largest_deviation_gain = 0.
    max_kkt_gap = 0.
    for x, y in np.ndindex(5, 5):
        state = [x / 4, y / 4, .7, .2]
        u, c = policy(state)
        bu, bc = conditional_best_responses(u, c, p.a_u * (1 - state[0]), p.a_c * (1 - state[1]),
                                            p.k_u, p.k_c, p.q_u, p.q_c)
        max_kkt_gap = max(max_kkt_gap, abs(u - bu), abs(c - bc))
        chosen = payoffs(state, u, c, p)
        for dev in np.linspace(0, 1, 41):
            largest_deviation_gain = max(largest_deviation_gain, payoffs(state, dev, c, p)[0] - chosen[0],
                                         payoffs(state, u, dev, p)[1] - chosen[1])
    if max(max_state_error, stationarity_error, max_kkt_gap, largest_deviation_gain) > TOLERANCE:
        raise ValueError("Zero-adaptation feedback failed a numerical crosscheck")
    actions = np.array([policy(state) for state in states])
    path = [dict(coupling_scenario=coupling, years=t, x=s[0], y=s[1], m=s[2], n=s[3], u=a[0], c=a[1])
            for t, s, a in zip(times, states, actions)]
    summary = dict(coupling_scenario=coupling,
                   contraction_product=abs((p.q_u / p.k_u) * (p.q_c / p.k_c)),
                   initial_feedback_u=actions[0, 0], initial_feedback_c=actions[0, 1],
                   stationary_x=stationary[0], stationary_y=stationary[1],
                   stationary_u=stationary[2], stationary_c=stationary[3],
                   stationary_drift_residual=stationarity_error,
                   maximum_pointwise_kkt_gap=float(max_kkt_gap),
                   maximum_sampled_pointwise_deviation_gain=float(largest_deviation_gain),
                   maximum_autonomous_trajectory_error=max_state_error,
                   global_stability_of_constructed_feedback=True,
                   stationary_markov_perfect_equilibrium_at_exact_zero_beta=True,
                   uniqueness_across_pipeline_dependent_feedback_claimed=False)
    return summary, path


def time_path_deviations(p, initial, constant):
    rows = []
    horizon = 32.0 / min(p.rho_u, p.rho_c)
    reference = constant_path_payoffs(p, initial, *constant, horizon=horizon)
    for index, actor in enumerate(ACTORS):
        other = 1 - index
        formula = zero_adaptation_constant_deviation(p, actor, initial[index], constant[index], constant[other])
        rho = (p.rho_u, p.rho_c)[index]
        early, late = formula["early_action"], formula["late_action"]

        def field(t, state):
            actions = constant.copy()
            actions[index] = late + (early - late) * math.exp(-formula["rate"] * t)
            reward = payoffs(state[:4], *actions, p)[index]
            return np.r_[dynamics(state[:4], *actions, p), math.exp(-rho * t) * reward]

        result = integrate(field, 0, horizon, np.r_[initial, 0])
        gain = result.y[4, -1] - reference["values"][index]
        error = abs(gain - formula["unrestricted_gain"])
        if error > TOLERANCE or gain <= 0 or abs(constant[index] - formula["optimal_constant"]) > TOLERANCE:
            raise ValueError("Closed-form time-path deviation failed the full-payoff crosscheck")
        rows.append(dict(actor=actor, own_constant=constant[index], opponent_constant=constant[other],
                         **formula, integrated_original_payoff_gain=gain, absolute_error=error))
    return rows


def unilateral_adaptation_experiments(base, initial, base_config, positive, negative):
    rows = []
    for coupling in ("adaptation_zero", "substitution", "complementarity"):
        p = base.with_updates(**base_config["scenarios"][coupling]).with_updates(beta_c=0., beta_u=0.)
        anchor = zero_constant_actions(p, initial)
        for index, actor in enumerate(ACTORS):
            target_beta = ("beta_c", "beta_u")[index]
            for scenario in (positive, negative):
                beta = base_config["scenarios"][scenario][target_beta]
                altered = p.with_updates(**{target_beta: beta})
                result = solve_constant_path_nash(altered, initial)
                u, c = (result["runs"][0][name] for name in ("u", "c"))
                change = np.array([u, c]) - anchor
                own_change, other_change = change[index], change[1 - index]
                opponent_q = (p.q_c, p.q_u)[index]
                sign_check = beta * own_change <= TOLERANCE and (
                    opponent_q * own_change * other_change >= -TOLERANCE
                    if opponent_q else abs(other_change) <= TOLERANCE)
                if not sign_check:
                    raise ValueError("Paired reciprocal adaptation-sign comparative static failed")
                rows.append(dict(coupling_scenario=coupling, actor=actor, targeted_beta=beta,
                                 opponent_cross_payoff=opponent_q, zero_beta_u=anchor[0], zero_beta_c=anchor[1],
                                 perturbed_u=u, perturbed_c=c, own_action_change=own_change,
                                 opponent_action_change=other_change,
                                 br_contraction_bound=result["certificate"]["br_composition_contraction_bound"],
                                 multi_start_spread=result["multiple_start_action_spread"],
                                 sign_comparison_passed=bool(sign_check)))
    return rows


def feedback_regret_experiments(zero, initial):
    """Check the uniform analytic certificate against full-ODE deviations."""
    policy = zero_adaptation_feedback(zero)
    paired = [(beta, beta) for beta in (-.7, -.1, -.05, -.025, 0, .025, .05, .1, .7)]
    asymmetric = [(.05, -.05), (-.05, .05), (.05, 0), (0, -.05)]
    rows = []
    for beta_c, beta_u in paired + asymmetric:
        p = zero.with_updates(beta_c=beta_c, beta_u=beta_u)
        for index, actor in enumerate(ACTORS):
            certificate = feedback_regret_bound(p, actor)
            rho = (p.rho_u, p.rho_c)[index]
            horizon = 28 / rho
            own_beta = (beta_c, beta_u)[index]
            scale = max(abs(own_beta), .025)
            amplitudes = [scale * factor for factor in (-.25, -.08, -.02, .02, .08, .25)]

            def value_for_offset(amplitude):
                def field(t, state):
                    actions = policy(state[:4])
                    actions[index] = np.clip(actions[index] + amplitude * math.exp(-rho * t), 0, 1)
                    reward = payoffs(state[:4], *actions, p)[index]
                    return np.r_[dynamics(state[:4], *actions, p), math.exp(-rho * t) * reward]

                result = integrate(field, 0, horizon, np.r_[initial, 0])
                return result.y[-1, -1]

            baseline = value_for_offset(0)
            gains = [value_for_offset(amplitude) - baseline for amplitude in amplitudes]
            maximum = max(0, max(gains))
            # Truncation is below the crosscheck tolerance in these registered cases.
            u_or_c = "u" if actor == "US" else "c"
            payoff_ceiling = sum(getattr(p, f"{name}_{u_or_c}") for name in ("a", "b", "d"))
            payoff_ceiling += (getattr(p, f"k_{u_or_c}") + getattr(p, f"h_{u_or_c}")) / 2
            payoff_ceiling += abs(getattr(p, f"q_{u_or_c}"))
            tail_bound = 2 * payoff_ceiling * math.exp(-rho * horizon) / rho
            if tail_bound > TOLERANCE / 100:
                raise ValueError("Feedback regret comparison needs a longer payoff horizon")
            if maximum > certificate.upper_discounted_gain + TOLERANCE:
                raise ValueError("Sampled full-ODE deviation exceeded the uniform feedback regret bound")
            rows.append(dict(actor=actor, beta_c=beta_c, beta_u=beta_u,
                             loop_spectral_radius=f"{certificate.loop_spectral_radius:.12g}",
                             upper_discounted_gain=f"{certificate.upper_discounted_gain:.12g}",
                             largest_sampled_gain=f"{maximum:.9f}", evaluated_deviations=len(amplitudes),
                             evaluation_horizon_years=horizon, tail_absolute_bound=f"{tail_bound:.5g}",
                             hypothetical_primitives=True))
    return rows


def pulse_experiments(base, initial, base_config, committed):
    rows = []
    for scenario in ("adaptation_positive", "adaptation_zero", "adaptation_negative"):
        p = base.with_updates(**base_config["scenarios"][scenario])
        regular = committed[scenario]
        reference = integrate(lambda _, s: dynamics(s, *regular, p), 0, 21, initial)
        for i, actor in enumerate(ACTORS):
            beta = (p.beta_c, p.beta_u)[i]
            a, _, _, _, g, delta, kappa = own_parameters(actor, p)
            raised = regular.copy()
            raised[i] = min(1., 1.25 * raised[i])
            pulse = integrate(lambda _, s: dynamics(s, *raised, p), 0, 1, initial)
            carry = integrate(lambda _, s: dynamics(s, *regular, p), 1, 21, pulse.y[:, -1])
            initial_gaps = carry.sol(1) - reference.sol(1)
            gaps = carry.sol(np.array([1, 2, 3, 6, 11, 21])) - reference.sol(np.array([1, 2, 3, 6, 11, 21]))
            first_year_gap = a * (raised[i] - regular[i]) * (1 - initial[i])
            for j, t in enumerate((1, 2, 3, 6, 11, 21)):
                x_diff, pipeline_diff = gaps[i, j], gaps[i + 2, j]
                effect = -a * regular[i] * x_diff
                bound = after_pulse_state_gap_bound(t - 1, initial_gaps[i], initial_gaps[i + 2],
                                                    g=g, delta=delta, beta=beta, kappa=kappa)
                error = abs(pipeline_diff - initial_gaps[i + 2] * math.exp(-kappa * (t - 1)))
                if abs(x_diff) > bound + TOLERANCE or error > TOLERANCE:
                    raise ValueError("Post-pulse state gap failed the analytic envelope or pipeline check")
                if (abs(effect) > TOLERANCE if beta == 0 else effect * beta > TOLERANCE):
                    raise ValueError("Post-pulse leverage effect has the wrong sign")
                rows.append(dict(scenario=scenario, actor=actor, year=t, beta=beta,
                                 regular_action=regular[i], pulse_action=raised[i],
                                 leverage_effect_at_pulse_start=first_year_gap,
                                 gross_leverage_effect_after_return=effect,
                                 absolute_target_state_gap_bound=bound, target_state_gap=x_diff,
                                 pipeline_gap_crosscheck_error=error))
    return rows


def permanent_experiments(p, initial, actions):
    results = []
    for i, actor in enumerate(ACTORS):
        a, _, _, _, g, delta, _ = own_parameters(actor, p)
        low = actions[i]
        high = min(1., 1.25 * low)
        beta_at_tie = permanent_increase_reversal_beta(low, high, g=g, delta=delta)
        for multiplier in (0.75, 1., 1.25):
            beta = multiplier * beta_at_tie
            altered = p.with_updates(**{("beta_c", "beta_u")[i]: beta})
            low_path = integrate(lambda _, s: dynamics(s, *actions, altered), 0, 100, initial)
            high_controls = actions.copy()
            high_controls[i] = high
            high_path = integrate(lambda _, s: dynamics(s, *high_controls, altered), 0, 100, initial)

            def gap(t):
                return a * (high * (1 - high_path.sol(t)[i]) - low * (1 - low_path.sol(t)[i]))

            terminal_gap = (long_run_leverage(high, a=a, g=g, delta=delta, beta=beta)
                            - long_run_leverage(low, a=a, g=g, delta=delta, beta=beta))
            crossing = float(brentq(gap, 0, 100, xtol=1e-9)) if multiplier > 1 else None
            tie_correct = abs(terminal_gap) < TOLERANCE if multiplier == 1 else (multiplier - 1) * terminal_gap < 0
            if not tie_correct or gap(0) <= 0 or (crossing is not None and abs(gap(crossing)) > TOLERANCE):
                raise ValueError("Long-run reversal calculation failed the analytical sign or numerical root check")
            if abs(gap(100) - terminal_gap) > TOLERANCE:
                raise ValueError("Numerical endpoint disagrees with the closed-form flow limit")
            results.append(dict(actor=actor, low_action=low, high_action=high, beta_at_tie=beta_at_tie,
                                evaluated_beta=beta, beta_multiple_of_threshold=multiplier,
                                initial_gross_leverage_difference=gap(0), limiting_gross_leverage_difference=terminal_gap,
                                numerical_crossing_year=crossing))
    return results


def plot(trajectories, pulses):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.45))
    main = [row for row in trajectories if row["coupling_scenario"] == "adaptation_zero"]
    for actor, field, color in (("U.S.", "u", "#146d86"), ("China", "c", "#b25729")):
        axes[0].plot([row["years"] for row in main], [row[field] for row in main], color=color, label=actor)
    axes[0].set(xlabel="Years", ylabel="Restriction intensity", title="Exact zero-adaptation feedback")
    for name, color in (("positive", "#146d86"), ("zero", "#777777"), ("negative", "#b25729")):
        rows = [r for r in pulses if r["actor"] == "US" and r["scenario"] == f"adaptation_{name}"]
        axes[1].plot([r["year"] for r in rows], [r["gross_leverage_effect_after_return"] for r in rows],
                     "o-", color=color, label=f"{name.capitalize()} adaptation", markersize=3)
    axes[1].set(xlabel="Years from shock onset", ylabel="U.S. gross leverage change",
                title="After the one-year restriction increase")
    for ax in axes:
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.tight_layout()
    for suffix in ("pdf", "png"):
        fig.savefig(OUT / f"feedback_and_pulse.{suffix}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base_config = yaml.safe_load((ROOT / "configs/game.yaml").read_text())
    constant_config = yaml.safe_load((ROOT / "configs/constant_controls.yaml").read_text())
    base = GameParameters(**base_config["parameters"])
    initial = np.array(constant_config["initial_state"])
    zero = base.with_updates(beta_c=0, beta_u=0)
    with (ROOT / "outputs/scenario/constant_controls/equilibria.csv").open(newline="", encoding="utf-8") as stream:
        committed = {row["scenario"]: np.array([float(row["u"]), float(row["c"])]) for row in csv.DictReader(stream)}
    exact_constant = zero_constant_actions(zero, initial)
    if max(abs(committed["adaptation_zero"] - exact_constant)) > TOLERANCE:
        raise ValueError("The archived benchmark differs from the exact matched constant game")
    feedback, trajectories = [], []
    for label in ("adaptation_zero", "substitution", "complementarity"):
        p = zero.with_updates(**base_config["scenarios"][label])
        summary, path = exact_zero_beta_outputs(p, initial, label)
        feedback.append(summary)
        trajectories.extend(path)
    deviations = time_path_deviations(zero, initial, exact_constant)
    regret = feedback_regret_experiments(zero, initial)
    comparative = unilateral_adaptation_experiments(base, initial, base_config, "adaptation_positive", "adaptation_negative")
    pulses = pulse_experiments(base, initial, base_config, committed)
    frontiers = permanent_experiments(zero, initial, exact_constant)
    for name, rows in (("zero_beta_feedback", feedback), ("zero_beta_trajectories", trajectories),
                       ("zero_beta_time_path_deviations", deviations), ("feedback_regret_bounds", regret),
                       ("unilateral_adaptation", comparative),
                       ("restriction_pulse", pulses), ("permanent_reversal_frontier", frontiers)):
        write_csv(name, rows)
    plot(trajectories, pulses)
    result = dict(passed=True, classification=base_config["classification"],
                  zero_beta_exact_feedback_scenarios=len(feedback), constant_path_counterexamples=len(deviations),
                  unilateral_adaptation_comparisons=len(comparative), fixed_opponent_pulse_checks=len(pulses),
                  limiting_leverage_checks=len(frontiers), max_constant_deviation_gain_crosscheck_error=max(d["absolute_error"] for d in deviations),
                  signed_uniform_feedback_regret_certificates=len(regret),
                  feedback_regret_deviation_paths_checked=sum(row["evaluated_deviations"] for row in regret),
                  uniform_near_zero_regret_bound_order="quadratic_in_own_targeted_induced_adaptation",
                  numerical_ode_interval_certified=False, exact_zero_beta_feedback_verified_analytically=True,
                  unrestricted_feedback_uniqueness_claimed=False, exact_nonzero_beta_equilibrium_certified=False,
                  empirically_calibrated=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
