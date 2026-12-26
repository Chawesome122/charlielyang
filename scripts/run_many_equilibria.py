"""One controller's equation with one responding target: the analytic family, and the other smooth equilibria where that
controller wants a stronger target (Theorem S3). Hypothetical parameters and ordinary numerics.

one_controller.csv     long-run play along the analytic family without pipeline damage to country 1, responses 0 to .7
many_equilibria.csv    other equilibria of the same games: long-run leverage against the static equilibrium at zero response
printed_games.csv      the same question with the printed damage h = .05, by collocation in all four states
"""

import csv
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
from scipy.optimize import fsolve

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from run_larger_responses import EXAMPLES  # noqa: E402
from run_weak_response import TURNS  # noqa: E402
from weaponized.game.one_controller import Neighbours, analytic_family  # noqa: E402
from weaponized.game.weak_response import Weak, baseline  # noqa: E402

OUT = ROOT / "outputs/scenario/weak_response"
NAMES = {"baseline": "Baseline"} | EXAMPLES
KEYS = ("a", "damage", "q", "growth", "delta", "kappa", "discount", "cost")
RESPONSES = tuple(k / 20 for k in range(15))
TOP = {"Example 1": .4, "Example 2": .3, "Example 3": .3, "Example 4": .7}
SHIFTS = [0.] + [side * .01 * 1.5 ** k for side in (1, -1) for k in range(22)]


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def games():
    for name, change in TURNS:
        if name in NAMES:
            yield NAMES[name], {k: tuple(float(x) for x in v) for k, v in baseline(**change).items()}


# --- the printed games, all four states, by least-squares collocation in Chebyshev polynomials ---------------------------

