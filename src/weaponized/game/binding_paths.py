"""Floating-point reconstruction of a binding-limit equilibrium, independent of the interval bounds.

The exact proof is in certificates/verify_binding.py. This module follows single
characteristics so that the derivative equations, the Hessian jump and the active
sets can be tested by finite differences, and so that paths can be drawn.
"""

from fractions import Fraction

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, root

NAMES = ("beta", "growth", "delta", "kappa", "discount", "a", "damage", "h", "b", "q")


class Binding:
    def __init__(self, cert, tau=()):
        number = lambda x: float(Fraction(x))
        for name in NAMES:
            setattr(self, name, np.array([number(x) for x in cert["parameters"][name]]))
        for m, t in zip(cert["moves"], tau):
            self.beta = self.beta + t * np.array([number(x) for x in m["beta"]])
        self.center, self.radii = (np.array([number(x) for x in cert[k]]) for k in ("center", "radii"))
        e = np.array(cert["exponents"])
        weight = np.prod(np.array(tau)[None, :]**e[:, 4:], axis=1) if len(tau) else np.ones(len(e))
        self.e, self.c = e[:, :4], np.array([[int(x) for x in row] for row in cert["value"]], float) / 2**50 * weight
        self.det = 1 - self.q[0] * self.q[1]

    def core(self, z):
        """V*, its gradient and u*."""
        eta = (np.asarray(z) - self.center) / self.radii
        n = self.e.max() + 1
        p = eta[:, None]**np.arange(n)
        d = np.zeros_like(p)
        d[:, 1:] = p[:, :-1] * np.arange(1, n)
        parts = np.array([p[l][self.e[:, l]] for l in range(4)])
        value, grad = self.c @ parts.prod(0), np.zeros((2, 4))
        for l in range(4):
            q = parts.copy()
            q[l] = d[l][self.e[:, l]]
            grad[:, l] = self.c @ q.prod(0) / self.radii[l]
        gain = self.a * (1 - np.asarray(z)[:2]) + self.kappa * grad[[0, 1], [2, 3]]
        return value, grad, (gain + self.q * gain[::-1]) / self.det

    def drift(self, z, u):
        r, s = np.asarray(z)[:2], np.asarray(z)[2:]
        return np.r_[self.growth * (1 - r) * np.exp(self.beta * s) - self.delta * r, self.kappa * (np.asarray(u) - s)]

    def flow(self, z, u):
        r, s, u = np.asarray(z)[:2], np.asarray(z)[2:], np.asarray(u)
        return self.a * u * (1 - r) - self.damage * u[::-1] * (1 - r[::-1]) - u**2 / 2 - self.h * s[::-1]**2 / 2 + self.b * r[::-1] + self.q * u[0] * u[1]

    def one_limit(self, z, i, horizon=30.):
        """(pi, sigma) of the free player j at z when i is at its limit, by shooting to the switching surface."""
        j, z = 1 - i, np.asarray(z, float)

        def shoot(y0):
            def f(t, y):
                x, pi, sigma = y[:4], y[4], y[5]
                act = np.ones(2)
                act[j] = self.a[j] * (1 - x[j]) + self.kappa[j] * pi + self.q[j]
                g = self.growth[j] * np.exp(self.beta[j] * x[2 + j])
                return np.r_[self.drift(x, act), (self.discount[j] + self.kappa[j]) * pi - self.beta[j] * g * (1 - x[j]) * sigma,
                             (self.discount[j] + g + self.delta[j]) * sigma + self.a[j] * act[j]]

            def meet(t, y):
                return self.core(y[:4])[2][i] - 1
            meet.terminal, meet.direction = True, -1
            out = solve_ivp(f, (0, horizon), np.r_[z, y0], events=meet, rtol=1e-10, atol=1e-12)
            if not len(out.t_events[0]):
                return None
            y = out.y_events[0][0]
            grad = self.core(y[:4])[1]
            return y[4:] - grad[j, [2 + j, j]], out
        start = self.core(z)[1][j, [2 + j, j]]
        got = root(lambda y: (lambda r: np.full(2, 10.) if r is None else r[0])(shoot(y)), start, tol=1e-11)
        if not got.success and np.abs(got.fun).max() > 1e-8:
            raise ValueError("The switching surface was not matched")
        return got.x

    def policy(self, z):
        z = np.asarray(z, float)
        u = self.core(z)[2]
        if u.max() <= 1:
            return u, "core"
        for i in np.argsort(-u):                          # the player further above its limit is at the limit
            j = 1 - i
            try:
                pi, _ = self.one_limit(z, i)
            except ValueError:
                continue
            act = np.ones(2)
            act[j] = self.a[j] * (1 - z[j]) + self.kappa[j] * pi + self.q[j]
            if act[j] < 1:
                return act, f"limit_{i}"
        return np.ones(2), "both"

    def path(self, z, years=60., step=.05, fixed=None):
        """Closed loop by the classical fourth-order method. ``fixed(t)`` may override one player: (index, action)."""
        def act(t, x):
            u = self.policy(x)[0].copy()
            if fixed is not None and fixed(t) is not None:
                i, v = fixed(t)
                u[i] = v
            return u
        x, rows, total, t = np.asarray(z, float), [], np.zeros(2), 0.
        while t < years - 1e-9:
            h = step if t < 5 else 4 * step
            k = []
            for frac, base in ((0, None), (.5, 0), (.5, 1), (1, 2)):
                y = x if base is None else x + frac * h * k[base][0]
                u = act(t + frac * h, y)
                k.append((self.drift(y, u), np.exp(-self.discount * (t + frac * h)) * self.flow(y, u), u))
            rows.append((t, *x, *k[0][2]))
            x = x + h / 6 * (k[0][0] + 2 * k[1][0] + 2 * k[2][0] + k[3][0])
            total = total + h / 6 * (k[0][1] + 2 * k[1][1] + 2 * k[2][1] + k[3][1])
            t += h
        return np.array(rows), total + np.exp(-self.discount * t) * self.core(x)[0]
