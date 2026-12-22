"""Checks on the polynomial identities and the continuous-state brackets."""

import numpy as np
import pytest
import sympy as sp

from weaponized.game.joint_feedback_correction import (
    JointCorrection, PolicyExperiment, certify_profile, short_departure_bounds,
)
from weaponized.game.leverage_reversals import zero_adaptation_feedback
from weaponized.game.primitives import GameParameters, dynamics, payoffs


@pytest.fixture(scope="module")
def game():
    return JointCorrection(GameParameters())


INITIAL = (.25, .25, 0., 0.)


def test_exact_linearized_policy_equations(game):
    assert game.first_order_equations == 30
    variables = game.stage[0].gens
    for i in range(2):
        k, j = game.cost[i], 1 - i
        flow = game.flow(i, game.stage)
        assert (game.discount[i] * game.v0[i] - flow - sum(
            game.v0[i].diff(v) * f for v, f in zip(variables, game.f0))).is_zero
        for direction in range(2):
            a, v = game.alpha[direction], game.v1[direction][i]
            assert (k * a[i] - game.q[i] * a[j] - game.kappa[i] * v.diff(variables[i + 2])).is_zero
            assert not a[i].is_zero
            # Independently extract the term linear in the perturbation
            # by differencing the full quadratic payoff at both signs.
            flow1 = (game.flow(i, tuple(u + w for u, w in zip(game.stage, a)))
                     - game.flow(i, tuple(u - w for u, w in zip(game.stage, a)))) * sp.Rational(1, 2)
            burst = [0, 0] + [game.kappa[b] * a[b] for b in range(2)]
            burst[direction] = (game.growth[direction] * (1 - game.state[direction])
                                * game.state[direction + 2])
            residual = game.discount[i] * v - flow1 - sum(
                v.diff(x) * f + game.v0[i].diff(x) * h for x, f, h in zip(variables, game.f0, burst))
            assert residual.is_zero


def test_continuous_law_and_gradients_against_original(game):
    p = GameParameters(beta_c=.05, beta_u=-.05)
    point = np.array([.33, .47, .8, .3])
    stage, _ = game.profile((0, 0))
    assert np.allclose(game.compile(stage)[0](point),
                       zero_adaptation_feedback(p.with_updates(beta_c=0, beta_u=0))(point))
    controls, _ = game.profile((p.beta_c, p.beta_u))
    for i in (0, 1):
        test = PolicyExperiment(p, game, controls, i, point)
        def evaluate(z):
            a = test.policy(z)
            a[i] += .03
            return np.r_[dynamics(z, *a, p), payoffs(z, *a, p)[i]]
        a = test.policy(point)
        a[i] += .03
        jac, grad, _ = test.field_derivatives(point, a)
        eps = 1e-6
        approx = np.column_stack([(evaluate(point + eps * e) - evaluate(point - eps * e)) / (2 * eps)
                                  for e in np.eye(4)])
        assert np.max(abs(approx - np.vstack((jac, grad)))) < 1e-9


def test_rational_regret_separation(game):
    beta = (.05, .05)
    stage = short_departure_bounds(game, beta, INITIAL, use_correction=False)
    joint = short_departure_bounds(game, beta, INITIAL, use_correction=True)
    for i in (0, 1):
        assert 0 < joint[i][0] < joint[i][1] < sp.Rational(1, 10**8) < stage[i][0] < stage[i][1]
        assert joint[i][3] > joint[i][4]
        assert joint[i][6] > sp.Rational(1, 10**7)
    # The stage opponent ignores the payoff-irrelevant own pipeline when
    # its response vanishes. The corrected opponent can react to it.
    erased = (0, .05)
    assert short_departure_bounds(game, erased, INITIAL, use_correction=False)[0][:2] == (0, 0)
    assert short_departure_bounds(game, erased, INITIAL, use_correction=True)[0][0] > 0


def test_scope_guards_and_signed_stability(game):
    for beta in ((.7, .7), (-.7, -.7)):
        certificate = certify_profile(game, beta)
        assert certificate.contraction_rate > 0
        assert certificate.action_margin > sp.Rational(12, 100)
        assert all(v.is_Rational and 0 < v < sp.Rational(2, 1000) for v in certificate.regret_upper)
    with pytest.raises(ValueError, match="contraction"):
        JointCorrection(GameParameters(q_c=1, q_u=1))
    with pytest.raises(ValueError, match="interior"):
        certify_profile(JointCorrection(GameParameters(a_u=2)), (0, 0))
    with pytest.raises(ValueError, match="outside"):
        short_departure_bounds(game, (0, 0), (0, 0, 0, 0), use_correction=True)
