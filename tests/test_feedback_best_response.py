import numpy as np
import pytest

from weaponized.game.feedback_best_response import InteriorProblem
from weaponized.game.feedback_regret import feedback_regret_bound
from weaponized.game.primitives import GameParameters

INITIAL = (.25, .25, 0., 0.)


@pytest.mark.parametrize("actor", ("US", "China"))
def test_forward_gradient_matches_independent_full_flow(actor):
    problem = InteriorProblem(GameParameters(beta_c=.05, beta_u=-.1), INITIAL, actor)
    edges = [0, 4, 8]
    offsets = np.array([.015, -.02])
    value, jacobian = problem.evaluate(offsets, edges, 32, gradient=True)
    actual = problem.evaluate(offsets, edges, 32, independent=True)[0]
    assert abs(value - actual) < 5e-8
    perturbation = 1e-5
    differences = []
    for direction in np.eye(2):
        above = problem.evaluate(offsets + perturbation * direction, edges, 32, independent=True)[0]
        below = problem.evaluate(offsets - perturbation * direction, edges, 32, independent=True)[0]
        differences.append((above - below) / (2 * perturbation))
    np.testing.assert_allclose(jacobian, differences, rtol=1e-5, atol=2e-8)


@pytest.mark.parametrize("actor,p", [
    ("US", GameParameters(beta_c=0, beta_u=.5)),
    ("China", GameParameters(beta_c=-.5, beta_u=0)),
])
def test_erased_target_channel_has_exact_discounted_action_cost(actor, p):
    problem = InteriorProblem(p, INITIAL, actor)
    value = problem.evaluate([.05, -.03], [0, 4, 8], 40, independent=True)[0]
    base = problem.evaluate([0, 0], [0, 4, 8], 40, independent=True)[0]
    decay = np.exp(-problem.rho * np.array([0, 4, 8]))
    cost = .5 * problem.k * np.dot(np.array([.05, -.03])**2, -np.diff(decay)) / problem.rho
    assert value - base == pytest.approx(-cost, abs=1e-9)


@pytest.mark.parametrize("actor", ("US", "China"))
def test_weak_adjoints_improve_payoff_below_uniform_bound(actor):
    p = GameParameters(beta_c=.05, beta_u=-.05)
    problem = InteriorProblem(p, INITIAL, actor)
    edges = np.linspace(0, 24, 13)
    offsets, coefficient = problem.first_order_seed(edges)
    assert coefficient > 0
    assert np.all(offsets * problem.beta[problem.actor] < 0)
    perturbed = problem.evaluate(offsets, edges, 144)[0]
    baseline = problem.evaluate(np.zeros(12), edges, 144)[0]
    assert 0 < perturbed - baseline < feedback_regret_bound(p, actor).upper_discounted_gain
    assert problem.tail_difference(144) < 1e-11


def test_unsupported_interior_is_rejected():
    with pytest.raises(ValueError, match="invariant interior"):
        InteriorProblem(GameParameters(), (1., 1., 0., 0.), "US")
