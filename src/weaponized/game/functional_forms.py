"""Rest states without complementarity for general growth, gain and cost functions.

Growth of capability is g (1-r) G(beta s), the gain a u (1-r)^theta and the cost k u^(1+eps)/(1+eps). With x = beta u,
m = delta/(delta + g G(x)) and N = kappa/(rho+kappa) * x g G'(x)/(rho+delta+g G(x)), an interior rest state solves k u^eps = a m^theta (1 - theta N).
Exponential G, theta = 1 and eps = 1 give the rest state of the paper.
"""

from __future__ import annotations

import mpmath as mp
import numpy as np
from scipy.optimize import minimize

RESPONSES = {
    "exponential": (lambda x: mp.exp(x), lambda x: mp.exp(x)),
    "linear": (lambda x: 1 + x, lambda x: mp.mpf(1)),
    "quadratic": (lambda x: 1 + x + x * x, lambda x: 1 + 2 * x),
    "runs out": (lambda x: 1 + 2 * x**4 / (1 + x**4), lambda x: 8 * x**3 / (1 + x**4) ** 2),      # breaks the condition of Theorem 3
}


def lack(p, form, x):
    """What the target still lacks at rest, m."""
    return p["delta"] / (p["delta"] + p["g"] * RESPONSES[form][0](x))


def foresight(p, form, x):
    """N: the part of a unit of response that the controller takes into account, times x."""
    G, D = RESPONSES[form]
    return p["kappa"] / (p["rho"] + p["kappa"]) * x * p["g"] * D(x) / (p["rho"] + p["delta"] + p["g"] * G(x))


def log_action(p, form, x):
    """Logarithm of the unclipped rest action as a function of x = beta u. None if it would not be positive."""
    rest = 1 - p["theta"] * foresight(p, form, x)
    return None if rest <= 0 else (mp.log(p["a"]) - mp.log(p["k"]) + p["theta"] * mp.log(lack(p, form, x)) + mp.log(rest)) / p["eps"]


def rest_action(p, form, beta):
    """The one solution of u = min(1, ...) for beta >= 0."""
    def gap(u):
        y = log_action(p, form, beta * u)
        return mp.mpf(1) if y is None else mp.log(u) - y
    if gap(mp.mpf(1)) <= 0:
        return mp.mpf(1)
    low, high = mp.mpf(10) ** -400, mp.mpf(1)      # powers far from one make very small actions
    for _ in range(120):
        mid = mp.sqrt(low * high)
        low, high = (mid, high) if gap(mid) < 0 else (low, mid)
    return high


def compare(p, form, low, high):
    """Fall of log leverage between two responses and the part of it that is the lower action."""
    u = [rest_action(p, form, b) for b in (low, high)]
    m = [lack(p, form, b * x) for b, x in zip((low, high), u)]
    fall = mp.log(u[0] * m[0] / (u[1] * m[1]))
    return dict(action_low_response=u[0], action_high_response=u[1], log_fall=fall, withdrawal_share=mp.log(u[0] / u[1]) / fall, bound=p["theta"] / (p["theta"] + p["eps"]) if u[0] < 1 else 0)


def direct_optimum(p, form, beta, horizon=60.0, periods=300):
    """Maximize the discretized payoff from the rest state, starting the search away from it. Returns rest action and range over years 5 to 30."""
    G, D = RESPONSES[form]
    G, D = (np.vectorize(lambda x, f=f: float(f(x)), otypes=[float]) for f in (G, D))
    a, k, g, d, kap, rho, th, eps = (float(p[x]) for x in ("a", "k", "g", "delta", "kappa", "rho", "theta", "eps"))
    h, u0 = horizon / periods, float(rest_action(p, form, beta))
    t = np.arange(periods) * h
    weight = np.exp(-rho * t) * h

    def loss(u):
        s, m = np.empty(periods + 1), np.empty(periods + 1)
        s[0], m[0] = u0, d / (d + g * float(G(beta * u0)))
        for i in range(periods):
            s[i + 1] = s[i] + h * kap * (u[i] - s[i])
        growth, slope = g * G(beta * s), g * D(beta * s)
        for i in range(periods):
            m[i + 1] = m[i] + h * (d - (d + growth[i]) * m[i])
        value = np.sum(weight * (a * u * m[:-1] ** th - k * u ** (1 + eps) / (1 + eps)))
        lm, ls = np.zeros(periods + 1), np.zeros(periods + 1)
        lm[-1] = np.exp(-rho * horizon) * a * u0 * th * m[-1] ** (th - 1) / (rho + d + growth[-1])
        ls[-1] = -beta * slope[-1] * m[-1] * lm[-1] / (rho + kap)
        for i in range(periods - 1, -1, -1):
            lm[i] = lm[i + 1] * (1 - h * (d + growth[i])) + weight[i] * a * u[i] * th * m[i] ** (th - 1)
            ls[i] = ls[i + 1] * (1 - h * kap) - lm[i + 1] * h * beta * slope[i] * m[i]
        return -value, -(weight * (a * m[:-1] ** th - k * u ** eps) + ls[1:] * h * kap)
    start = np.clip(u0 * (1 + .3 * np.sin(t / 3)), .01, 1)
    found = minimize(loss, start, jac=True, bounds=[(1e-6, 1)] * periods, method="L-BFGS-B", options=dict(maxiter=800, ftol=1e-15, gtol=1e-9))
    inner = found.x[(t >= 5) & (t <= 30)]
    return u0, float(inner.min()), float(inner.max())
