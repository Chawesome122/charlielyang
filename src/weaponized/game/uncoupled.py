"""Equilibrium when neither side's restriction changes the other's marginal gain.

Without complementarity each country's payoff splits into a part that only it moves and a part
that only its rival moves. This module holds the closed-form rest state, an interval bound on the
contraction constant of the optimality map, and a path solver. See docs/uncoupled_theorem.md.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import mpmath as mp
import numpy as np
from scipy.optimize import brentq


@dataclass(frozen=True)
class Side:
    gain: float
    cost: float
    growth: float
    depreciation: float
    pipeline: float
    discount: float
    response: float = 0.0

    def at(self, response: float) -> "Side":
        return replace(self, response=response)


def side(game: dict, player: int, response: float = 0.0) -> Side:
    row = game[player]
    return Side(row["a"], row["k"], row["g"], row["delta"], row["kappa"], row["rho"], response)


def rest_state(p: Side) -> dict[str, float]:
    """The only candidate for a stationary state at a nonnegative response."""
    def policy(u):
        inflow = p.growth*np.exp(p.response*u)
        lack = p.depreciation/(p.depreciation + inflow)
        foresight = p.pipeline/(p.discount + p.pipeline)*inflow/(p.discount + p.depreciation + inflow)
        return p.gain/p.cost*lack*(1 - p.response*u*foresight), lack, foresight
    capped = policy(1.0)[0] >= 1
    u = 1.0 if capped else brentq(lambda v: policy(v)[0] - v, 0.0, 1.0, xtol=1e-15, rtol=1e-14)
    _, lack, foresight = policy(u)
    x = p.response*u
    r = 1 - lack
    if capped:
        share = 0.0
    else:
        inflow = p.growth*np.exp(x)
        curve = foresight*(1 + x*(p.discount + p.depreciation)/(p.discount + p.depreciation + inflow))/(1 - x*foresight)
        share = (r + curve)/(2*r + curve)
    return dict(action=u, capability=r, leverage=u*lack, at_upper_limit=capped, marginal_withdrawal_share=share,
                foresight=foresight, response_times_action=x)


def comparison(p: Side, low: float, high: float) -> dict:
    """Withdrawal's part of the fall in log leverage between two rest states at responses 0 <= low < high."""
    a, b = (rest_state(p.at(v)) for v in (low, high))
    case = ("limit at both" if b["at_upper_limit"] else "leaves the limit") if a["at_upper_limit"] else "below the limit at both"
    fall, drawn = np.log(a["leverage"]/b["leverage"]), np.log(a["action"]/b["action"])
    return dict(case=case, action_low=a["action"], action_high=b["action"], leverage_low=a["leverage"], leverage_high=b["leverage"], log_fall=float(fall), withdrawal_share=float(drawn/fall))


def leaving_response(p: Side, top: float = 200.0) -> float:
    """Response at which the action leaves its upper limit. Zero if it is below the limit without a response."""
    if not rest_state(p.at(0.0))["at_upper_limit"]:
        return 0.0
    gap = lambda b: p.gain/p.cost*(1 - _r(p, b))*(1 - b*_n(p, b)) - 1
    return brentq(gap, 0.0, top, xtol=1e-14)


def _r(p, x):
    inflow = p.growth*np.exp(x)
    return inflow/(p.depreciation + inflow)


def _n(p, x):
    inflow = p.growth*np.exp(x)
    return p.pipeline/(p.discount + p.pipeline)*inflow/(p.discount + p.depreciation + inflow)


