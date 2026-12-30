"""Equilibria with small jumps at zero response and without pipeline damage to country 1 (Supplement S4).

V_1 = V_1(static) + W(sigma), sigma = s_1 - zeta(r), needs an affine zeta with zeta' = kappa_1 (S_1(r) - zeta) along the
drift x_l' = -(g_l + delta_l) x_l of capabilities. Write S_1 = S + b . x and zeta = S + c . x. Then

    (kappa_1 - g_l - delta_l) c_l = kappa_1 b_l        for l = 1, 2.

If kappa_1 = g_l + delta_l and b_l is not zero there is no such zeta. An outside AI review found this on December 28, 2026.
Earlier texts asserted that zeta exists for all parameters.
"""

from fractions import Fraction as Q
from math import sqrt

import numpy as np


class Resonance(ValueError):
    pass


def static(p, m):
    det = p["k"][0] * p["k"][1] - p["q"][0] * p["q"][1]
    one, two = p["a"][0] * m[0], p["a"][1] * m[1]
    return (p["k"][1] * one + p["q"][0] * two) / det, (p["k"][0] * two + p["q"][1] * one) / det


def loss(p, m):
    """Gamma_1 without pipeline damage."""
    return p["q"][0] * static(p, m)[0] - p["d"][0] * m[1]


def level(p, m):
    """S_1 at zero slope: the pipeline level toward which country 1's equation steers."""
    det = p["k"][0] * p["k"][1] - p["q"][0] * p["q"][1]
    return static(p, m)[0] + p["q"][1] * loss(p, m) / det


def affine(p):
    """(S, b, c) in terms of r: S_1 = S + b.x, zeta = S + c.x, x = r - rest. Raises Resonance if there is no c."""
    rest = [p["delta"][l] / (p["g"][l] + p["delta"][l]) for l in (0, 1)]
    S = level(p, rest)
    b = [level(p, [rest[l] - (l == n) for l in (0, 1)]) - S for n in (0, 1)]
    c = []
    for l in (0, 1):
        rate = p["kappa"][0] - p["g"][l] - p["delta"][l]
        if rate == 0 and b[l] != 0:
            raise Resonance(f"0 * c_{l + 1} = {p['kappa'][0] * b[l]}")
        c.append(p["kappa"][0] * b[l] / rate if rate else Q(0))
    return S, b, c


class Jump:
    """Capabilities at rest. W(0) = eps, W' > 0 below and W' < 0 above sigma = 0."""

    def __init__(self, p, eps):
        self.p = {k: tuple(float(x) for x in v) for k, v in p.items()}
        self.m = [d / (g + d) for g, d in zip(self.p["g"], self.p["delta"])]
        self.det = self.p["k"][0] * self.p["k"][1] - self.p["q"][0] * self.p["q"][1]
        self.u = static(self.p, self.m)
        self.S, self.eps = level(self.p, self.m), eps
        self.kappa, self.rho = self.p["kappa"][0], self.p["rho"][0]
        self.c = self.kappa ** 2 * self.p["k"][0] * self.p["k"][1] ** 2 / self.det ** 2
        self.flow0 = self.flow(*self.u)
        x = np.linspace(0, 1.5, 60001)
        self.tables = {side: (x, self.integrate(x, side)) for side in (-1, 1)}

    def slope(self, sigma, W, side):
        """rho W = -kappa sigma W' + c W'^2 / 2, with W' of the sign of -side."""
        return (self.kappa * sigma - side * np.sqrt(self.kappa ** 2 * sigma ** 2 + 2 * self.rho * self.c * W)) / self.c

    def integrate(self, x, side):
        W, out, dx = self.eps, [self.eps], x[1] - x[0]
        f = lambda s, w: side * self.slope(side * s, max(w, 0.), side)
        for s in x[:-1]:
            k1 = f(s, W); k2 = f(s + dx / 2, W + dx * k1 / 2); k3 = f(s + dx / 2, W + dx * k2 / 2); k4 = f(s + dx, W + dx * k3)
            W += dx * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            out.append(W)
        return np.array(out)

    def W(self, sigma):
        sigma = np.asarray(sigma, float)
        return np.where(sigma < 0, np.interp(-sigma, *self.tables[-1]), np.interp(sigma, *self.tables[1]))

    def flow(self, u, v):
        p = self.p
        return p["a"][0] * u * self.m[0] - p["d"][0] * v * self.m[1] - p["k"][0] * u * u / 2 + p["q"][0] * u * v

    def rule(self, s):
        sigma = np.asarray(s, float) - self.S
        slope = np.where(sigma < 0, self.slope(sigma, self.W(sigma), -1), self.slope(sigma, self.W(sigma), 1))
        return self.u[0] + self.kappa * self.p["k"][1] * slope / self.det, self.u[1] + self.kappa * self.p["q"][1] * slope / self.det

    def one_period(self, tau, states=801, actions=2001):
        """Largest excess of one period's payoff plus continuation over the value, over states near the jump and over actions,
        when the rival holds the action of the start of the period. The proof says: at most a constant times tau^2."""
        s = np.concatenate([np.linspace(0, 1, states), self.S + np.linspace(-1, 1, states) * 2 * self.kappa * tau])
        u, v = np.linspace(0, 1, actions), self.rule(s)[1]
        value = self.flow0 / self.rho + self.W(s - self.S)
        after = u[None] + (s[:, None] - u[None]) * np.exp(-self.kappa * tau)
        weight = (1 - np.exp(-self.rho * tau)) / self.rho
        total = weight * self.flow(u[None], v[:, None]) + np.exp(-self.rho * tau) * (self.flow0 / self.rho + self.W(after - self.S))
        return float((total.max(1) - value).max()), float(abs(total.max(1) - value).max())
