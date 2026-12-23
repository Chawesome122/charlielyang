"""Exact accounting of leverage loss, the retention tie, and an observation design for the response sign.

Leverage of i is u_i (1 - r_i). With settled pipelines the target's long-run
capability has odds r/(1-r) = (g/delta) exp(beta u).
"""

import numpy as np
from scipy.optimize import brentq


def odds(r):
    return r / (1 - r)


def decomposition(r0, r1, u0, u1, growth, delta, beta):
    """ln(leverage_1/leverage_0) at a rest state (r1, u1), split exactly into three parts.

    catch_up   : the change in 1-r had the response been zero
    adaptation : the further change caused by exp(beta u1)
    withdrawal : the actor's own change of restriction
    """
    rest = growth / (growth + delta)
    out = dict(catch_up=np.log((1 - rest) / (1 - r0)), adaptation=np.log((growth + delta) / (growth * np.exp(beta * u1) + delta)), withdrawal=np.log(u1 / u0))
    out["total"] = sum(out.values())
    out["direct"] = np.log(u1 * (1 - r1) / (u0 * (1 - r0)))
    return out


def backfire_threshold(growth, delta):
    """Smallest beta*u at which a marginally higher constant restriction lowers long-run leverage: e^x (x-1) = delta/g."""
    return brentq(lambda x: np.exp(x) * (x - 1) - delta / growth, 1, 50)


def response_from_odds(r_a, r_b, u_a, u_b):
    """Rest-state capabilities at two settled intensities give beta without growth or depreciation."""
    return np.log(odds(r_a) / odds(r_b)) / (u_a - u_b)


def response_interval(r_a, r_b, u_a, u_b, error, drift=0.):
    """All beta consistent with rest-state readings known to +-error, and odds g/delta that may differ by a factor exp(+-drift)."""
    lo, hi = np.log(odds(r_a - error) / odds(r_b + error)) - drift, np.log(odds(r_a + error) / odds(r_b - error)) + drift
    d = u_a - u_b
    return tuple(sorted((lo / d, hi / d)))


def largest_error(beta, u_a, u_b, growth, delta, drift=0.):
    """Largest reading error at which the sign of beta is still determined from two settled intensities."""
    rest = lambda u: (lambda o: o / (1 + o))(growth / delta * np.exp(beta * u))
    a, b = rest(u_a), rest(u_b)

    def spare(e):
        lo, hi = response_interval(a, b, u_a, u_b, e, drift)
        return lo if beta > 0 else -hi
    return 0. if spare(0) <= 0 else brentq(spare, 0, .999 * min(a, b, 1 - a, 1 - b))


def simulate(theta, intensity, years, r0, s0, step=.05):
    """Capability at the listed years for theta = (beta, ln g, ln delta, ln kappa), restriction path intensity(t)."""
    beta, g, d, k = theta[0], *np.exp(theta[1:])

    def f(t, x):
        return np.array([g * (1 - x[0]) * np.exp(beta * x[1]) - d * x[0], k * (intensity(t) - x[1])])
    x, t, out = np.array([r0, s0], float), 0., []
    for goal in years:
        n = max(1, int(np.ceil((goal - t) / step - 1e-9)))
        h = (goal - t) / n if goal > t else 0.
        for _ in range(n if h else 0):
            a = f(t + 1e-12, x)
            b = f(t + h / 2, x + h / 2 * a)
            c = f(t + h / 2, x + h / 2 * b)
            e = f(t + h - 1e-12, x + h * c)
            x, t = x + h / 6 * (a + 2 * b + 2 * c + e), t + h
        out.append(x[0])
    return np.array(out)


def precision(beta, growth, delta, kappa, intensity, years, r0, s0, free=("beta", "g", "delta", "r0"), scale=False):
    """Standard deviation of the efficient estimate of beta per unit of reading noise, with nuisance parameters free.

    Readings are capability plus independent noise of standard deviation one. ``scale`` adds an unknown
    multiplicative scale of the index. Infinite when beta is not locally identified.
    """
    base = np.array([beta, np.log(growth), np.log(delta), np.log(kappa), r0, s0, 0.])
    names = ("beta", "g", "delta", "kappa", "r0", "s0", "scale")
    run = lambda p: np.exp(p[6]) * simulate(p[:4], intensity, years, p[4], p[5])
    use = [names.index(n) for n in free] + ([6] if scale else [])
    J = np.array([(run(base + h) - run(base - h)) / 2e-4 for h in 1e-4 * np.eye(7)[use]]).T
    # What is left of the response's effect after the nuisance directions are projected out. Nuisance parameters
    # may be unidentified among themselves without affecting this.
    J = J / np.maximum(np.linalg.norm(J, axis=0), 1e-300)
    size = np.linalg.norm((run(base + 1e-4 * np.eye(7)[0]) - run(base - 1e-4 * np.eye(7)[0])) / 2e-4)
    if not len(use) - 1:
        return float(1 / size)
    fit = np.linalg.lstsq(J[:, 1:], J[:, 0], rcond=1e-7)[0]
    left = np.linalg.norm(J[:, 0] - J[:, 1:] @ fit)
    return float(1 / (size * left)) if left > 1e-5 else np.inf
