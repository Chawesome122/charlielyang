"""Sufficient global exponential stability of the instantaneous stage policy."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit

from .feedback_regret import _stage_lipschitz
from .leverage_reversals import zero_adaptation_feedback
from .primitives import GameParameters


@dataclass(frozen=True)
class StabilityCertificate:
    radius: float
    decay_per_year: float | None
    stationary_state: tuple[float, ...] | None


def certify_stage_feedback_stability(p: GameParameters) -> StabilityCertificate:
    """Certify a policy's dynamics. Unilateral optimality is a separate test."""
    lipschitz = _stage_lipschitz(p)
    growth = np.array([p.g_c, p.g_u])
    depreciation = np.array([p.delta_c, p.delta_u])
    beta = np.array([p.beta_c, p.beta_u])
    kappa = np.array([p.kappa_c, p.kappa_u])
    initial_log_odds = np.log(growth) - np.log(depreciation, where=depreciation > 0, out=np.full(2, -np.inf))
    final_log_odds = initial_log_odds + beta
    peak = np.clip(0, np.minimum(initial_log_odds, final_log_odds), np.maximum(initial_log_odds, final_log_odds))
    target_slope = abs(beta) * expit(peak) * expit(-peak)
    min_rate = growth * np.exp(np.minimum(beta, 0)) + depreciation
    if min(min_rate) <= 0 or not np.isfinite(min_rate).all():
        raise ValueError("The capability rates need a positive finite lower bound")

    def radius(alpha):
        gains = target_slope * (min_rate / (min_rate - alpha)) * (kappa / (kappa - alpha))
        return float(max(abs(np.linalg.eigvals(gains[:, None] * lipschitz))))

    dc_radius = radius(0)
    if dc_radius >= 1:
        return StabilityCertificate(dc_radius, None, None)

    pole = float(min(min(min_rate), min(kappa)))
    interior = np.nextafter(pole, 0)
    boundary = brentq(lambda alpha: radius(alpha) - 1, 0, interior) if radius(interior) > 1 else pole
    decay = boundary / 2
    if decay <= 0 or radius(decay) >= 1:
        raise ArithmeticError("The numerical rate did not satisfy the strict matrix inequality")

    policy = zero_adaptation_feedback(p.with_updates(beta_c=0, beta_u=0))
    state = np.full(4, .5)
    for _ in range(10_000):
        action = policy(state)
        updated = np.r_[expit(initial_log_odds + beta * action), action]
        if max(abs(updated - state)) < 2e-13:
            return StabilityCertificate(dc_radius, float(decay), tuple(map(float, updated)))
        state = updated
    raise ArithmeticError("Stationary iteration exceeded the computation budget")
