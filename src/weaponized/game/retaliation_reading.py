"""Retaliation read as the cost of a disproportionate answer. All parameters are hypothetical.

If country i pays (c_i/2) u_i^2 for restricting and (t_i/2)(u_i - theta_i u_j)^2 for departing from an answer
proportional to its rival's restriction, then
    k_i = c_i + t_i,   q_i = t_i theta_i,   and the payoff loses (lam_i/2) u_j^2 with lam_i = q_i theta_i >= q_i^2 / k_i.
Best replies are those of the printed payoff. Only the marginal effect of the rival's restriction changes, by -lam_i u_j.
`Proportional` adds that term to the exact first-order solution of weak_response.py (Corollary 2 of the paper).
"""
from fractions import Fraction as Q

from .weak_response import Weak, add, at, mul, scale, solve


class Proportional(Weak):
    def __init__(self, p, lam):
        super().__init__(p)
        self.lam = tuple(Q(x) for x in lam)
        for i in range(2):
            # at zero response actions and drift are unchanged, so the term adds its own discounted integral
            more = solve(p["discount"][i], self.drift, scale(mul(self.u[1 - i], self.u[1 - i]), -self.lam[i] / 2))
            self.V[i] = add(self.V[i], more)
            self.G[i] = add(self.G[i], scale(self.u[1 - i], -self.lam[i]))
        self.push, self.cross = map(list, zip(*(self._first_order(i) for i in range(2))))

    def constants(self, i):
        Gi, Gj, A, B, loop = super().constants(i)
        return Gi - self.lam[i] * self.rest[3 - i], Gj - self.lam[1 - i] * self.rest[2 + i], A, B, loop

    def formula_parts(self, i):
        """As in the parent, with the changed marginal effect in the part that looks ahead."""
        p, j = self.p, 1 - i
        _, reply, passed = super().formula_parts(i)
        kap, g, a, k, rho = p["kappa"][i], p["growth"][i], p["a"][i], p["cost"][j], p["discount"][i]
        top = kap * g * (1 - self.rest[i]) * k * a * self.steered_to(i)
        return -top / ((rho + kap) * (rho + g + p["delta"][i]) * self.det * self.rest[2 + i]), reply, passed

    def steered_to(self, i):
        """S_i: the pipeline level at which a single controller who counts the rival's reply would rest."""
        return steered_to(self, i)


def steered_to(w, i):
    return w.rest[2 + i] + w.p["q"][1 - i] * at(w.G[i], w.rest) / w.det


def payoff(p, i, u, v, m, n, s=0, r=0, lam=0):
    """Printed payoff of i, less (lam/2) v^2. u, m are i's restriction and what its target lacks; v, n the rival's."""
    a, d, k, h, b, q = (p[x][i] for x in ("a", "damage", "cost", "h", "b", "q"))
    return a * u * m - d * v * n - k * u * u / 2 - h * s * s / 2 + b * r + q * u * v - lam * v * v / 2


def payoff_with_a_norm(p, i, c, t, theta, u, v, m, n, s=0, r=0):
    """The same payoff written with a cost of restricting and a cost of departing from proportion."""
    a, d, h, b = (p[x][i] for x in ("a", "damage", "h", "b"))
    return a * u * m - d * v * n - c * u * u / 2 - t * (u - theta * v) ** 2 / 2 - h * s * s / 2 + b * r
