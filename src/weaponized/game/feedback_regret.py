"""Uniform unilateral-gain bound for the instantaneous stage-Nash policy."""

from dataclasses import dataclass
import math

import numpy as np

from .primitives import GameParameters


@dataclass(frozen=True)
class FeedbackRegretBound:
    """Coefficients ordered as US/China actions, x/y states, and m/n pipelines."""

    actor: str
    discount_rate_per_year: float
    response_lipschitz: tuple[tuple[float, float], tuple[float, float]]
    state_control_gain: tuple[float, float]
    loop_spectral_radius: float
    state_gap_per_deviation: tuple[float, float]
    opponent_action_gap_per_deviation: float
    opponent_pipeline_gap_per_deviation: float
    payoff_gap_per_deviation: float
    upper_discounted_gain: float


def _stage_lipschitz(p: GameParameters) -> np.ndarray:
    # Clipping is nonexpansive. Solve the pair of positive reaction inequalities.
    us_response = abs(p.q_u) / p.k_u
    china_response = abs(p.q_c) / p.k_c
    cross = us_response * china_response
    if not math.isfinite(cross) or cross >= 1:
        raise ValueError("Stage best-response composition must be a strict contraction")
    light_u, light_c = p.a_u / p.k_u, p.a_c / p.k_c
    return np.array([[light_u, us_response * light_c],
                     [china_response * light_u, light_c]]) / (1 - cross)


def _filtered_gains(p: GameParameters, rho: float) -> tuple[np.ndarray, np.ndarray]:
    pipeline_gains = []
    state_gains = []
    for g, delta, beta, kappa in (
        (p.g_c, p.delta_c, p.beta_c, p.kappa_c),
        (p.g_u, p.delta_u, p.beta_u, p.kappa_u),
    ):
        # Dividing before multiplying avoids a needless overflow in large rates.
        filter_gain = kappa / (kappa + rho / 2)
        if beta == 0:
            gain = 0.0
        else:
            decay_floor = g * math.exp(min(0, beta)) + delta
            slope_per_decay = (g / (decay_floor + rho / 2)) * math.exp(max(0, beta))
            gain = filter_gain * abs(beta) * slope_per_decay
        pipeline_gains.append(filter_gain)
        state_gains.append(gain)
    return np.array(pipeline_gains), np.array(state_gains)


def feedback_regret_bound(p: GameParameters, actor: str) -> FeedbackRegretBound:
    """Bound gains over the stage selector for all initial states and deviations.

    Baseline and deviating paths use the same primitives p. Both actors use the
    stage-Nash selector in the baseline. The nondeviating actor continues to
    apply the selector at the actual state. The deviating actor can use any
    measurable admissible action path. If the deviator's targeted response
    coefficient vanishes, the unilateral bound is exactly zero. Otherwise a
    failed small-gain check leaves the bound unavailable.
    """
    if actor == "US":
        index = 0
        rho, a, d, k, h, b, q = p.rho_u, p.a_u, p.d_u, p.k_u, p.h_u, p.b_u, p.q_u
        beta = p.beta_c
    elif actor == "China":
        index = 1
        rho, a, d, k, h, b, q = p.rho_c, p.a_c, p.d_c, p.k_c, p.h_c, p.b_c, p.q_c
        beta = p.beta_u
    else:
        raise ValueError("Actor must be US or China")

    lipschitz = _stage_lipschitz(p)
    filters, gamma = _filtered_gains(p, rho)
    response_lipschitz = tuple(tuple(map(float, row)) for row in lipschitz)
    state_control_gain = tuple(map(float, gamma))
    opponent = 1 - index
    if beta == 0:
        # The action changes only its own payoff-irrelevant pipeline. The zero
        # row in the state-response loop leaves just the opponent diagonal.
        radius = float(gamma[opponent]) * float(lipschitz[opponent, opponent])
        return FeedbackRegretBound(actor, rho, response_lipschitz, state_control_gain,
                                   radius, (0.0, 0.0), 0.0, 0.0, 0.0, 0.0)

    with np.errstate(over="ignore", invalid="ignore"):
        loop = gamma[:, None] * lipschitz
    if not np.isfinite(loop).all():
        raise ValueError("State-response loop must have finite gains below the small-gain limit")

    diag_x, diag_y = loop[0, 0], loop[1, 1]
    # For a nonnegative 2-by-2 matrix, these conditions are equivalent to r < 1.
    if max(diag_x, diag_y) >= 1:
        raise ValueError("State-response loop must satisfy the strict small-gain condition")
    off_diagonal_product = float(loop[0, 1]) * float(loop[1, 0])
    determinant = (1 - diag_x) * (1 - diag_y) - off_diagonal_product
    if determinant <= 0:
        raise ValueError("State-response loop must satisfy the strict small-gain condition")
    radius = (diag_x + diag_y + math.hypot(diag_x - diag_y, 2 * math.sqrt(off_diagonal_product))) / 2

    # Inverse of I - diag(gamma) L is entrywise nonnegative under the guard.
    inverse = np.array([[1 - diag_y, loop[0, 1]], [loop[1, 0], 1 - diag_x]]) / determinant
    z = inverse[:, index] * gamma[index]
    opponent_action_gap = float(lipschitz[opponent] @ z)
    opponent_pipeline_gap = float(filters[opponent]) * opponent_action_gap
    opponent_action_lipschitz = max(d - min(0, q), max(0, q))
    payoff_gap = (a * float(z[index]) + (d + b) * float(z[opponent])
                  + opponent_action_lipschitz * opponent_action_gap + h * opponent_pipeline_gap)
    upper_gain = (0.5 * (payoff_gap / k)) * (payoff_gap / rho)
    if not all(math.isfinite(v) for v in (radius, opponent_action_gap, opponent_pipeline_gap, payoff_gap, upper_gain)):
        raise ValueError("Feedback regret bound is outside the finite numerical range")
    return FeedbackRegretBound(actor, rho, response_lipschitz,
                               state_control_gain, float(radius), tuple(map(float, z)),
                               opponent_action_gap, opponent_pipeline_gap, payoff_gap, upper_gain)
