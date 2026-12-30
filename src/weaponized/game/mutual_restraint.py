"""The second equilibrium at zero response and without interaction, state by state.

Each side refrains if both pipelines are empty and capabilities lie in a set A, and plays its static action a m / k
otherwise. m_i = 1 - r_i is what the target of i lacks. It moves on its own: m_i' = delta_i - (g_i + delta_i) m_i.
Both sides look at the state at dates tau apart and act on it until the next date.

    gap_i(m) = (value of restraint for ever) - (value of static play), both from empty pipelines
             = int e^{-rho t} [ d_i (a_j/k_j) m_j^2 + (h_i/2) s_j^2 - a_i^2/(2 k_i) m_i^2 ] dt

Three sets. Each asks for a sign for both sides, now and at all later dates:
    original   gap without pipeline damage > 0. Printed until December 27, 2026. An outside AI review (December 28) found a
               state outside this set from which a deviation pays
    inclusive  gap without pipeline damage >= 0. Closed, so for each start the gain vanishes with the period. But for each
               period some starts just outside the set still have a gain that does not get small
    corrected  the full gap >= 0. The gain is at most a constant times the period, from every start

Since capabilities move on their own, a deviation of i can change the rival's play only by the date at which a pipeline is
first in use. So the best deviation is a choice among dates, and `best_gain` finds it from any state.
"""

from fractions import Fraction as Q
from math import exp

import numpy as np

BASE = dict(a=(Q(4, 5),) * 2, d=(Q(1, 2),) * 2, k=(Q(1),) * 2, h=(Q(1, 20),) * 2, rho=(Q(1, 5),) * 2, kappa=(Q(1, 2),) * 2,
            g=(Q(3, 25), Q(1, 10)), delta=(Q(2, 25), Q(7, 100)))