class FourStates:
    DEGREES = (3, 2, 14, 5)

    def __init__(self, p, low, high, points=1100, seed=0):
        self.p, self.low, self.high = p, np.array(low), np.array(high)
        self.e = np.array([e for e in itertools.product(*[range(d + 1) for d in self.DEGREES]) if sum(a / b for a, b in zip(e, self.DEGREES)) <= 1.35])
        self.z = self.sample(np.cos(np.random.default_rng(seed).random((points, 4)) * np.pi))
        self.basis = self.table(self.z)
        k, q = p["cost"], p["q"]
        self.gain = np.array([[k[1], q[0]], [q[1], k[0]]]) / (k[0] * k[1] - q[0] * q[1])

    def sample(self, x):
        return self.low + (x + 1) / 2 * (self.high - self.low)

    def table(self, z):
        x, top = 2 * (z - self.low) / (self.high - self.low) - 1, self.e.max() + 1
        t, d = np.ones((len(z), 4, top)), np.zeros((len(z), 4, top))
        t[:, :, 1], d[:, :, 1] = x, 1
        for n in range(2, top):
            t[:, :, n], d[:, :, n] = 2 * x * t[:, :, n - 1] - t[:, :, n - 2], 2 * t[:, :, n - 1] + 2 * x * d[:, :, n - 1] - d[:, :, n - 2]
        f = [t[:, l, self.e[:, l]] for l in range(4)]
        g = [d[:, l, self.e[:, l]] * 2 / (self.high - self.low)[l] for l in range(4)]
        return f[0] * f[1] * f[2] * f[3], [np.prod([g[l] if l == n else f[l] for l in range(4)], axis=0) for n in range(4)]

    def equations(self, c, beta, z, table):
        p, (b, db) = self.p, table
        m, s, grad = 1 - z[:, :2], z[:, 2:], [[d @ v for d in db] for v in c]
        want = [p["a"][k] * m[:, k] + p["kappa"][k] * grad[k][2 + k] for k in (0, 1)]
        u = [self.gain[k] @ np.array(want) for k in (0, 1)]
        speed = [p["growth"][k] * m[:, k] * np.exp(beta[k] * s[:, k]) - p["delta"][k] * z[:, k] for k in (0, 1)] + [p["kappa"][k] * (u[k] - s[:, k]) for k in (0, 1)]
        gap, cross = [], []
        for k in (0, 1):
            j = 1 - k
            flow = p["a"][k] * u[k] * m[:, k] - p["damage"][k] * u[j] * m[:, j] - p["cost"][k] / 2 * u[k] ** 2 - p["h"][k] / 2 * s[:, j] ** 2 + p["b"][k] * z[:, j] + p["q"][k] * u[k] * u[j]
            gap.append(p["discount"][k] * (b @ c[k]) - flow - sum(f * g for f, g in zip(speed, grad[k])))
            cross.append(p["q"][k] * u[k] - p["damage"][k] * m[:, j] + p["kappa"][j] * grad[k][2 + j])
        return u, speed, gap, cross

    def newton(self, c, beta, keep=1e-8, steps=8):
        b, db = self.basis
        n, points = b.shape[1], len(b)
        for _ in range(steps):
            _, speed, gap, cross = self.equations(c, beta, self.z, self.basis)
            along, jac = sum(f[:, None] * d for f, d in zip(speed, db)), np.zeros((2 * points, 2 * n))
            for k in (0, 1):
                jac[k * points:(k + 1) * points, k * n:(k + 1) * n] += self.p["discount"][k] * b - along
                for y in (0, 1):
                    jac[k * points:(k + 1) * points, y * n:(y + 1) * n] -= (cross[k] * self.gain[1 - k, y] * self.p["kappa"][y])[:, None] * db[2 + y]
            step = np.linalg.lstsq(jac, -np.concatenate(gap), rcond=keep)[0].reshape(2, n)
            c = c + step
            if np.abs(step).max() < 1e-11:
                break
        z = self.low + np.random.default_rng(9).random((3000, 4)) * (self.high - self.low)
        u, _, gap, _ = self.equations(c, beta, z, self.table(z))
        return c, max(float(np.abs(x).max()) for x in gap), min(float(x.min()) for x in u), max(float(x.max()) for x in u)

    def fit(self, f):
        return np.linalg.lstsq(self.basis[0], f(self.z), rcond=1e-13)[0]

    def static(self):
        """The quadratic static equilibrium values at zero response."""
        w = Weak({k: tuple(Q(x).limit_denominator(10 ** 6) for x in v) for k, v in self.p.items()})
        value = lambda v: lambda z: sum(float(x) * np.prod(z ** np.array(e), axis=1) for e, x in v.items())
        return np.array([self.fit(value(v)) for v in w.V]), [float(x) for x in w.rest[2:]]

    def rest(self, c, beta, guess):
        p = self.p

        def state(u):
            fast = [p["growth"][k] * np.exp(beta[k] * u[k]) for k in (0, 1)]
            return np.array([[f / (f + d) for f, d in zip(fast, p["delta"])] + list(u)])
        act = lambda u: np.array([x[0] for x in self.equations(c, beta, state(u), self.table(state(u)))[0]])
        u = fsolve(lambda u: act(u) - u, guess, xtol=1e-12)
        return u, np.log(u * (1 - state(u)[0, :2]))


def printed(job):
    name, p, response, low, amounts = job
    x = p["growth"][0] * np.exp(response) / (p["growth"][0] * np.exp(response) + p["delta"][0])
    high = (x + .002, p["growth"][1] / (p["growth"][1] + p["delta"][1]) + .001, 1., 1.)
    s = FourStates(p, (*low, 0., 0.), high)
    c, u = s.static()
    before = s.rest(c, (0., 0.), u)[1][0]
    for b in np.linspace(0, response, 3)[1:] if response else ():
        c = s.newton(c, (b, 0.), 1e-12)[0]
    rows, target = [], levels(p)[0]
    for amount in amounts:
        power = (p["discount"][0] + p["kappa"][0]) / p["kappa"][0]
        bump = (lambda z: amount * (1 - target) ** power * (z[:, 2] - target) ** (1 - power) / (1 - power)) if target < 0 else (lambda z: amount * z[:, 2])
        d, gap, least, most = s.newton(c + np.array([s.fit(bump), 0 * c[0]]), (response, 0.), 1e-8, 7)
        v, log = s.rest(d, (response, 0.), u)
        rows.append(dict(example=name, response=response, start_moved_by=amount, change_in_log_leverage=f"{log[0] - before:.3f}", restriction=f"{v[0]:.4f}", rival_restriction=f"{v[1]:.4f}", least_action=f"{least:.2f}", largest_action=f"{most:.2f}", residual_below=f"{10. ** np.ceil(np.log10(max(gap, 1e-12))):.0e}"))
    return rows


