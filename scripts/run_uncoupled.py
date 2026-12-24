"""Closed-form rest states and certified contraction bounds when complementarity is zero."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from weaponized.game.uncoupled import contraction_constant, rest_state, side, solve_path  # noqa: E402

OUT = ROOT / "outputs/scenario/uncoupled"
GAME = [dict(a=.8, k=1., g=.12, delta=.08, kappa=.5, rho=.2), dict(a=.8, k=1., g=.10, delta=.07, kappa=.5, rho=.2)]
ACTORS = ("us", "china")


def direct_optimum(p, seed, horizon=40.0, dt=0.5, capability=0.25):
    """Maximize the discretized payoff itself. It uses neither shadow costs nor the optimality map."""
    n, rng = round(horizon/dt), np.random.default_rng(seed)
    parts = 5
    h = dt/parts

    def loss(u):
        s, m, total = 0.0, 1 - capability, 0.0
        for t in range(n):
            for part in range(parts):
                middle = u[t] + (s - u[t])*np.exp(-p.pipeline*h/2)
                rate = p.depreciation + p.growth*np.exp(p.response*middle)
                next_m = p.depreciation/rate + (m - p.depreciation/rate)*np.exp(-rate*h)
                weight = np.exp(-p.discount*(t*dt + (part + .5)*h))*h
                if t == n - 1 and part == parts - 1:
                    weight /= 1 - np.exp(-p.discount*h)
                total += weight*(p.gain*u[t]*(m + next_m)/2 - p.cost*u[t]**2/2)
                s, m = u[t] + (s - u[t])*np.exp(-p.pipeline*h), next_m
        return -total
    found = minimize(loss, rng.uniform(0, 1, n), bounds=[(0, 1)]*n, method="L-BFGS-B", options=dict(maxiter=60, maxfun=10**5, ftol=1e-13))
    return found.x


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.10g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"]
    own = [{name: base[f"{name}_{mine}"] for name in ("a", "k", "rho")} | dict(g=base[f"g_{target}"], delta=base[f"delta_{target}"], kappa=base[f"kappa_{target}"])
           for mine, target in (("u", "c"), ("c", "u"))]
    assert own == [{k: row[k] for k in own[0]} for row in GAME]
    rows, constants, checks = [], [], []
    for i, actor in enumerate(ACTORS):
        for b in (-.7, .7):   # the constant rises with the size of the response on each side of zero
            constants.append(dict(actor=actor, response=b, contraction_constant_upper_bound=float(contraction_constant(side(GAME, i, b)).b)))
        for b in (0., .1, .35, .7, 1.5, 3.):
            r = rest_state(side(GAME, i, b))
            rows.append(dict(actor=actor, response=b, action=float(r["action"]), capability=float(r["capability"]), leverage=float(r["leverage"]),
                             marginal_withdrawal_share=float(r["marginal_withdrawal_share"]), convergence_proved=bool(float(contraction_constant(side(GAME, i, b)).b) < 1)))
        p = side(GAME, i, .7)
        path = solve_path(p)
        exact = rest_state(p)
        optimum = direct_optimum(p, seed=i)
        grid = np.array([path["action"][round((t + .5)*.5/.05)] for t in range(20)])   # first ten model years
        checks.append(dict(actor=actor, response=.7, path_converged=path["converged"], end_gap_to_closed_form=float(abs(path["action"][-1] - exact["action"])),
                           largest_gap_to_direct_optimum_first_ten_years=float(np.max(np.abs(optimum[:20] - grid)))))
    write("rest_states", rows)
    write("contraction", constants)
    write("numerical_checks", checks)
    ordered = all(x["leverage"] > y["leverage"] for x, y in zip(rows, rows[1:]) if x["actor"] == y["actor"])
    result = dict(classification="hypothetical_scenario", parameters_empirical=False, complementarity=0.0, computer_assisted_existence=False,
                  passed=ordered and all(r["contraction_constant_upper_bound"] < 1 for r in constants)
                  and all(c["path_converged"] and c["end_gap_to_closed_form"] < 1e-6 and c["largest_gap_to_direct_optimum_first_ten_years"] < .01 for c in checks),
                  proof="docs/uncoupled_theorem.md", specialist_review=False, registered_complementarity=.15,
                  not_claimed=["uniqueness among strategies that condition on the rival's block", "convergence at every positive parameter value", "any estimate of a response"])
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in rows + constants + checks:
        print(r)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
