"""Exact equilibrium to first order in the responses, for any parameters with interior actions.

At zero response the states move independently of actions and both values are quadratic.
The first derivative in a response then solves linear equations between quadratic
polynomials, which are solved here with rational numbers.

Correction, 26 December 2026. Earlier versions dropped the change in the rival's policy, so
the closed form and the linear solve shared one mistake and agreed with each other. The
change in the rival's policy does depend on the actor's own pipeline when q_j h_i > 0.
`superseded_formula` keeps the old expression for comparison only.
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
    x = eliminate(M)
    return {e: x[k] for k, e in enumerate(MONOMIALS) if x[k]}


def eliminate(M):
    """Gauss-Jordan in exact rationals. A singular matrix raises StopIteration."""
    n = len(M)
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c])
        M[c], M[p] = M[p], M[c]
        pivot = M[c][c]
        M[c] = [x / pivot if x else x for x in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [x - f * y if y else x for x, y in zip(M[r], M[c])]
    return [row[n] for row in M]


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
        self.V, self.push, self.cross = [], [], []
        for i in range(2):
            j = 1 - i
            square = {tuple(2 * x for x in UNIT[2 + j]): -h[i] / 2}
            flow = add(scale(mul(u[i], m[i]), a[i]), scale(mul(u[j], m[j]), -D[i]), scale(mul(u[i], u[i]), -k[i] / 2), square, {UNIT[j]: b[i]}, scale(mul(u[i], u[j]), q[i]))
            self.V.append(solve(rho[i], drift, flow))
        self.drift = drift
        # effect on player i of a small rise in the rival's action, free of s_i
        self.G = [add(scale(u[i], q[i]), scale(m[1 - i], -D[i]), scale(diff(self.V[i], 3 - i), kap[1 - i])) for i in range(2)]
        for i in range(2):
            P, R = self._first_order(i)
            self.push.append(P)
            self.cross.append(R)
        self.rest = [g[i] / (g[i] + d[i]) for i in range(2)]
        self.rest = self.rest + [at(u[i], [*self.rest, 0, 0]) for i in range(2)]

    def _policy(self, i, P, R):
        """First-order change in both policies when only beta_i moves. P = d(dV_i/ds_i), R = d(dV_j/ds_j)."""
        p, j = self.p, 1 - i
        kap, k, q = p["kappa"], p["cost"], p["q"]
        return (add(scale(P, k[j] * kap[i] / self.det), scale(R, q[i] * kap[j] / self.det)),
                add(scale(R, k[i] * kap[j] / self.det), scale(P, q[j] * kap[i] / self.det)))

    def _first_order(self, i):
        """Quadratic P and R that solve, identically in the state,
        (rho_i + kappa_i) P = F.grad P + g_i m_i dV_i/dr_i + G_i d(change in u_j)/ds_i
        (rho_j + kappa_j) R = F.grad R + G_j d(change in u_i)/ds_j
        """
        p, j, n = self.p, 1 - i, len(MONOMIALS)
        rate = [p["discount"][i] + p["kappa"][i], p["discount"][j] + p["kappa"][j]]
        source = [scale(mul(self.m[i], diff(self.V[i], i)), p["growth"][i]), {}]
        where = {e: x for x, e in enumerate(MONOMIALS)}

        def image(P, R):
            own, rival = self._policy(i, P, R)
            out = []
            for y, r, G, shift, l in ((P, rate[0], self.G[i], rival, 2 + i), (R, rate[1], self.G[j], own, 2 + j)):
                out.append(add(scale(y, r), *[scale(mul(self.drift[x], diff(y, x)), Q(-1)) for x in range(4)], scale(mul(G, diff(shift, l)), Q(-1))))
            return out
        M = [[Q(0)] * (2 * n) + [source[b].get(e, Q(0))] for b in range(2) for e in MONOMIALS]
        for b in range(2):
            for c, e in enumerate(MONOMIALS):
                for b2, y in enumerate(image(*([{e: Q(1)}, {}] if b == 0 else [{}, {e: Q(1)}]))):
                    for f, x in y.items():
                        M[b2 * n + where[f]][b * n + c] += x      # a cubic term would raise a KeyError
        x = eliminate(M)
        return ({e: x[c] for c, e in enumerate(MONOMIALS) if x[c]}, {e: x[n + c] for c, e in enumerate(MONOMIALS) if x[n + c]})

    def interior(self, box=((0, 1), (0, 1))):
        ends = [at(u, [x, y, 0, 0]) for u in self.u for x in box[0] for y in box[1]]
        return min(ends) > 0 and max(ends) < 1

    def action_slope(self, i, j, z):
        """d u_i / d beta_j at a fixed state."""
        return at(self._policy(j, self.push[j], self.cross[j])[0 if i == j else 1], z)

    def parts(self, i):
        """d ln L_i / d beta_i at rest: direct, own reaction to the higher capability, change in the policy itself."""
        r, u, m = self.rest[i], self.rest[2 + i], 1 - self.rest[i]
        x = self.p["cost"][1 - i] * self.p["a"][i] * m / (self.det * u)
        return -r * u, -r * u * x, self.action_slope(i, i, self.rest) / u

    def constants(self, i):
        """At rest: G_i, G_j, and the slopes A = dP/ds_j and B = dR/ds_i that carry the rival's reply."""
        p, j = self.p, 1 - i
        g, d, kap, rho, a, D, k, h, _, q = (p[x] for x in NAMES)
        u, m = self.rest[2:], [1 - x for x in self.rest[:2]]
        G = [q[x] * u[x] - D[x] * m[1 - x] - kap[1 - x] * h[x] * u[1 - x] / (rho[x] + kap[1 - x]) for x in range(2)]
        eta = [h[x] / (rho[x] + 2 * kap[1 - x]) for x in range(2)]                    # V_x contains -eta_x s_y^2 / 2
        S = rho[i] + kap[i] + kap[j], rho[j] + kap[i] + kap[j]
        phi = [kap[1 - x]**2 * eta[x] * k[x] / (self.det * S[0 if x == i else 1]) for x in range(2)]
        C = kap[j] * eta[i] * q[j] * a[i] / (self.det * (rho[i] + kap[j] + g[i] + d[i]))   # d2V_i / dr_i ds_j
        A = g[i] * m[i] * C / S[0] / (1 - phi[0] * phi[1])
        return G[i], G[j], A, -phi[j] * A, phi[0] * phi[1]

    def formula_parts(self, i):
        """Closed form of parts()[2]: foresight about the target, the rival's reply to i's pipeline, the rival's own change passed on by q_i."""
        p, j = self.p, 1 - i
        kap, k, q, rho = p["kappa"], p["cost"], p["q"], p["discount"]
        Gi, Gj, A, B, _ = self.constants(i)
        reply = k[j] * kap[i] / ((rho[i] + kap[i]) * self.det) * Gi * k[i] * kap[j] * B / self.det
        passed = q[i] * kap[j] / ((rho[j] + kap[j]) * self.det) * Gj * k[j] * kap[i] * A / self.det
        return self.superseded_formula(i), reply / self.rest[2 + i], passed / self.rest[2 + i]

    def formula(self, i):
        """Closed form of parts()[2]."""
        return sum(self.formula_parts(i))

    def superseded_formula(self, i):
        """The expression published before 26 December 2026. It is exact only if q_j h_i = 0."""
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

    def existence_gap(self):
        """k_1 k_2 - (q_1+chi_1)(q_2+chi_2). Positive: exact equilibria exist at small responses (docs/weak_response_theorem.md)."""
        p = self.p
        chi = [p["kappa"][1 - x] * p["h"][x] / (p["discount"][x] + 2 * p["kappa"][1 - x]) for x in range(2)]
        return p["cost"][0] * p["cost"][1] - (p["q"][0] + chi[0]) * (p["q"][1] + chi[1])

    def sign_rule(self, i):
        """The exact condition for d ln L_i / d beta_i > 0, written with flows and as a threshold in the harm d_i.

        `net_cost` N_x is what one more unit of the rival's restriction costs x at rest. `harm_flow` is u_j N_i and `gain_flow` is a_i L_i.
        """
        p, j = self.p, 1 - i
        g, d, kap, rho, a, D, k, h, _, q = (p[x] for x in NAMES)
        u, m, e = self.rest[2:], [1 - x for x in self.rest[:2]], g[i] + d[i]
        G_i, G_j, _, _, loop = self.constants(i)
        N = {i: -G_i, j: -G_j}
        S = [rho[x] + kap[0] + kap[1] for x in range(2)]
        amplify = loop / (1 - loop) * (rho[i] + e) / (rho[i] + kap[j] + e)
        patience = kap[i] * e / ((rho[i] + kap[i]) * (rho[i] + e))
        mixed = q[i] * a[j] * m[j] / (k[j] * a[i] * m[i])
        passed = q[i] * q[j] * kap[i] * kap[j]**2 * h[i] * e / (self.det**2 * (rho[j] + kap[j]) * (rho[i] + kap[j] + e) * (rho[i] + 2 * kap[j]) * S[i] * (1 - loop))
        total = -self.rest[i] * u[i] / (1 + mixed) * (2 + mixed + patience * (1 - (1 + amplify) * q[j] * N[i] / (self.det * u[i])) + passed * N[j] / u[i])
        turning = None
        if q[j]:
            need = self.det * (u[i] + ((2 + mixed) * u[i] + passed * N[j]) / patience) / (q[j] * (1 + amplify))
            turning = (need + q[i] * u[i] - h[i] * kap[j] * u[j] / (rho[i] + kap[j])) / m[j]
        return dict(total=total, turning_damage=turning, amplify=amplify, patience=patience, net_cost_to_rival=N[j], harm_flow=u[j] * N[i], gain_flow=a[i] * u[i] * m[i])
