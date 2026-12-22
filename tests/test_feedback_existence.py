"""Checks on the existence proof that do not reuse its own inequalities."""

import csv
from fractions import Fraction as F
import math
from pathlib import Path

import numpy as np
import pytest

from weaponized.game.feedback_existence import (
    analyse, certify, exp_near, exp_upper, invariant_box, norm, primitives, reaction_inverse, shift,
)
from weaponized.game.feedback_linearization import (
    formula_symbol, homogeneous_operator, nonsingular_mod_prime, numerical_symbol, symbolic_characteristic,
    zero_response_gradient,
)
from weaponized.game.feedback_series import ResponseSeries, _add, _diff, _mul, evaluate
from weaponized.game.joint_feedback_correction import JointCorrection
from weaponized.game.primitives import GameParameters, dynamics, payoffs

ROOT = Path(__file__).resolve().parents[1]
P = GameParameters()
GAME = JointCorrection(P)
C = {k: tuple(map(float, v)) for k, v in primitives(GAME).items()}
CENTER = np.array([.6, .59, .37, .38])


def random_pair(rng, degree=3, scale=.05):
    exponents = [e for e in np.ndindex(*(degree + 1,) * 4) if sum(e) <= degree]
    return [{e: scale * v for e, v in zip(exponents, rng.normal(size=len(exponents)))} for _ in range(2)]


def gradient(value, y):
    return np.array([[evaluate(_diff(v, l), y[None])[0] for l in range(4)] for v in value])


def equilibrium_residual(value, y, p):
    """rho V - H(V) with the unconstrained stage solution, from primitives."""
    z, g = CENTER + y, gradient(value, y)
    m = np.array([[p.k_u, -p.q_u], [-p.q_c, p.k_c]])
    u = np.linalg.solve(m, [p.a_u * (1 - z[0]) + p.kappa_c * g[0, 2], p.a_c * (1 - z[1]) + p.kappa_u * g[1, 3]])
    v = np.array([evaluate(q, y[None])[0] for q in value])
    return np.array([p.rho_u, p.rho_c]) * v - np.array(payoffs(z, *u, p)) - g @ dynamics(z, *u, p), u, g


def linear_part(value, w, y, p):
    _, u, g = equilibrium_residual(value, y, p)
    z, gw = CENTER + y, gradient(w, y)
    inverse = np.array(reaction_inverse(primitives(GAME)), float)
    move = inverse @ [p.kappa_c * gw[0, 2], p.kappa_u * gw[1, 3]]
    cross = [-p.d_u * (1 - z[1]) + p.q_u * u[0] + p.kappa_u * g[0, 3], -p.d_c * (1 - z[0]) + p.q_c * u[1] + p.kappa_c * g[1, 2]]
    v = np.array([evaluate(q, y[None])[0] for q in w])
    linear = p.rho_u * v - gw @ dynamics(z, *u, p) - np.array([cross[0] * move[1], cross[1] * move[0]])
    quadratic = np.array([p.k_u * move[0]**2 / 2 + p.kappa_u * move[1] * gw[0, 3], p.k_c * move[1]**2 / 2 + p.kappa_c * move[0] * gw[1, 2]])
    return linear, quadratic


def test_hamiltonian_expands_as_the_proof_states():
    rng = np.random.default_rng(3)
    for beta in (-.6, .7):
        p = P.with_updates(beta_c=beta, beta_u=beta)
        for _ in range(8):
            value, w, y = random_pair(rng), random_pair(rng), rng.uniform(-.3, .3, 4)
            base, *_ = equilibrium_residual(value, y, p)
            full, *_ = equilibrium_residual([_add((1, a), (1, b)) for a, b in zip(value, w)], y, p)
            linear, quadratic = linear_part(value, w, y, p)
            np.testing.assert_allclose(full, base + linear - quadratic, atol=1e-11)


def polynomial_operator(value, w, beta, terms=18):
    """Apply the linearized operator coefficientwise, coded separately."""
    one, inv = (0,) * 4, np.array(reaction_inverse(primitives(GAME)), float)
    var = lambda l: {one: CENTER[l], tuple(int(k == l) for k in range(4)): 1.}
    idle = [_add((1, {one: 1.}), (-1, var(i))) for i in range(2)]
    demand = [_add((C["a"][i], idle[i]), (C["kappa"][i], _diff(value[i], 2 + i))) for i in range(2)]
    u = [_add((inv[i, 0], demand[0]), (inv[i, 1], demand[1])) for i in range(2)]
    drift = []
    for i in range(2):
        e = tuple(int(k == 2 + i) for k in range(4))
        growth = {tuple(n * x for x in e): math.exp(beta * CENTER[2 + i]) * beta**n / math.factorial(n) for n in range(terms)}
        drift.append(_add((C["growth"][i], _mul(growth, idle[i])), (-C["delta"][i], var(i))))
    drift += [_add((C["kappa"][i], u[i]), (-C["kappa"][i], var(2 + i))) for i in range(2)]
    slope = [_add((C["kappa"][i], _diff(w[i], 2 + i))) for i in range(2)]
    move = [_add((inv[i, 0], slope[0]), (inv[i, 1], slope[1])) for i in range(2)]
    out = []
    for i in range(2):
        j = 1 - i
        cross = _add((-C["damage"][i], idle[j]), (C["q"][i], u[i]), (C["kappa"][j], _diff(value[i], 2 + j)))
        out.append(_add((C["discount"][i], w[i]), (-1, _mul(cross, move[j])), *[(-1, _mul(drift[l], _diff(w[i], l))) for l in range(4)]))
    return out


