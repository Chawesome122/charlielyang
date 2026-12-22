"""Adversarial checks of the standalone verifier against separately written code."""

import copy
from fractions import Fraction as Q
import gzip
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))
import verify_certificate as V  # noqa: E402

from weaponized.game.primitives import GameParameters, dynamics, payoffs  # noqa: E402

POINTS = {c["name"]: c for c in V.load(ROOT / "certificates/points.json")["certificates"]}
SQUARE = V.load(ROOT / "certificates/response_square.json.gz")["certificates"]
START = ("1/4", "1/4", "0", "0")


def game(cert, tau=()):
    p = {k: [float(Q(x)) for x in v] for k, v in cert["parameters"].items()}
    for m, t in zip(cert["moves"], tau):
        for name, pair in m.items():
            p[name] = [a + t * float(Q(b)) for a, b in zip(p[name], pair)]
    g, d, k, r = p["growth"], p["delta"], p["kappa"], p["discount"]
    return GameParameters(g_c=g[0], g_u=g[1], delta_c=d[0], delta_u=d[1], kappa_c=k[0], kappa_u=k[1], rho_u=r[0], rho_c=r[1],
                          beta_c=p["beta"][0], beta_u=p["beta"][1], a_u=p["a"][0], a_c=p["a"][1], d_u=p["damage"][0], d_c=p["damage"][1],
                          k_u=p["cost"][0], k_c=p["cost"][1], h_u=p["h"][0], h_c=p["h"][1], b_u=p["b"][0], b_c=p["b"][1],
                          q_u=p["q"][0], q_c=p["q"][1])


def value_and_gradient(cert, z, tau=()):
    c, r = (np.array([float(Q(x)) for x in cert[k]]) for k in ("center", "radii"))
    e = np.array(cert["exponents"])
    v = np.array([[int(a) / 2**50 for a in row] for row in cert["value"]])
    y = np.r_[(z - c) / r, tau]
    grad = np.empty((2, 4))
    for l in range(4):
        low = e.copy()
        low[:, l] = np.maximum(low[:, l] - 1, 0)
        grad[:, l] = (v * e[:, l]) @ np.prod(y**low, 1) / r[l]
    return v @ np.prod(y**e, 1), grad


@pytest.mark.parametrize("name", ["common +0.70", "common -0.70", "unequal +0.70,-0.70", "scenario substitution"])
def test_original_primitives_reproduce_the_certified_residual(name):
    """Sample the HJB residual with the registered payoff and drift functions."""
    cert, rng = POINTS[name], np.random.default_rng(4)
    result, p = V.verify(cert), game(cert)
    box = np.array([[float(Q(x)) for x in pair] for pair in cert["box"]])
    largest = 0
    for _ in range(200):
        z = rng.uniform(*box.T)
        v, g = value_and_gradient(cert, z)
        u = np.linalg.solve([[p.k_u, -p.q_u], [-p.q_c, p.k_c]], [p.a_u * (1 - z[0]) + p.kappa_c * g[0, 2], p.a_c * (1 - z[1]) + p.kappa_u * g[1, 3]])
        assert np.all((u > float(result["action_margin"])) & (u < 1 - float(result["action_margin"])))
        residual = np.array([p.rho_u, p.rho_c]) * v - np.array(payoffs(z, *u, p)) - g @ dynamics(z, *u, p)
        largest = max(largest, np.abs(residual).sum())
    assert 0 < largest <= float(result["residual_norm"]) + 1e-13


