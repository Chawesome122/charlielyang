#!/usr/bin/env python3
"""Exact check that neighbouring certified cells carry the same equilibrium.

    python3 verify_connection.py CELLS.json.gz [--json OUT] [--workers N] [--bounds SAVED]

Cells a and b have solutions V_a, V_b, analytic on their own polydiscs. Choose a
response pair in both cells and a polydisc c inside both polydiscs. Let P be the
polynomial of a there. With 𝓛 and G for P on c, the equation has at most one
solution V with ||𝓛(V - P)|| < 1/(2 q G^2), because S -> -E + Q(𝓛^-1 S) is a strict
contraction between any two such points. The program bounds ||𝓛(V_a - P)|| and
||𝓛(V_b - P)|| on c. If both are below the threshold, V_a = V_b on c at that response.
Both sides of the strict inequality are continuous in the responses, so the two agree
on a neighbourhood, hence by analyticity on the whole common domain of states and
responses. When all touching tiles of a cover pass, the cells carry one
real-analytic branch. This says nothing about solutions outside the balls.

A touching pair can also pass through a third cell. If a = b and b = c on their common
domains and one response lies inside all three parameter polydiscs, then a = c on an
open set there, hence on all of their common domain. These pairs are marked `via`.
"""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so that python -I finds the neighbouring programs

import numpy as np  # noqa: E402

import verify_certificate as base  # noqa: E402
from verify_certificate import BITS, UNIT, Refused, need, outward  # noqa: E402

FINE = 60


def expand(cert, center, radii, tau):
    """The polynomials of a cell in the coordinates of a smaller polydisc: integers in 2^-BITS and an error bound per
    coefficient sum. Exact integer arithmetic with object arrays."""
    exponents = [tuple(e) for e in cert["exponents"]]
    need(len(set(exponents)) == len(exponents), "a repeated exponent")
    n = [max(e[l] for e in exponents) + 1 for l in range(4)]
    moves = len(tau)
    power = [[(t**k * (1 << FINE)).__round__() for k in range(max((e[4 + j] for e in exponents), default=0) + 1)] for j, t in enumerate(tau)]
    out = []
    for row in cert["value"]:
        c, lost, mass = np.zeros(n, dtype=object), 0, 0
        for e, a in zip(exponents, row):
            x = int(a) << 10                              # guard bits
            mass += abs(int(a))
            for j in range(moves):
                x = (x * power[j][e[4 + j]]) >> FINE
                lost += 1 + (abs(x) >> (FINE - 2))
            c[e[:4]] += x
        for l in range(4):
            old_c, old_r = Q(cert["center"][l]), Q(cert["radii"][l])
            m, h = (center[l] - old_c) / old_r, radii[l] / old_r
            need(abs(m) + h <= 1, "the common polydisc is not inside both")
            T = np.zeros((n[l], n[l]), dtype=object)
            for p in range(n[l]):
                binom = 1
                for j in range(p + 1):
                    x = binom * m**(p - j) * h**j * (1 << FINE)
                    T[p, j] = x.numerator // x.denominator
                    binom = binom * (p - j) // (j + 1)
            moved = np.moveaxis(c, l, 0)
            flat = (T.T @ moved.reshape(n[l], -1)).reshape(moved.shape)
            c = np.moveaxis(np.vectorize(lambda x: x >> FINE, otypes=[object])(flat), 0, l)
            lost += n[l] * (((mass << 10) >> FINE) + 1) + c.size
        out.append((c, lost))
    return out


def inverse(o):
    for reach in (Q(4), Q(8)):
        one, two, _, _ = base.column_bounds(o["c"]["discount"], o["mu"], o["transport"], o["strategic"], o["s"].np, reach)
        if two < Q(3, 4) or one < Q(9, 10):
            break
    gains = ([1 / (1 - one)] if one < 1 else []) + ([(1 + one) / (1 - two)] if two < 1 else [])
    need(gains, f"no inverse bound: one-step {float(one):.4f}, two-step {float(two):.4f}")
    return one, two, min(gains)


def refine(cell, beta, tau):
    """Sharper ||A w|| on the cell's own polydisc at the single common response. The solution lies in the smaller ball
    when the cell's bound 2 ||E|| for ||𝓛 w|| is below the uniqueness threshold at that response, which is checked."""
    center, radii = [Q(x) for x in cell["center"]], [Q(x) for x in cell["radii"]]
    P = expand(cell, center, radii, tau)
    degree = max(sum(x[:4]) for x in cell["exponents"])
    exponents = [e for e in np.ndindex(*P[0][0].shape) if sum(e) <= degree]
    cert = dict(cell, moves=[], exponents=[list(e) for e in exponents], value=[[int(c[e]) >> 10 for e in exponents] for c, _ in P],
                parameters=cell["parameters"] | dict(beta=[str(x) for x in beta]))
    o = base.operator(cert)
    one, _, gain = inverse(o)
    r = base.conclude(cert, o, gain, interior=False)
    slope = r["residual_norm"] * gain * (1 + r["contraction"])
    lost = sum(Q(l, UNIT << 10) + Q(len(exponents), UNIT) for _, l in P) * (1 + 20 * max(o["mu"]))      # the polynomial was rounded
    need(Q(cell["_bounds"]["ball"]) + 3 * lost < 1 / (2 * r["quadratic_constant"] * gain**2), "the refined ball does not contain the solution")
    return dict(slope=slope + lost, mu=o["mu"])


