"""Computer-assisted existence of exact interior feedback equilibria.

Seek V = P + w, with P a rational polynomial value pair and w a convergent
power series about a rational center. The norm is
  ||w|| = sum_i sum_e |w_i,e| R^e,
so products satisfy ||fg|| <= ||f|| ||g||. Every inequality used in the
conclusion is evaluated with Python integers and fractions. The proof is in
docs/response_continuation_review.md.
"""

from dataclasses import dataclass
from fractions import Fraction as F
from math import comb, factorial

import numpy as np

from .feedback_series import _add, _diff, _mul, evaluate

ZERO = (0, 0, 0, 0)


def _frac(x):
    return F(int(x.p), int(x.q)) if hasattr(x, "q") else F(x)


def unit(j):
    return tuple(int(i == j) for i in range(4))


def shift(p, h):
    """Exact re-expansion p(y + h)."""
    for j in range(4):
        out = {}
        for e, v in p.items():
            for k in range(e[j] + 1):
                key = e[:j] + (k,) + e[j + 1:]
                out[key] = out.get(key, 0) + v * comb(e[j], k) * h[j]**(e[j] - k)
        p = out
    return p


def norm(p, radius):
    top = max((max(e) for e in p), default=0)
    powers = [[r**k for k in range(top + 1)] for r in radius]
    return sum(abs(v) * powers[0][e[0]] * powers[1][e[1]] * powers[2][e[2]] * powers[3][e[3]] for e, v in p.items())


def exp_upper(x, degree=24):
    x = F(x)
    if not 0 <= x < degree + 2:
        raise ValueError("Exponent outside the remainder rule")
    return (sum(x**k / factorial(k) for k in range(degree + 1))
            + x**(degree + 1) / factorial(degree + 1) / (1 - x / (degree + 2)))


def exp_near(x, digits=24):
    """Rational approximation and a certified absolute error for exp(x)."""
    x = F(x)
    partial = sum(x**k / factorial(k) for k in range(31))
    tail = abs(x)**31 / factorial(31) * exp_upper(abs(x))
    value = F(round(partial * 10**digits), 10**digits)
    return value, tail + abs(value - partial)


def box_range(p, box, center):
    """Range enclosure on a box by expansion about its midpoint."""
    mid = [(a + b) / 2 for a, b in box]
    q = shift(p, [m - c for m, c in zip(mid, center)])
    c = q.pop(ZERO, F(0))
    half = norm(q, [(b - a) / 2 for a, b in box])
    return c - half, c + half


@dataclass(frozen=True)
class ExistenceCertificate:
    beta: tuple
    half_width: F
    box: tuple
    center: tuple
    radii: tuple
    minimum_slack: F
    residual_norm: F
    quadratic_constant: F
    contraction: F
    ball: F
    action_error: tuple
    action_margin: F
    value_error: tuple
    value: tuple
    actions: tuple


def primitives(game):
    keys = ("growth", "delta", "kappa", "discount", "a", "damage", "cost", "h", "b", "q")
    return {k: tuple(map(_frac, getattr(game, k))) for k in keys}


def reaction_inverse(c):
    k, q = c["cost"], c["q"]
    D = k[0] * k[1] - q[0] * q[1]
    if D <= 0 or min(k) <= 0:
        raise ValueError("Reaction system must be a strict concave contraction")
    return ((k[1] / D, q[0] / D), (q[1] / D, k[0] / D))


def invariant_box(c, beta, half_width):
    box = []
    for i in range(2):
        low = F(23, 100)
        e = exp_upper(max(F(0), beta[i] + half_width))
        top = c["growth"][i] * e / (c["growth"][i] * e + c["delta"][i])
        high = max(F(63, 100), F(int(100 * top) + 1, 100))
        slowest = 1 / exp_upper(max(F(0), half_width - beta[i]))
        if not (c["growth"][i] * slowest * (1 - low) > c["delta"][i] * low
                and c["growth"][i] * e * (1 - high) < c["delta"][i] * high and high < 1):
            raise ValueError("Capability drift is not inward on the proposed box")
        box.append((low, high))
    return tuple(box) + ((F(0), F(1)),) * 2


