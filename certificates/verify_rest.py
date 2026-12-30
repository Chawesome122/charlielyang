#!/usr/bin/env python3
"""Exact statements about the long-run state on the certified response square.

    python3 verify_rest.py CELLS.json.gz [--json OUT] [--workers N]

Every cell is first verified by verify_certificate.py. Its policy is then u = p + d with
p a known polynomial and d analytic whose coefficients in the unit polydisc sum to at
most e_i (the certified action error). So |d| <= e_i, and for |x_l| <= t < 1
    |d d_i / d x_l| <= e_i max_n n t^(n-1),
in the state coordinates and in the two responses alike.

For each sub-tile of responses the program proves, with rational intervals:
  1. SQUEEZE. Start from the invariant box X. If every state of a box B gives actions in
     U, then limsup s_i <= sup U_i, liminf s_i >= inf U_i, and r_i is squeezed between the
     capability rest points at those pipelines. Repeating gives a small box B that every
     path from X enters and keeps.
  2. CONTRACTION. On B the closed-loop Jacobian has negative logarithmic norm in
     max(|r_i|, |s_i| / w). Two paths in B approach each other at a fixed rate, so there
     is exactly one rest state in X and every path from X converges to it.
  3. DERIVATIVES. Implicit differentiation at the rest state gives intervals for the
     derivatives of long-run leverage and of the share of leverage kept.
A sub-tile is split until the wanted sign is decided or the depth limit is reached.
"""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so that python -I finds the neighbouring programs

import numpy as np  # noqa: E402

import verify_certificate as base  # noqa: E402
from verify_binding import I, lift  # noqa: E402
from verify_certificate import UNIT, exp_bounds, need, outward  # noqa: E402

FINE = 24
SLACK = Q(1, 1 << 24)
START = (Q(1, 4), Q(1, 4), Q(0), Q(0))


def steepest(t):
    """max over n >= 1 of n t^(n-1), 0 <= t < 1. The sequence rises until n = t/(1-t) and then falls."""
    need(0 <= t < 1, "a derivative was asked for at the edge of the polydisc")
    return max(n * t**(n - 1) for n in range(1, int(t / (1 - t)) + 3))


class Poly:
    """Exact int64 tensor in units of 2^-50: differentiation and enclosure on boxes."""

    def __init__(self, c):
        need(int(np.abs(c).max(initial=0)) < 1 << 54, "a coefficient left the integer range")
        self.c = c

    def diff(self, v):
        c = np.moveaxis(self.c, v, 0)
        if c.shape[0] == 1:
            return Poly(np.zeros_like(self.c))
        n = np.arange(1, c.shape[0], dtype=np.int64).reshape((-1,) + (1,) * (c.ndim - 1))
        return Poly(np.moveaxis(c[1:] * n, 0, v))

    def __call__(self, box):
        """Interval for the polynomial on a product of intervals inside [-1, 1].

        Each variable is written as midpoint plus h y with |y| <= 1. Orders above one in y go straight into the
        radius, because later steps cannot increase a sum of absolute coefficients."""
        c, radius = self.c, 0
        for v in (4, 5, 0, 1, 2, 3):
            lo, hi = box[v]
            m, h, n = (lo + hi) / 2, (hi - lo) / 2, c.shape[v]
            need(abs(m) + h <= 1, "range outside the unit polydisc")
            T = np.zeros((n, n), dtype=np.int64)
            for p in range(n):
                binom = 1
                for j in range(p + 1):
                    x = binom * m**(p - j) * h**j * (1 << FINE)
                    T[p, j] = x.numerator // x.denominator
                    binom = binom * (p - j) // (j + 1)
            flat = np.moveaxis(c, v, 0)
            rest = flat.shape[1:]
            flat = flat.reshape(n, -1)
            out = ((T.T @ (flat >> 25)) << (25 - FINE)) + ((T.T @ (flat & ((1 << 25) - 1))) >> FINE)
            # table entries are at most 2^-24 low, n of them per row; the last shift loses at most one unit per entry
            size = np.abs(flat).sum(1)
            radius += sum((int(a) * (p + 1) >> FINE) + 1 for p, a in enumerate(size)) + out.size + int(np.abs(out[2:]).sum())
            c = np.moveaxis(out[:2].reshape((min(n, 2),) + rest), 0, v)
        mean = int(c.flat[0])
        spread = int(np.abs(c).sum()) - abs(mean) + radius
        return Q(mean - spread, UNIT), Q(mean + spread, UNIT)


