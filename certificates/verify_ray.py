#!/usr/bin/env python3
"""Exact check that long-run leverage rises along whole ranges of responses, in the stated games.

    python3 verify_ray.py stronger_response.json.gz [--json OUT] [--workers N]

The file holds rays. A ray is one game with beta_2 = 0 and cells for beta_1 in consecutive intervals. For every cell the program proves
  1. an exact feedback equilibrium on the box, analytic in the state and in the response, with both actions strictly
     inside (0,1). Within this class no measurable deviation pays (same argument as in verify_certificate.py);
  2. one rest state in the box, which every path from the box reaches;
  3. for every beta_1 in the interval: d u_i/d beta_1 > 0 and d ln L_i/d beta_1 > 0 at rest, for both players;
and then that the intervals of a ray fill [0, top], that neighbouring cells carry the same equilibrium (verify_connection.py),
and a lower bound for ln L_i(top) - ln L_i(0), where L_i(0) is the closed form without a response.

Parts 1 to 3 are proved twice, by two implementations that share no code: exact integers (verify_certificate.py and
verify_rest.py) and double precision with outward rounding (verify_difference.py). The implicit differentiation below, the
cover and the join of neighbouring cells are done once.
"""

import argparse
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so that python -I finds the neighbouring programs

import verify_certificate as exact  # noqa: E402
import verify_connection as connection  # noqa: E402
import verify_difference as other  # noqa: E402
import verify_rest as rest  # noqa: E402
from verify_certificate import need  # noqa: E402

NONE = (Q(0), Q(0))


def derivatives(one, beta, r, u, A, direct):
    """At rest u = s, r_l = r_l(s_l). Differentiate u_i(r(s), s, beta_1) = s_i, with r_l' = r_l (1 - r_l) beta_l ds_l and
    the direct effect r_1 (1 - r_1) s_1 of beta_1. `one` is the interval [1, 1] of the arithmetic in use."""
    v = [r[l] * (one - r[l]) for l in (0, 1)]
    M = [[one * (1 if i == l else 0) - A[i][2 + l] - A[i][l] * v[l] * beta[l] for l in (0, 1)] for i in (0, 1)]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    d = [direct[i] + A[i][0] * v[0] * u[0] for i in (0, 1)]
    du = [(M[1][1] * d[0] - M[0][1] * d[1]) / det, (M[0][0] * d[1] - M[1][0] * d[0]) / det]
    dl = [du[i] * (one / u[i] - r[i] * beta[i]) - (r[0] * u[0] if i == 0 else one * 0) for i in (0, 1)]
    return du, dl


def exactly(cert, interval):
    """Integer and rational arithmetic."""
    result = exact.verify(cert)
    policy = rest.Policy(cert, result)

    def at(beta):
        t = rest.Tile(policy, [beta, NONE])
        B = t.squeeze()
        rate, _ = t.contraction()
        u = [policy.action(i, B, t.tau).meet(*B[2 + i]) for i in (0, 1)]
        return t, rate, u, [u[i] * (1 - t.r[i]) for i in (0, 1)]
    t, rate, u, _ = at(interval)
    du, dl = derivatives(rest.I(1), t.beta, t.r, u, t.grad, [policy.slope(i, 4, t.B, t.tau) for i in (0, 1)])
    return result, dict(contraction=result["contraction"], action_margin=result["action_margin"], rate=rate, du=du, dl=dl, end=at((interval[1],) * 2)[3])


def rounded(cert, interval):
    """The independent double-precision implementation with outward rounding."""
    need(__debug__, "verify_difference.py states its inequalities as assertions: do not run with python -O")
    cell = other.cell_from(cert)
    try:
        found = other.existence(cell)
        other.prepare(cell)

        def at(beta):
            t = other.Tile(cell, [beta, NONE])
            B = t.squeeze()
            assert t.rate() > 0, "no contraction"
            u = [t.action(i, B).meet(B[2 + i].lo, B[2 + i].hi) for i in (0, 1)]
            return t, u, [u[i] * (1 - B[i]) for i in (0, 1)]
        t, u, _ = at(interval)
        du, dl = derivatives(other.I(1.0), t.beta, t.B[:2], u, t.A, [t.slope(i, 4, t.B) for i in (0, 1)])
        return dict(contraction=found["kappa"], action_margin=found["margin"], rate=t.rate(), du=du, dl=dl, end=at((interval[1],) * 2)[2])
    except AssertionError as why:
        raise exact.Refused(f"second implementation: {why}") from None


