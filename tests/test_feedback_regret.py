"""Regressions for the analytic uniform feedback regret bound."""

import numpy as np
import pytest

from weaponized.game.active_set import solve_stage_nash
from weaponized.game.feedback_regret import feedback_regret_bound
from weaponized.game.primitives import GameParameters


@pytest.mark.parametrize("actor", ["US", "China"])
@pytest.mark.parametrize("sign", [-1, 1])
def test_signed_response_has_quadratic_regret_order_at_zero(actor, sign):
    zero = feedback_regret_bound(GameParameters(beta_c=0, beta_u=0), actor)
    assert zero.upper_discounted_gain == 0
    assert zero.state_control_gain == (0, 0)
    assert zero.loop_spectral_radius == 0
    assert zero.state_gap_per_deviation == (0, 0)

    beta = sign * 0.001
    near = feedback_regret_bound(GameParameters(beta_c=beta, beta_u=beta), actor)
    farther = feedback_regret_bound(GameParameters(beta_c=2 * beta, beta_u=2 * beta), actor)
    assert 0 < near.loop_spectral_radius < farther.loop_spectral_radius < 1
    assert all(value > 0 for value in near.state_control_gain)
    assert farther.upper_discounted_gain / near.upper_discounted_gain == pytest.approx(4, rel=0.01)
    assert near.upper_discounted_gain == pytest.approx(
        near.payoff_gap_per_deviation**2 / (2 * near.discount_rate_per_year)
    )


@pytest.mark.parametrize(
    ("beta_c", "beta_u", "erased_actor", "active_actor"),
    [(0, 3, "US", "China"), (3, 0, "China", "US")],
)
def test_erased_unilateral_feedback_channel_is_exact_above_small_gain(
    beta_c, beta_u, erased_actor, active_actor
):
    p = GameParameters(beta_c=beta_c, beta_u=beta_u)
    erased = feedback_regret_bound(p, erased_actor)
    assert erased.loop_spectral_radius > 1
    assert erased.upper_discounted_gain == 0
    assert erased.state_gap_per_deviation == (0, 0)
    assert erased.opponent_pipeline_gap_per_deviation == 0
    with pytest.raises(ValueError, match="strict small-gain"):
        feedback_regret_bound(p, active_actor)


def test_discounted_gain_scales_with_time_units():
    p = GameParameters(beta_c=-0.1, beta_u=0.3, rho_u=0.13, rho_c=0.41)
    rate_fields = ("g_c", "delta_c", "kappa_c", "g_u", "delta_u", "kappa_u", "rho_u", "rho_c")
    rate_scale = 1 / 12
    scaled = p.with_updates(**{name: rate_scale * getattr(p, name) for name in rate_fields})
    for actor in ("US", "China"):
        yearly = feedback_regret_bound(p, actor)
        monthly_rates = feedback_regret_bound(scaled, actor)
        assert monthly_rates.state_control_gain == pytest.approx(yearly.state_control_gain)
        assert monthly_rates.payoff_gap_per_deviation == pytest.approx(yearly.payoff_gap_per_deviation)
        assert monthly_rates.upper_discounted_gain == pytest.approx(yearly.upper_discounted_gain / rate_scale)


def test_negative_cross_payoff_lipschitz_bound_covers_stage_clipping():
    p = GameParameters(a_u=2, a_c=2, q_u=-0.35, q_c=0.25, beta_c=-0.1, beta_u=0.15)
    bound = feedback_regret_bound(p, "US")
    lipschitz = np.asarray(bound.response_lipschitz)
    grid = [(x, y) for x in np.linspace(0, 1, 5) for y in np.linspace(0, 1, 5)]
    actions = []
    for x, y in grid:
        solution, = solve_stage_nash(p.a_u * (1 - x), p.a_c * (1 - y), p.k_u, p.k_c, p.q_u, p.q_c)
        actions.append(np.array([solution.u, solution.c]))
    for state, action in zip(grid, actions):
        for other_state, other_action in zip(grid, actions):
            state_gap = np.abs(np.subtract(state, other_state))
            assert np.all(np.abs(action - other_action) <= lipschitz @ state_gap + 1e-14)


def test_stage_contraction_and_small_gain_are_separate_conditions():
    with pytest.raises(ValueError, match="strict contraction"):
        feedback_regret_bound(GameParameters(beta_c=0, beta_u=0, q_u=-1, q_c=1), "US")
    with pytest.raises(ValueError, match="strict small-gain"):
        feedback_regret_bound(GameParameters(beta_c=3, beta_u=3), "US")