class Policy:
    """Enclosures of the certified policy and its derivatives, in original units."""

    def __init__(self, cert, result):
        p = cert["parameters"]
        self.c = {k: [Q(x) for x in v] for k, v in p.items()}
        self.center, self.R = [Q(x) for x in cert["center"]], [Q(x) for x in cert["radii"]]
        self.box = [tuple(Q(x) for x in b) for b in cert["box"]]
        need([sorted(m) for m in cert["moves"]] == [["beta"], ["beta"]] and Q(cert["moves"][0]["beta"][1]) == Q(cert["moves"][1]["beta"][0]) == 0,
             "cells must vary the two responses and nothing else")
        self.width = [Q(cert["moves"][j]["beta"][j]) for j in range(2)]
        self.err = result["action_error"]
        k, q = self.c["cost"], self.c["q"]
        det = k[0] * k[1] - q[0] * q[1]
        self.K = K = [[k[1] / det, q[0] / det], [q[1] / det, k[0] / det]]
        E = np.array(cert["exponents"], dtype=np.int64)
        shape = tuple(int(x) + 1 for x in E.max(0))
        where = {tuple(e): n for n, e in enumerate(E.tolist())}
        value = [[int(x) for x in row] for row in cert["value"]]
        self.p = []
        for i in range(2):                                # u_i without its revenue part, each entry rounded down once
            f = [K[i][k] * self.c["kappa"][k] / self.R[2 + k] for k in range(2)]
            c = np.zeros(shape, dtype=np.int64)
            for e in where:
                x = Q(0)
                for k in range(2):
                    n = where.get(e[:2 + k] + (e[2 + k] + 1,) + e[3 + k:])
                    if n is not None:
                        x += f[k] * (e[2 + k] + 1) * value[k][n]
                c[e] = x.numerator // x.denominator
            self.p.append(Poly(c))
        rounding = Q(len(where) * int(E.max()), UNIT)     # covers the values and every first derivative
        self.round = rounding
        self.d = {(i, v): self.p[i].diff(v) for i in range(2) for v in range(6)}

    def coordinates(self, state, tau):
        return [((lo - c) / r, (hi - c) / r) for (lo, hi), c, r in zip(state, self.center, self.R)] + tau

    def action(self, i, state, tau):
        lo, hi = self.p[i](self.coordinates(state, tau))
        e = self.err[i] + self.round
        out = I(lo - e, hi + e)
        for k in range(2):
            out = out + self.K[i][k] * self.c["a"][k] * (1 - I(*state[k]))
        return out

    def slope(self, i, v, state, tau):
        """d u_i / d z_v for v < 4, d u_i / d beta_(v-4) otherwise."""
        x = self.coordinates(state, tau)
        t = max(map(abs, x[v]))
        lo, hi = self.d[i, v](x)
        e = self.err[i] * steepest(t) + self.round
        out = I(lo - e, hi + e) * (1 / self.R[v] if v < 4 else 1 / self.width[v - 4])
        return out - self.K[i][v] * self.c["a"][v] if v < 2 else out


def hull(x, y):
    return (min(x[0], y[0]), max(x[1], y[1]))


