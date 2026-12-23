"""Do the main comparative statics survive other primitives? Registered in configs/claude_iteration4.yaml.

Ordinary numerical equilibria (analytic collocation), not certificates. Each case is solved at
the response pair and at four neighbours. Every failed claim is written out.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from weaponized.game.analytic_feedback import Cell  # noqa: E402

OUT = ROOT / "outputs/scenario/parameter_directions"
BASE = dict(beta=(0., 0.), growth=(.12, .10), delta=(.08, .07), kappa=(.5, .5), discount=(.2, .2), a=(.8, .8), damage=(.5, .5),
            cost=(1., 1.), h=(.05, .05), b=(.2, .2), q=(.15, .15))
NAMES = dict(cost="cost", damage="damage", complementarity="q", discount="discount", adjustment="kappa")
START, STEP = np.array([.25, .25, 0., 0.]), .02


class Solved:
    """One numerical equilibrium on capabilities from .2 up to an invariant bound."""

    def __init__(self, c, degree=9):
        top = [c["growth"][i] * np.exp(max(0, c["beta"][i])) for i in range(2)]
        box = [(.2, top[i] / (top[i] + c["delta"][i]) + .01) for i in range(2)] + [(0., 1.)] * 2
        center = np.array([.35 * a + .65 * b for a, b in box[:2]] + [.4, .4])
        radii = 1.02 * np.array([max(center[l] - box[l][0], box[l][1] - center[l]) for l in range(4)])
        self.c, self.cell = c, Cell(c, center, radii, (), degree)
        self.v = self.cell.newton(steps=15)
        g = self.cell.gradient(self.v)
        self.u = np.array(self.cell.actions(g))
        self.value = np.array(self.v)
        self.e = self.cell.alg.exponents[:, :4]
        rng = np.random.default_rng(4)
        z = np.array([a + (b - a) * rng.random(300) for a, b in box]).T
        self.corners = np.array(np.meshgrid(*box, indexing="ij")).reshape(4, -1).T
        self.residual = max(float(np.abs(self.gap(z, i)).max()) for i in range(2))
        acts = self.poly(self.u, np.vstack([z, self.corners]))
        self.action_range = float(acts.min()), float(acts.max())

    def poly(self, coefficients, z):
        y = (np.atleast_2d(z) - self.cell.center) / self.cell.radii
        n = int(self.e.max()) + 1
        p = y[:, :, None]**np.arange(n)
        terms = np.prod([p[:, l][:, self.e[:, l]] for l in range(4)], axis=0)
        return terms @ np.atleast_2d(coefficients).T

    def drift(self, z, u):
        c, r, s = self.c, z[:, :2], z[:, 2:]
        g, d, b, k = (np.array(c[x]) for x in ("growth", "delta", "beta", "kappa"))
        return np.hstack([g * (1 - r) * np.exp(b * s) - d * r, k * (u - s)])

    def gap(self, z, i):
        """Equation error at states, evaluated without truncation."""
        c, j, u = self.c, 1 - i, self.poly(self.u, z)
        r, s = z[:, :2], z[:, 2:]
        flow = (c["a"][i] * u[:, i] * (1 - r[:, i]) - c["damage"][i] * u[:, j] * (1 - r[:, j]) - c["cost"][i] * u[:, i]**2 / 2 - c["h"][i] * s[:, j]**2 / 2
                + c["b"][i] * r[:, j] + c["q"][i] * u[:, i] * u[:, j])
        grad = self.poly(np.array(self.cell.gradient(self.v)[i]), z)
        return c["discount"][i] * self.poly(self.value[i], z)[:, 0] - flow - (grad * self.drift(z, u)).sum(1)

    def walk(self, z, years, step=.1):
        """RK4 path and discounted leverage of each player."""
        z, total, rho = np.atleast_2d(z).astype(float), np.zeros((len(np.atleast_2d(z)), 2)), np.array(self.c["discount"])
        f = lambda x: self.drift(x, self.poly(self.u, x))
        lev = lambda x: self.poly(self.u, x) * (1 - x[:, :2])
        t = 0.
        for _ in range(int(round(years / step))):
            k1 = f(z); k2 = f(z + step / 2 * k1); k3 = f(z + step / 2 * k2); k4 = f(z + step * k3)
            mid, new = z + step / 2 * k2, z + step / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            total += step / 6 * (np.exp(-rho * t) * lev(z) + 4 * np.exp(-rho * (t + step / 2)) * lev(mid) + np.exp(-rho * (t + step)) * lev(new))
            z, t = new, t + step
        return z, total

    def summary(self):
        ends, _ = self.walk(np.vstack([START, self.corners]), 160.)
        rest = ends[0]
        u0, u = self.poly(self.u, START)[0], self.poly(self.u, rest)[0]
        lead = u * (1 - rest[:2])
        _, cum = self.walk(START, min(160., 12 / min(self.c["discount"])), .1)
        return dict(leverage=np.log(lead), kept=np.log(lead / (u0 * (1 - START[:2]))), start=u0, value=self.poly(self.value, START)[0], cumulative=np.log(cum[0]),
                    spread=float(np.abs(ends - rest).max()), rest=rest)


def study(job):
    name, setting, c, beta = job
    make = lambda d0=0., d1=0.: Solved(c | dict(beta=(beta[0] + d0, beta[1] + d1)))
    base = make()
    s, d = base.summary(), []
    for j in range(2):
        a, b = (make(*(x * STEP * np.eye(2)[j])).summary() for x in (1, -1))
        d.append({k: (a[k] - b[k]) / (2 * STEP) for k in ("leverage", "kept", "start", "value", "cumulative")})
    row = dict(direction=name, setting=setting, beta_target_china=beta[0], beta_target_us=beta[1], residual=base.residual, least_action=base.action_range[0], largest_action=base.action_range[1],
               rest_spread=s["spread"])
    for i, actor in enumerate(("us", "china")):
        for k in ("leverage", "kept", "start", "cumulative", "value"):
            row[f"d_{k}_{actor}"] = float(d[i][k][i])
        row[f"d_target_value_{actor}"] = float(d[i]["value"][1 - i])
        row[f"d_leverage_cross_{actor}"] = float(d[1 - i]["leverage"][i])
    gap = [d[j]["kept"][0] - d[j]["kept"][1] for j in range(2)]
    row["tie_slope"] = float(-gap[0] / gap[1])
    both = lambda k, sign: all(sign * row[f"{k}_{a}"] > 0 for a in ("us", "china"))
    row.update(long_run_leverage=both("d_leverage", -1), share_kept=both("d_kept", -1), start_action=both("d_start", -1), restrictor_value=both("d_value", -1),
               target_value=both("d_target_value", 1), cumulative=both("d_cumulative", -1), one_rest_state=s["spread"] < 1e-5)
    return row


def main():
    plan = yaml.safe_load((ROOT / "configs/claude_iteration4.yaml").read_text())
    cases = [("baseline", "", BASE)]
    for name, item in plan["directions"].items():
        for x in item.get("values", []):
            cases.append((name, x, BASE | {NAMES[name]: (float(x),) * 2}))
        for x in item.get("factors", []):
            cases.append((name, f"x{x}", BASE | dict(delta=tuple(v * x for v in BASE["delta"]))))
    jobs = [(n, s, c, tuple(b)) for n, s, c in cases for b in plan["responses"]]
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(study, jobs))
    with (OUT / "cases.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    claims = {k: dict(statement=v, holds=sum(r[k] for r in rows), cases=len(rows), fails=[[r["direction"], str(r["setting"]), r["beta_target_china"], r["beta_target_us"]] for r in rows if not r[k]])
              for k, v in plan["claims"].items()}
    result = dict(classification="hypothetical_scenario", certified=False, parameters_empirical=False, method="numerical collocation, not certified", passed=len(rows) == 52, claims=claims, largest_residual=max(r["residual"] for r in rows),
                  cases_with_an_action_outside_limits=[[r["direction"], str(r["setting"]), r["beta_target_china"], r["beta_target_us"]] for r in rows if r["least_action"] < 0 or r["largest_action"] > 1],
                  tie_slope_range=[min(r["tie_slope"] for r in rows), max(r["tie_slope"] for r in rows)])
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