def link(job):
    """One pair of touching tiles."""
    a, b = job
    name = [a["name"], b["name"]]
    try:
        tiles = [[Q(x) for x in c["tile"]] for c in (a, b)]
        lows = [max(t[k] - t[2] for t in tiles) for k in range(2)]
        highs = [min(t[k] + t[2] for t in tiles) for k in range(2)]
        need(all(lo <= hi for lo, hi in zip(lows, highs)), "the tiles do not touch")
        beta = [(lo + hi) / 2 for lo, hi in zip(lows, highs)]
        taus = []
        for c in (a, b):
            width = [Q(c["moves"][0]["beta"][0]), Q(c["moves"][1]["beta"][1])]
            need(Q(c["moves"][0]["beta"][1]) == Q(c["moves"][1]["beta"][0]) == 0, "unexpected parametrization")
            taus.append([(x - Q(m)) / w for x, m, w in zip(beta, c["parameters"]["beta"], width)])
            need(max(map(abs, taus[-1])) < 1, "the common response is not inside both cells")
        same = {k: v for k, v in a["parameters"].items() if k != "beta"}
        need(same == {k: v for k, v in b["parameters"].items() if k != "beta"}, "the cells use different games")
        lo = [max(Q(c["center"][l]) - Q(c["radii"][l]) for c in (a, b)) for l in range(4)]
        hi = [min(Q(c["center"][l]) + Q(c["radii"][l]) for c in (a, b)) for l in range(4)]
        center, radii = [(x + y) / 2 for x, y in zip(lo, hi)], [(y - x) / 2 for x, y in zip(lo, hi)]
        need(min(radii) > 0, "the polydiscs do not overlap")
        PA, PB = expand(a, center, radii, taus[0]), expand(b, center, radii, taus[1])
        degree = max(sum(x[:4]) for x in a["exponents"])
        exponents = [e for e in np.ndindex(*PA[0][0].shape) if sum(e) <= degree]
        pinned = [[int(P[e]) >> 10 for e in exponents] for P, _ in PA]
        cert = dict(format=a["format"], name="link", parameters=same | dict(beta=[str(x) for x in beta]), moves=[], box=a["box"], denominator_bits=BITS,
                    center=[str(x) for x in center], radii=[str(x) for x in radii], exponents=[list(e) for e in exponents], value=pinned)
        o = base.operator(cert, 3, contain=False)
        one, two, gain = inverse(o)
        mu, rho = o["mu"], o["c"]["discount"]
        q = base.conclude(cert, o, gain, interior=False)["quadratic_constant"]
        limit = 1 / (2 * q * gain**2)
        sizes, where = [], {e: k for k, e in enumerate(exponents)}
        for c, P, tau in ((a, PA, taus[0]), (b, PB, taus[1])):
            gaps = Q(0)                                   # ||A (P_cell - P)|| on c, both components
            for k in range(2):
                poly, lost = P[k]
                top = sum(poly.shape)
                for e in np.ndindex(*poly.shape):
                    gap = int(poly[e]) - ((pinned[k][where[e]] << 10) if e in where else 0)
                    if gap:
                        gaps += Q(abs(gap), UNIT << 10) * (rho[k] + sum(m * n for m, n in zip(mu, e)))
                gaps += Q(lost, UNIT << 10) * (rho[k] + max(mu) * top)
            # ||A w|| on the cell sums rho|w_e| + sum_l mu_l e_l |w_e|. Passing to c multiplies the l-th derivative
            # part by at most R_c/R and swaps mu_l, so the whole sum grows by at most the largest of these factors.
            reach = lambda v: Q(v["slope"]) * max([Q(1)] + [m * r / (Q(x) * Q(old)) for m, r, x, old in zip(mu, radii, v["mu"], c["radii"])])
            size = (1 + one) * (gaps + reach(c["_bounds"]))
            if size >= limit:
                size = (1 + one) * (gaps + reach(refine(c, beta, tau)))
            sizes.append(size)
        need(max(sizes) < limit, f"the two solutions are not shown to share a uniqueness ball: {float(max(sizes)):.2e} against {float(limit):.2e}")
        return dict(cells=name, linked=True, responses=[str(x) for x in beta], one_step=outward(0, one)[1][:8], two_step=outward(0, two)[1][:8],
                    distance=outward(0, max(sizes), 15)[1], uniqueness_radius=outward(limit, limit, 15)[0])
    except Refused as why:
        return dict(cells=name, linked=False, reason=str(why))