class Tile:
    """All statements for one rectangle of responses."""

    def __init__(self, policy, beta):
        self.P, self.beta = policy, [I(*b) for b in beta]
        c = policy.c
        self.tau = [((lo - c["beta"][j]) / policy.width[j], (hi - c["beta"][j]) / policy.width[j]) for j, (lo, hi) in enumerate(beta)]

    def lift(self, i, s):
        x = self.beta[i] * s
        return I(exp_bounds(x.lo)[0], exp_bounds(x.hi)[1])

    def capability(self, i, s):
        """Rest capability at a pipeline interval; rises in g exp(beta s)."""
        g, d, e = self.P.c["growth"][i], self.P.c["delta"][i], self.lift(i, s)
        f = lambda x: g * x / (g * x + d)
        return I(f(e.lo), f(e.hi))

    def squeeze(self, steps=14):
        B = list(self.P.box)
        for n in range(steps):
            U = [self.P.action(i, B, self.tau) for i in range(2)]
            new = [self.capability(i, I(max(B[2 + i][0], U[i].lo - SLACK), min(B[2 + i][1], U[i].hi + SLACK))) for i in range(2)] + U
            new = [(max(b[0], x.lo - SLACK), min(b[1], x.hi + SLACK)) for b, x in zip(B, new)]
            need(all(lo < hi for lo, hi in new), "the squeezed box is empty")
            done = max((b[1] - b[0]) - (x[1] - x[0]) for b, x in zip(B, new)) < Q(1, 4000)
            B = new
            if done:
                break
        self.B = B
        self.r, self.s = [I(*B[0]), I(*B[1])], [I(*B[2]), I(*B[3])]
        self.grad = [[self.P.slope(i, v, B, self.tau) for v in range(4)] for i in range(2)]
        return B

    def contraction(self, weights=(Q(3, 2), Q(2), Q(5, 2), Q(1), Q(3), Q(4))):
        """Largest certified rate for the norm max(|r_i|, |s_i|/w)."""
        best, size = None, lambda x: max(abs(x.lo), abs(x.hi))
        c = self.P.c
        for w in weights:
            rows = []
            for i in range(2):
                e = c["growth"][i] * self.lift(i, self.s[i])
                rows.append(-(e.lo + c["delta"][i]) + w * size(self.beta[i] * (1 - self.r[i]) * e))
                own = self.grad[i][2 + i].hi - 1 + size(self.grad[i][3 - i])
                rows.append(c["kappa"][i] * (own + (size(self.grad[i][0]) + size(self.grad[i][1])) / w))
            if best is None or max(rows) < best[0]:
                best = max(rows), w
        need(best[0] < 0, f"no contraction in the squeezed box: {float(best[0]):.4f}")
        return -best[0], best[1]

    def shares(self):
        """Leverage at rest, share kept, and derivatives of their logarithms in both responses."""
        P, r, s, A = self.P, self.r, self.s, self.grad
        start = [(x, x) for x in START]
        u0 = [P.action(i, start, self.tau) for i in range(2)]
        u = [P.action(i, self.B, self.tau).meet(*self.B[2 + i]) for i in range(2)]
        width = [r[i] * (1 - r[i]) for i in range(2)]
        M = [[(1 if i == l else 0) - A[i][2 + l] - A[i][l] * width[l] * self.beta[l] for l in range(2)] for i in range(2)]
        det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        out = dict(u0=u0, leverage=[u[i] * (1 - r[i]) for i in range(2)])
        out["kept"] = [out["leverage"][i] / (u0[i] * Q(3, 4)) for i in range(2)]
        for j in range(2):
            direct = [P.slope(i, 4 + j, self.B, self.tau) + A[i][j] * width[j] * s[j] for i in range(2)]
            ds = [(M[1][1] * direct[0] - M[0][1] * direct[1]) / det, (M[0][0] * direct[1] - M[1][0] * direct[0]) / det]
            for i in range(2):
                own = r[i] * s[i] if i == j else I(0)
                log_l = ds[i] / u[i] - r[i] * self.beta[i] * ds[i] - own
                out["dL", i, j] = log_l
                out["dKept", i, j] = log_l - P.slope(i, 4 + j, start, self.tau) / u0[i]
                out["dU", i, j] = ds[i]
            out["dGap", j] = out["dKept", 0, j] - out["dKept", 1, j]
        out["gap"] = out["kept"][0] / out["kept"][1] - 1
        return out


