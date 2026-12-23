"""Exact equilibrium to first order in the responses, for any parameters with interior actions.

At zero response the states move independently of actions and both values are quadratic.
The first derivative in a response then solves linear equations between quadratic
polynomials, which are solved here with rational numbers.
Notation: docs/weak_response_theorem.md. Player i restricts capability r_i, j is the rival.
"""

from fractions import Fraction as Q
from itertools import product

NAMES = ("growth", "delta", "kappa", "discount", "a", "damage", "cost", "h", "b", "q")
MONOMIALS = [e for e in product(range(3), repeat=4) if sum(e) <= 2]
ONE = (0, 0, 0, 0)
UNIT = [tuple(int(k == l) for k in range(4)) for l in range(4)]


def baseline(**change):
    p = dict(growth=("3/25", "1/10"), delta=("2/25", "7/100"), kappa=("1/2",) * 2, discount=("1/5",) * 2, a=("4/5",) * 2, damage=("1/2",) * 2,
             cost=("1",) * 2, h=("1/20",) * 2, b=("1/5",) * 2, q=("3/20",) * 2) | change
    return {k: tuple(Q(x) for x in v) for k, v in p.items()}


def add(*ps):
    out = {}
    for p in ps:
        for e, x in p.items():
            out[e] = out.get(e, Q(0)) + x
    return {e: x for e, x in out.items() if x}


def scale(p, x):
    return {e: v * x for e, v in p.items()}


def mul(p, r):
    out = {}
    for e, x in p.items():
        for f, y in r.items():
            g = tuple(a + b for a, b in zip(e, f))
            out[g] = out.get(g, Q(0)) + x * y
    return {e: x for e, x in out.items() if x}


def diff(p, l):
    return {e[:l] + (e[l] - 1,) + e[l + 1:]: x * e[l] for e, x in p.items() if e[l]}


def at(p, z):
    total = Q(0)
    for e, x in p.items():
        for y, n in zip(z, e):
            x = x * y**n
        total += x
    return total


def solve(rate, drift, source):
    """The quadratic polynomial y with rate y = source + drift . grad y."""
    n = len(MONOMIALS)
    M = [[Q(0)] * n + [source.get(e, Q(0))] for e in MONOMIALS]
    where = {e: k for k, e in enumerate(MONOMIALS)}
    for k, e in enumerate(MONOMIALS):
        image = add({e: Q(rate)}, *[scale(mul(drift[l], diff({e: Q(1)}, l)), Q(-1)) for l in range(4)])
        for f, x in image.items():
            M[where[f]][k] += x
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c])
        M[c], M[p] = M[p], M[c]
        pivot = M[c][c]
        M[c] = [x / pivot for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return {e: M[k][n] for k, e in enumerate(MONOMIALS) if M[k][n]}


class Weak:
    def __init__(self, p):
        self.p = p
        g, d, kap, rho, a, D, k, h, b, q = (p[x] for x in NAMES)
        self.det = det = k[0] * k[1] - q[0] * q[1]
        if det <= 0:
            raise ValueError("reaction functions must be stable")
        self.m = m = [{ONE: Q(1), UNIT[i]: Q(-1)} for i in range(2)]
        self.u = u = [add(scale(m[i], k[1 - i] * a[i] / det), scale(m[1 - i], q[i] * a[1 - i] / det)) for i in range(2)]
        drift = [{ONE: g[i], UNIT[i]: -(g[i] + d[i])} for i in range(2)] + [scale(add(u[i], {UNIT[2 + i]: Q(-1)}), kap[i]) for i in range(2)]
        self.V, self.push = [], []
        for i in range(2):
            j = 1 - i
            square = {tuple(2 * x for x in UNIT[2 + j]): -h[i] / 2}
            flow = add(scale(mul(u[i], m[i]), a[i]), scale(mul(u[j], m[j]), -D[i]), scale(mul(u[i], u[i]), -k[i] / 2), square, {UNIT[j]: b[i]}, scale(mul(u[i], u[j]), q[i]))
            self.V.append(solve(rho[i], drift, flow))
            # d/d beta_i of dV_i/ds_i: (rho + kappa) P = F.grad P + g (1-r) dV/dr
            self.push.append(solve(rho[i] + kap[i], drift, scale(mul(m[i], diff(self.V[i], i)), g[i])))
        self.rest = [g[i] / (g[i] + d[i]) for i in range(2)]
        self.rest = self.rest + [at(u[i], [*self.rest, 0, 0]) for i in range(2)]

    def interior(self, box=((0, 1), (0, 1))):
        ends = [at(u, [x, y, 0, 0]) for u in self.u for x in box[0] for y in box[1]]
        return min(ends) > 0 and max(ends) < 1

    def action_slope(self, i, j, z):
        """d u_i / d beta_j at a fixed state."""
        p = self.p
        return p["kappa"][j] * at(self.push[j], z) / self.det * (p["cost"][1 - i] if i == j else p["q"][i])

    def parts(self, i):
        """d ln L_i / d beta_i at rest: direct, own reaction to the higher capability, own restraint in advance."""
        r, u, m = self.rest[i], self.rest[2 + i], 1 - self.rest[i]
        x = self.p["cost"][1 - i] * self.p["a"][i] * m / (self.det * u)
        return -r * u, -r * u * x, self.action_slope(i, i, self.rest) / u

    def formula(self, i):
        """Closed form of parts()[2]."""
        p, j = self.p, 1 - i
        u, m = self.rest[2:], [1 - x for x in self.rest[:2]]
        G = p["q"][i] * u[i] - p["damage"][i] * m[j] - p["kappa"][j] * p["h"][i] * u[j] / (p["discount"][i] + p["kappa"][j])
        top = p["kappa"][i] * p["growth"][i] * m[i] * p["cost"][j] * p["a"][i] * (u[i] + p["q"][j] * G / self.det)
        return -top / ((p["discount"][i] + p["kappa"][i]) * (p["discount"][i] + p["growth"][i] + p["delta"][i]) * self.det * u[i])

    def long_run(self, i, j):
        """d ln L_i / d beta_j at rest."""
        if i == j:
            return sum(self.parts(i))
        r, u, m = self.rest, self.rest[2:], [1 - x for x in self.rest[:2]]
        return (self.action_slope(i, j, r) - self.p["q"][i] * self.p["a"][j] / self.det * r[j] * m[j] * u[j]) / u[i]

    def kept(self, i, j, start=(Q(1, 4), Q(1, 4), Q(0), Q(0))):
        return self.long_run(i, j) - self.action_slope(i, j, start) / at(self.u[i], start)
