"""Focused regressions for the analytic equilibrium and leverage comparisons."""

import math

import numpy as np
import pytest
from scipy.integrate import quad

from weaponized.game.leverage_reversals import (
    after_pulse_state_gap_bound,
    long_run_leverage,
    permanent_increase_reversal_beta,
    zero_adaptation_constant_deviation,
    zero_adaptation_feedback,
    zero_adaptation_limits,
)
from weaponized.game.primitives import GameParameters, dynamics


def zero_game():
    return GameParameters(beta_c=0, beta_u=0)


def test_exact_feedback_ignores_pipelines_and_stationary_state_solves_original_drift():
    p = zero_game()
    policy = zero_adaptation_feedback(p)
    assert policy([.25, .25, .99, .01]) == pytest.approx(policy([.25, .25, .02, .98]))
    terminal, _ = zero_adaptation_limits(p)
    actions = policy([*terminal, 0, 0])
    stationary = np.r_[terminal, actions]
    assert dynamics(stationary, *actions, p) == pytest.approx([0, 0, 0, 0], abs=1e-15)


def test_exact_feedback_refuses_a_nonzero_response_or_unverified_stage_contraction():
    p = zero_game()
    with pytest.raises(ValueError, match="Exact zero"):
        zero_adaptation_feedback(p.with_updates(beta_u=1e-7))
    with pytest.raises(ValueError, match="strict contraction"):
        zero_adaptation_feedback(p.with_updates(q_u=1, q_c=1))


def test_closed_form_time_path_gain_agrees_with_independent_discounted_square():
    p = zero_game()
    result = zero_adaptation_constant_deviation(p, "US", .25, .54, .55)
    early, late, rate = (result[key] for key in ("early_action", "late_action", "rate"))
    integrated_gain, _ = quad(
        lambda time: math.exp(-p.rho_u * time) * p.k_u / 2
        * (late + (early - late) * math.exp(-rate * time) - .54)**2, 0, np.inf)
    assert result["unrestricted_gain"] == pytest.approx(integrated_gain, abs=2e-10)
    assert result["unrestricted_gain"] > 0


def test_unclipped_deviation_formula_refuses_boundary_path_and_allows_zero_gain():
    p = zero_game()
    with pytest.raises(ValueError, match="unclipped"):
        zero_adaptation_constant_deviation(p.with_updates(a_u=4), "US", .25, .5, .5)
    mean = (p.a_u * (1 - p.g_c / (p.g_c + p.delta_c)) + p.q_u * .55) / p.k_u
    stationary = zero_adaptation_constant_deviation(p, "US", p.g_c / (p.g_c + p.delta_c), mean, .55)
    assert stationary["unrestricted_gain"] == pytest.approx(0, abs=1e-15)


def test_permanent_ranking_changes_across_the_unique_positive_beta_threshold():
    beta = permanent_increase_reversal_beta(.45, .55, g=.12, delta=.08)
    cases = [(beta - .2, 1), (beta, 0), (beta + .2, -1)]
    for value, expected in cases:
        difference = (long_run_leverage(.55, a=.8, g=.12, delta=.08, beta=value)
                      - long_run_leverage(.45, a=.8, g=.12, delta=.08, beta=value))
        if expected == 0:
            assert difference == pytest.approx(0, abs=1e-12)
        else:
            assert expected * difference > 0
    with pytest.raises(ValueError, match="Degenerate"):
        permanent_increase_reversal_beta(.45, .55, g=.12, delta=0)


def test_post_pulse_bound_handles_equal_adjustment_rates_and_zero_response():
    t = 2.
    equal = after_pulse_state_gap_bound(t, .01, .02, g=.1, delta=.1, beta=.6, kappa=.2)
    expected = math.exp(-.2 * t) * (.01 + .6 * .1 * math.exp(.6) * .02 * t)
    assert equal == pytest.approx(expected)
    independent = after_pulse_state_gap_bound(t, 0, .02, g=.1, delta=.1, beta=0, kappa=.4)
    assert independent == 0