def test_quadratic_remainder_is_exact():
    """Re-derive the expansion of both stationary equations with computer algebra."""
    r1, r2, s1, s2 = z = sp.symbols("r1 r2 s1 s2")
    n = ("rho", "g", "b", "delta", "kappa", "a", "d", "k", "h", "B", "q")
    p = {x: sp.symbols(f"{x}1 {x}2") for x in n}
    P, w = [sp.symbols(f"P{i}0:5") for i in "xy"], [sp.symbols(f"w{i}0:5") for i in "xy"]     # value then gradient

    def equations(value):
        det = p["k"][0] * p["k"][1] - p["q"][0] * p["q"][1]
        m = [p["a"][i] * (1 - z[i]) + p["kappa"][i] * value[i][3 + i] for i in range(2)]
        u = [(p["k"][1] * m[0] + p["q"][0] * m[1]) / det, (p["q"][1] * m[0] + p["k"][0] * m[1]) / det]
        f = [p["g"][i] * (1 - z[i]) * sp.exp(p["b"][i] * z[2 + i]) - p["delta"][i] * z[i] for i in range(2)] + [p["kappa"][i] * (u[i] - z[2 + i]) for i in range(2)]
        out = []
        for i in range(2):
            j = 1 - i
            pay = (p["a"][i] * u[i] * (1 - z[i]) - p["d"][i] * u[j] * (1 - z[j]) - p["k"][i] * u[i]**2 / 2 - p["h"][i] * z[2 + j]**2 / 2
                   + p["B"][i] * z[j] + p["q"][i] * u[i] * u[j])
            out.append(p["rho"][i] * value[i][0] - pay - sum(f[l] * value[i][1 + l] for l in range(4)))
        return out, u, f
    E, u, f = equations(P)
    whole, u_new, _ = equations([[a + b for a, b in zip(x, y)] for x, y in zip(P, w)])
    for i in range(2):
        j = 1 - i
        du = [x - y for x, y in zip(u_new, u)]
        cross = -p["d"][i] * (1 - z[j]) + p["q"][i] * u[i] + p["kappa"][j] * P[i][3 + j]
        linear = p["rho"][i] * w[i][0] - sum(f[l] * w[i][1 + l] for l in range(4)) - cross * du[j]
        quadratic = p["k"][i] * du[i]**2 / 2 + p["kappa"][j] * du[j] * w[i][3 + j]
        assert sp.cancel(sp.together(whole[i] - E[i] - linear + quadratic)) == 0


