"""Run rational certificates and independent path checks for joint feedback."""

import csv
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
import json
from pathlib import Path

import numpy as np
from scipy.optimize import root
import yaml

from weaponized.game.feedback_regret import feedback_regret_bound
from weaponized.game.joint_feedback_correction import (
    JointCorrection, PolicyExperiment, certify_profile, short_departure_bounds,
)
from weaponized.game.primitives import GameParameters, dynamics

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/joint_feedback_correction"
PAIRS = ((0, 0), (.025, .025), (.05, .05), (-.05, -.05), (.1, .1), (.05, -.05),
         (0, .05), (-.05, 0), (.7, .7), (-.7, -.7))
ACTORS = ("US", "China")
INITIAL = (.25, .25, 0, 0)
CHECK_TOLERANCE = 2e-10
HORIZON = 144.


def report_decimal(value, *, lower=False):
    """Directed rounding from a rational to ten significant decimal digits."""
    with localcontext() as ctx:
        ctx.prec = 10
        ctx.rounding = ROUND_FLOOR if lower else ROUND_CEILING
        numerator, denominator = value.as_numer_denom()
        return str(Decimal(int(numerator)) / Decimal(int(denominator)))


def stationary_check(p, game, controls, certificate):
    experiment = PolicyExperiment(p, game, controls, 0, INITIAL)
    solution = root(lambda z: dynamics(z, *experiment.policy(z), p), np.array(game.center, dtype=float))
    z = solution.x
    drift = dynamics(z, *experiment.policy(z), p)
    if not solution.success or np.linalg.norm(drift, np.inf) > 1e-11:
        raise ArithmeticError("Could not locate the stationary point of a contractive policy")
    if not all(float(a) < b < float(c) for b, (a, c) in zip(z, certificate.box)):
        raise ArithmeticError("Numerical stationary point lies outside the certified open box")
    jac, _, _ = experiment.field_derivatives(z, experiment.policy(z))
    largest_real = max(np.linalg.eigvals(jac).real)
    if largest_real > -float(certificate.contraction_rate) + 1e-10:
        raise ArithmeticError("Numerical stationary eigenvalue disagrees with contraction bound")
    return z, largest_real


def checked_hamiltonian(p, game, controls, certificate, actor, z_star):
    points = (INITIAL, z_star, (.31, .52, .8, .2), (.53, .33, .1, .9))
    foc_errors, hjb_errors, values = [], [], []
    for z in points:
        experiment = PolicyExperiment(p, game, controls, actor, z)
        a = experiment.policy(experiment.initial)
        value, gradient = experiment.evaluate([0], [0, 24], HORIZON, derivative="state")
        _, _, own = experiment.field_derivatives(experiment.initial, a)
        foc_error = abs(own + experiment.kappa[actor] * gradient[actor + 2])
        hjb = (experiment.rho * value - gradient @ dynamics(experiment.initial, *a, p))
        from weaponized.game.primitives import payoffs
        hjb_errors.append(abs(hjb - payoffs(experiment.initial, *a, p)[actor]))
        foc_errors.append(foc_error)
        values.append(value)
    if max(foc_errors) > float(certificate.hamiltonian_derivative_upper[actor]) + CHECK_TOLERANCE:
        raise ArithmeticError("Sampled Hamiltonian derivative exceeds the exact enclosure")
    if max(hjb_errors) > CHECK_TOLERANCE:
        raise ArithmeticError("Finite-horizon numerical profile-value residual exceeds tolerance")
    return max(foc_errors), values[0]


