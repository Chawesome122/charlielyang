"""Standalone check of the numbers used in the hand proofs of Theorems 1 to 3 (docs/uncoupled_theorem.md).

Standard library only, rational arithmetic only. It imports nothing from this project.

    python certificates/verify_benchmark.py

It checks
  concavity     sqrt2 w^(3/4) + w^2 < 1 for w = x(1-x)e^x on [0,1]            (one optimal control if 0 <= a beta <= k)
  convergence   1/4 + t(1-t) A(t) < 1 on [0,1]                                 (every optimal path settles, same range)
  shares        withdrawal shares in three comparisons: cap to cap, below the cap, and across it
  other forms   linear growth: the share exceeds one half. A response that runs out: a stronger one raises restriction and leverage
  restraint     a second equilibrium, in which both sides refrain while no restriction is in the pipeline

The arguments that turn these numbers into theorems are written, not checked here.
"""

import json
from fractions import Fraction as Q


class Refused(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Refused(message)


def exp(x):
    """Rational enclosure of e^x for -4 <= x <= 4."""
    need(-4 <= x <= 4, "exponent range")
    if x < 0:
        low, high = exp(-x)
        return 1 / high, 1 / low
    total = term = Q(1)
    for n in range(1, 25):
        term = term * x / n
        total += term
    return total, total + term * (x / 25) / (1 - x / 25)


def log(low, high):
    """Rational enclosure of ln on [low, high], by bisection of exp. Width at most 2^-40."""
    def bound(y, upper):
        a, b = Q(-4), Q(4)
        for _ in range(43):
            c = (a + b) / 2
            e = exp(c)
            if e[1] < y:
                a = c
            elif e[0] > y:
                b = c
            else:                                      # y and e^c lie in [e0, e1], so |ln y - c| <= (e1 - e0)/e0
                gap = (e[1] - e[0]) / e[0]
                return c + gap if upper else c - gap
        return b if upper else a
    return bound(low, False), bound(high, True)


def concavity(chi=Q(1), cells=400):
    """Bound H = 2 chi x q/sqrt(x+q) + chi^2 x^2 q^3 with q = (1-x) e^x by sqrt2 chi w^(3/4) + chi^2 w^2, w = x q, q <= 1."""
    w = max(Q(n + 1, cells) * (1 - Q(n, cells)) * exp(Q(n + 1, cells))[1] for n in range(cells))
    # least c on a grid with (sqrt2 chi w^(3/4))^4 = 4 chi^4 w^3 <= c^4
    c = next(Q(n, 10 ** 4) for n in range(1, 10 ** 5) if Q(n, 10 ** 4) ** 4 >= 4 * chi ** 4 * w ** 3)
    H = c + chi ** 2 * w ** 2
    need(H < 1, f"the payoff is not shown to be concave: bound {float(H):.4f}")
    return H


def convergence(slope=Q(1), cells=3000):
    """Distance D of limsup and liminf of beta u satisfies D <= slope D [1/4 + t(1-t) A], with
    A = int_0^1 e^{Dz}(1 + 3t - 3D(1-z)) dz and 0 <= D <= t. Uses e^y <= 1 + y + c y^2 on [0,1], c = e - 2."""
    c = exp(Q(1))[1] - 2
    worst = Q(0)
    for n in range(cells):
        lo, hi = Q(n, cells), Q(n + 1, cells)
        # A <= 1 + 3t + D(3t/2 - 1) + D^2 (c t - 1/2 + c/3 ) - c D^3/4 , every bracket increasing in t; D in [0,t]
        first, second = max(3 * hi / 2 - 1, 0), max(c * hi - Q(1, 2) + c / 3, 0)
        A = 1 + 3 * hi + hi * first + hi ** 2 * second
        worst = max(worst, slope * (Q(1, 4) + hi * (1 - lo) * A))
    need(worst < 1, f"the limits are not shown to meet: bound {float(worst):.4f}")
    return worst


class Rest:
    """Rest state of one controller: k u = a m (1 - beta u n), or u = 1."""

    def __init__(self, a, k, g, delta, kappa, rho, beta):
        self.p = a, k, g, delta, kappa, rho
        self.beta = beta
        at_cap = self.motive(Q(1))
        need(at_cap[0] >= 1 or at_cap[1] < 1, "cannot tell whether the action is at its limit")
        self.capped = at_cap[0] >= 1
        lo, hi = (Q(1), Q(1)) if self.capped else (Q(0), Q(1))
        while not self.capped and hi - lo > Q(1, 2 ** 40):
            mid = (lo + hi) / 2
            v = self.motive(mid)                       # falls in u, so u - motive rises
            if v[0] > mid:
                lo = mid
            elif v[1] < mid:
                hi = mid
            else:
                break
        self.u = lo, hi
        low, high = self.lack(hi)[0], self.lack(lo)[1]
        self.m = low, high

    def lack(self, u):
        a, k, g, d, *_ = self.p
        e = exp(self.beta * u)
        return d / (d + g * e[1]), d / (d + g * e[0])

    def motive(self, u):
        a, k, g, d, kap, rho = self.p
        out = []
        for e in reversed(exp(self.beta * u)):
            G = g * e
            out.append(a / k * d / (d + G) * (1 - self.beta * u * kap / (rho + kap) * G / (rho + d + G)))
        return min(out), max(out)


def share(primitives, low, high):
    """Enclosure of (fall in ln u)/(fall in ln u m) between two responses."""
    A, B = Rest(*primitives, low), Rest(*primitives, high)
    ln = lambda x: log(*x)
    u = [x - y for x, y in zip(ln(A.u), reversed(ln(B.u)))]
    m = [x - y for x, y in zip(ln(A.m), reversed(ln(B.m)))]
    if A.capped and B.capped:
        u = [Q(0), Q(0)]
    need(m[0] > 0 and u[0] >= 0, "leverage does not fall by a visible amount")
    return dict(limit_at_both=A.capped and B.capped, limit_at_low=A.capped, share=(u[0] / (u[0] + m[1]), u[1] / (u[1] + m[0])), fall=(u[0] + m[0], u[1] + m[1]))


def other_forms():
    """Rest states at a given x = beta u are rational if growth is: u = (a/k) m (1 - N), beta = x/u.

    N = kappa/(rho+kappa) x g Phi'(x)/(rho + delta + g Phi(x)). Baseline of the first country, except g = delta = 3/10 in the second case.
    """
    def rest(x, value, slope, g, d, a=Q(4, 5), k=Q(1), kap=Q(1, 2), rho=Q(1, 5)):
        G = g * value(x)
        N = kap / (rho + kap) * x * g * slope(x) / (rho + d + G)
        m = d / (d + G)
        u = a / k * m * (1 - N)
        need(0 < u < 1, "the action is not interior")
        return dict(beta=x / u, u=u, m=m, N=N)
    linear = [rest(x, lambda y: 1 + y, lambda y: Q(1), Q(3, 25), Q(2, 25)) for x in (Q(0), Q(1, 5))]
    a, b = linear
    need(a["beta"] < b["beta"] and a["N"] < b["N"], "linear growth: order")
    need(a["u"] * b["m"] > b["u"] * a["m"] > 0 and a["m"] > b["m"], "linear growth: the fall in ln u is not the larger part")
    late = [rest(x, lambda y: 1 + 2 * y ** 4 / (1 + y ** 4), lambda y: 8 * y ** 3 / (1 + y ** 4) ** 2, Q(3, 10), Q(3, 10)) for x in (Q(11, 8), Q(5))]
    a, b = late
    need(a["beta"] < b["beta"] and a["N"] > b["N"] and a["m"] > b["m"], "a response that runs out: order")
    need(a["u"] < b["u"] and a["u"] * a["m"] < b["u"] * b["m"], "a response that runs out: leverage does not rise")
    return linear, late


def restraint(harm=Q(1, 2), cells=4000):
    """Baseline with zero response and zero complementarity, capability .25 on both sides, empty pipelines.

    If nobody restricts, i earns the integral of b_i r_j. In the own-target equilibrium i earns that plus a_i^2 m_i^2/2k_i - d_i(a_j/k_j)m_j^2
    minus pipeline damage. Dropping the damage favours the equilibrium. So restraint is worth more to i at every date T if
        d_i (a_j/k_j) I_j > a_i^2/(2 k_i) I_i,   I = int e^{-rho t} m^2 = x^2/rho + 2 x y/(rho+e) + y^2/(rho+2e),
    where x = delta/e, e = g+delta and y = (3/4 - x) e^{-eT}. With z = e^{-T/100} in (0,1] everything is a polynomial in z.
    """
    a, k, rho = Q(4, 5), Q(1), Q(1, 5)
    g, d = (Q(12, 100), Q(10, 100)), (Q(8, 100), Q(7, 100))
    e = [g[i] + d[i] for i in (0, 1)]
    x = [d[i] / e[i] for i in (0, 1)]
    power = [int(e[i] * 100) for i in (0, 1)]
    I = lambda i, z: x[i] ** 2 / rho + 2 * x[i] * (y := (Q(3, 4) - x[i]) * z ** power[i]) / (rho + e[i]) + y ** 2 / (rho + 2 * e[i])
    least = [min(harm * a / k * I(1 - i, Q(n, cells)) - a ** 2 / (2 * k) * I(i, Q(n + 1, cells)) for n in range(cells)) for i in (0, 1)]
    need(min(least) > 0, "restraint is not worth more than the own-target equilibrium at every date")
    return least


def main():
    H, D = concavity(), convergence()
    three = tuple(Q(x) for x in (3, 1, 1, 1, 1, 1))                            # a/k = 3, all rates one
    base = tuple(Q(x) for x in ("4/5", "1", "3/25", "2/25", "1/2", "1/5"))      # first country, Table of parameters
    capped, across, inside = share(three, Q(1, 20), Q(1, 10)), share(three, Q(1, 10), Q(13, 25)), share(base, Q(0), Q(7, 10))
    need(three[0] * Q(1, 10) <= three[1] and three[0] * Q(13, 25) > three[1] and base[0] * Q(7, 10) <= base[1], "range of the convergence theorem")
    need(capped["limit_at_both"] and capped["share"] == (0, 0), "cap to cap")
    need(across["limit_at_low"] and 0 < across["share"][0] and across["share"][1] < Q(1, 20), "across the cap")
    need(not inside["limit_at_low"] and inside["share"][0] > Q(1, 2), "below the cap")
    gain = restraint()
    linear, late = other_forms()
    pair = lambda rows: [{k: round(float(v), 4) for k, v in r.items()} | dict(leverage=round(float(r["u"] * r["m"]), 4)) for r in rows]
    show = lambda r: dict(withdrawal_share=[float(v) for v in r["share"]], fall_in_log_leverage=[float(v) for v in r["fall"]])
    out = dict(passed=True, concavity_bound=float(H), convergence_bound=float(D), limit_to_limit=show(capped), across_the_limit=show(across), below_the_limit=show(inside), least_gain_from_mutual_restraint=[float(v) for v in gain], linear_growth=pair(linear), response_that_runs_out=pair(late))
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    try:
        main()
    except Refused as why:
        print(json.dumps(dict(passed=False, refused=str(why))))
        raise SystemExit(1)