def test_ball_arithmetic_encloses_products_and_both_routes_agree():
    rng = np.random.default_rng(7)
    fast, slow = V.Space(1, 3, 1, True), V.Space(1, 3, 1, False)
    raw = [[int(x) for x in rng.integers(-2**48, 2**48, fast.size) // 40] for _ in range(2)]
    balls = lambda s: [V.Ball(s, s.np.array(r) if s.np else list(r), e) for r, e in zip(raw, (5, 9))]
    a, b = balls(fast), balls(slow)
    p, q = a[0] * a[1], b[0] * b[1]
    assert p.c.tolist() == q.c and p.err == q.err
    # full untruncated product in rationals
    full = {}
    for e, x in zip(fast.exponents, raw[0]):
        for f, y in zip(fast.exponents, raw[1]):
            g = tuple(i + j for i, j in zip(e, f))
            full[g] = full.get(g, 0) + Q(x * y, V.UNIT**2)
    gap = sum(abs(v - (Q(q.at(e), V.UNIT) if e in slow.where else 0)) for e, v in full.items())
    assert gap <= Q(q.err, V.UNIT)
    x = V.Space(0, 6, 0, False)
    y = V.exp_ball(x.constant(Q(-1, 3)) + x.variable(2, Q(2, 5)) + x.variable(3, Q(1, 7)))
    exact = np.exp(-1 / 3 + .4 * .9 - .8 / 7)
    got = sum(c / V.UNIT * (.9**e[2]) * ((-.8)**e[3]) for c, e in zip(y.c, x.exponents) if e[0] == e[1] == 0)
    assert abs(got - exact) <= y.err / V.UNIT + 1e-14


def test_pure_and_numpy_routes_give_identical_certificates():
    cert = POINTS["common +0.10"]
    small = V.verify(cert, fast=True, extra=0), V.verify(cert, fast=False, extra=0)
    assert all(small[0][k] == small[1][k] for k in small[0] if k != "evaluate")


def test_two_step_bound_dominates_the_operator_it_describes():
    """Apply B A^-1 twice to monomials using independent float code; compare column sums."""
    rho, mu = [Q(1, 5), Q(1, 5)], [Q(17, 100), Q(14, 100), Q(1, 2), Q(1, 2)]
    rng = np.random.default_rng(11)
    pick = [(0, 0, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 1), (0, 0, 2, 1)]
    source = lambda size: ({e: Q(int(1000 * x), 1000) * size for e, x in zip(pick, rng.uniform(size=5))}, Q(0))
    transport = [source(Q(3, 100)) for _ in range(2)] + [source(Q(5, 100)) for _ in range(2)]
    strategic = [[source(Q(2, 100)), source(Q(9, 100))], [source(Q(9, 100)), source(Q(2, 100))]]
    one, two, _, _ = V.column_bounds(rho, mu, transport, strategic)
    pure = V.column_bounds(rho, mu, transport, strategic, reach=Q(1))
    assert pure[0] == one

    def step(w):
        out = {}
        for (k, e), a in w.items():
            a = a / float(rho[k] + sum(m * n for m, n in zip(mu, e)))
            for l in range(4):
                if e[l]:
                    jobs = [(k, transport[l])] + ([(i, strategic[i][k]) for i in range(2)] if l == 2 + k else [])
                    for i, (p, _) in jobs:
                        for f, b in p.items():
                            g = tuple(x + y - (m == l) for m, (x, y) in enumerate(zip(e, f)))
                            out[i, g] = out.get((i, g), 0) + a * e[l] * float(b)
        return out
    for e in [(1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 3), (2, 1, 1, 0), (0, 0, 5, 5), (0, 0, 30, 0), (0, 0, 25, 25), (40, 0, 10, 0), (9, 9, 9, 9)]:
        for k in range(2):
            first = step({(k, e): 1.})
            assert sum(first.values()) <= float(one) + 1e-12
            assert sum(step(first).values()) <= min(float(two), float(pure[1])) + 1e-12


def test_corrupted_certificates_are_refused():
    base = POINTS["common -0.70"]
    V.verify(base)

    def refuse(change):
        bad = copy.deepcopy(base)
        change(bad)
        with pytest.raises(V.Refused):
            V.verify(bad)
    refuse(lambda c: c["value"][0].__setitem__(1, str(int(c["value"][0][1]) + 2**42)))
    refuse(lambda c: c["box"][0].__setitem__(1, "3/5"))
    refuse(lambda c: c["radii"].__setitem__(0, "1/5"))
    refuse(lambda c: c["parameters"].__setitem__("damage", ["9/10", "1/2"]))
    refuse(lambda c: c["parameters"].__setitem__("q", ["11/10", "1"]))


def test_square_cells_cover_every_registered_response_pair():
    """Exact area and disjointness of the tiles, each inside its own certified cell."""
    tiles = []
    for c in SQUARE:
        x, y, h = map(Q, c["tile"])
        wide = [abs(Q(m["beta"][i])) for i, m in enumerate(c["moves"])]
        assert [Q(b) for b in c["parameters"]["beta"]] == [x, y] and min(wide) >= h
        tiles.append((x - h, x + h, y - h, y + h))
    assert all(-Q(7, 10) <= a and b <= Q(7, 10) and -Q(7, 10) <= c and d <= Q(7, 10) for a, b, c, d in tiles)
    for i, s in enumerate(tiles):
        for t in tiles[:i]:
            assert s[1] <= t[0] or t[1] <= s[0] or s[3] <= t[2] or t[3] <= s[2]
    assert sum((b - a) * (d - c) for a, b, c, d in tiles) == Q(49, 25)


def test_a_square_cell_matches_the_primitives_and_its_neighbours():
    cert = next(c for c in SQUARE if Q(c["tile"][0]) < 0 < Q(c["tile"][1]))
    result, rng = V.verify(cert), np.random.default_rng(2)
    box = np.array([[float(Q(x)) for x in pair] for pair in cert["box"]])
    for _ in range(60):
        z, tau = rng.uniform(*box.T), rng.uniform(-1, 1, 2)
        p = game(cert, tau)
        v, g = value_and_gradient(cert, z, tau)
        u = np.linalg.solve([[p.k_u, -p.q_u], [-p.q_c, p.k_c]], [p.a_u * (1 - z[0]) + p.kappa_c * g[0, 2], p.a_c * (1 - z[1]) + p.kappa_u * g[1, 3]])
        residual = np.array([p.rho_u, p.rho_c]) * v - np.array(payoffs(z, *u, p)) - g @ dynamics(z, *u, p)
        assert np.abs(residual).sum() <= float(result["residual_norm"]) + 1e-12
    f = result["evaluate"]
    values, actions = f(START, ("0", "0"))
    up_, down = f(START, ("1/100", "0"))[1], f(START, ("-1/100", "0"))[1]
    _, slope = f.slopes(START, ("0", "0"), 0)
    middle = lambda x: float(x[0] + x[1]) / 2
    assert abs((middle(up_[0]) - middle(down[0])) * 50 - middle(slope[0])) < 1e-5


def test_outward_rounding_never_shrinks_an_interval():
    for lo, hi in ((Q(1, 3), Q(2, 3)), (Q(-2, 3), Q(-1, 3)), (Q(-1, 7), Q(1, 7)), (Q(1, 4), Q(1, 4))):
        a, b = V.outward(lo, hi, 6)
        assert Q(a) <= lo and hi <= Q(b) and Q(b) - Q(a) <= hi - lo + Q(2, 10**6)


def test_verifier_runs_from_an_empty_directory_without_the_project(tmp_path):
    (tmp_path / "one.json").write_text(json.dumps(POINTS["common +0.05"]))
    (tmp_path / "v.py").write_text((ROOT / "certificates/verify_certificate.py").read_text())
    done = subprocess.run([sys.executable, "-I", "v.py", "one.json"], cwd=tmp_path, capture_output=True, text=True)
    assert done.returncode == 0 and done.stdout.startswith("VERIFIED common +0.05")
