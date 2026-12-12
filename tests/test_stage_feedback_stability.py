import numpy as np
import pytest

from weaponized.game.leverage_reversals import zero_adaptation_feedback
from weaponized.game.primitives import GameParameters, dynamics
from weaponized.game.stage_feedback_stability import certify_stage_feedback_stability


@pytest.mark.parametrize("p", [
    GameParameters(beta_c=0, beta_u=0),
    GameParameters(beta_c=-.7, beta_u=.7, kappa_c=.15),
    GameParameters(beta_c=1.5, beta_u=-1.2, q_u=-.4, q_c=.15),
    GameParameters(beta_c=-6, beta_u=5, delta_c=0, delta_u=0),
])
def test_certified_profile_has_a_positive_rate_and_stationary_state(p):
    result = certify_stage_feedback_stability(p)
    assert 0 <= result.radius < 1
    assert result.decay_per_year > 0
    policy = zero_adaptation_feedback(p.with_updates(beta_c=0, beta_u=0))
    state = result.stationary_state
    np.testing.assert_allclose(policy(state), state[2:], atol=1e-12, rtol=0)
    np.testing.assert_allclose(dynamics(state, *policy(state), p), np.zeros(4), atol=1e-12, rtol=0)


def test_outside_region_and_nonunique_stage_selector():
    outside = certify_stage_feedback_stability(GameParameters(beta_c=-6, beta_u=-6))
    assert outside.radius > 1 and outside.stationary_state is None
    with pytest.raises(ValueError, match="contraction"):
        certify_stage_feedback_stability(GameParameters(q_u=1, q_c=1))
