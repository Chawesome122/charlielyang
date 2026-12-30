#!/usr/bin/env python3
"""Exact verifier for feedback equilibria that need a direction-weighted norm.

    python3 verify_weighted.py FILE [FILE ...] [--json OUT]

Same game, claim, operator and fixed-point argument as verify_certificate.py.
Only the bound for the inverse of L = A - B changes. NumPy int64 arrays hold
exact integers; no floating-point number enters a decision.

WHY A WEIGHT. In w = (w_0, w_1), component k acts on the other equations only
through d w_k/d s_k. A long monomial in s_k therefore feeds the rival, whose
own long monomials in s_k do not feed back. The plain norm ignores this.
Let x_l = mu_l e_l and give component i at exponent e the weight
    omega_i(e) = N / (N + C_i x_j),   N = rho_i + mu.e,   x_j = rival's pipeline,
raised where needed at finitely many exponents (mu.e <= R - max mu). If
    sum over outputs of |coefficient| omega(output) <= theta (rho_k + mu.e) omega_k(e)
for every k and e, then ||B A^-1|| <= theta < 1 in the weighted norm and
||A L^-1|| <= 1/(1-theta). The proof needs rho_0 = rho_1.

HOW IT IS CHECKED. For mu.e <= R every column is computed with integers rounded
against the claim. The raised weights are generated here, so a wrong table can
only make the check fail. For mu.e > R put y = x/N, t = 1/N <= 1/(R+rho). An
output e + m - 1_l has rival share
    y_j' = (y_j + t mu_j (m_j - [l=j])) / (1 + t (mu.m - mu_l)),
increasing in y_j and monotone in t, so its least value on a band is at an end
point. The column inequality is then checked on a grid of (y_2, y_3) cells, where
it is linear in the two capability shares.
"""

import argparse
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))      # so that python -I finds the neighbouring programs

import numpy as np  # noqa: E402

import verify_certificate as base  # noqa: E402
from verify_certificate import UNIT, ceil_div, need, outward, up  # noqa: E402

W = 24                                                   # fixed-point bits of weights and coefficients
ONE = 1 << W


def down(x, bits=W):
    x = Q(x)
    return (x.numerator << bits) // x.denominator