def fingerprint(cert):
    return sha256(json.dumps({k: v for k, v in cert.items() if not k.startswith("_")}, sort_keys=True).encode()).hexdigest()


def bounds(cert, r=None):
    """The quantities of the cell's own certificate that the link needs."""
    r = r or base.verify(cert)
    # The verifier reports 2 G ||E||. With k = 4 q G^2 ||E|| < 1 the fixed point satisfies ||S|| <= ||E|| (1 + k).
    slope = max(x * p for x, p in zip(r["value_error"], [Q(z) for z in cert["parameters"]["discount"]])) * (1 + r["contraction"]) / 2
    up = lambda x: str(Q(base.up(x, 80), 1 << 80))
    return dict(certificate_sha256=fingerprint(cert), slope=up(slope), ball=up(2 * r["residual_norm"]), mu=[str(Q((x.numerator << 40) // x.denominator, 1 << 40)) for x in r["transport"]])


def touching(cells):
    T = [[Q(x) for x in c["tile"]] for c in cells]
    return [(i, j) for i in range(len(T)) for j in range(i + 1, len(T)) if all(abs(T[i][k] - T[j][k]) <= T[i][2] + T[j][2] for k in range(2))]


def inside(cell, beta):
    """A response lies strictly inside the open parameter polydisc on which the cell's solution is analytic."""
    return all(abs(x - Q(m)) < Q(cell["moves"][j]["beta"][j]) for j, (x, m) in enumerate(zip(beta, cell["parameters"]["beta"])))


def bridge(cells, pairs, results):
    """Close the direct links under the three-cell argument. Marks repaired pairs and keeps the reason they needed it."""
    equal = {p for p, r in zip(pairs, results) if r["linked"]}
    near = {}
    for i, j in pairs:
        near.setdefault(i, set()).add(j)
        near.setdefault(j, set()).add(i)
    changed = True
    while changed:
        changed = False
        for (i, j), r in zip(pairs, results):
            if r["linked"]:
                continue
            for k in sorted(near[i] & near[j]):
                if {tuple(sorted((i, k))), tuple(sorted((k, j)))} <= equal:
                    T = [[Q(x) for x in cells[m]["tile"]] for m in (i, j, k)]
                    lo, hi = ([f(t[a] + s * t[2] for t in T) for a in range(2)] for f, s in ((max, -1), (min, 1)))
                    if any(a > b for a, b in zip(lo, hi)):
                        continue
                    beta = [(a + b) / 2 for a, b in zip(lo, hi)]
                    states = all(max(Q(cells[m]["center"][l]) - Q(cells[m]["radii"][l]) for m in (i, j, k)) < min(Q(cells[m]["center"][l]) + Q(cells[m]["radii"][l]) for m in (i, j, k)) for l in range(4))
                    if states and all(inside(cells[m], beta) for m in (i, j, k)):
                        r.update(linked=True, via=cells[k]["name"], responses=[str(x) for x in beta])
                        equal.add((i, j))
                        changed = True
                        break
    return results


def components(n, links):
    root = list(range(n))

    def find(i):
        while root[i] != i:
            i = root[i]
        return i
    for i, j in links:
        root[find(i)] = find(j)
    return len({find(i) for i in range(n)})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("--json")
    parser.add_argument("--bounds", help="cell bounds saved by an earlier run; without it every cell is verified again")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--first", type=int, help="check only this many pairs")
    args = parser.parse_args(argv)
    cells = [c for c in base.load(args.file)["certificates"] if "tile" in c]
    pairs = touching(cells)[:args.first]
    used = sorted({i for p in pairs for i in p})
    with ProcessPoolExecutor(args.workers) as pool:
        if args.bounds:
            with open(args.bounds) as f:
                saved = {b["certificate_sha256"]: b for b in json.load(f)}
            found = [saved[fingerprint(cells[i])] for i in used]
        else:
            found = list(pool.map(bounds, [cells[i] for i in used]))
        for i, b in zip(used, found):
            cells[i]["_bounds"] = b
        results = []
        for r in pool.map(link, [(cells[i], cells[j]) for i, j in pairs], chunksize=4):
            results.append(r)
            if len(results) % 48 == 0:
                print(f"{len(results)} of {len(pairs)} pairs, {sum(x['linked'] for x in results)} linked", file=sys.stderr, flush=True)
    direct = sum(r["linked"] for r in results)
    for r in bridge(cells, pairs, results):
        if not r["linked"]:
            print("OPEN", r["cells"], r["reason"], flush=True)
    done = [p for p, r in zip(pairs, results) if r["linked"]]
    summary = dict(cells=len(used), touching_pairs=len(pairs), directly_linked=direct, linked_pairs=len(done), connected_components=components(len(cells), done) - (len(cells) - len(used)))
    print(summary)
    if args.json:
        with open(args.json, "w") as f:
            json.dump(dict(summary=summary, links=results), f, indent=1)
            f.write("\n")
    return 0 if len(done) == len(pairs) else 1


if __name__ == "__main__":
    sys.exit(main())
