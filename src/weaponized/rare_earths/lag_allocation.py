"""Which recorded exports could have supplied which recorded arrivals, when shipping times differ between lots.

Exports of month s leave on a route (direct, or first declared to Canada or Mexico). Arrivals of
month d fall in two lines: sintered neodymium, or the rest of heading 8505.11. A flow f(route, s, d, line)
is allowed when lag_min <= d - s <= lag_max. Two rules hold everywhere:

    sum over d and line of f(route, s, d, line) <= exports of month s on that route      (nothing is used twice)
    sum over route and s of f(route, s, d, line) = arrivals of month d in that line      (every arrival is covered)

A solution shows that the totals do not rule a pattern out. It is not evidence that any lot moved that way.
"""

from fractions import Fraction as Q

import numpy as np
from scipy.optimize import linprog


def index(month):
    return int(month[:4]) * 12 + int(month[4:]) - 1


def label(n):
    return f"{n // 12}{n % 12 + 1:02d}"


def earliest_first(exports, arrivals, lag_min, lag_max):
    """Largest coverage of one line from one route, in exact arithmetic.

    Months are served in order and each uses the oldest exports still allowed. The first and the last
    usable export month both rise with the arrival month, so by the usual exchange argument no other
    rule covers more. Returns (flows, uncovered mass by month).
    """
    left, flows, short = {index(m): Q(v) for m, v in exports.items()}, {}, {}
    for m in sorted(arrivals):
        need, d = Q(arrivals[m]), index(m)
        for s in range(d - lag_max, d - lag_min + 1):
            use = min(need, left.get(s, Q(0)))
            if use > 0:
                flows[label(s), m] = use
                left[s] -= use
                need -= use
        short[m] = need
    return flows, short


def whole_heading(direct, onward, line, heading, lag_min, lag_max):
    """Cover every heading arrival, the sintered line from direct exports only, with the least onward use.

    Data are integers in grams. This is a transportation problem, so an optimal vertex is integral.
    Returns {(route, export month, arrival month, line): grams} or None. The answer is checked exactly.
    """
    supply = {("direct", s): v for s, v in direct.items()} | {("onward", s): v for s, v in onward.items()}
    demand = {(d, "sintered"): line[d] for d in line} | {(d, "other"): heading[d] - line[d] for d in line}
    if min(demand.values()) < 0:
        return None
    arcs = [(r, s, d, k) for (r, s) in supply for (d, k) in demand if lag_min <= index(d) - index(s) <= lag_max and not (r == "onward" and k == "sintered")]
    A = np.array([[a[:2] == n for a in arcs] for n in supply], float)
    E = np.array([[a[2:] == n for a in arcs] for n in demand], float)
    found = linprog([a[0] == "onward" for a in arcs], A_ub=A, b_ub=list(supply.values()), A_eq=E, b_eq=list(demand.values()), method="highs-ds")
    if not found.success:
        return None
    flows = {a: round(x) for a, x in zip(arcs, found.x) if round(x)}
    check(flows, supply, demand, lag_min, lag_max)
    return flows


def check(flows, supply, demand, lag_min, lag_max):
    """Exact test of both rules. Raises on any violation."""
    for (r, s, d, _), v in flows.items():
        if v < 0 or not lag_min <= index(d) - index(s) <= lag_max:
            raise ValueError("a flow is negative or outside its shipping window")
    for n, cap in supply.items():
        if sum(v for a, v in flows.items() if a[:2] == n) > cap:
            raise ValueError(f"exports of {n} used twice")
    for n, need in demand.items():
        if sum(v for a, v in flows.items() if a[2:] == n) != need:
            raise ValueError(f"arrivals of {n} not covered")


def joint_system(exports, arrivals, lag_min, lag_max, price):
    """Mass and value together: x = (mass, value) of each arc, x >= 0, A x <= b, E x = c, all exact rationals.

    `exports[route, month]` and `arrivals[month, line]` hold (kg, USD). Every arc, and every unused
    remainder of a month's exports, has a unit value inside `price`. Export values are free on board
    and arrivals are customs values, so equality across them is itself an assumption.
    """
    low, high = map(Q, price)
    arcs = [(r, s, d, k) for (r, s) in exports for (d, k) in arrivals
            if lag_min[r] <= index(d) - index(s) <= lag_max and not (r == "onward" and k == "sintered")]
    n, A, b, E, c = len(arcs), [], [], [], []
    for node, (x, v) in exports.items():
        on = [e for e, a in enumerate(arcs) if a[:2] == node]
        for m, u, top in ((1, 0, x), (0, 1, v), (high, -1, high * x - v), (-low, 1, v - low * x)):
            A.append({**{e: Q(m) for e in on if m}, **{n + e: Q(u) for e in on if u}})
            b.append(Q(top))
    for node, (x, v) in arrivals.items():
        on = [e for e, a in enumerate(arcs) if a[2:] == node]
        E += [{e: Q(1) for e in on}, {n + e: Q(1) for e in on}]
        c += [Q(x), Q(v)]
    for e in range(n):
        A += [{n + e: Q(1), e: -high}, {e: low, n + e: Q(-1)}]
        b += [Q(0), Q(0)]
    size = [exports[a[:2]][0] for a in arcs] + [exports[a[:2]][1] for a in arcs]
    return arcs, A, b, E, c, size


def dense(rows, n):
    out = np.zeros((len(rows), n))
    for i, r in enumerate(rows):
        for j, v in r.items():
            out[i, j] = float(v)
    return out


def joint_status(system):
    """'feasible' (numerical), 'infeasible, certified' (exact), or 'infeasible, numerical only'.

    Certificate: for y >= 0 and any z, every feasible x has 0 <= y(b - Ax) + z(c - Ex). With w = A'y + E'z
    and 0 <= x <= size this is at most yb + zc + sum of max(0, -w)size. A negative total is a contradiction.
    """
    arcs, A, b, E, c, size = system
    n = 2 * len(arcs)
    a, e = dense(A, n), dense(E, n)
    found = linprog(np.zeros(n), A_ub=a, b_ub=[float(v) for v in b], A_eq=e, b_eq=[float(v) for v in c], method="highs")
    if found.success:
        return "feasible", None
    dual = linprog([float(v) for v in b + c], A_ub=-np.vstack([a, e]).T, b_ub=np.zeros(n), bounds=[(0, 1)] * len(b) + [(-1, 1)] * len(c), method="highs")
    if not dual.success:
        return "infeasible, numerical only", None
    y = [Q(round(v * 2**40), 2**40) for v in dual.x]
    y[:len(b)] = [max(v, Q(0)) for v in y[:len(b)]]
    w = [Q(0)] * n
    for v, row in zip(y, A + E):
        for j, u in row.items():
            w[j] += v * u
    total = sum(v * t for v, t in zip(y, b + c)) + sum(max(Q(0), -v) * Q(s) for v, s in zip(w, size))
    return ("infeasible, certified", total) if total < 0 else ("infeasible, numerical only", total)
