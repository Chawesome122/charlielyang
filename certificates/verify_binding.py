#!/usr/bin/env python3
"""Exact verifier for feedback equilibria in which action limits bind.

    python3 verify_binding.py FILE [--json OUT]

Notation as in verify_certificate.py; k_i = 1. The certificate supplies an
analytic pair V* that solves the equations WITHOUT action limits near the state
box X = [0,h]^2 x [0,1]^2. Its policies u* may exceed one. Write
    D   = {x in X: u*_0 <= 1 and u*_1 <= 1},   n_i = grad u*_i,
    P_i = kappa_i dV_i/ds_i,  D_i = a_i(1-r_i) + P_i   (marginal gain at zero action),
    G_i = -damage_i (1-r_j) + q_i u_i + kappa_j dV_i/ds_j   (rival's action on i).
Outside D the policy field is the solution of one closed system. Each player j has a
pair (pi_j, sigma_j) and a tentative action, its best reply to a rival at the limit:
    y_j = a_j(1-r_j) + kappa_j pi_j + q_j,   u_j = min(1, max(0, y_j)),
    pi_j'    = (rho_j + kappa_j) pi_j - c_j sigma_j,       c_j = d r_j'/d s_j,
    sigma_j' = (rho_j + lambda_j) sigma_j + a_j u_j,       lambda_j = -d r_j'/d r_j,
along the flow, with (pi_j, sigma_j) = (dV*_j/ds_j, dV*_j/dr_j) where the path enters D.
The right-hand sides are Lipschitz, so the field exists and is unique by a contraction
on Lipschitz functions; docs/binding_action_theorem.md gives that proof. It needs no
prior knowledge of the regions
    S_i = {outside D, y_j < 1}  (i at its limit, j free)   and   B = {y_0, y_1 >= 1}.
In S_i the pair of j is the true gradient. The pair of i is only an index of whether i
is still at its limit; the true gradient of V_i is bounded separately, since the rival's
action then moves with the state.
Every first and second derivative used obeys y' = c y - f with c > 0, so backward in time
it stays in any interval that holds its exit value and f/c.
The pipeline values dV_i/ds_i are also bounded relative to e_i = (1-r_i) exp(beta_i s_i):
w = (dV_i/ds_i)/e_i obeys w' = (c + r_i'/(1-r_i) - beta_i s_i') w - f/e_i.
The program finds such intervals and then checks, with exact rational intervals,
  1. u* > 0 on X, and u*_i falls along the flow wherever u*_i = 1 and u*_j <= 1;
  2. r_0 + r_1 rises at a positive rate everywhere outside D, whatever the actions, so
     a path spends at most a computable time outside D (``stay``; ``horizon`` is the next
     whole number of years);
  3. the true multiplier D_i + q_i u_j - 1 falls along the flow in S_i, and the free
     action stays positive there;
  4. every tentative action falls along the flow wherever it is at least one. The
     intervals for this check hold the exit values of the limited player as well, so
     it covers the index of i in S_i, the free action where it meets one, and both
     true multipliers in B.
In S_i, sigma_sj = pi_rj: both solve the same linear equation from equal exit values.
The checks are inequalities. The written proof turns them into an equilibrium on all of X
against every measurable unilateral deviation.
"""

import argparse
import json
import sys
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so that python -I finds the neighbouring programs

import numpy as np  # noqa: E402

import verify_certificate as base  # noqa: E402
from verify_certificate import BITS, UNIT, Refused, exp_bounds, need, outward  # noqa: E402


