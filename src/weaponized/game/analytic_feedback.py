"""Floating-point search for candidate certificates of exact feedback equilibria.

Nothing here is a proof. This module proposes a polynomial value pair, a center
and radii. ``certificates/verify_certificate.py`` decides whether a proposal is
a certificate, and it does not import this file.

States are z_l = center_l + R_l eta_l. A cell of parameters is written
theta = theta0 + sum_j tau_j * move_j, |tau_j| <= 1. One polynomial in
(eta, tau) then covers the cell. Its norm is the sum of absolute coefficients.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import product

import numpy as np
from scipy.optimize import minimize
from scipy.sparse.linalg import LinearOperator, gmres

NAMES = ("beta", "growth", "delta", "kappa", "discount", "a", "damage", "cost", "h", "b", "q")
MOVABLE = ("beta", "growth", "delta", "a", "damage", "h", "b")


def primitives(p):
    """Game parameters indexed by initiator; growth terms belong to its target."""
    return dict(beta=(p.beta_c, p.beta_u), growth=(p.g_c, p.g_u), delta=(p.delta_c, p.delta_u), kappa=(p.kappa_c, p.kappa_u),
                discount=(p.rho_u, p.rho_c), a=(p.a_u, p.a_c), damage=(p.d_u, p.d_c), cost=(p.k_u, p.k_c),
                h=(p.h_u, p.h_c), b=(p.b_u, p.b_c), q=(p.q_u, p.q_c))


def simplex(n, d):
    return [e for e in product(range(d + 1), repeat=n) if sum(e) <= d] if n else [()]


class Algebra:
    """Polynomials with state degree at most d and parameter degree at most t."""

    def __init__(self, moves, d, t):
        self.d, self.t, self.moves = d, t, moves
        one, two = np.array(simplex(4, d)), np.array(simplex(moves, t), dtype=np.int64).reshape(-1 if moves else 1, moves)
        self.exponents = np.hstack([np.repeat(one, len(two), 0), np.tile(two, (len(one), 1))])
        self.size, self.n = len(self.exponents), 4 + moves
        self.base = np.r_[(2 * d + 1) ** np.arange(4), (2 * d + 1) ** 4 * (2 * t + 1) ** np.arange(moves)].astype(np.int64)
        code = self.exponents @ self.base
        self._order = np.argsort(code)
        self._codes = code[self._order]
        a, b = self._pairs(one, d), self._pairs(two, t)
        m = len(two)
        self.left = (a[0][:, None] * m + b[0]).ravel()
        self.right = (a[1][:, None] * m + b[1]).ravel()
        self.out = self.locate(code[self.left] + code[self.right])
        self.lower = []
        for v in range(4):
            has = np.flatnonzero(self.exponents[:, v])
            self.lower.append((has, self.locate(code[has] - self.base[v]), self.exponents[has, v].astype(float)))
        self.one = np.zeros(self.size)
        self.one[self.index(())] = 1

    @staticmethod
    def _pairs(e, d):
        s = e.sum(1)
        i, j = np.nonzero(s[:, None] + s[None] <= d)
        return i, j

    def locate(self, codes):
        return self._order[np.searchsorted(self._codes, codes)]

    def index(self, variables):
        return int(self.locate(np.array([sum(self.base[v] for v in variables)]))[0])

    def variable(self, v):
        out = np.zeros(self.size)
        out[self.index((v,))] = 1
        return out

    def mul(self, a, b):
        return np.bincount(self.out, a[self.left] * b[self.right], self.size)

    def diff(self, a, v):
        has, to, factor = self.lower[v]
        out = np.zeros(self.size)
        out[to] = a[has] * factor
        return out

    def embed(self, other, a):
        out = np.zeros(self.size)
        out[self.locate(other.exponents @ self.base)] = a
        return out


@lru_cache(maxsize=12)
def algebra(moves, d, t):
    return Algebra(moves, d, t)


class Cell:
    """One parameter cell in one scaled coordinate system."""

    def __init__(self, c, center, radii, moves=(), degree=6, parameter_degree=3):
        self.c, self.center, self.radii, self.moves = c, np.array(center, float), np.array(radii, float), tuple(moves)
        self.alg = al = algebra(len(moves), degree, parameter_degree if moves else 0)
        tau = [al.variable(4 + j) for j in range(len(moves))]
        self.p = {name: [c[name][i] * al.one + sum((m.get(name, (0, 0))[i] * x for m, x in zip(moves, tau)), 0 * al.one)
                         for i in range(2)] for name in MOVABLE}
        self.state = [self.center[l] * al.one + self.radii[l] * al.variable(l) for l in range(4)]
        self.idle = [al.one - self.state[i] for i in range(2)]
        self.drift_capability = []
        for i in range(2):
            x = al.mul(self.p["beta"][i], self.state[2 + i])
            constant = x @ al.one
            x = x - constant * al.one
            total, power = al.one.copy(), al.one
            for k in range(1, 19):
                power = al.mul(power, x) / k
                total = total + power
            self.drift_capability.append(al.mul(al.mul(self.p["growth"][i], np.exp(constant) * total), self.idle[i])
                                         - al.mul(self.p["delta"][i], self.state[i]))
        k, q = c["cost"], c["q"]
        self.inverse = np.array([[k[1], q[0]], [q[1], k[0]]]) / (k[0] * k[1] - q[0] * q[1])
        self.revenue = [al.mul(self.p["a"][i], self.idle[i]) for i in range(2)]
        self.harm = [al.mul(self.p["damage"][i], self.idle[1 - i]) for i in range(2)]
        self.fixed = [al.mul(self.p["b"][i], self.state[1 - i])
                      - al.mul(self.p["h"][i], al.mul(self.state[3 - i], self.state[3 - i])) / 2 for i in range(2)]

    def gradient(self, v):
        return [[self.alg.diff(v[i], l) / self.radii[l] for l in range(4)] for i in range(2)]

    def actions(self, g):
        demand = [self.revenue[i] + self.c["kappa"][i] * g[i][2 + i] for i in range(2)]
        return [self.inverse[i, 0] * demand[0] + self.inverse[i, 1] * demand[1] for i in range(2)]

    def residual(self, v):
        c, mul, g = self.c, self.alg.mul, self.gradient(v)
        u = self.actions(g)
        f = self.drift_capability + [c["kappa"][i] * (u[i] - self.state[2 + i]) for i in range(2)]
        out = []
        for i in range(2):
            j = 1 - i
            flow = (mul(u[i], self.revenue[i] - c["cost"][i] / 2 * u[i] + c["q"][i] * u[j]) - mul(u[j], self.harm[i]) + self.fixed[i])
            out.append(c["discount"][i] * v[i] - flow - sum(mul(f[l], g[i][l]) for l in range(4)))
        return out, u, f, g

    def cross(self, u, g):
        c = self.c
        return [-self.harm[i] + c["q"][i] * u[i] + c["kappa"][1 - i] * g[i][3 - i] for i in range(2)]

    def _speeds(self, f):
        return np.array([-f[l][self.alg.index((l,))] / self.radii[l] for l in range(4)])

    def newton(self, v=None, steps=12, tol=1e-13):
        al, c, n = self.alg, self.c, self.alg.size
        v = [0 * al.one, 0 * al.one] if v is None else v
        for _ in range(steps):
            e, u, f, g = self.residual(v)
            if sum(np.abs(x).sum() for x in e) < tol:
                break
            cross = self.cross(u, g)

            def apply(x):
                w = [x[:n], x[n:]]
                gw = self.gradient(w)
                move = [sum(self.inverse[j, k] * c["kappa"][k] * gw[k][2 + k] for k in range(2)) for j in range(2)]
                return np.concatenate([c["discount"][i] * w[i] - sum(al.mul(f[l], gw[i][l]) for l in range(4))
                                       - al.mul(cross[i], move[1 - i]) for i in range(2)])
            speed = np.maximum(self._speeds(f), .02)
            diagonal = np.concatenate([c["discount"][i] + al.exponents[:, :4] @ speed for i in range(2)])
            op = LinearOperator((2 * n, 2 * n), matvec=lambda x: apply(x / diagonal), dtype=float)
            x, _ = gmres(op, -np.concatenate(e), rtol=1e-10, atol=1e-15, restart=60, maxiter=8)
            x = x / diagonal
            v = [v[0] + x[:n], v[1] + x[n:]]
        return v

    def constants(self, v):
        """Floating versions of every quantity in the contraction test."""
        c = self.c
        e, u, f, g = self.residual(v)
        mu = self._speeds(f)
        rest = np.array([np.abs(f[l]).sum() / self.radii[l] - abs(mu[l]) for l in range(4)])
        cross = [np.abs(x).sum() for x in self.cross(u, g)]
        feed = [c["kappa"][k] / self.radii[2 + k] * sum(cross[i] * abs(self.inverse[1 - i, k]) for i in range(2)) for k in range(2)]
        loss = np.array([[rest[l] + feed[k] * (l == 2 + k) for l in range(4)] for k in range(2)])
        slack = mu - loss
        out = dict(theta=float(np.max(loss / mu)) if mu.min() > 0 else np.inf, slack=slack.min(), mu=mu, rest=rest, cross=cross,
                   feed=feed, residual=sum(np.abs(x).sum() for x in e))
        if slack.min() > 0:
            pipe = lambda k, m: 1 / (self.radii[2 + m] * slack[k, 2 + m])
            move = [max(abs(self.inverse[j, k]) * c["kappa"][k] * pipe(k, k) for k in range(2)) for j in range(2)]
            quadratic = sum(c["cost"][i] * move[i]**2 / 2 for i in range(2)) + max(c["kappa"][1 - i] * move[1 - i] * pipe(i, 1 - i) for i in range(2))
            out |= dict(quadratic=quadratic, product=4 * quadratic * out["residual"], move=move)
        return out


LOW = np.array(simplex(4, 5)[1:], float)
FACES = np.array([e for e in simplex(4, 8) if sum(e) == 8], float) / 8


def two_step(cell, v):
    """Floating estimate of ||(B A^-1)^2||, the largest column sum after two applications.

    The strategic term sends component k to the other component, so it cannot act
    twice along the same pipeline. One application may exceed one while two do not.
    Low exponents are enumerated. High exponents matter only through their direction.
    """
    c, al = cell.c, cell.alg
    e, u, f, g = cell.residual(v)
    mu = cell._speeds(f)
    if mu.min() <= 0:
        return dict(theta=np.inf)
    per = len(simplex(al.moves, al.t))
    ex = al.exponents[::per, :4].astype(float)
    fold = lambda a: np.abs(a).reshape(-1, per).sum(1)
    drift = []
    for l in range(4):
        a = f[l] / cell.radii[l]
        a[al.index((l,))] = 0
        drift.append(fold(a))
    cross = [fold(x) for x in cell.cross(u, g)]
    rest, size = np.array([x.sum() for x in drift]), [x.sum() for x in cross]
    rate = np.array([[c["kappa"][k] / cell.radii[2 + k] * abs(cell.inverse[1 - i, k]) for k in range(2)] for i in range(2)])
    L = np.array([rest + rate[:, k] @ size * np.eye(4)[2 + k] for k in range(2)])
    one, worst = max((L[k] / mu).max() for k in range(2)), 0.
    for points, high in ((LOW, False), (FACES / mu, True)):
        d = points @ mu
        rho = [0 if high else c["discount"][k] for k in range(2)]

        def after(i, l, a):
            n, base = points @ L[i], d + rho[i]
            if high:
                return a.sum() * n / base
            keep = a > 1e-9
            return ((n[:, None] - L[i, l] + ex[keep] @ L[i]) / (base[:, None] - mu[l] + ex[keep] @ mu)) @ a[keep]
        for k in range(2):
            col = 0
            for l in range(4):
                part = after(k, l, drift[l])
                if l == 2 + k:
                    part = part + sum(rate[i, k] * after(i, l, cross[i]) for i in range(2))
                col = col + points[:, l] * np.where(points[:, l] > 0, part, 0)
            worst = max(worst, (col / (d + rho[k])).max())
    pipe = [1 / (cell.radii[2 + k] * mu[2 + k]) for k in range(2)]
    move = [max(abs(cell.inverse[j, k]) * c["kappa"][k] * pipe[k] for k in range(2)) for j in range(2)]
    q = sum(c["cost"][i] * move[i]**2 / 2 for i in range(2)) + max(c["kappa"][1 - i] * move[1 - i] * pipe[1 - i] for i in range(2))
    gain = (1 + one) / (1 - worst) if worst < 1 else np.inf
    if one < 1:
        gain = min(gain, 1 / (1 - one))
    residual = sum(np.abs(x).sum() for x in e)
    return dict(theta=worst, one=one, gain=gain, residual=residual, product=4 * q * gain * gain * residual if np.isfinite(gain) else np.inf,
                mu=mu, rest=rest, feed=L[[0, 1], [2, 3]] - rest[2:])


def extremes(c, moves, name, i):
    spread = sum(abs(m.get(name, (0, 0))[i]) for m in moves)
    return c[name][i] - spread, c[name][i] + spread


def region(c, moves=(), lower=(.25, .25), cap=1., spare=2e-5):
    """Smallest forward-invariant box above ``lower``, rounded outward to four digits."""
    box = []
    for i in range(2):
        (_, beta), (_, g), (delta, _) = (extremes(c, moves, name, i) for name in ("beta", "growth", "delta"))
        fast = g * np.exp(max(0, beta) * cap)
        box.append((lower[i], float(np.ceil((fast + spare) / (fast + delta) * 1e4) / 1e4)))
    return box + [(0., cap), (0., cap)]


def unpack(x, box):
    if np.any(x[:4] < .02) or np.any(x[:4] > .98) or np.any(np.abs(x[4:]) > 3):
        return None
    far = np.array([max(z - lo, hi - z) for z, (lo, hi) in zip(x, box)])
    return x[:4], far * (1.0002 + np.abs(x[4:]))


STARTS = (np.array([.60, .60, .33, .33, .02, .02, .6, .6]), np.array([.53, .53, .45, .45, .01, .01, .5, .5]),
          np.array([.65, .64, .32, .33, .02, .02, .25, .25]))


def tune(c, moves=(), box=None, starts=STARTS[1:], evaluations=350, degree=3, polish=70, measure=two_step):
    """Choose a center and radii that minimize the chosen loss ratio."""
    box = region(c, moves) if box is None else box

    def loss(x, d):
        got = unpack(x, box)
        if got is None:
            return 10.
        cell = Cell(c, *got, moves, d, 1)
        value = measure(cell, cell.newton(steps=3, tol=1e-6))["theta"]
        return value if np.isfinite(value) else 10.

    def search(x, d, n, size):
        steps = size * np.array([.05, .05, .08, .08, .03, .03, .15, .15])
        return minimize(loss, x, args=(d,), method="Nelder-Mead", options=dict(
            maxfev=n, xatol=1e-4, fatol=1e-5, adaptive=True, initial_simplex=np.vstack([x, x + np.diag(steps)])))
    best = min((search(np.array(s), degree, evaluations, 1.) for s in starts), key=lambda r: r.fun)
    best = search(best.x, 5, polish, .3)
    return box, *unpack(best.x, box), best.fun, best.x


def propose(name, parameters, moves=(), degree=8, parameter_degree=3, lower=("1/4", "1/4"), tuned=None, **search):
    """Rational certificate file for one cell. ``parameters`` holds exact strings."""
    number = lambda x: float(Fraction(x))
    c = {k: tuple(number(x) for x in v) for k, v in parameters.items()}
    m = [{k: tuple(number(x) for x in v) for k, v in step.items()} for step in moves]
    box, center, radii, ratio, x = tuned or tune(c, m, region(c, m, tuple(number(q) for q in lower)), **search)
    exact = lambda q: str(Fraction(round(float(q) * 2**20), 2**20))
    center = [Fraction(round(float(q) * 2**20), 2**20) for q in center]
    edges = [[lower[i], str(Fraction(round(box[i][1] * 10**4), 10**4))] for i in range(2)] + [["0", "1"], ["0", "1"]]
    far = [max(z - Fraction(lo), Fraction(hi) - z) for z, (lo, hi) in zip(center, edges)]
    radii = [max(Fraction(exact(r)), Fraction(-((-f.numerator * 2**20) // f.denominator), 2**20)) for r, f in zip(radii, far)]
    cell = Cell(c, [float(q) for q in center], [float(q) for q in radii], m, degree, parameter_degree)
    v = cell.newton()
    return dict(format="feedback-equilibrium-certificate/1", name=name, parameters=parameters, moves=list(moves), box=edges,
                center=[str(q) for q in center], radii=[str(q) for q in radii], denominator_bits=50,
                exponents=[[int(q) for q in e] for e in cell.alg.exponents],
                value=[[str(round(float(a) * 2**50)) for a in row] for row in v]), (box, center, radii, ratio, x)