def without_response(p):
    """Leverage at rest for zero responses: u = K a m with m_i = delta_i/(g_i + delta_i)."""
    p = {k: [Q(x) for x in v] for k, v in p.items()}
    k, q, m = p["cost"], p["q"], [p["delta"][i] / (p["growth"][i] + p["delta"][i]) for i in (0, 1)]
    det = k[0] * k[1] - q[0] * q[1]
    return [(k[1 - i] * p["a"][i] * m[i] + q[i] * p["a"][1 - i] * m[1 - i]) / det * m[i] for i in (0, 1)]


def log_ratio_low(value, reference):
    """A lower bound of ln(value/reference). The logarithm is rounded down by a wide relative margin."""
    x = Q(value) / reference
    need(x > 1, "leverage at the largest response is not shown to exceed its level without a response")
    guess = Q(math.floor((math.log(float(x)) - 1e-9) * 2**40), 2**40)
    need(guess > 0 and exact.exp_bounds(guess)[1] <= x, "logarithm")
    return guess


def study(cert):
    x, y, half = (Q(v) for v in cert["tile"])
    interval = (x - half, x + half)
    try:
        need(y == 0 and half > 0, "a cell must lie on the ray")
        result, first = exactly(cert, interval)
        second = rounded(cert, interval)
        for route in (first, second):
            need(all(v.lo > 0 for v in route["du"]), "a restriction at rest is not shown to rise")
            need(all(v.lo > 0 for v in route["dl"]), "leverage at rest is not shown to rise")
        return dict(ok=True, interval=interval, routes=[first, second], bounds=connection.bounds(cert, result))
    except exact.Refused as why:
        return dict(ok=False, interval=interval, reason=str(why))


def join(cells, found, links):
    """Statements for one ray from its cells, in order."""
    same = {k: v for k, v in cells[0]["parameters"].items() if k != "beta"}
    corner = [b[0] for b in cells[0]["box"]]
    need(all({k: v for k, v in c["parameters"].items() if k != "beta"} == same and [b[0] for b in c["box"]] == corner for c in cells),
         "the cells use different games or different lower corners")
    ends = [f["interval"] for f in found]
    need(ends[0][0] == 0 and all(a[1] == b[0] for a, b in zip(ends, ends[1:])), "the intervals do not fill the range")
    for r in links:
        need(r["linked"], f"{r['cells']}: {r.get('reason')}")
    start = without_response(same)
    rise = [[log_ratio_low(Q(f["end"][i].lo), start[i]) for i in (0, 1)] for f in found[-1]["routes"]]
    low = lambda name, i, n: down(min(float(f["routes"][n][name][i].lo) for f in found))
    return dict(name=cells[0]["ray"], parameters=same, largest_response=str(ends[-1][1]), box_lower_corner=corner, cells=len(cells), links=len(links),
                leverage_without_response=[float(v) for v in start],
                routes=[dict(arithmetic=("exact integers", "double precision with outward rounding")[n], log_leverage_rise_at_top_at_least=[down(v) for v in rise[n]],
                             least_log_leverage_slope=[low("dl", i, n) for i in (0, 1)], least_restriction_slope=[low("du", i, n) for i in (0, 1)],
                             largest_contraction=float(max(f["routes"][n]["contraction"] for f in found)), least_action_margin=down(min(f["routes"][n]["action_margin"] for f in found)),
                             least_rate=down(min(f["routes"][n]["rate"] for f in found))) for n in (0, 1)])


def down(v):
    return math.floor(float(v) * 1e6) / 1e6


def check(cells, workers=4):
    rays = {}
    for n, c in enumerate(cells):
        rays.setdefault(c["ray"], []).append(n)
    with ProcessPoolExecutor(workers) as pool:
        found = list(pool.map(study, cells))
        for c, f in zip(cells, found):
            need(f["ok"], f"{c['name']}: {f.get('reason')}")
            c["_bounds"] = f["bounds"]
        pairs = [(a, b) for row in rays.values() for a, b in zip(row, row[1:])]
        links = dict(zip(pairs, pool.map(connection.link, [(cells[a], cells[b]) for a, b in pairs])))
    return dict(passed=True, rays=[join([cells[n] for n in row], [found[n] for n in row], [links[p] for p in zip(row, row[1:])]) for row in rays.values()])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("--json")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    try:
        out = check(exact.load(args.file)["certificates"], args.workers)
    except exact.Refused as why:
        out = dict(passed=False, refused=str(why))
    text = json.dumps(out, indent=1)
    print(text)
    if args.json:
        with open(args.json, "w") as f:
            f.write(text + "\n")
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