def cdiv(a, b):
    return -((-a) // b)


def split(p, cut, pad):
    """Leading coefficients, and everything else as one number acting at the largest weight."""
    head = [(m, up(a, W)) for m, a in p[0].items() if a > cut and max(m) <= pad]
    loose = sum((a for m, a in p[0].items() if not (a > cut and max(m) <= pad)), Q(0)) + p[1]
    return head, up(loose, W)


def weighted_bound(rho, mu, transport, strategic, C, R, theta, rounds, cut=Q(1, 100000), pad=6, grid=1200):
    """Return (lower, upper) bounds of the weights if every column passes, otherwise raise Refused."""
    need(rho[0] == rho[1], "the weights are defined for one discount rate")
    need(theta < 1 and R > 4 * max(mu) and R <= 40, "malformed weight parameters")
    muL, muU = [down(m) for m in mu], [up(m, W) for m in mu]
    routes = [[(l, k, split(transport[l], cut, pad)) for l in range(4)] + [(2 + k, i, split(strategic[i][k], cut, pad)) for i in range(2)]
              for k in range(2)]
    # ------------------------------------------------------------------ finite table
    n = [down(R) // m + 1 for m in muL]
    axis = np.meshgrid(*[np.arange(a + pad + 1, dtype=np.int64) for a in n], indexing="ij", sparse=True)
    low = down(rho[0]) + sum(a * m for a, m in zip(axis, muL))
    high = up(rho[0], W) + sum(a * m for a, m in zip(axis, muU))
    need(int(high.max()) < 1 << 34, "exponent table outside the integer range")
    formula = []                                         # rounded up
    for i in range(2):
        x = (axis[3 - i] * muL[3 - i] >> 4) * down(C[i], 4)
        formula.append(np.minimum(cdiv(high << W, high + x), ONE))
    for i, f in enumerate(formula):                      # rounding stays within the relative margin 2^-10
        x = ((axis[3 - i] * muU[3 - i] >> 4) + 1) * up(C[i], 4)
        g = (low << W) // (low + x)
        need(bool(np.all((f - g) << 10 <= g)), "a weight lost too much precision")
    table = [f.copy() for f in formula]
    body = tuple(slice(0, a + 1) for a in n)
    inside = (low <= up(R + rho[0], W))[body]            # contains every exponent with mu.e <= R
    may_raise = (high <= down(R + rho[0]) - max(muU))[body]
    rhs_scale = (low[body] * down(theta)) >> W

    def column(k):
        top = max(int(t.max()) for t in table)
        total = np.zeros([a + 1 for a in n], dtype=np.int64)
        for l, i, (head, loose) in routes[k]:
            here = list(body)
            here[l] = slice(1, n[l] + 1)
            acc = np.zeros_like(total)
            for m, a in head:
                source = [slice(m[d], m[d] + n[d] + 1) for d in range(4)]
                source[l] = slice(m[l], m[l] + n[l])
                acc[tuple(here)] += a * table[i][tuple(source)]
            total += (acc + loose * top) * axis[l][body]
        need(0 <= int(total.max()) < 1 << 61, "column outside the integer range")
        return total                                     # units 2^-2W

    for used in range(rounds + 1):
        done = True
        for k in range(2):
            wanted = cdiv(column(k), rhs_scale)
            bad = inside & (wanted > table[k][body])
            done &= not bool(bad.any())
            raised = np.where(bad & may_raise, wanted + (wanted >> 12) + 1, table[k][body])
            table[k][body] = raised
        if done:
            break
    for k in range(2):
        wanted = column(k)
        excess = np.where(inside, wanted - rhs_scale * table[k][body], -1)
        if int(excess.max()) > 0:
            at = np.unravel_index(int(excess.argmax()), excess.shape)
            ratio = float(wanted[at]) / float(rhs_scale[at] * table[k][body][at]) * float(theta)
            need(False, f"a finite column needs theta above {ratio:.4f}: component {k}, exponent {tuple(map(int, at))}, {int((excess > 0).sum())} columns")
    top = max(int(t.max()) for t in table)
    # ------------------------------------------------------------------ mu.e > R
    # An output has mu.e > R - max(mu), so its weight is never raised. It is the exact formula or that formula
    # rounded up by less than the factor 1 + 2^-10, which is charged to the left side below.
    t_ends = [Q(0)] + [Q(96, 100)**j / (R + rho[0]) for j in range(40, -1, -1)]
    fine = 1 << 30
    zL = np.arange(grid, dtype=np.int64) * fine // grid  # lower end of each share cell
    margin = None
    for t0, t1 in zip(t_ends, t_ends[1:]):
        coef = [[], []]
        for k in range(2):
            for l, i, (head, loose) in routes[k]:
                j = 3 - i
                total = np.zeros(grid, dtype=np.int64)
                for m, a in head:
                    least = None
                    for t in (t0, t1):
                        shift = t * mu[j] * (m[j] - (l == j))
                        scale = 1 + t * (sum(x * y for x, y in zip(m, mu)) - mu[l])
                        need(scale > 0, "band outside the admissible range")
                        z = np.maximum((zL + (shift * fine).__floor__()) * 1, 0) * 1024 // up(scale * 1024, 0)
                        least = z if least is None else np.minimum(least, z)
                    w = cdiv(np.int64(fine) << W, fine + (least >> 6) * down(C[i], 6))
                    total += a * w
                total += loose * top
                coef[k].append((l, 1 - i, total >> 8))   # a function of the rival pipeline's share cell
        for k in range(2):
            rows = [[np.zeros(grid, dtype=np.int64) for _ in range(2)] for _ in range(4)]
            for l, var, value in coef[k]:
                rows[l][var] = rows[l][var] + cdiv((value + 1) << 8, muL[l])
            full = [rows[l][0][:, None] + rows[l][1][None, :] for l in range(4)]     # axis 0: share of s_0, axis 1: share of s_1
            a = np.arange(grid, dtype=np.int64)
            A, B = a[:, None], a[None, :]
            keep = A + B < grid
            # capability shares sum to 1 - rho t - y_2 - y_3
            free = np.maximum((grid - A - B) * 256 - down(grid * rho[0] * t0, 8), 0)
            left = cdiv(np.maximum(full[0], full[1]) * free, 256) + full[2] * (A + 1) + full[3] * (B + 1)
            left = left + (left >> 10) + 1
            zU = (a + 1) * fine // grid + 1
            own = (np.int64(fine) << W) // (fine + ((zU >> 6) + 1) * up(C[k], 6))
            own = own[:, None] if k == 1 else own[None, :]
            right = own * down(theta) // ONE * grid
            ratio = np.where(keep, left / np.broadcast_to(right, left.shape), 0) * float(theta)     # for the message only
            need(bool(np.all((left <= right) | ~keep)), f"a distant column needs theta above {ratio.max():.4f}: component {k}, "
                 f"shares {np.unravel_index(int(ratio.argmax()), ratio.shape)} of {grid}, 1/N in [{float(t0):.4f}, {float(t1):.4f}]")
            gap = float(np.where(keep, right - left, right).min()) / grid / ONE
            margin = gap if margin is None else min(margin, gap)
    return min(1 / (1 + c) for c in C), max(Q(1), Q(top, ONE)), dict(columns=int(inside.sum()) * 2, rounds=used, distant_margin=margin)


def verify(cert, extra=3):
    """As verify_certificate.verify, with the weighted inverse bound."""
    need(cert["format"] == "feedback-equilibrium-certificate/1" and cert["denominator_bits"] == base.BITS, "unknown format")
    plan = cert["weight"]
    o = base.operator(cert, extra)
    C, R, theta = [Q(x) for x in plan["C"]], Q(plan["R"]), Q(plan["theta"])
    least, top, notes = weighted_bound(o["c"]["discount"], o["mu"], o["transport"], o["strategic"], C, R, theta, int(plan["rounds"]))
    # In the weighted norm: ||E||_w <= top ||E||, ||A L^-1|| <= 1/(1-theta), plain <= weighted / least.
    gain = 1 / (1 - theta)
    result = base.conclude(cert, o, gain, stretch=(least, top))
    result.update(theta=theta, weight_range=(least, top), **notes)
    return result


def report(result):
    out = base.report({**result, "one_step": result["theta"], "two_step": result["theta"]**2})
    del out["one_step"], out["two_step"]
    return out | dict(weighted_one_step=outward(0, result["theta"])[1], weight_range=[outward(x, x)[k] for k, x in enumerate(result["weight_range"])],
                      finite_columns=result["columns"])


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
                print(f"VERIFIED {r['name']}: weighted one-step {r['weighted_one_step'][:7]}, 4qG^2E {float(r['contraction']):.2e}, margin {r['action_margin'][:6]}")
            except base.Refused as why:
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
