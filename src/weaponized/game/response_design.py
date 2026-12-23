"""What reveals the sign of the adaptation response, and when a restriction backfires.

Target law: r' = g(t) (1-r) exp(beta s) - delta r, pipeline s' = kappa (u - s).
Proofs are in docs/response_design_theorem.md. Everything here is hypothetical.
"""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

KAPPA = .5


def pipeline(t, schedule, kappa=KAPPA, s0=0.):
    """Exact pipeline for a piecewise-constant action. ``schedule`` lists (start time, action)."""
    t, out, s = np.asarray(t, float), np.empty(len(t)), s0
    for k, (a, u) in enumerate(schedule):
        b = schedule[k + 1][0] if k + 1 < len(schedule) else np.inf
        here = (t >= a) & (t < b)
        out[here] = u + (s - u) * np.exp(-kappa * (t[here] - a))
        if np.isfinite(b):
            s = u + (s - u) * np.exp(-kappa * (b - a))
    return out


def capability(t, beta, log_g, delta, r0, schedule, kappa=KAPPA, trend=()):
    """Capability readings when ln g(t) = log_g + sum_k trend[k] (t/10)^(k+1)."""
    drift = lambda x: log_g + sum(c * (x / 10)**(k + 1) for k, c in enumerate(trend))
    cuts, out, r = [a for a, _ in schedule[1:]] + [float(t[-1]) + 1e-9], np.empty(len(t)), r0
    a = float(t[0])
    for b in cuts:
        here = (t >= a - 1e-12) & (t < b)
        f = lambda x, y: np.exp(drift(x) + beta * pipeline([x], schedule, kappa)) * (1 - y) - delta * y
        got = solve_ivp(f, (a, b), [r], t_eval=np.r_[t[here], b], rtol=1e-9, atol=1e-11, max_step=1.)
        out[here], r, a = got.y[0][:-1], got.y[0][-1], b
    return out


def identified_set(x, s, eta):
    """{beta : max(x - beta s) - min(x - beta s) <= eta}, an interval. x = ln[(r' + delta r)/(1-r)]."""
    x, s = np.asarray(x, float), np.asarray(s, float)
    dx, ds = x[:, None] - x[None], s[:, None] - s[None]
    use, tol = ds > 1e-7, 1e-10
    if (np.abs(dx[np.abs(ds) <= 1e-7]) > eta + 1e-6).any():
        return None                                          # no constant response fits: drift exceeds eta
    if not use.any():
        return -np.inf, np.inf
    lo, hi = ((dx[use] - eta - tol) / ds[use]).max(), ((dx[use] + eta + tol) / ds[use]).min()
    return (lo, hi) if lo <= hi else None


def settled_set(gap, a, b, eta):
    """Response interval from a log-odds interval ``gap`` between settled episodes with actions in intervals a > b."""
    lo, hi = gap[0] - eta, gap[1] + eta
    small, large = a[0] - b[1], a[1] - b[0]
    if small <= 0:
        return -np.inf, np.inf
    return (lo / large if lo >= 0 else lo / small), (hi / small if hi >= 0 else hi / large)


def trend_order(s, t):
    """Smallest polynomial order that reproduces the pipeline at the observed dates. Drift of that order hides the response."""
    x = (np.asarray(t, float) - np.mean(t)) / np.ptp(t)
    for k in range(len(t)):
        A = np.vander(x, k + 1)
        if np.abs(A @ np.linalg.lstsq(A, s, rcond=None)[0] - s).max() < 1e-9:
            return k
    return len(t)


def largest_noise(beta, schedule, years, free_trend=0, log_g=np.log(.12), delta=.08, r0=.25, known_scale=True, control=False, spacing=1.):
    """Largest noise standard deviation at which a true response is 1.96 standard errors from zero (local calculation).

    Unknown: response, ln g, depreciation, starting capability, ``free_trend`` drift terms and, unless the scale is known,
    the scale of the index. ``control`` adds an unrestricted target with its own level, start and depreciation but the same drift.
    """
    t = np.arange(0, years + 1e-9, spacing)
    n = free_trend

    def model(p):
        beta_, g, d, r, c = p[:5]
        y = [np.exp(c) * capability(t, beta_, g, d, r, schedule, trend=p[5:5 + n])]
        if control:
            y.append(np.exp(c) * capability(t, 0., p[5 + n], p[6 + n], p[7 + n], [(0., 0.)], trend=p[5:5 + n]))
        return np.concatenate(y)
    p = np.r_[beta, log_g, delta, r0, 0., np.zeros(n), ([log_g, delta, r0] if control else [])]
    J = []
    for k in range(len(p)):
        if k == 4 and known_scale:
            continue
        h = 1e-4 * np.eye(len(p))[k]
        J.append((model(p + h) - model(p - h)) / 2e-4)
    J = np.array(J).T
    size = np.linalg.norm(J, axis=0)
    size[size == 0] = 1
    u, sv, vt = np.linalg.svd(J / size, full_matrices=False)
    if sv[-1] < 1e-7 * sv[0]:
        return 0.
    return abs(beta) * size[0] / (1.96 * np.linalg.norm(vt[:, 0] / sv))


def undone(x, g, delta, rho=0.):
    """Share of a marginal rise in a permanent restriction that adaptation undoes, x = beta u.

    rho = 0 gives long-run leverage exactly. rho > 0 gives an upper bound for leverage discounted at rho.
    """
    e = g * np.exp(x)
    return x * e / (rho + delta + e)


def threshold(g, delta, rho=0.):
    """x = beta u above which a marginal rise in a permanent restriction can lower (discounted) leverage."""
    return brentq(lambda x: undone(x, g, delta, rho) - 1, 1, 20)


def discounted_leverage(u, beta, g, delta, rho, r0, kappa=KAPPA, horizon=400.):
    f = lambda t, y: [g * np.exp(beta * u * (1 - np.exp(-kappa * t))) * (1 - y[0]) - delta * y[0], np.exp(-rho * t) * u * (1 - y[0])]
    return solve_ivp(f, (0, horizon), [r0, 0.], rtol=1e-10, atol=1e-13, max_step=5.).y[1][-1]