class I:
    """Closed rational interval. Results are rounded outward to 40 bits."""

    __slots__ = ("lo", "hi")
    GRID = 1 << 40

    def __init__(self, lo, hi=None):
        lo, hi = Q(lo), Q(lo if hi is None else hi)
        g = I.GRID
        self.lo, self.hi = Q(lo.numerator * g // lo.denominator, g), Q(-(-hi.numerator * g // hi.denominator), g)

    def __add__(self, o):
        o = lift(o)
        return I(self.lo + o.lo, self.hi + o.hi)
    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + (-lift(o))

    def __rsub__(self, o):
        return lift(o) - self

    def __mul__(self, o):
        o = lift(o)
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return I(min(p), max(p))
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = lift(o)
        need(o.lo > 0 or o.hi < 0, "division by an interval containing zero")
        return self * I(1 / o.hi, 1 / o.lo)

    def hull(self, o):
        return I(min(self.lo, o.lo), max(self.hi, o.hi))

    def meet(self, lo=None, hi=None):
        return I(self.lo if lo is None else max(self.lo, lo), self.hi if hi is None else min(self.hi, hi))

    def holds(self, o):
        return self.lo <= o.lo and o.hi <= self.hi

    def __repr__(self):
        return f"[{float(self.lo):.4f}, {float(self.hi):.4f}]"


def lift(x):
    return x if isinstance(x, I) else I(x)


class Range:
    """Enclosures of one polynomial on many boxes, by exact int64 re-expansion about each midpoint."""

    FINE = 24

    def __init__(self, ball):
        s = ball.s
        need(all(abs(int(x)) < 1 << 54 for x in (ball.c.max(), ball.c.min())) and ball.size() < 64 * UNIT, "a derivative left the integer range")
        index = np.array(s.exponents, dtype=np.int64)
        used = np.flatnonzero(ball.c)
        self.n = [int(index[used, l].max(initial=0)) + 1 for l in range(4)]
        other = {}
        slot = np.array([other.setdefault(tuple(e), len(other)) for e in index[used, 4:].tolist()], dtype=np.int64)
        self.base = other.get((0,) * s.moves, None)
        self.c = np.zeros(self.n + [max(1, len(other))], dtype=np.int64)
        self.c[index[used, 0], index[used, 1], index[used, 2], index[used, 3], slot] = ball.c[used]
        self.err, self.saved = ball.err, {}

    def table(self, l, lo, hi):
        """Row n holds the coefficients of (m + h y)^n, rounded down to 24 bits; their absolute sum is at most one."""
        m, h, rows = (lo + hi) / 2, (hi - lo) / 2, np.zeros((self.n[l], self.n[l]), dtype=np.int64)
        need(abs(m) + h <= 1, "range outside the unit polydisc")
        for n in range(self.n[l]):
            binom = 1
            for j in range(n + 1):
                x = binom * m**(n - j) * h**j * (1 << self.FINE)
                rows[n, j] = x.numerator // x.denominator
                binom = binom * (n - j) // (j + 1)
        return rows

    def step(self, state, l, lo, hi):
        c, lost = state
        T = self.table(l, lo, hi)
        moved = np.moveaxis(c, l, 0)
        high, low = moved >> 25, moved & ((1 << 25) - 1)
        flat = lambda x: (T.T @ x.reshape(x.shape[0], -1)).reshape(moved.shape)
        out = (flat(high) << (25 - self.FINE)) + (flat(low) >> self.FINE)
        # table rounding: at most (n+1) 2^-24 |c| per coefficient; the final shift loses at most one unit per entry
        weight = np.arange(1, moved.shape[0] + 1).reshape((-1,) + (1,) * (moved.ndim - 1))
        lost += int(((np.abs(moved) >> 20) * weight).sum() >> 4) + 2 * int(weight.sum()) * moved[0].size + out.size
        return np.moveaxis(out, 0, l), lost

    def __call__(self, ends):
        key = tuple(ends[2] + ends[3])
        if key not in self.saved:                         # pipelines are subdivided least, so their expansion is reused
            self.saved[key] = self.step(self.step((self.c, 0), 2, *ends[2]), 3, *ends[3])
        c, lost = self.step(self.step(self.saved[key], 0, *ends[0]), 1, *ends[1])
        mean = 0 if self.base is None else int(c[0, 0, 0, 0, self.base])
        spread = int(np.abs(c).sum()) - abs(mean) + lost + self.err
        return Q(mean - spread, UNIT), Q(mean + spread, UNIT)


def steepest(t, k):
    """max over n of n t^(n-1) for k = 1, of n(n-1) t^(n-2) for k = 2. Both rise up to n = (k-1+t)/(1-t) and then fall."""
    need(0 <= t < 1, "a derivative was asked for at the edge of the polydisc")
    t = Q(base.up(t, 20), 1 << 20)                        # coarser and larger, so that the powers stay short
    need(t < 1, "a derivative was asked for at the edge of the polydisc")
    f = (lambda n: n * t**(n - 1)) if k == 1 else (lambda n: n * (n - 1) * t**(n - 2))
    top = int((k - 1 + t) / (1 - t))
    return max(f(n) for n in range(max(k, top), top + 3))


class Core:
    """Enclosures of V*, its first two derivatives and u* on sub-boxes of X."""

    def __init__(self, cert, o, result):
        c, s, R, mu = o["c"], o["s"], o["radii"], o["mu"]
        self.o, V = o, []
        for row in cert["value"]:
            b = s.blank()
            for e, x in zip(o["exponents"], row):
                b[s.where[e]] = int(x)
            V.append(base.Ball(s, b))
        size = max(result["value_error"])
        slope = max(x * r for x, r in zip(result["value_error"], c["discount"]))
        reach = [max(abs(e - o["center"][l]) for e in o["box"][l]) / R[l] for l in range(4)]
        need(max(reach) < 1, "the box is not inside the open polydisc")
        # w = V* - polynomial has summed coefficients at most value_error, and R_l mu_l |dw/dz_l| <= slope. For second
        # derivatives each coefficient is multiplied by at most max_n n(n-1) t^(n-2), or max_n n t^(n-1) twice.
        first = [slope / (R[l] * mu[l]) for l in range(4)]
        second = lambda a, b: size / (R[a] * R[b]) * (steepest(reach[a], 2) if a == b else steepest(reach[a], 1) * steepest(reach[b], 1))
        self.poly = {}
        for i in range(2):
            self.poly["u", i] = (o["u"][i], result["action_error"][i])
            for a in range(4):
                self.poly["p", i, a] = (V[i].diff(a).times(1 / R[a]), first[a])
                for b in (i, 2 + i):
                    self.poly["H", i, b, a] = (V[i].diff(b).diff(a).times(1 / (R[a] * R[b])), second(a, b))

    def __call__(self, key, cell):
        ball, err = self.poly[key]
        if isinstance(ball, base.Ball):
            ball = Range(ball)
            self.poly[key] = ball, err
        o = self.o
        ends = [[(x - o["center"][l]) / o["radii"][l] for x in cell[l]] for l in range(4)]
        lo, hi = ball([tuple(e) for e in ends])
        return I(lo - err, hi + err)


class Model:
    """Primitives as intervals over the parameter cell and a state region."""

    def __init__(self, o):
        c, moves = o["c"], o["moves"]
        need(all(set(m) <= {"beta"} for m in moves), "only the responses may vary inside a binding cell")
        need(c["cost"] == (1, 1) and min(c["q"]) >= 0, "the binding proof is written for unit action cost and q >= 0")
        spread = [sum((abs(m["beta"][i]) for m in moves), Q(0)) for i in range(2)]
        self.beta = [I(c["beta"][i] - spread[i], c["beta"][i] + spread[i]) for i in range(2)]
        for name in ("growth", "delta", "kappa", "discount", "a", "damage", "h", "b", "q"):
            setattr(self, name, c[name])
        self.det = 1 - self.q[0] * self.q[1]
        self.top = [b[1] for b in o["box"]][:2]

    def lift(self, i, s):
        """exp(beta_i s_i)"""
        x = self.beta[i] * s
        return I(exp_bounds(x.lo)[0], exp_bounds(x.hi)[1])

    def rate(self, i, r, s):
        """r_i' ; decreasing in r_i."""
        e = self.lift(i, s)
        f = lambda x, y: self.growth[i] * (1 - x) * y - self.delta[i] * x
        return I(f(r.hi, e.lo), f(r.lo, e.hi))

    def push(self, i, r, s):
        """c_i = d r_i'/d s_i"""
        return self.beta[i] * self.growth[i] * (1 - r) * self.lift(i, s)

    def scale(self, i, r, s):
        """(1-r_i) exp(beta_i s_i)"""
        return (1 - r) * self.lift(i, s)

    def drag(self, i, r, s, u):
        """Minus the growth rate of scale(i) along the flow."""
        return self.rate(i, r, s) / (1 - r) - self.beta[i] * self.kappa[i] * (u - s)

    def loss(self, i, s):
        """lambda_i = -d r_i'/d r_i"""
        return self.growth[i] * self.lift(i, s) + self.delta[i]


UNITS = I(0, 1)
RATIOS = ("w_pi", "w_p", "w")       # optional sharper bounds on p / scale; no other equation uses them
NO_BOUND = I(-10**9, 10**9)         # true of every ratio: |p| < 50 below and scale >= (1 - top) exp(-|beta|)


def settle(start, equations, steps=200):
    """Intervals containing the exit values and every f/c; y' = c y - f then cannot leave them backward in time.

    A ratio whose rate c is not positive has no such interval. It is dropped, and its trivial bound is used."""
    y, dropped = dict(start), set()
    whole = equations

    def equations(y):
        return {k: v for k, v in whole(y).items() if k not in dropped}
    for _ in range(steps):
        for k in RATIOS:
            if k in y and k not in dropped and (y[k].holds(NO_BOUND) or whole(y)[k][0].lo <= 0):
                dropped.add(k)
                y[k] = NO_BOUND
        wanted = {k: f / c for k, (c, f) in equations(y).items()}
        loose = [k for k in wanted if not y[k].holds(wanted[k])]
        if not loose:
            need(all(c.lo > 0 for c, _ in equations(y).values()) and all(y[k].holds(start[k]) for k in y), "malformed derivative bounds")
            return y
        for k in loose:                                   # step past the wanted value so that the search ends
            lo, hi = max(Q(0), y[k].lo - wanted[k].lo), max(Q(0), wanted[k].hi - y[k].hi)
            y[k] = I(y[k].lo - lo * Q(5, 4) - (lo > 0) * Q(1, 10**7), y[k].hi + hi * Q(5, 4) + (hi > 0) * Q(1, 10**7))
        need(max(abs(x) for k, v in y.items() if k not in dropped for x in (v.lo, v.hi)) < 50, "no backward-invariant derivative bounds were found")
    raise Refused("the derivative bounds did not settle")


def both(x, y):
    """Intersection of two enclosures, None if they are disjoint."""
    lo, hi = max(x.lo, y.lo), min(x.hi, y.hi)
    return I(lo, hi) if lo <= hi else None


def exit_values(m, core, i, cell, u, F):
    """Derivatives on the S_i side of {u*_i = 1}, for one sub-box, and the speed of u*_i there."""
    j = 1 - i
    H = lambda k, b: [core(("H", k, b, a), cell) for a in range(4)]
    pi, sigma, rival = H(j, 2 + j), H(j, j), H(i, 2 + i)
    n = []
    for a in range(4):
        own = m.kappa[i] * rival[a] - (m.a[i] if a == i else 0)
        other = m.kappa[j] * pi[a] - (m.a[j] if a == j else 0)
        n.append((own + m.q[i] * other) / m.det)
    speed = sum((F[a] * n[a] for a in range(4)), I(0))
    need(speed.hi < 0, f"u* does not fall along the flow where it meets the limit: {speed}, r_{i} {[float(x) for x in cell[i]]}, r_{j} {[float(x) for x in cell[j]]}")
    r = [I(*cell[0]), I(*cell[1])]
    p = {k: [core(("p", k, a), cell) for a in range(4)] for k in range(2)}
    G = m.q[j] * u[j] - m.damage[j] * (1 - r[i]) + m.kappa[i] * p[j][2 + i]
    jump = G / speed                                      # the Hessian of V_j jumps by jump * n n'
    out = {"pi": p[j][2 + j], "sigma": p[j][j]}
    for name, a in (("ri", i), ("si", 2 + i), ("rj", j), ("sj", 2 + j)):
        out["pi_" + name] = pi[a] + jump * n[2 + j] * n[a]
        if name != "sj":
            out["sigma_" + name] = sigma[a] + jump * n[j] * n[a]
        out["p_" + name] = p[i][a]
    size = [m.scale(k, r[k], I(*cell[2 + k])) for k in range(2)]
    out["w_pi"], out["w_p"] = out["pi"] / size[j], out["p_si"] / size[i]
    return out, speed


def one_limit(m, i, start):
    """Derivative bounds and sign checks in S_i."""
    j = 1 - i
    K, k = m.kappa, None

    def region(y):
        Pi, Pj = K[i] * y["p_si"], K[j] * y["pi"]
        cap = m.a[i] - 1 + m.q[i] * (m.a[j] + m.q[j]) + Pi.hi + m.q[i] * Pj.hi           # a_i r_i + q_i a_j r_j <= cap
        least = max(Q(0), (m.a[j] + m.q[j] - 1 + Pj.lo) / m.a[j])                        # from u_j <= 1
        need(least < m.top[j] and cap > m.q[i] * m.a[j] * least, "empty one-limit region")
        return cap, least, I(0, min(m.top[i], (cap - m.q[i] * m.a[j] * least) / m.a[i])), I(least, min(m.top[j], cap / (m.q[i] * m.a[j])) if m.q[i] else m.top[j])

    def equations(y):
        _, _, ri, rj = region(y)
        ci, cj, li, lj = m.push(i, ri, UNITS), m.push(j, rj, UNITS), m.loss(i, UNITS), m.loss(j, UNITS)
        uj = (m.a[j] * (1 - rj) + K[j] * y["pi"] + m.q[j]).meet(0, 1)
        ej = m.beta[j] * m.growth[j] * m.lift(j, UNITS)
        rho = m.discount
        turn = K[j] * y["pi_rj"] - m.a[j]                                                # du_j/dr_j
        Gi = m.q[i] - m.damage[i] * (1 - rj) + K[j] * y["p_sj"]
        k2 = K[j]**2
        return {
            "pi": (I(rho[j] + K[j]), cj * y["sigma"]),
            "sigma": (rho[j] + lj, -(m.a[j] * uj)),
            "pi_si": (I(rho[j] + K[j] + K[i]), cj * y["sigma_si"] + ci * y["pi_ri"] + k2 * y["pi_si"] * y["pi_sj"]),
            "pi_ri": (rho[j] + K[j] + li, cj * y["sigma_ri"] + k2 * y["pi_ri"] * y["pi_sj"]),
            "pi_rj": (rho[j] + K[j] + lj, cj * y["sigma_rj"] - ej * y["sigma"] + K[j] * turn * y["pi_sj"]),
            "pi_sj": (I(rho[j] + 2 * K[j]), m.beta[j] * cj * y["sigma"] + 2 * cj * y["pi_rj"] + k2 * y["pi_sj"] * y["pi_sj"]),
            "sigma_si": (rho[j] + lj + K[i], ci * y["sigma_ri"] + k2 * y["pi_si"] * y["pi_rj"] - m.a[j] * K[j] * y["pi_si"]),
            "sigma_ri": (rho[j] + lj + li, k2 * y["pi_ri"] * y["pi_rj"] - m.a[j] * K[j] * y["pi_ri"]),
            "sigma_rj": (rho[j] + 2 * lj, K[j] * turn * y["pi_rj"] - m.a[j] * turn),
            "p_si": (I(rho[i] + K[i]), ci * y["p_ri"] + K[j] * y["pi_si"] * Gi),
            "p_ri": (rho[i] + li, K[j] * y["pi_ri"] * Gi - m.a[i]),
            "p_sj": (I(rho[i] + K[j]), cj * y["p_rj"] + K[j] * y["pi_sj"] * Gi - m.h[i] * UNITS),
            "p_rj": (rho[i] + lj, m.b[i] + m.damage[i] * uj + turn * Gi),
            "w_pi": (rho[j] + K[j] + m.drag(j, rj, UNITS, uj), m.beta[j] * m.growth[j] * y["sigma"]),
            "w_p": (rho[i] + K[i] + m.drag(i, ri, UNITS, I(1)), m.beta[i] * m.growth[i] * y["p_ri"] + K[j] * y["pi_si"] * Gi / m.scale(i, ri, UNITS)),
        }
    y = settle(start, equations)
    cap, least, ri, rj = region(y)
    eq = equations(y)
    rise = lambda name: eq[name][0] * y[name] - eq[name][1]
    A, B = m.a[i], m.q[i] * m.a[j]

    def multiplier_fall(si, sj, r_i, r_j):
        """Least fall of the limit's multiplier on a sub-box, None if the sub-box lies outside S_i."""
        pi, p = both(y["pi"], m.scale(j, r_j, sj) * y["w_pi"]), both(y["p_si"], m.scale(i, r_i, si) * y["w_p"])
        if pi is None or p is None:
            return None
        ci, uj = m.push(i, r_i, si), m.a[j] * (1 - r_j) + K[j] * pi + m.q[j]
        if uj.lo > 1 or (m.a[i] * (1 - r_i) + K[i] * p + m.q[i] * uj).hi < 1:
            return None
        uj = uj.meet(0, 1)
        Gi = m.q[i] - m.damage[i] * (1 - r_j) + K[j] * y["p_sj"]
        own = (m.discount[i] + K[i]) * p - ci * y["p_ri"] - K[j] * y["pi_si"] * Gi
        free = (m.discount[j] + K[j]) * pi - m.push(j, r_j, sj) * y["sigma"]
        return (A * m.rate(i, r_i, si) + B * m.rate(j, r_j, sj) - K[i] * own - m.q[i] * K[j] * free).lo

    cut = lambda x, n: [I(x.lo + (x.hi - x.lo) * Q(k, n), x.lo + (x.hi - x.lo) * Q(k + 1, n)) for k in range(n)]
    multiplier, stack = None, [(UNITS, UNITS, ri, rj, 0)]
    while stack:                                          # bisect only where the coarse bound does not decide
        si, sj, r_i, r_j, depth = stack.pop()
        if A * r_i.lo + B * r_j.lo > cap:                 # outside S_i, where the multiplier would be negative
            continue
        fall = multiplier_fall(si, sj, r_i, r_j)
        if fall is None:
            continue
        if fall <= 0 and depth < 7:
            pick = [("r", r_i, r_j), ("s", si, sj)][depth % 2]
            for x in cut(pick[1], 2):
                for z in cut(pick[2], 2):
                    stack.append((si, sj, x, z, depth + 1) if pick[0] == "r" else (x, z, r_i, r_j, depth + 1))
            continue
        need(fall > 0, f"the multiplier of limit {i} is not shown to fall: {float(fall):.4f}")
        multiplier = fall if multiplier is None else min(multiplier, fall)
    need(multiplier is not None, "empty one-limit region")
    free, stack = None, [(rj, UNITS, y["pi"], 0)]
    while stack:                                          # points of S_i where the free action equals one
        r_j, sj, pi, depth = stack.pop()
        pi = both(pi, m.scale(j, r_j, sj) * y["w_pi"])
        if pi is None:
            continue
        act = m.a[j] * (1 - r_j) + K[j] * pi + m.q[j]
        if act.lo > 1 or act.hi < 1:
            continue
        got = (m.a[j] * m.rate(j, r_j, sj) - K[j] * ((m.discount[j] + K[j]) * pi - m.push(j, r_j, sj) * y["sigma"])).lo
        if got <= 0 and depth < 7:
            stack += [(*v, depth + 1) for v in product(*[cut(v, 2) for v in (r_j, sj, pi)])]
            continue
        need(got > 0, f"the free action is not shown to fall where it meets its limit: {float(got):.4f}")
        free = got if free is None else min(free, got)
    need(free is not None, "the free action never meets its limit")
    action = m.a[j] * (1 - rj) + K[j] * y["pi"] + m.q[j]
    need(action.lo > 0, "the free action may reach zero")
    return y, dict(multiplier_fall=multiplier, free_action_fall=free, free_action_least=action.lo, region=(ri, rj))


def both_limits(m, start):
    """Derivative bounds and sign checks in B, one player at a time."""
    out = []
    for i in range(2):
        def edge(y):
            return max(Q(0), min(m.top[i], (m.a[i] + m.q[i] - 1 + (m.kappa[i] * y["p_si"]).hi) / m.a[i]))

        def equations(y):
            r = I(0, edge(y))
            return {"p_si": (I(m.discount[i] + m.kappa[i]), m.push(i, r, UNITS) * y["p_ri"]),
                    "p_ri": (m.discount[i] + m.loss(i, UNITS), I(-m.a[i])),
                    "w": (m.discount[i] + m.kappa[i] + m.drag(i, r, UNITS, I(1)), m.beta[i] * m.growth[i] * y["p_ri"])}
        y = settle(start[i], equations)
        fall, stack = None, [(I(0, edge(y)), UNITS, y["p_si"], 0)]
        while stack:                                      # bisect capability, pipeline and pipeline value together
            r, x, p, depth = stack.pop()
            p = both(p, m.scale(i, r, x) * y["w"])
            if p is None or m.a[i] * r.lo > m.a[i] + m.q[i] - 1 + (m.kappa[i] * p).hi:      # the limit would not bind
                continue
            got = (m.a[i] * m.rate(i, r, x) - m.kappa[i] * ((m.discount[i] + m.kappa[i]) * p - m.push(i, r, x) * y["p_ri"])).lo
            if got <= 0 and depth < 7:
                halves = [[I(v.lo, (v.lo + v.hi) / 2), I((v.lo + v.hi) / 2, v.hi)] for v in (r, x, p)]
                stack += [(*v, depth + 1) for v in product(*halves)]
                continue
            need(got > 0, f"multiplier {i} is not shown to fall where both limits bind: {float(got):.4f}")
            fall = got if fall is None else min(fall, got)
        need(fall is not None, "both limits are never shown to bind together")
        out.append((y, fall))
    return out


def verify(cert, extra=3):
    need(cert["format"] == "feedback-equilibrium-certificate/1", "unknown format")
    o = base.operator(cert, extra)
    if "weight" in cert:
        import verify_weighted
        plan = cert["weight"]
        least, top, _ = verify_weighted.weighted_bound(o["c"]["discount"], o["mu"], o["transport"], o["strategic"], [Q(x) for x in plan["C"]],
                                                       Q(plan["R"]), Q(plan["theta"]), int(plan["rounds"]))
        gain, stretch = 1 / (1 - Q(plan["theta"])), (least, top)
    else:
        for reach in (Q(4), Q(8)):
            one, two, _, _ = base.column_bounds(o["c"]["discount"], o["mu"], o["transport"], o["strategic"], o["s"].np, reach)
            if two < Q(3, 4) or one < Q(9, 10):
                break
        gains = ([1 / (1 - one)] if one < 1 else []) + ([(1 + one) / (1 - two)] if two < 1 else [])
        need(gains, f"transport does not dominate: one-step {float(one):.4f}, two-step {float(two):.4f}")
        gain, stretch = min(gains), (1, 1)
    result = base.conclude(cert, o, gain, stretch, interior=False)
    m, core, box = Model(o), Core(cert, o, result), o["box"]
    need(min(box[0][0], box[1][0]) >= 0 and max(m.top) < 1, "the capability box must lie between zero and one")
    parts = [int(x) for x in cert["grid"]]
    edges = [[lo + (hi - lo) * Q(k, n) for k in range(n + 1)] for (lo, hi), n in zip(box, parts)]
    exits, binding, falls, lowest, climb = [None, None], 0, [], None, None
    stack = [([(edges[l][k], edges[l][k + 1]) for l, k in enumerate(index)], 0) for index in product(*[range(n) for n in parts])]
    splits, cells = [tuple(int(l) for l in x) for x in cert["splits"]], 0
    while stack:
        cell, depth = stack.pop()
        u = [core(("u", i), cell) for i in range(2)]
        if depth < len(splits) and any(u[i].lo <= 1 <= u[i].hi and u[1 - i].lo <= 1 for i in range(2)):      # meets a switching surface
            halves = [[(lo, (lo + hi) / 2), ((lo + hi) / 2, hi)] if l in splits[depth] else [(lo, hi)] for l, (lo, hi) in enumerate(cell)]
            stack += [(list(x), depth + 1) for x in product(*halves)]
            continue
        cells += 1
        lowest = min([x.lo for x in u] + ([] if lowest is None else [lowest]))
        r, s = [I(*cell[0]), I(*cell[1])], [I(*cell[2]), I(*cell[3])]
        rates = [m.rate(i, r[i], s[i]) for i in range(2)]
        if max(u[0].hi, u[1].hi) > 1:
            binding += min(u[0].lo, u[1].lo) > 1 or max(u[0].lo, u[1].lo) > 1
            up = (rates[0] + rates[1]).lo
            climb = up if climb is None else min(climb, up)
        for i in range(2):
            j = 1 - i
            if u[i].lo <= 1 <= u[i].hi and u[j].lo <= 1:
                act = [None, None]
                act[i], act[j] = I(1), u[j].meet(hi=1)
                F = rates + [m.kappa[k] * (act[k] - s[k]) for k in range(2)]
                values, speed = exit_values(m, core, i, cell, act, F)
                falls.append(-speed.hi)
                exits[i] = values if exits[i] is None else {k: v.hull(values[k]) for k, v in exits[i].items()}
    need(lowest > 0, f"u* may reach zero: {float(lowest):.4f}")
    need(climb is not None and binding > 0, "no action limit binds on this box")
    need(climb > 0, f"total capability is not shown to rise outside D: {float(climb):.4f}")
    stay = sum(hi - lo for lo, hi in box[:2]) / climb     # longest possible time outside D
    need(None not in exits, "one of the two switching surfaces is empty")
    sides = [one_limit(m, i, exits[i]) for i in range(2)]
    joint = both_limits(m, [{"p_si": sides[i][0]["p_si"].hull(sides[1 - i][0]["pi"]), "p_ri": sides[i][0]["p_ri"].hull(sides[1 - i][0]["sigma"]),
                             "w": sides[i][0]["w_p"].hull(sides[1 - i][0]["w_pi"])} for i in range(2)])
    for i in range(2):                                    # check 4 must cover the index of the limited player from its exit on
        held = joint[i][0]
        need(all(held[k].holds(exits[i][k]) for k in ("p_si", "p_ri")) and held["p_si"].holds(sides[1 - i][0]["pi"]) and held["p_ri"].holds(sides[1 - i][0]["sigma"]),
             "the index of the limited player is not covered")
    horizon = stay.numerator // stay.denominator + 1      # every path is in D by then
    result.update(verified=True, core_action_least=lowest, switching_speed=min(falls), climb=climb, stay=stay, horizon=horizon, binding_cells=binding, cells=cells,
                  sides=[x[1] for x in sides], bounds=[x[0] for x in sides], joint_fall=[x[1] for x in joint], joint=[x[0] for x in joint])
    return result


def report(result):
    low = lambda x: outward(x, x)[0]
    return {
        "name": result["name"], "verified": True, "monomials": result["monomials"],
        "inverse_bound": outward(0, result["inverse_bound"])[1], "contraction": outward(0, result["contraction"], 15)[1],
        "value_error": [outward(0, x, 15)[1] for x in result["value_error"]],
        "least_unlimited_action": low(result["core_action_least"]), "least_switching_speed": low(result["switching_speed"]),
        "least_capability_climb_outside_core": low(result["climb"]), "longest_time_outside_core": outward(0, result["stay"])[1], "horizon_years": result["horizon"], "cells": result["cells"], "cells_entirely_binding": result["binding_cells"],
        "multiplier_fall_one_limit": [low(x["multiplier_fall"]) for x in result["sides"]],
        "free_action_fall_at_limit": [low(x["free_action_fall"]) for x in result["sides"]],
        "free_action_least": [low(x["free_action_least"]) for x in result["sides"]],
        "multiplier_fall_both_limits": [low(x) for x in result["joint_fall"]],
        "tentative_action_fall": [low(x) for x in result["joint_fall"]],
        "derivative_bounds_one_limit": [{k: outward(v.lo, v.hi) for k, v in y.items()} for y in result["bounds"]]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    out, failed = [], 0
    for path in args.files:
        data = base.load(path)
        for cert in data["certificates"] if "certificates" in data else [data]:
            try:
                r = report(verify(cert))
                print(f"VERIFIED {r['name']}: multiplier falls {[x[:6] for x in r['multiplier_fall_one_limit'] + r['multiplier_fall_both_limits']]}, "
                      f"switching speed {r['least_switching_speed'][:6]}, {r['cells_entirely_binding']} of {r['cells']} cells entirely binding")
            except Refused as why:
                failed += 1
                r = {"name": cert["name"], "verified": False, "reason": str(why)}
                print(f"REFUSED  {cert['name']}: {why}")
            out.append(r)
            sys.stdout.flush()
    if args.json:
        with open(args.json, "w") as f:
            json.dump(out, f, indent=1)
            f.write("\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