def deviation_checks(p, game, controls, certificate, key, actor):
    experiment = PolicyExperiment(p, game, controls, actor, INITIAL)
    if float(certificate.action_margin) < .12:
        raise ValueError("The requested signed unilateral offsets exceed the guaranteed action margin")
    stages = []
    baseline = experiment.evaluate([0], [0, 24], HORIZON)[0]
    search_base = experiment.evaluate([0], [0, 24], 96, derivative="controls")[0]
    beta_radius = max(abs(p.beta_c), abs(p.beta_u))
    previous = None
    for bins in (3, 6, 12):
        ages = np.linspace(0, 24., bins + 1)
        inherited = np.zeros(bins) if previous is None else np.repeat(previous, 2)
        seeds = (inherited, np.full(bins, .03 * beta_radius**2), np.full(bins, -.03 * beta_radius**2)) if previous is None else (inherited,)
        outcomes = experiment.best_path(ages, seeds, max(beta_radius**4, .00001), search_base) if beta_radius else []
        feasible = [solution for solution, _, _ in outcomes] + [inherited, np.zeros(bins)]
        gains = [experiment.evaluate(path, ages, HORIZON)[0] - baseline for path in feasible]
        best = int(np.argmax(gains))
        achieved = gains[best]
        previous = feasible[best]
        if achieved > float(certificate.regret_upper[actor]) + CHECK_TOLERANCE:
            raise ArithmeticError("The checked feasible gain exceeds the exact enclosure")
        independent = ""
        if bins == 12:
            alternate_baseline = experiment.evaluate([0], [0, 24], HORIZON, method="RK45")[0]
            alternate = experiment.evaluate(previous, ages, HORIZON, method="RK45")[0] - alternate_baseline
            if abs(alternate - achieved) > CHECK_TOLERANCE:
                raise ArithmeticError("Distinct finite-horizon integrators disagree")
            independent = "agree_within_2e-10"
        stages.append(dict(**key, actor=ACTORS[actor], bins=bins, optimizer_starts=len(outcomes),
                           reported_optimizer_non_success=sum(not ok for _, ok, _ in outcomes),
                           finite_horizon_gain=f"{max(0, achieved):.6g}", alternate_integrator_status=independent,
                           exact_infinite_horizon_gain_upper=report_decimal(certificate.regret_upper[actor]),
                           omitted_payoff_tail_bound="6.758e-12", selected_offsets=";".join(f"{x:.8g}" for x in previous)))
    if experiment.tail_difference(HORIZON) > 6.758e-12:
        raise ArithmeticError("The stated payoff tail no longer encloses the numerical experiment")
    return stages