class Restraint:
    def __init__(self, p=BASE):
        self.p, self.cache = p, {}
        self.e = tuple(g + d for g, d in zip(p["g"], p["delta"]))
        self.rest = tuple(d / e for d, e in zip(p["delta"], self.e))

    def square(self, i, l, m):
        """int e^{-rho_i t} m_l(t)^2 dt from m_l(0) = m."""
        rho, e, x = self.p["rho"][i], self.e[l], self.rest[l]
        return x * x / rho + 2 * x * (m - x) / (rho + e) + (m - x) ** 2 / (rho + 2 * e)

    def margin(self, i, m):
        """The gap without pipeline damage."""
        p, j = self.p, 1 - i
        return p["d"][i] * p["a"][j] / p["k"][j] * self.square(i, j, m[j]) - p["a"][i] ** 2 / (2 * p["k"][i]) * self.square(i, i, m[i])

    def damage(self, i, m):
        """(h_i/2) int e^{-rho_i t} s_j^2 dt when j plays its static action from an empty pipeline. Needs kappa_j != g_j + delta_j."""
        p, j = self.p, 1 - i
        c, x, e, kappa = p["a"][j] / p["k"][j], self.rest[j], self.e[j], p["kappa"][j]
        one, two = c * x, c * (m[j] - x) * kappa / (kappa - e)
        parts = (one, 0), (two, e), (-one - two, kappa)
        return p["h"][i] / 2 * sum(x1 * x2 / (p["rho"][i] + r1 + r2) for x1, r1 in parts for x2, r2 in parts)

    def gap(self, i, m):
        return self.margin(i, m) + self.damage(i, m)

    def later(self, m, t):
        return tuple(x + (y - x) * exp(-e * t) for x, y, e in zip(self.rest, m, self.e))

    def in_set(self, m, rule, dates=np.concatenate([[0.], np.geomspace(1e-7, 80, 400)])):
        """Membership, with the later dates on a grid. The quadratics in m are smooth, so the grid resolves their sign."""
        m = [float(x) for x in m]
        path = [np.array([float(self.rest[l]) + (m[l] - float(self.rest[l])) * np.exp(-float(self.e[l]) * dates)]).ravel() for l in (0, 1)]
        f = self.gap if rule == "corrected" else self.margin
        low = [np.asarray(f(i, path), float) for i in (0, 1)]
        return all((v > 0).all() if rule == "original" else (v >= -1e-13).all() for v in low)

    def rival(self, i, tau, years=80):
        """Harm and damage to i from the date at which j first restricts, seen at that date, when j's actions are held for tau.
        A quadratic in y = m_j - rest_j at that date. Returned by its values at three points, which fix it exactly."""
        if (i, tau) not in self.cache:
            p, j = {k: [float(x) for x in v] for k, v in self.p.items()}, 1 - i
            rest, e, rho, kappa = float(self.rest[j]), float(self.e[j]), p["rho"][i], p["kappa"][j]
            y0, s, total = np.array([-1., 0., 1.]), np.zeros(3), np.zeros(3)
            inner = np.linspace(0, tau, 9)
            weight = np.array([1, 4, 2, 4, 2, 4, 2, 4, 1]) * tau / 24 * np.exp(-rho * inner)
            for l in range(round(years / tau)):
                m = rest + y0[:, None] * np.exp(-e * (l * tau + inner))
                u = p["a"][j] / p["k"][j] * m[:, :1]
                pipeline = u + (s[:, None] - u) * np.exp(-kappa * inner)
                total += np.exp(-rho * l * tau) * ((p["d"][i] * u * m + p["h"][i] / 2 * pipeline ** 2) @ weight)
                s = pipeline[:, -1]
            low, mid, high = total
            self.cache[i, tau] = mid, (high - low) / 2, (high + low) / 2 - mid
        return self.cache[i, tau]

    def best_gain(self, i, m, rule, tau, dates=2000):
        """Most that i gains by leaving the rule, against a rival who follows it, in play with decision dates tau apart.

        i's payoff is that of its own chokepoint less harm and damage from the rival. Once the rival restricts it does so for
        good. Let F be the first date at which the rival does if i keeps its own pipeline empty (never, inside the set).
        If i restricts first after date n < F, the rival follows at n + 1. From its first restriction on, i can do no better
        than a m / k in continuous time. So the maximum over n bounds every measurable deviation. i's own play on the path
        is counted in continuous time too. Held actions cost it of the order of tau.
        """
        p, j, m = self.p, 1 - i, [float(x) for x in m]
        inside = self.in_set(m, rule)
        F = None
        if not inside:
            F = 0 if m[j] > 0 else next((n for n in range(1, 60) if not self.in_set(self.later(m, n * tau), rule)), None)
        t = tau * np.arange(dates + 1)
        path = [float(self.rest[l]) + (m[l] - float(self.rest[l])) * np.exp(-float(self.e[l]) * t) for l in (0, 1)]
        seen = np.exp(-float(p["rho"][i]) * t)
        c0, c1, c2 = self.rival(i, tau)
        y = path[j] - float(self.rest[j])
        harm = seen * (c0 + c1 * y + c2 * y * y)                       # of a rival who starts at each date
        own = seen * float(p["a"][i] ** 2 / (2 * p["k"][i])) * np.asarray(self.square(i, i, path[i]), float)
        last = dates - 1 if F is None else F
        answer = np.minimum(np.arange(last + 1) + 1, dates if F is None else F)
        never = 0. if F is None else -harm[F]
        best = max(float((own[:last + 1] - harm[answer]).max()), never)
        if inside:
            return best
        first = min([1] * (m[i] > 0) + [F] * (F is not None))          # i restricts at once unless its target lacks nothing
        return best - float(own[0] - harm[first])


def boundary_state(game, i=0, bits=200):
    """The state with r_j = 1 at which country i's margin is zero, as a rational interval for m_i."""
    low, high = Q(0), Q(1)
    m = lambda x: (x, Q(0)) if i == 0 else (Q(0), x)
    assert game.margin(i, m(low)) > 0 > game.margin(i, m(high))
    for _ in range(bits):
        mid = (low + high) / 2
        low, high = (mid, high) if game.margin(i, m(mid)) > 0 else (low, mid)
    return low, high