def rational_center(series, beta_t, order):
    """Approximate closed-loop steady state. Its accuracy is not assumed."""
    c = primitives(series.game)
    old = np.array([float(x) for x in series.game.center])
    controls = series.truncated(beta_t, order, "controls")
    z = old.copy()
    for _ in range(400):
        u = [evaluate(p, (z - old)[None])[0] for p in controls]
        e = [float(c["growth"][i]) * np.exp(beta_t * series.direction[i] * z[2 + i]) for i in range(2)]
        z = np.array([e[i] / (e[i] + float(c["delta"][i])) for i in range(2)] + u)
    return tuple(F(round(x * 10**6), 10**6) for x in z)


def analyse(c, value, center, radius, beta, half_width, *, taylor=16):
    """All norm quantities. Works in fractions or, for tuning, in floats."""
    exact = isinstance(radius[0], F)
    num = F if exact else float
    inv = [[num(x) for x in row] for row in reaction_inverse(c)]
    c = {k: tuple(map(num, v)) for k, v in c.items()}
    g, delta, kappa, rho = c["growth"], c["delta"], c["kappa"], c["discount"]
    beta, h, z = tuple(map(num, beta)), num(half_width), tuple(map(num, center))
    one = num(1)
    up = exp_upper if exact else (lambda x: float(np.exp(x)))
    state = [{ZERO: z[l], unit(l): one} for l in range(4)]
    idle = [_add((1, {ZERO: one}), (-1, state[i])) for i in range(2)]
    dv = [[_diff(value[i], l) for l in range(4)] for i in range(2)]
    demand = [_add((c["a"][i], idle[i]), (kappa[i], dv[i][2 + i])) for i in range(2)]
    u = [_add((inv[i][0], demand[0]), (inv[i][1], demand[1])) for i in range(2)]

    slack, perturb, drift = [None] * 4, [], [None] * 4
    for i in range(2):
        s = 2 + i
        level, miss = exp_near(F(beta[i]) * F(z[s])) if exact else (float(np.exp(beta[i] * z[s])), 0.)
        span, pull = abs(z[s]) + radius[s], up(abs(beta[i]) * radius[s])
        extra = (h * span * up((abs(beta[i]) + h) * span) if h else 0) + miss * pull
        width = 1 - z[i] + radius[i]
        mu = g[i] * level + delta[i]
        other = abs(g[i] * level * (1 - z[i]) - delta[i] * z[i]) + g[i] * level * (pull - 1) * width + g[i] * extra * width
        slack[i] = mu - other / radius[i]
        tail = up(abs(beta[i]) * radius[s]) * (abs(beta[i]) * radius[s])**(taylor + 1) / factorial(taylor + 1)
        perturb.append(g[i] * width * (level * tail + extra))
        series, power = {ZERO: one}, {ZERO: one}
        for k in range(1, taylor + 1):
            power = _mul(power, {unit(s): beta[i]})
            series = _add((1, series), (one / factorial(k), power))
        drift[i] = _add((g[i] * level, _mul(series, idle[i])), (-delta[i], state[i]))
        drift[s] = _add((kappa[i], u[i]), (-kappa[i], state[s]))
        own = drift[s].get(unit(s), num(0))
        slack[s] = -own - norm({e: v for e, v in drift[s].items() if e != unit(s)}, radius) / radius[s]
    cross = []
    for i in range(2):
        j = 1 - i
        cross.append(norm(_add((-c["damage"][i], idle[j]), (c["q"][i], u[i]), (kappa[j], dv[i][2 + j])), radius))
    # Column k of the coupling: only d w_k / d s_k moves either action.
    grid = [[slack[l] - (kappa[k] * sum(cross[i] * abs(inv[1 - i][k]) for i in range(2)) / radius[2 + k] if l == 2 + k else 0)
             for l in range(4)] for k in range(2)]
    low = min(min(row) for row in grid)
    if low <= 0:
        return dict(slack=low, u=u)
    a = lambda k, l: 1 / (radius[l] * grid[k][l])
    move = [max(abs(inv[j][k]) * kappa[k] * a(k, 2 + k) for k in range(2)) for j in range(2)]
    quadratic = sum(c["cost"][i] * move[i]**2 / 2 + kappa[1 - i] * move[1 - i] * a(i, 3 - i) for i in range(2))
    residual = num(0)
    for i in range(2):
        j = 1 - i
        payoff = _add((c["a"][i], _mul(u[i], idle[i])), (-c["damage"][i], _mul(u[j], idle[j])), (-c["cost"][i] / 2, _mul(u[i], u[i])),
                      (-c["h"][i] / 2, _mul(state[2 + j], state[2 + j])), (c["b"][i], state[j]), (c["q"][i], _mul(u[i], u[j])))
        poly = _add((rho[i], value[i]), (-1, payoff), *[(-1, _mul(drift[l], dv[i][l])) for l in range(4)])
        residual += norm(poly, radius) + sum(perturb[l] * norm(dv[i][l], radius) for l in range(2))
    return dict(slack=low, u=u, move=move, quadratic=quadratic, residual=residual)