SIGNS = {("dL", 0, 0): -1, ("dL", 1, 1): -1, ("dL", 0, 1): -1, ("dL", 1, 0): -1, ("dKept", 0, 0): -1, ("dKept", 1, 1): -1,
         ("dGap", 0): -1, ("dGap", 1): 1}

MAIN = [("dL", 0, 0), ("dL", 1, 1), ("dKept", 0, 0), ("dKept", 1, 1), ("dGap", 0), ("dGap", 1)]     # split until these are decided


def study(job):
    """One cell: verify it, then split its tile until contraction holds and the tie question is decided."""
    cert, bounds, depth = job
    result = bounds or base.verify(cert)
    P = Policy(cert, result)
    x, y, half = (Q(v) for v in cert["tile"])
    stack, leaves = [([(x - half, x + half), (y - half, y + half)], 0)], []
    while stack:
        beta, level = stack.pop()
        row = dict(beta=[[str(v) for v in b] for b in beta], level=level)
        try:
            t = Tile(P, beta)
            B = t.squeeze()
            rate, w = t.contraction()
            v = t.shares()
            signs = {k: (v[k].hi < 0 if want < 0 else v[k].lo > 0) for k, want in SIGNS.items()}
            row.update(ok=True, rate=rate, weight=w, box=B, values=v, signs=signs)
            tie = v["gap"].lo > 0 or v["gap"].hi < 0 or signs["dGap", 1]
            enough = tie and all(signs[k] for k in MAIN)
        except base.Refused as why:
            row.update(ok=False, reason=str(why))
            enough = False
        if enough or level >= depth:
            leaves.append(row)
            continue
        mid = [(a + b) / 2 for a, b in beta]
        stack += [([(beta[0][0], mid[0]) if i else (mid[0], beta[0][1]), (beta[1][0], mid[1]) if j else (mid[1], beta[1][1])], level + 1) for i in range(2) for j in range(2)]
    return cert["name"], leaves


def text(x):
    return outward(x.lo, x.hi, 8) if isinstance(x, I) else x


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("--json")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--only", type=int, nargs="*")
    args = parser.parse_args(argv)
    cells = base.load(args.file)["certificates"]
    if args.only is not None:
        cells = [cells[k] for k in args.only]
    out = []
    with ProcessPoolExecutor(args.workers) as pool:
        for name, leaves in pool.map(study, [(c, None, args.depth) for c in cells]):
            good = [x for x in leaves if x["ok"]]
            for x in leaves:
                if x["ok"]:
                    out.append(dict(cell=name, beta=x["beta"], contraction_rate=outward(x["rate"], x["rate"])[0], weight=str(x["weight"]), box=[outward(*b, 8) for b in x["box"]],
                                    **{"_".join(map(str, k)) if isinstance(k, tuple) else k: ([text(z) for z in v] if isinstance(v, list) else text(v)) for k, v in x["values"].items()}))
                else:
                    out.append(dict(cell=name, beta=x["beta"], refused=x["reason"]))
            print(name, len(leaves), "parts, contraction on", len(good), ", undecided:",
                  {"_".join(map(str, k)): n for k in SIGNS if (n := sum(not x["signs"][k] for x in good))}, flush=True)
    if args.json:
        with open(args.json, "w") as f:
            json.dump(out, f, indent=0)
            f.write("\n")
    return 0 if all("refused" not in x for x in out) else 1


if __name__ == "__main__":
    sys.exit(main())