def test_inverse_bound_holds_for_random_perturbations():
    rng, radius = np.random.default_rng(4), (.43, .42, 1.1, 1.1)
    value = ResponseSeries(GAME, order=3).truncated(.3, 3)
    value = [shift(v, CENTER - np.array(GAME.center, float)) for v in value]
    c = primitives(GAME)
    r = analyse(c, value, tuple(CENTER), radius, (.3, .3), 0)
    assert r["slack"] > 0
    for degree in (1, 2, 3, 5):
        for _ in range(3):
            w = random_pair(rng, min(degree, 3), 1.)
            if degree == 5:
                w = [{tuple(rng.permutation([degree, 0, 0, 0])): 1.} for _ in range(2)]
            image = sum(norm(x, radius) for x in polynomial_operator(value, w, .3))
            weighted = sum(abs(v) * np.prod(np.power(radius, e)) * (C["discount"][0] + sum(e) * r["slack"]) for q in w for e, v in q.items())
            assert image >= weighted - 1e-9


def test_norm_exponential_and_shift_primitives():
    rng = np.random.default_rng(5)
    a, b = random_pair(rng)
    radius = (.4, .5, 1.2, .9)
    assert norm(_mul(a, b), radius) <= norm(a, radius) * norm(b, radius) + 1e-12
    y, h = rng.uniform(-.2, .2, 4), rng.uniform(-.2, .2, 4)
    assert evaluate(shift(a, h), y[None])[0] == pytest.approx(evaluate(a, (y + h)[None])[0])
    for x in (F(0), F(7, 10), F(3)):
        assert 0 <= float(exp_upper(x)) - math.exp(x) < 1e-9
    value, error = exp_near(F(-3, 10))
    assert abs(float(value) - math.exp(-.3)) < 1e-15 and error < F(1, 10**20)


def test_exact_certificate_and_its_refusals():
    series = ResponseSeries(GAME, order=4)
    c = certify(series, .05, 4)
    assert all(isinstance(x, F) for x in (c.contraction, c.residual_norm, c.minimum_slack, *c.action_error))
    assert c.contraction < F(1, 10**5) and c.action_margin > F(1, 5)
    assert all(max(z - lo, hi - z) < r for z, (lo, hi), r in zip(c.center, c.box, c.radii))
    # A poor starting polynomial, too small a domain, and strong response all fail.
    with pytest.raises(ValueError, match="Residual"):
        certify(series, .3, 0)
    with pytest.raises((ValueError, ArithmeticError)):
        certify(series, .05, 4, radii=(.3, .3, 1.5, 1.5))
    with pytest.raises(ValueError, match="inward|dominant"):
        certify(series, 1.5, 1)


def test_invariant_box_faces_point_inward_for_all_admissible_pipelines():
    c = primitives(GAME)
    for beta in (-.7, 0, .7):
        box = invariant_box(c, (F(str(beta)),) * 2, F(0))
        p = P.with_updates(beta_c=beta, beta_u=beta)
        for i in range(2):
            for s in np.linspace(0, 1, 21):
                for side, sign in ((0, 1), (1, -1)):
                    z = np.array([.5, .5, s, s])
                    z[i] = float(box[i][side])
                    assert sign * dynamics(z, 0, 0, p)[i] > 0


def test_characteristic_roots_and_polynomial_blocks():
    result = symbolic_characteristic()
    assert result["characteristic_identity"] and result["indefinite_identity"]
    p = P.with_updates(beta_c=0., beta_u=0.)
    z = np.array([.25, .25, 0, 0])
    g = zero_response_gradient(GAME, z)
    for xi in np.random.default_rng(6).normal(size=(5, 4)):
        np.testing.assert_allclose(numerical_symbol(z, g, xi, p), formula_symbol(z, g, xi, p)[0], atol=1e-9)
    roots = [np.linalg.eigvals(formula_symbol(z, g, np.array([0, 0, 1, s]), p)[0]) for s in (1, -1)]
    assert sorted(abs(r.imag).max() > 1e-6 for r in roots) == [False, True]
    entries, size = homogeneous_operator(GAME, 3)
    assert nonsingular_mod_prime(entries, size, GAME.discount[0])
    assert not nonsingular_mod_prime({(0, 0): 1}, 2, 1)


def test_released_certificates_keep_their_scope():
    with (ROOT / "outputs/scenario/response_continuation/existence_certificates.csv").open() as stream:
        rows = {(float(r["beta"]), float(r["half_width"])): r for r in csv.DictReader(stream)}
    default = rows[.7, 0]
    assert default["exact_equilibrium_exists"] == "certified" and float(default["contraction_product_upper"]) < 1
    assert float(default["sampled_hjb_residual_sum"]) <= float(default["residual_norm_upper"])
    assert rows[-.7, 0]["exact_equilibrium_exists"] == "not_certified"