def levels(p):
    """S_i = u_i + q_j Gamma_i / Delta of the printed game at its zero-response rest state."""
    det = p["cost"][0] * p["cost"][1] - p["q"][0] * p["q"][1]
    m = [p["delta"][i] / (p["growth"][i] + p["delta"][i]) for i in (0, 1)]
    u = [(p["cost"][1 - i] * p["a"][i] * m[i] + p["q"][i] * p["a"][1 - i] * m[1 - i]) / det for i in (0, 1)]
    marginal = [p["q"][i] * u[i] - p["damage"][i] * m[1 - i] - p["kappa"][1 - i] * p["h"][i] * u[1 - i] / (p["discount"][i] + p["kappa"][1 - i]) for i in (0, 1)]
    return [u[i] + p["q"][1 - i] * marginal[i] / det for i in (0, 1)]


def reduced(job):
    """Everything for one example without pipeline damage."""
    name, p = job
    family_rows, many_rows = [], []
    family = analytic_family({k: p[k] for k in KEYS} | dict(b=p["b"][0]), RESPONSES)
    for x in family:
        family_rows.append(dict(example=name, response=x["response"], change_in_log_leverage=f"{x['change']:.4f}", restriction=f"{x['restriction']:.4f}", rival_restriction=f"{x['rival']:.4f}", target_capability=f"{x['capability']:.4f}", pipeline_at_the_controllers_far_rest_point=f"{x['far'][1]:.3f}"))
    change, first = [x["change"] for x in family], family[0]["game"]
    found = dict(level_without_damage=round(first.level(first.r0), 4), level_at_printed_damage=[round(x, 4) for x in levels(p)], highest_at=RESPONSES[int(np.argmax(change))], first_response_below_the_start=next((b for b, x in zip(RESPONSES, change) if x < -1e-9), None))
    if name in TOP:
        zero = first.log_leverage(family[0]["capability"], family[0]["restriction"])
        for b in (0., TOP[name]):
            rows = Neighbours(next(x for x in family if x["response"] == b)).sweep(SHIFTS)
            many_rows += [dict(example=name, response=b, value_moved_at_empty_pipeline=f"{r['shift']:.4f}", change_in_log_leverage=f"{r['log_leverage'] - zero:.4f}", restriction=f"{r['restriction']:.4f}", rival_restriction=f"{r['rival']:.4f}", controllers_value_at_rest=f"{r['value_at_rest']:.4f}") for r in rows]
            span = [r["log_leverage"] - zero for r in rows]
            found[f"log_leverage_at_response_{b:g}"] = [round(min(span), 4), round(max(span), 4)]
    return family_rows, many_rows, found


def main():
    everything = dict(games())
    one, base = everything["Example 1"], everything["Baseline"]
    jobs = [("Example 1", one, b, (.82, .24), (move,)) for b in (0., .4) for move in (-.012, .01, .03)] + [("Baseline", base, b, (.59, .578), (.03,)) for b in (0., .7)]
    with ProcessPoolExecutor(4) as pool:
        moved, plain = pool.map(printed, jobs), pool.map(reduced, everything.items())
        rows, plain = [r for part in moved for r in part], list(plain)
    write("one_controller", [r for x in plain for r in x[0]])
    write("many_equilibria", [r for x in plain for r in x[1]])
    write("printed_games", rows)
    summary = {name: x[2] for name, x in zip(everything, plain)}
    (OUT / "many_equilibria.json").write_text(json.dumps(dict(classification="hypothetical_scenario", method="numerical solution of the equations of Theorem S3, no certificate", parameters_empirical=False, games=summary), indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
