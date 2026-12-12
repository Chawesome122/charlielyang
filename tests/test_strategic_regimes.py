from dataclasses import replace

import numpy as np
import pytest

from weaponized.game.leverage_reversals import long_run_leverage
from weaponized.game.strategic_regimes import FixedRestrictionPair, fixed_pair_trajectory, reversal_times


@pytest.fixture
def pair():
    return FixedRestrictionPair(.4, .6, .8, .12, .08, .5, 2.5)


def test_fixed_policy_stationary_tie_and_peak(pair):
    cutoff = pair.response_tie
    tie = replace(pair, response=cutoff)
    assert tie.stationary_gap == pytest.approx(0., abs=1e-12)
    assert tie.tie_depreciation_growth_ratio == pytest.approx(pair.depreciation / pair.growth)
    assert replace(tie, response=cutoff * 1.02).stationary_gap < 0
    assert replace(tie, response=cutoff * .98).stationary_gap > 0
    optimum = pair.stationary_peak
    assert 0 < optimum < 1
    values = [
        long_run_leverage(action, a=pair.loading, g=pair.growth, delta=pair.depreciation, beta=pair.response)
        for action in (optimum - .02, optimum, optimum + .02)
    ]
    assert values[1] > max(values[0], values[2])
    assert replace(pair, response=-.2).stationary_peak == 1.


def test_onset_exclusion_and_initial_vulnerability_slope(pair):
    times = np.linspace(0, 12, 241)
    least = fixed_pair_trajectory(pair, initial_pipeline=.05, initial_vulnerability=0., horizon=12)
    most = fixed_pair_trajectory(pair, initial_pipeline=.05, initial_vulnerability=1., horizon=12)
    low, high, gap_integral = most(times)
    low_zero, high_zero, _ = least(times)
    before = gap_integral <= pair.onset_log_ratio
    high_policy_advantage = pair.higher * high - pair.lower * low
    sensitivity = pair.higher * (high - high_zero) - pair.lower * (low - low_zero)
    assert before.any() and (~before).any()
    assert min(high_policy_advantage[before]) > 0
    assert min(sensitivity[before]) > 0
    assert max(sensitivity[~before]) < 0


def test_one_crossing_theorem_and_two_crossing_counterexample(pair):
    times = np.linspace(0, 40, 801)
    below = replace(pair, response=pair.response_tie * .97)
    w = below.steady_vulnerability(below.lower)
    path = fixed_pair_trajectory(below, initial_pipeline=below.lower, initial_vulnerability=w, horizon=40)
    assert below.crossing_bound(below.lower, w) == "no_crossing"
    assert reversal_times(below, path, times) == []
    path = fixed_pair_trajectory(below, initial_pipeline=below.lower, initial_vulnerability=1, horizon=40)
    assert below.crossing_bound(below.lower, 1.) is None
    assert reversal_times(below, path, times) == pytest.approx([5.896944316, 13.33518801], rel=1e-7)
    above = replace(pair, response=pair.response_tie * 1.1)
    w = above.steady_vulnerability(above.lower)
    path = fixed_pair_trajectory(above, initial_pipeline=above.lower, initial_vulnerability=w, horizon=40)
    assert above.crossing_bound(above.lower, w) == "exactly_one_crossing"
    assert len(reversal_times(above, path, times)) == 1


def test_sufficient_persistence_applies_outside_steady_state_assumptions(pair):
    p = replace(pair, response=.7)
    assert p.depreciation / p.growth > p.sufficient_no_crossing_ratio
    assert p.crossing_bound(.52, 1.) == "no_crossing"
    assert replace(p, response=-.7).crossing_bound(.99, .3) == "no_crossing"