def certify(series, t, order, *, half_width=0, radii=None, multipliers=(1, F(5, 4), F(3, 2), F(7, 4), 2, F(5, 2), 3)):
    """Return a certificate or raise ValueError.

    Floating point only proposes the center, polynomial and radii. Every
    inequality in the returned certificate is then checked in fractions.
    """
    c = primitives(series.game)
    beta = tuple(F(str(t)) * F(str(d)) for d in series.direction)
    half_width = F(str(half_width))
    box = invariant_box(c, beta, half_width)
    center = rational_center(series, float(t), order)
    old = tuple(map(_frac, series.game.center))
    raw = series.truncated(float(t), order)
    value = [shift({e: F(round(v * 10**17), 10**17) for e, v in p.items()}, [a - b for a, b in zip(center, old)]) for p in raw]
    need = [max(z - lo, hi - z) for z, (lo, hi) in zip(center, box)]
    light = [{e: float(v) for e, v in p.items()} for p in value]
    best = None if radii is None else (0, tuple(F(str(r)) for r in radii))
    for m in multipliers if radii is None else ():
        for n in (1, F(9, 8), F(5, 4)):
            radius = tuple(F(int(1000 * x * k) + 1, 1000) for x, k in zip(need, (n, n, m, m)))
            r = analyse(c, light, center, tuple(map(float, radius)), beta, half_width)
            if r["slack"] > 0:
                score = r["quadratic"] * r["residual"]
                if best is None or score < best[0]:
                    best = score, radius
    if best is None:
        raise ValueError("No registered radii give a dominant transport operator")
    radius = best[1]
    r = analyse(c, value, center, radius, beta, half_width)
    if r["slack"] <= 0:
        raise ValueError("Rational operator check failed")
    product = 4 * r["quadratic"] * r["residual"]
    if product >= 1:
        raise ValueError("Residual is too large for the contraction")
    ball = 2 * r["residual"]
    action_error = tuple(m * ball for m in r["move"])
    ranges = [box_range(p, box, center) for p in r["u"]]
    margin = min(min(lo - e, 1 - hi - e) for (lo, hi), e in zip(ranges, action_error))
    if margin <= 0:
        raise ValueError("Exact actions are not shown to be interior")
    if any(max(z - lo, hi - z) >= q for z, (lo, hi), q in zip(center, box, radius)):
        raise ArithmeticError("Series domain does not contain the state box")
    return ExistenceCertificate(beta, half_width, box, center, radius, r["slack"], r["residual"], r["quadratic"], product, ball,
                                action_error, margin, tuple(ball / rate for rate in c["discount"]), tuple(value), tuple(r["u"]))
