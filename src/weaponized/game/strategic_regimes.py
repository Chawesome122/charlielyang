"""Gross-leverage orderings for two fixed restriction paths in the original law."""

import math
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import lambertw

from .leverage_reversals import long_run_leverage, permanent_increase_reversal_beta


@dataclass(frozen=True)
class FixedRestrictionPair:
    """A fixed low and high policy with a common starting pipeline and state."""

    lower: float
    higher: float
    loading: float
    growth: float
    depreciation: float
    adjustment: float
    response: float

    def __post_init__(self):
        if not (0 < self.lower < self.higher <= 1 and
                min(self.loading, self.growth, self.depreciation, self.adjustment) > 0 and
                all(math.isfinite(value) for value in (
                    self.loading, self.growth, self.depreciation, self.adjustment, self.response
                ))):
            raise ValueError("Require two distinct positive controls and positive rates and loading")

    def steady_vulnerability(self, policy):
        return self.depreciation / (self.growth * math.exp(self.response * policy) + self.depreciation)

    @property
    def stationary_gap(self):
        def leverage(level):
            return long_run_leverage(level, a=self.loading, g=self.growth, delta=self.depreciation, beta=self.response)

        return leverage(self.higher) - leverage(self.lower)

    @property
    def response_tie(self):
        return permanent_increase_reversal_beta(self.lower, self.higher, g=self.growth, delta=self.depreciation)

    @property
    def tie_depreciation_growth_ratio(self):
        """Untruncated tie boundary. A negative boundary lies outside positive rates."""
        low, high, beta = self.lower, self.higher, self.response
        return (low * math.exp(beta * high) - high * math.exp(beta * low)) / (high - low)

    @property
    def sufficient_no_crossing_ratio(self):
        """Sufficient common-history persistence if initial pipeline is at most h."""
        low, high, beta = self.lower, self.higher, self.response
        return low * (math.exp(beta * high) - math.exp(beta * low)) / (high - low)

    @property
    def stationary_peak(self):
        """Action in [0,1] maximizing limiting gross leverage."""
        if self.response <= 0:
            return 1.0
        peak = (1 + float(lambertw(self.depreciation / (self.growth * math.e)).real)) / self.response
        return min(1., peak)

    @property
    def onset_log_ratio(self):
        return math.log(self.higher / self.lower)

    def crossing_bound(self, initial_pipeline, initial_vulnerability):
        """Sufficient qualitative ordering, or None if the bounds leave it open."""
        if self.response <= 0:
            return "no_crossing"
        if initial_pipeline <= self.higher and self.depreciation / self.growth >= self.sufficient_no_crossing_ratio:
            return "no_crossing"
        if initial_pipeline == self.lower and initial_vulnerability <= self.steady_vulnerability(self.lower):
            return "exactly_one_crossing" if self.response > self.response_tie else "no_crossing"
        return None


def fixed_pair_trajectory(pair, *, initial_pipeline, initial_vulnerability, horizon, rtol=3e-11, atol=2e-13):
    """Scalar vulnerability pair with exact pipelines and integrated rate difference."""
    if not (0 <= initial_pipeline <= 1 and 0 <= initial_vulnerability <= 1 and horizon > 0):
        raise ValueError("Initial states belong to the unit cube and the horizon must be positive")
    levels = np.array([pair.lower, pair.higher])

    def field(time, states):
        pipeline = levels + (initial_pipeline - levels) * math.exp(-pair.adjustment * time)
        rate = pair.growth * np.exp(pair.response * pipeline) + pair.depreciation
        return np.r_[pair.depreciation - rate * states[:2], rate[1] - rate[0]]

    path = solve_ivp(field, (0, horizon), [initial_vulnerability, initial_vulnerability, 0.0],
                     method="DOP853", rtol=rtol, atol=atol, dense_output=True)
    if not path.success:
        raise RuntimeError(path.message)
    return path.sol


def reversal_times(pair, solution, times, tolerance=1e-11):
    """Numerically resolve sign-changing roots bracketed on a registered mesh."""
    def gap(time):
        lo, hi, _ = solution(time)
        return pair.loading * (pair.higher * hi - pair.lower * lo)

    values = gap(times)
    resolved = np.flatnonzero(abs(values) > tolerance)
    return [
        float(brentq(gap, times[left], times[right]))
        for left, right in zip(resolved[:-1], resolved[1:])
        if np.signbit(values[left]) != np.signbit(values[right])
    ]