def write_csv(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        out = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def regret_brackets(game):
    rows = []
    for beta in PAIRS:
        stage = short_departure_bounds(game, beta, INITIAL, use_correction=False)
        joint = short_departure_bounds(game, beta, INITIAL, use_correction=True)
        for i, actor in enumerate(ACTORS):
            for policy, record in (("stage", stage[i]), ("joint", joint[i])):
                lower, upper, offset, point, error, duration, action_error = record
                rows.append(dict(
                    beta_c=beta[0], beta_u=beta[1], actor=actor, policy=policy,
                    value_order=1 if policy == "stage" else 2,
                    registered_start_gain_lower=report_decimal(lower, lower=True),
                    uniform_gain_upper=report_decimal(upper),
                    uniform_hamiltonian_advantage_upper=report_decimal(upper * game.discount[i]),
                    uniform_action_gap_upper=report_decimal(action_error),
                    deviation_offset_exact=str(offset), deviation_duration_years=str(duration),
                    approximate_value_foc_at_start_rounded_up=report_decimal(point),
                    uniform_foc_error_upper=report_decimal(error),
                    stage_lower_exceeds_joint_upper=bool(stage[i][0] > joint[i][1]),
                ))
    return rows


def main():
    base = GameParameters(**yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"])
    game = JointCorrection(base)
    stage_history = ROOT / "outputs/scenario/feedback_best_response/nested_search.csv"
    with stage_history.open(encoding="utf-8") as stream:
        prior = {(float(r["beta_c"]), float(r["beta_u"]), r["actor"]): r for r in csv.DictReader(stream) if r["bins"] == "12"}
    certificates, profiles, deviations, coefficients = [], [], [], []
    for direction, vec in zip(("beta_c", "beta_u"), game.alpha):
        for actor, poly in zip(ACTORS, vec):
            coefficients.extend(dict(actor=actor, direction=direction, x_power=e[0], y_power=e[1], m_power=e[2],
                                     n_power=e[3], exact_coefficient=str(value)) for e, value in poly.terms() if value)

    for beta in PAIRS:
        p = base.with_updates(beta_c=beta[0], beta_u=beta[1])
        reg = dict(beta_c=beta[0], beta_u=beta[1])
        stage, joint = (certify_profile(game, beta, use_correction=corrected) for corrected in (False, True))
        if stage.box != joint.box:
            raise ArithmeticError("Policies must be certified on a common state box")
        certs = []
        for name, certificate in (("stage", stage), ("joint", joint)):
            controls, _ = game.profile(beta, use_correction=name == "joint")
            z_star, largest_real = stationary_check(p, game, controls, certificate)
            certs.append(controls)
            for i, actor in enumerate(ACTORS):
                certificates.append(dict(**reg, policy=name, actor=actor, x_lo=str(certificate.box[0][0]),
                                         x_hi=str(certificate.box[0][1]), y_lo=str(certificate.box[1][0]),
                                         y_hi=str(certificate.box[1][1]), pipeline_support="0;1",
                                         action_margin_lower=report_decimal(certificate.action_margin, lower=True),
                                         contraction_rate_per_year_lower=report_decimal(certificate.contraction_rate, lower=True),
                                         exact_regret_upper=report_decimal(certificate.regret_upper[i]),
                                         exact_hamiltonian_derivative_upper=report_decimal(certificate.hamiltonian_derivative_upper[i]),
                                         exact_value_approximation_flow_residual_upper=report_decimal(certificate.hjb_flow_residual_upper[i]),
                                         older_whole_cube_stage_upper=f"{feedback_regret_bound(p, actor).upper_discounted_gain:.9g}" if name == "stage" else ""))
                observed, baseline = checked_hamiltonian(p, game, controls, certificate, i, z_star)
                experiment = PolicyExperiment(p, game, controls, i, INITIAL)
                profiles.append(dict(**reg, policy=name, actor=actor,
                                     initial_action=f"{experiment.policy(experiment.initial)[i]:.9g}",
                                     discounted_value_at_registered_start=f"{baseline:.9g}",
                                     stationary_capability_targeted=f"{z_star[i]:.9g}", stationary_action=f"{z_star[2 + i]:.9g}",
                                     stationary_jacobian_largest_real_eigenvalue=f"{largest_real:.9g}",
                                     four_state_sample_numerical_max_hamiltonian_derivative=f"{observed:.6g}" if any(beta) else "zero_at_beta_zero",
                                     numerical_profile_value_hjb_residual_below="2e-10"))

        for i, actor in enumerate(ACTORS):
            case = deviation_checks(p, game, certs[1], joint, reg, i)
            for row in case:
                record = prior[(*beta, actor)]
                row["prior_stage_12_bin_gain_comparator"] = record["achieved_gain"]
                row["prior_stage_comparator_is_measured_with_distinct_state_opponent"] = True
            deviations.extend(case)
        print(f"Certified and evaluated joint policy at beta={beta}", flush=True)

    OUT.mkdir(parents=True, exist_ok=True)
    write_csv("certificate", certificates)
    write_csv("profile_comparison", profiles)
    write_csv("deviation_search", deviations)
    write_csv("first_order_coefficients", coefficients)
    brackets = regret_brackets(game)
    write_csv("regret_brackets", brackets)
    report = dict(analytic_brackets=len(brackets),
                  strict_improvements_at_registered_start=sum(row["stage_lower_exceeds_joint_upper"]
                                                             for row in brackets if row["policy"] == "joint"),
                  optimizer_non_successes=sum(row["reported_optimizer_non_success"] for row in deviations),
                  passed=True, classification="hypothetical_coupled_polynomial_feedback",
                  rational_linear_equations=game.first_order_equations, exogenous_response_directions=2,
                  centered_state_anchor=[str(x) for x in game.center], certified_signed_boxes=len(PAIRS),
                  certified_actor_policy_bounds=len(certificates), nested_clock_searches=len(deviations),
                  distinct_integrator_gain_checks=len(PAIRS) * 2, sampled_state_profile_residual_checks=len(profiles) * 4,
                  infinite_horizon_regret_certificate_uses_ode=False, approximate_gain_search_uses_ode=True,
                  global_over_the_unit_cube=False, exact_nonzero_feedback_mpe=False, empirical_calibration=False,
                  coupled_hamiltonian_first_derivative_matches_exactly_for_approximate_value=True,
                  asymptotic_uniform_regret_upper_order=4, round_upper_decimal_digits=10)
    (OUT / "analysis.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
