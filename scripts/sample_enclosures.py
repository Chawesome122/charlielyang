"""Does what the certificate checker encloses contain what an evaluation from the primitives gives? Sampled, not proved.

For every cell of Theorem S2 and every sixth cell of Theorem 5 this program reads the polynomials from the file and evaluates the game from its own
formulas in double precision. It takes from the checker only the bounds it tests:
  residual     sum |rho V - flow - F.grad V| at random complex points of the unit torus <= norm of the residual
  columns      column sums of |B A^-1| and of its square at random exponents up to 80 <= the two operator bounds
  actions      min(u, 1 - u) at random real points of the box >= the action margin plus the error of the policy
  response     at three responses: the rest state found by iteration, and d u/d beta, d ln L/d beta by differences, have the
               sign that the theorem states (Theorem S2: both rise. Theorem 5: leverage falls in both responses)
A failure would refute the checker. A pass is evidence only. The proof is the checker's interval arithmetic.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_certificate as checker  # noqa: E402

OUT = ROOT / "outputs/scenario/review_corrections"
FILES = (("Theorem 5", "response_square.json.gz"), ("Theorem S2", "stronger_response.json.gz"))


def number(x):
    a, _, b = str(x).partition("/")
    return float(a) / float(b or 1)


class Game:
    def __init__(self, cert):
        self.p = {k: np.array([number(x) for x in v]) for k, v in cert["parameters"].items()}
        self.move = [{k: np.array([number(x) for x in v]) for k, v in m.items()} for m in cert["moves"]]
        self.center, self.radii = (np.array([number(x) for x in cert[k]]) for k in ("center", "radii"))
        self.box = np.array([[number(x) for x in b] for b in cert["box"]])
        self.e = np.array(cert["exponents"])
        self.c = np.array(cert["value"], dtype=float) / 2.0 ** cert["denominator_bits"]
        self.n = 4 + len(cert["moves"])

    def value(self, eta):
        """V_i and its gradient in original units at the points eta, one per column."""
        power = np.ones((self.n, self.e.max() + 1, eta.shape[1]), dtype=eta.dtype)
        for d in range(1, power.shape[1]):
            power[:, d] = power[:, d - 1] * eta
        each = [power[v, self.e[:, v]] for v in range(self.n)]
        V = self.c @ np.prod(each, axis=0)
        grad = np.empty((2, 4, eta.shape[1]), dtype=eta.dtype)
        for l in range(4):
            low = self.e[:, l, None] * power[l, np.maximum(self.e[:, l] - 1, 0)]
            grad[:, l] = self.c @ (low * np.prod([x for v, x in enumerate(each) if v != l], axis=0)) / self.radii[l]
        return V, grad

    def play(self, eta):
        p, (V, g) = self.p, self.value(eta)
        z = self.center[:, None] + self.radii[:, None] * eta[:4]
        at = lambda name, i: p[name][i] + sum(m[name][i] * eta[4 + j] for j, m in enumerate(self.move) if name in m)
        k, q = p["cost"], p["q"]
        want = [at("a", i) * (1 - z[i]) + p["kappa"][i] * g[i, 2 + i] for i in (0, 1)]      # k_i u_i - q_i u_j
        det = k[0] * k[1] - q[0] * q[1]
        u = [(k[1 - i] * want[i] + q[i] * want[1 - i]) / det for i in (0, 1)]
        F = [at("growth", i) * (1 - z[i]) * np.exp(at("beta", i) * z[2 + i]) - at("delta", i) * z[i] for i in (0, 1)] + [p["kappa"][i] * (u[i] - z[2 + i]) for i in (0, 1)]
        miss = 0
        for i in (0, 1):
            j = 1 - i
            flow = at("a", i) * u[i] * (1 - z[i]) - at("damage", i) * u[j] * (1 - z[j]) - k[i] * u[i] ** 2 / 2 - at("h", i) * z[2 + j] ** 2 / 2 + at("b", i) * z[j] + q[i] * u[i] * u[j]
            miss = miss + abs(p["discount"][i] * V[i] - flow - sum(F[l] * g[i, l] for l in range(4)))
        return np.array(u), miss

    def rest(self, tau):
        """Rest actions, by iterating the policy with capabilities at rest for the pipelines."""
        p, s = self.p, np.array([.3, .3])
        beta = p["beta"] + sum(m["beta"] * t for m, t in zip(self.move, tau))
        for _ in range(4000):
            lift = p["growth"] * np.exp(beta * s)
            r = lift / (lift + p["delta"])
            eta = np.concatenate([(np.concatenate([r, s]) - self.center) / self.radii, tau])[:, None]
            new = self.play(eta)[0][:, 0]
            if abs(new - s).max() < 1e-13:
                break
            s = s + .7 * (new - s)
        return s, np.log(s * (1 - r))


def columns(o, rng, count=300):
    """Largest column sums of |B A^-1| and of its square at random exponents, with coefficients as in the operator."""
    f = lambda t: (np.array([e for e in t[0]] or [(0, 0, 0, 0)]), np.array([float(a) for a in t[0].values()] or [0.]), float(t[1]))
    move, feed = [f(t) for t in o["transport"]], [[f(t) for t in row] for row in o["strategic"]]
    mu, rho = np.array([float(m) for m in o["mu"]]), np.array([float(r) for r in o["c"]["discount"]])
    size = lambda t: t[1].sum() + t[2]
    L = np.array([[size(move[l]) + (size(feed[0][k]) + size(feed[1][k]) if l == 2 + k else 0) for l in range(4)] for k in (0, 1)])
    ratio = lambda i, e: (e @ L[i]) / (rho[i] + e @ mu)
    worst = [0., 0.]
    E = np.concatenate([rng.integers(0, 4, (count, 4)), rng.integers(0, 81, (count, 4)) * rng.integers(0, 2, (count, 4))])
    for e in E[E.sum(1) > 0]:
        for k in (0, 1):
            total = 0.
            for l in np.flatnonzero(e):
                back = e - np.eye(4, dtype=int)[l]
                for i, (x, a, loose) in [(k, move[l])] + ([(0, feed[0][k]), (1, feed[1][k])] if l == 2 + k else []):
                    total += e[l] * (a @ ratio(i, back + x) + loose * (L[i] / mu).max())
            worst = [max(worst[0], ratio(k, e)), max(worst[1], total / (rho[k] + e @ mu))]
    return worst


def study(job):
    claim, cert, seed = job
    rng, game = np.random.default_rng(seed), Game(cert)
    kept, operator = [], checker.operator
    checker.operator = lambda *a, **k: kept.append(operator(*a, **k)) or kept[-1]      # keep what verify computes, to save time
    try:
        bound = checker.verify(cert)
    finally:
        checker.operator = operator
    o = kept[0]
    torus = np.exp(2j * np.pi * rng.uniform(size=(game.n, 60)))
    torus[:, :6] = rng.choice([-1., 1.], size=(game.n, 6))
    residual = game.play(torus)[1].max()
    points = rng.uniform(game.box[:, 0, None], game.box[:, 1, None], size=(4, 300))
    points[:, :16] = np.array(np.meshgrid(*game.box)).reshape(4, 16)
    eta = np.concatenate([(points - game.center[:, None]) / game.radii[:, None], rng.uniform(-1, 1, (game.n - 4, 300))])
    u = game.play(eta)[0].real
    one, two = columns(o, rng)
    x, y, half = (number(v) for v in cert["tile"])
    width = [game.move[j]["beta"][j] for j in (0, 1)]
    ok = True
    slope = []
    for _ in range(3):
        beta = np.array([x, y]) + half * rng.uniform(-1, 1, 2) * (1, claim == "Theorem 5")
        tau, step = (beta - game.p["beta"]) / width, 1e-4
        for j in (0, 1) if claim == "Theorem 5" else (0,):
            d = np.eye(2)[j] * step
            (hu, hl), (lu, ll) = game.rest(tau + d / width), game.rest(tau - d / width)
            du, dl = (hu - lu) / (2 * step), (hl - ll) / (2 * step)
            slope += list(-dl) if claim == "Theorem 5" else [*du, *dl]
    least = float(np.minimum(u, 1 - u).min())
    ok = residual <= float(bound["residual_norm"]) and one <= float(bound["one_step"]) and two <= float(bound["two_step"]) and least >= float(bound["action_margin"]) and min(slope) > 0
    return dict(result=claim, cell=cert["name"], passed=bool(ok), residual_sampled=residual, residual_bound=float(bound["residual_norm"]), one_step_sampled=one, one_step_bound=float(bound["one_step"]),
                two_step_sampled=two, two_step_bound=float(bound["two_step"]), least_action_distance_sampled=least, action_margin_bound=float(bound["action_margin"]), least_signed_slope_sampled=float(min(slope)))


def main(argv=None):
    share = [int(x) for x in (argv or sys.argv[1:])]           # part, parts: study a share of the cells and write nothing
    jobs = [(claim, cert, n) for claim, name in FILES for n, cert in enumerate(checker.load(ROOT / "certificates" / name)["certificates"]) if claim == "Theorem S2" or n % 6 == 0]
    if share:
        jobs = jobs[share[0]::share[1]]
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(study, jobs, chunksize=2))
    result = dict(classification="sampled_numerical_check", proof=False, independent_of_the_checker="evaluation of the game, yes. The bounds under test come from it", cells={c: sum(r["result"] == c for r in rows) for c, _ in FILES},
                  passed=all(r["passed"] for r in rows), failed=[r["cell"] for r in rows if not r["passed"]],
                  largest_ratio_to_bound={k: float(f"{max(r[k + '_sampled'] / r[k + '_bound'] for r in rows):.3g}") for k in ("residual", "one_step", "two_step")},
                  least_signed_slope={c: float(f"{min(r['least_signed_slope_sampled'] for r in rows if r['result'] == c):.3g}") for c, _ in FILES if any(r["result"] == c for r in rows)})
    print(json.dumps(result, indent=1))
    if not share:
        OUT.mkdir(parents=True, exist_ok=True)
        with (OUT / "enclosure_samples.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows({k: f"{v:.4g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
        (OUT / "enclosure_samples.json").write_text(json.dumps(result, indent=1) + "\n")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
