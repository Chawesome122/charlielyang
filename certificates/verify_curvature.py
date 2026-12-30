#!/usr/bin/env python3
"""Why the second-order equations at a rest state do not close.

    python3 verify_curvature.py points.json [--json OUT]

At an interior rest state F = 0. Differentiate rho_i V_i = pi_i(z,u) + F . grad V_i twice, in z_a and z_b.
Two kinds of second derivatives of policy appear. Player i's own drops out, because dH_i/du_i = 0.
The rival's does not:
    C_i d_ab u_j,   C_i = q_i u_i - damage_i (1 - r_j) + kappa_j dV_i/ds_j,
    d_ab u_j = sum_k (K^-1)_jk kappa_k d_ab d_{s_k} V_k,
which contains THIRD derivatives of the values. A system in the rest state, gradients and Hessians that leaves
this term out is a truncation and not a consequence of equilibrium.
For each certificate the program encloses C_i d_ab u_j at the true rest state of the certified equilibrium and
counts how many of the 20 second-order equations are changed by a certified nonzero amount.
"""

import argparse
import json
import sys
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "src"), str(Path(__file__).resolve().parent)]      # so that python -I finds them

import verify_certificate as base
from verify_binding import I, steepest
from verify_certificate import UNIT, need, outward


def power(x, n):
    out = I(1)
    for _ in range(n):
        out = out * x
    return out


def polynomial(exponents, coefficients, order, x, radii):
    """Interval of one mixed derivative, order = how often each state is differentiated, on the box x."""
    powers = [[power(x[l], n) for n in range(max(e[l] for e in exponents) + 1)] for l in range(4)]
    total = I(0)
    for e, a in zip(exponents, coefficients):
        a = int(a)
        if a and all(m >= k for m, k in zip(e, order)):
            f = Q(a, UNIT)
            for l in range(4):
                for k in range(order[l]):
                    f = f * (e[l] - k) / radii[l]
            term = I(f)
            for l in range(4):
                term = term * powers[l][e[l] - order[l]]
            total = total + term
    return total


def study(cert):
    from weaponized.game import feedback_comparatives as fc
    result = base.verify(cert)
    f, c = result["evaluate"], result["evaluate"].c
    rest = fc.steady_state(f, base.exp_bounds)
    need(rest is not None, "no enclosure of the rest state")
    z = [I(*v) for v in rest["capabilities"] + rest["pipelines"]]
    x = [(z[l] - f.center[l]) * (1 / f.radii[l]) for l in range(4)]
    reach = [max(abs(v.lo), abs(v.hi)) for v in x]
    need(max(reach) < 1, "the rest state is not inside the polydisc")
    around = lambda e: I(-e, e)
    unit = lambda *vs: [vs.count(l) for l in range(4)]
    rows = []
    for i in range(2):
        j = 1 - i
        # |d w / d x_l| <= e max n t^(n-1), and twice for second derivatives, for the unknown analytic part
        push = polynomial(f.exponents, f.value[i], unit(2 + j), x, f.radii) + around(f.value_error[i] / f.radii[2 + j] * steepest(reach[2 + j], 1))
        C = c["q"][i] * z[2 + i] - c["damage"][i] * (1 - z[j]) + c["kappa"][j] * push
        for a, b in combinations_with_replacement(range(4), 2):
            bend = f.action_error[j] / (f.radii[a] * f.radii[b]) * (steepest(reach[a], 2) if a == b else steepest(reach[a], 1) * steepest(reach[b], 1))
            curve = around(bend)
            for k in range(2):
                curve = curve + f.K[j][k] * c["kappa"][k] * polynomial(f.exponents, f.value[k], unit(2 + k, a, b), x, f.radii)
            rows.append(dict(player=i, a=a, b=b, C=C, curvature=curve, omitted=C * curve))
    return result["name"], rest, rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("--json")
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args(argv)
    out = []
    states = ("r_us_policy", "r_china_policy", "s_us", "s_china")
    for cert in base.load(args.file)["certificates"]:
        if args.only and cert["name"] not in args.only:
            continue
        name, rest, rows = study(cert)
        clear = [r for r in rows if r["omitted"].lo > 0 or r["omitted"].hi < 0]
        top = max(rows, key=lambda r: min(abs(r["omitted"].lo), abs(r["omitted"].hi)) if r in clear else 0)
        out.append(dict(case=name, equations=len(rows), equations_with_a_certified_nonzero_omitted_term=len(clear),
                        largest=dict(player=("us", "china")[top["player"]], states=[states[top["a"]], states[top["b"]]], omitted=outward(top["omitted"].lo, top["omitted"].hi, 8)) if clear else None,
                        terms=[dict(player=("us", "china")[r["player"]], states=[states[r["a"]], states[r["b"]]], C=outward(r["C"].lo, r["C"].hi, 8),
                                    curvature=outward(r["curvature"].lo, r["curvature"].hi, 8), omitted=outward(r["omitted"].lo, r["omitted"].hi, 8)) for r in rows]))
        print(name, f"{len(clear)} of {len(rows)} equations changed; largest", out[-1]["largest"], flush=True)
    if args.json:
        with open(args.json, "w") as g:
            json.dump(out, g, indent=1)
            g.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
