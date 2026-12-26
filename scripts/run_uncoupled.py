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

from weaponized.game import functional_forms as forms  # noqa: E402
from weaponized.game.uncoupled import Side, comparison, contraction_constant, leaving_response, payoff, rest_state, side, solve_path  # noqa: E402

OUT = ROOT / "outputs/scenario/uncoupled"
FORMS = [("exponential", 1, 1), ("exponential", 1, 2), ("exponential", .5, 2), ("exponential", 2, .5), ("linear", 1, 1), ("linear", 1, 2)]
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


def restraint(response, dates=np.arange(0., 61., 3.)):
    """Is refraining for ever worth more than the own-target equilibrium, at every date on the path without restrictions?

    Start: capability .25 on both sides and empty pipelines. Then "refrain while both pipelines are empty, else play the
    own-target strategy" is a second equilibrium, because an emptied pipeline cannot be reached again.
    """
    dt, rows = .05, []
    for date in dates:
        paths = []
        for i in range(2):
            p = side(GAME, i, response)
            top = p.growth/(p.growth + p.depreciation)
            r0 = top + (.25 - top)*np.exp(-(p.growth + p.depreciation)*date)
            path = solve_path(p, capability=r0, dt=dt)
            t = dt*np.arange(len(path["action"]))
            w = np.exp(-p.discount*t)*dt
            w[0] /= 2
            idle = 1 - (top + (r0 - top)*np.exp(-(p.growth + p.depreciation)*t))
            paths.append(dict(w=w, u=path["action"], m=path["lack"], s=path["pipeline"], idle=idle, p=p))
        for i, actor in enumerate(ACTORS):
            own, other = paths[i], paths[1 - i]
            p = own["p"]
            play = own["w"] @ (p.gain*own["u"]*own["m"] - p.cost*own["u"]**2/2) + other["w"] @ (.2*(1 - other["m"]) - .5*other["u"]*other["m"] - .05*other["s"]**2/2)
            rows.append((actor, float(date), float(other["w"] @ (.2*(1 - other["idle"])) - play)))
    return [dict(response=response, actor=a, least_gain_from_mutual_restraint=min(g for x, _, g in rows if x == a), at_date=min((g, d) for x, d, g in rows if x == a)[1], gain_at_start=next(g for x, d, g in rows if x == a and d == 0)) for a in ACTORS]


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
            constants.append(dict(actor=actor, response=b, contraction_constant_upper_bound=float(contraction_constant(side(GAME, i, b)).b),
                                  with_every_pipeline_in_unit_interval=float(contraction_constant(side(GAME, i, b), whole_box=True).b)))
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
    limit = Side(gain=3., cost=1., growth=1., depreciation=1., pipeline=1., discount=1.)
    leaves = leaving_response(limit)
    pairs = [("supervisor's example", limit, .05, .10), ("just past the limit", limit, .05, leaves + .01), ("far past the limit", limit, .05, 3.),
             ("U.S. baseline without complementarity", side(GAME, 0), 0., .7), ("China baseline without complementarity", side(GAME, 1), 0., .7)]
    compared = [dict(example=name, gain_over_cost=p.gain/p.cost, response_low=low, response_high=high) | comparison(p, low, high) | dict(contraction_bound_at_high=float(contraction_constant(p.at(high)).b)) for name, p, low, high in pairs]
    write("comparisons", compared)
    # A rest state that is not optimal even from itself: a slowly growing oscillation around it pays more.
    wild = Side(gain=50., cost=1., growth=1., depreciation=.5, pipeline=1., discount=.05, response=1.5)
    at, period = rest_state(wild), 2*np.pi/3
    swing = lambda t: at["action"] + (.1*np.exp(wild.discount*t/2)*np.cos(3*t) if t < 6*period else 0.)
    unsettled = []
    for steps in (200, 400):
        stay, move = (payoff(wild, c, 60, period, steps) for c in (lambda t: at["action"], swing))
        unsettled.append(dict(steps_per_cycle=steps, rest_action=float(at["action"]), largest_action=float(at["action"] + .1*np.exp(wild.discount*3*period)), payoff_of_staying_to_horizon=float(stay), gain_from_oscillating=float(move - stay)))
    write("unsettled", unsettled)
    second = [row for b in (0., .35, .7, 1.) for row in restraint(b)]
    write("second_equilibrium", second)
    general = []
    for form, theta, eps, g, delta, low, high in [(*f, .12, .08, 0, .7) for f in FORMS] + [("runs out", 1, 1, .3, .3, 8, 25)]:
        p = dict(a=.8, k=1., g=g, delta=delta, kappa=.5, rho=.2, theta=theta, eps=eps)
        found, ends = forms.compare(p, form, low, high), [forms.direct_optimum(p, form, b) for b in (low, high)]
        general.append(dict(growth=form, gain_power=theta, marginal_cost_power=eps, response_from=low, response_to=high) | {k: float(v) for k, v in found.items()}
                       | dict(largest_gap_of_direct_optimum_years_5_to_30=round(max(max(most - rest, rest - least) for rest, least, most in ends), 4)))
    write("functional_forms", general)
    write("rest_states", rows)
    write("contraction", constants)
    write("numerical_checks", checks)
    ordered = all(x["leverage"] > y["leverage"] for x, y in zip(rows, rows[1:]) if x["actor"] == y["actor"])
    result = dict(classification="hypothetical_scenario", parameters_empirical=False, complementarity=0.0, computer_assisted_existence=False,
                  passed=ordered and compared[0]["withdrawal_share"] == 0 and compared[0]["log_fall"] > 0 and compared[1]["withdrawal_share"] < .5 and min(r["withdrawal_share"] for r in compared[3:]) > .5 and min(r["gain_from_oscillating"] for r in unsettled) > .01 and min(r["least_gain_from_mutual_restraint"] for r in second[:6]) > 0 and all(r["contraction_constant_upper_bound"] < 1 for r in constants) and all(r["largest_gap_of_direct_optimum_years_5_to_30"] < .002 for r in general) and all(r["log_fall"] > 0 and r["withdrawal_share"] >= r["bound"] for r in general[:-1]) and general[-1]["log_fall"] < 0
                  and all(c["path_converged"] and c["end_gap_to_closed_form"] < 1e-6 and c["largest_gap_to_direct_optimum_first_ten_years"] < .01 for c in checks),
                  proof="docs/uncoupled_theorem.md", specialist_review=False, registered_complementarity=.15,
                  equilibrium_unique_among_all_strategies=False, not_claimed=["uniqueness among continuous strategies that condition on the rival's block", "convergence at every positive parameter value", "that the rest state is optimal where paths do not settle", "any estimate of a response"])
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in rows + constants + checks + compared + unsettled + second + general:
        print(r)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