def payoff(p: Side, control, periods: int, length: float, steps: int = 200, start=None):
    """Discounted own payoff of an open-loop control over periods*length years, Runge-Kutta, then of the rest action for ever."""
    rest = rest_state(p)
    m, s, total, t, h = *(start or (1 - rest["capability"], rest["action"])), 0.0, 0.0, length/steps

    def slope(t, m, s):
        u = control(t)
        return p.depreciation - (p.depreciation + p.growth*np.exp(p.response*s))*m, p.pipeline*(u - s), np.exp(-p.discount*t)*(p.gain*u*m - p.cost*u*u/2)
    for _ in range(periods*steps):
        k1 = slope(t, m, s)
        k2 = slope(t + h/2, m + h/2*k1[0], s + h/2*k1[1])
        k3 = slope(t + h/2, m + h/2*k2[0], s + h/2*k2[1])
        k4 = slope(t + h*(1 - 1e-12), m + h*k3[0], s + h*k3[1])
        m, s, total = (v + h/6*(a + 2*b + 2*c + d) for v, a, b, c, d in zip((m, s, total), k1, k2, k3, k4))
        t += h
    return total


def contraction_constant(p: Side, whole_box: bool = False):
    """Interval enclosure of the Lipschitz constant of the optimality map in the supremum norm.

    Pipelines run up to the largest optimal action, or up to one if whole_box.
    """
    iv = mp.iv
    a, k, g, d, kap, rho, b = (iv.mpf(str(v)) for v in (p.gain, p.cost, p.growth, p.depreciation, p.pipeline, p.discount, p.response))
    size, one = abs(b), iv.mpf(1)
    top = one if p.response < 0 or p.gain >= p.cost else a/k
    largest = iv.exp(b*(one if whole_box else top)) if p.response >= 0 else one
    smallest = one if p.response >= 0 else iv.exp(b)
    inflow = g*largest
    decay = rho + d + g*smallest
    lack = size*inflow/(d + inflow)
    shadow = (1 + top*size*inflow/(rho + d + inflow))/decay
    level = top/decay
    return a/k*(lack + kap/(rho + kap)*size*inflow*(shadow + level*lack + level*size))


def optimality_map(p: Side, u, dt, capability=0.25, stock=0.0):
    """One application of the map u -> projection of (gain * lack - pipeline * shadow cost)/cost."""
    n = len(u)
    s, m = np.empty(n), np.empty(n)
    s[0], m[0] = stock, 1 - capability
    keep = np.exp(-p.pipeline*dt)
    for t in range(n - 1):
        s[t+1] = u[t] + (s[t] - u[t])*keep
        rate = p.depreciation + p.growth*np.exp(p.response*(s[t] + s[t+1])/2)
        m[t+1] = p.depreciation/rate + (m[t] - p.depreciation/rate)*np.exp(-rate*dt)
    growth = p.growth*np.exp(p.response*s)
    q, w = np.empty(n), np.empty(n)
    q[-1] = p.gain*u[-1]/(p.discount + p.depreciation + growth[-1])
    w[-1] = p.response*growth[-1]*m[-1]*q[-1]/(p.discount + p.pipeline)
    fade = np.exp(-(p.discount + p.pipeline)*dt)
    for t in range(n - 2, -1, -1):
        rate = p.discount + p.depreciation + (growth[t] + growth[t+1])/2
        target = p.gain*u[t]/rate
        q[t] = target + (q[t+1] - target)*np.exp(-rate*dt)
        source = p.response*(growth[t]*m[t]*q[t] + growth[t+1]*m[t+1]*q[t+1])/2/(p.discount + p.pipeline)
        w[t] = source + (w[t+1] - source)*fade
    return np.clip((p.gain*m - p.pipeline*w)/p.cost, 0, 1), m, s


def solve_path(p: Side, capability=0.25, stock=0.0, horizon=120.0, dt=0.05, start=0.5, tolerance=1e-11, limit=400):
    u = np.full(round(horizon/dt) + 1, float(start))
    changes = []
    for _ in range(limit):
        new, m, s = optimality_map(p, u, dt, capability, stock)
        changes.append(float(np.max(np.abs(new - u))))
        u = new
        if changes[-1] < tolerance:
            break
    ratios = [b/a for a, b in zip(changes, changes[1:]) if a > 1e-8]
    return dict(action=u, lack=m, pipeline=s, converged=changes[-1] < tolerance, iterations=len(changes), largest_ratio=max(ratios))
