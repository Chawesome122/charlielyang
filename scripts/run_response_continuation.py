"""Characteristic structure, exact existence and regret at moderate response."""

import csv
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
import yaml

from weaponized.game.feedback_existence import certify
from weaponized.game.feedback_linearization import (
    certified_cross_signs, dense, formula_symbol, homogeneous_operator, nonsingular_mod_prime,
    numerical_symbol, symbolic_characteristic, zero_response_gradient,
)
from weaponized.game.feedback_series import ResponseSeries, evaluate
from weaponized.game.joint_feedback_correction import JointCorrection, short_departure_bounds
from weaponized.game.primitives import GameParameters, dynamics, payoffs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/response_continuation"
ACTORS = ("US", "China")
STATE = ("target_capability_china", "target_capability_us", "pipeline_china", "pipeline_us")


def directed(x, lower=False, digits=8):
    with localcontext() as ctx:
        ctx.prec = digits
        ctx.rounding = ROUND_FLOOR if lower else ROUND_CEILING
        n, d = (x.numerator, x.denominator) if not hasattr(x, "q") else (int(x.p), int(x.q))
        return str(Decimal(n) / Decimal(d))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        out = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def parameters():
    return GameParameters(**yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"])


def existence_case(case, start):
    """One rational certificate plus floating-point checks on original primitives."""
    base = parameters()
    game = JointCorrection(base)
    t, order = float(case["beta"]), case["order"]
    series = ResponseSeries(game, order=order)
    row = dict(beta=t, half_width=case.get("half_width", 0), polynomial_order=order)
    try:
        c = certify(series, t, order, half_width=case.get("half_width", 0), radii=case.get("radii"))
    except ValueError as error:
        return row | dict(exact_equilibrium_exists="not_certified", reason=str(error)), None
    p = base.with_updates(beta_c=t, beta_u=t)
    center = np.array([float(x) for x in c.center])
    light = [[{e: float(v) for e, v in q.items()} for q in group] for group in (c.value, c.actions)]
    policy = lambda z: [evaluate(q, np.atleast_2d(z) - center) for q in light[1]]
    # Original primitives, sampled HJB residual against its rational norm bound.
    rng = np.random.default_rng(20261011)
    box = np.array([[float(a), float(b)] for a, b in c.box])
    z = rng.uniform(box[:, 0], box[:, 1], (3000, 4))
    u = policy(z)
    drift, flow = dynamics(z, *u, p), payoffs(z, *u, p)
    residual = 0
    for i in range(2):
        gradient = [evaluate({e[:l] + (e[l] - 1,) + e[l + 1:]: v * e[l] for e, v in light[0][i].items() if e[l]}, z - center) for l in range(4)]
        rate = (p.rho_u, p.rho_c)[i]
        residual += np.max(abs(rate * evaluate(light[0][i], z - center) - flow[i] - sum(g * drift[:, l] for l, g in enumerate(gradient))))
    if residual > float(c.residual_norm) + 1e-12:
        raise ArithmeticError("Sampled HJB residual exceeds the rational norm")

    def field(_, y):
        a = [x[0] for x in policy(y[:4])]
        return np.r_[dynamics(y[:4], *a, p), payoffs(y[:4], *a, p)]
    grid = np.linspace(0, 160, 1601)
    path = solve_ivp(field, (0, 160), np.r_[start, 0, 0], method="DOP853", rtol=1e-11, atol=1e-12, t_eval=grid)
    nodes, weights = np.polynomial.legendre.leggauss(8)
    total = np.zeros(2)
    dense_path = solve_ivp(lambda s, y: dynamics(y, *[x[0] for x in policy(y)], p), (0, 160), start, method="DOP853",
                           rtol=1e-11, atol=1e-12, dense_output=True).sol
    for a, b in zip(grid[:-1:10], grid[10::10]):
        s = (a + b) / 2 + (b - a) / 2 * nodes
        y = dense_path(s).T
        total += (b - a) / 2 * (np.exp(-p.rho_u * s) * np.array(payoffs(y, *policy(y), p))) @ weights
    start_value = [evaluate(q, np.atleast_2d(start) - center)[0] for q in light[0]]
    # Residual E gives |V_policy - P| <= sup|E| / rho for the polynomial policy itself.
    gap = np.max(abs(total - start_value))
    if gap > float(c.residual_norm) / p.rho_u + 1e-9:
        raise ArithmeticError("Integrated policy value contradicts the residual bound")
    joint = game.compile(game.profile((t, t))[0])[0]
    joint_gap = max(np.max(abs(np.array([joint(x)[i] for x in z[:400]]) - u[i][:400])) for i in range(2))
    row |= dict(exact_equilibrium_exists="certified", reason="")
    row |= {f"box_{n}_{side}": float(v) for n, pair in zip(STATE[:2], c.box) for side, v in zip(("low", "high"), pair)}
    row |= {f"radius_{n}": float(r) for n, r in zip(STATE, c.radii)}
    row |= dict(minimum_transport_slack_lower=directed(c.minimum_slack, True), residual_norm_upper=directed(c.residual_norm),
                quadratic_constant_upper=directed(c.quadratic_constant), contraction_product_upper=directed(c.contraction),
                action_error_us_upper=directed(c.action_error[0]), action_error_china_upper=directed(c.action_error[1]),
                value_error_upper=directed(c.value_error[0]), interior_action_margin_lower=directed(c.action_margin, True),
                sampled_hjb_residual_sum=f"{residual:.6g}", integrated_value_gap=f"{gap:.2g}",
                joint_correction_sampled_action_distance=f"{joint_gap:.6g}")
    acts = [x[0] for x in policy(np.array(start))]
    equilibrium = dict(beta=t, half_width=row["half_width"])
    for i, a in enumerate(ACTORS):
        value, slack = start_value[i], float(c.value_error[i]) + 1e-12
        equilibrium |= {f"value_{a}_lower": round(value - slack - 5e-10, 9), f"value_{a}_upper": round(value + slack + 5e-10, 9),
                        f"action_{a}": round(acts[i], 8), f"action_{a}_error_upper": float(c.action_error[i])}
    equilibrium |= {f"approximate_steady_{n}": float(v) for n, v in zip(STATE, c.center)}
    return row, equilibrium


def departure_case(beta, start):
    game = JointCorrection(parameters())
    rows = []
    bounds = {}
    for name, corrected in (("stage", False), ("joint", True)):
        try:
            bounds[name] = short_departure_bounds(game, (beta, beta), start, use_correction=corrected)
        except ValueError as error:
            return [dict(beta=beta, actor=a, stage_start_gain_lower="", stage_uniform_gain_upper="", joint_start_gain_lower="",
                         joint_uniform_gain_upper="", strict_improvement_at_start="not_certified", reason=str(error)) for a in ACTORS]
    for i, a in enumerate(ACTORS):
        s, j = bounds["stage"][i], bounds["joint"][i]
        rows.append(dict(beta=beta, actor=a, stage_start_gain_lower=directed(s[0], True), stage_uniform_gain_upper=directed(s[1]),
                         joint_start_gain_lower=directed(j[0], True), joint_uniform_gain_upper=directed(j[1]),
                         strict_improvement_at_start="certified" if s[0] > j[1] else "not_separated", reason=""))
    return rows


def main():
    config = yaml.safe_load((ROOT / "configs/claude_iteration1.yaml").read_text())["response_continuation"]
    OUT.mkdir(parents=True, exist_ok=True)
    start = config["start"]
    base = parameters()
    game = JointCorrection(base)
    with ProcessPoolExecutor(4) as pool:
        cases = config["existence"]["equal_responses"] + config["existence"]["interval"]
        order = sorted(cases, key=lambda c: -c["order"])
        existence = {id(c): pool.submit(existence_case, c, start) for c in order}
        betas = [s * b for s in (1, -1) for b in config["equal_responses"]]
        departures = [pool.submit(departure_case, b, start) for b in betas]

        symbolic = symbolic_characteristic()
        box = ((.23, .63), (.23, .63), (0, 1), (0, 1))
        signs = certified_cross_signs(game, box)
        zero = base.with_updates(beta_c=0., beta_u=0.)
        rng = np.random.default_rng(20261011)
        rows, worst = [], 0
        for name, z in (("registered_start", start), ("zero_response_steady_state", [float(x) for x in game.center]), ("other_interior", [.5, .3, .7, .2])):
            z, gradient = np.array(z, float), zero_response_gradient(game, z)
            for xi in rng.normal(size=(20, 4)):
                worst = max(worst, abs(numerical_symbol(z, gradient, xi, zero) - formula_symbol(z, gradient, xi, zero)[0]).max())
            angles = np.linspace(0, np.pi, 3601)[:-1]
            roots = [np.linalg.eigvals(formula_symbol(z, gradient, np.array([0, 0, np.cos(a), np.sin(a)]), zero)[0]) for a in angles]
            imaginary = np.array([abs(r.imag).max() for r in roots])
            c = formula_symbol(z, gradient, np.ones(4), zero)[1]
            rows.append(dict(state=name, cross_effect_us=round(c[0], 10), cross_effect_china=round(c[1], 10),
                             share_of_pipeline_directions_complex=round(float((imaginary > 1e-9).mean()), 4),
                             largest_growth_per_unit_frequency=round(float(imaginary.max()), 8)))
        write("characteristics", rows)
        blocks = []
        for n in range(1, 11):
            entries, size = homogeneous_operator(game, n)
            blocks.append(dict(degree=n, unknowns=size, exactly_nonsingular=nonsingular_mod_prime(entries, size, game.discount[0]),
                               largest_real_transport_eigenvalue=round(float(np.linalg.eigvals(dense(entries, size)).real.max()), 8)))
        write("polynomial_solvability", blocks)
        results = [existence[id(c)].result() for c in cases]
        regret = [r for d in departures for r in d.result()]
    keys = max((r for r, _ in results), key=len)
    write("existence_certificates", [{k: r.get(k, "") for k in keys} for r, _ in results])
    equilibrium = [e for _, e in results if e]
    write("equilibrium_start", equilibrium)
    write("regret_continuation", regret)
    certified = sorted(r["beta"] for r, _ in results if r["exact_equilibrium_exists"] == "certified")
    refused = sorted(r["beta"] for r, _ in results if r["exact_equilibrium_exists"] != "certified")
    analysis = dict(
        passed=bool(symbolic["characteristic_identity"] and symbolic["indefinite_identity"] and all(b < 0 for _, b in signs)
                    and all(b["exactly_nonsingular"] for b in blocks) and worst < 1e-9 and .7 in certified),
        classification="theoretical_with_hypothetical_parameters",
        characteristic_identity_symbolic=bool(symbolic["characteristic_identity"]),
        discriminant_indefinite_symbolic=bool(symbolic["indefinite_identity"]),
        cross_effect_ranges_on_registered_box=[[float(a), float(b)] for a, b in signs],
        numerical_symbol_maximum_error=float(f"{worst:.2g}"),
        certified_equal_responses=certified, not_certified_equal_responses=refused,
        default_response_equilibrium_exists=.7 in certified,
        equilibrium_domain="every state in the printed invariant box, including the registered start",
        uniqueness_claimed=False, equilibrium_outside_box_claimed=False, nonexistence_claimed=False,
        every_response_between_grid_points_certified=False, empirical_calibration=False,
        ill_posedness_scope="frozen linearized terminal-value problem in Sobolev or smooth classes",
        strict_start_improvement_betas=sorted({r["beta"] for r in regret if all(
            q["strict_improvement_at_start"] == "certified" for q in regret if q["beta"] == r["beta"])}),
    )
    (OUT / "analysis.json").write_text(json.dumps(analysis, indent=2) + "\n")
    print(json.dumps(analysis, indent=2))


if __name__ == "__main__":
    main()
