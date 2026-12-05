"""Analytical results for distinct restrictions of the original reciprocal game."""

import math

import numpy as np
from scipy.optimize import brentq

from .active_set import solve_stage_nash


def zero_adaptation_feedback(p):
    """Return the verified stationary Markov-perfect policy at exactly zero beta.

    The global best-response verification uses autonomy of x and y and the
    fact that the opponent's policy ignores the pipeline a deviator controls.
    A contraction secures a unique action pair for this class of policies.
    """
    if p.beta_c != 0 or p.beta_u != 0:
        raise ValueError("Exact zero induced adaptation on both sides is required")
    if abs((p.q_u / p.k_u) * (p.q_c / p.k_c)) >= 1:
        raise ValueError("The stage best-response composition needs a strict contraction")

    def policy(state):
        x, y, _, _ = state
        solutions = solve_stage_nash(p.a_u * (1 - x), p.a_c * (1 - y),
                                     p.k_u, p.k_c, p.q_u, p.q_c)
        if len(solutions) != 1 or solutions[0].continuum_endpoints is not None:
            raise ArithmeticError("The numerical stage selector must recover the unique action pair")
        selected = solutions[0]
        return np.array([selected.u, selected.c])

    return policy


def zero_adaptation_limits(p):
    """Autonomous capability/resilience limits under exactly zero beta."""
    if p.beta_c != 0 or p.beta_u != 0:
        raise ValueError("Exact zero induced adaptation on both sides is required")
    growth = np.array([p.g_c, p.g_u])
    decay = growth + np.array([p.delta_c, p.delta_u])
    return growth / decay, decay


def own_parameters(player, p):
    """Return the actor's payoff primitives and the target's response primitives."""
    if player == "US":
        return p.a_u, p.k_u, p.q_u, p.rho_u, p.g_c, p.delta_c, p.kappa_c
    if player == "China":
        return p.a_c, p.k_c, p.q_c, p.rho_c, p.g_u, p.delta_u, p.kappa_u
    raise ValueError("Actor must be US or China")


def zero_adaptation_constant_deviation(p, player, target_state, own_constant, opponent_constant):
    """Exact unrestricted time-varying unilateral gain against a fixed constant.

    Valid when both endpoints of the unconstrained time-varying best response
    are inside the action interval. Gross utility units retain scenario scale.
    """
    zero_adaptation_limits(p)
    if not all(0 <= value <= 1 for value in (target_state, own_constant, opponent_constant)):
        raise ValueError("States and constant actions must be within the unit interval")
    a, k, q, rho, g, delta, _ = own_parameters(player, p)
    rate = g + delta
    steady = g / rate
    late_action = (a * (1 - steady) + q * opponent_constant) / k
    transient = a * (steady - target_state) / k
    early_action = late_action + transient
    if not all(0 <= action <= 1 for action in (early_action, late_action)):
        raise ValueError("Exact deviation gain formula requires an unclipped best-response path")
    mean_action = late_action + transient * rho / (rho + rate)
    discounted_variance = transient**2 * rate**2 / ((rho + 2 * rate) * (rho + rate)**2)
    return dict(early_action=early_action, late_action=late_action, rate=rate,
                optimal_constant=mean_action,
                unrestricted_gain=k / 2 * (discounted_variance + (mean_action - own_constant)**2 / rho))


def long_run_leverage(control, *, a, g, delta, beta):
    """Gross coercive flow in the fixed-policy limit, in scenario utility per year."""
    if not (0 <= control <= 1 and a >= 0 and g > 0 and delta >= 0):
        raise ValueError("Invalid leverage or target-response primitives")
    return a * control * delta / (g * math.exp(beta * control) + delta)


def permanent_increase_reversal_beta(lower, higher, *, g, delta):
    """Unique positive beta where distinct positive controls tie in the limit."""
    if not (0 < lower < higher <= 1 and g > 0 and delta > 0):
        raise ValueError("Degenerate controls or zero steady vulnerability lack this threshold")

    def difference(beta):
        # Multiply the level comparison by exp(-beta*higher) for stable evaluation.
        return (lower - higher * math.exp(-beta * (higher - lower))
                - (higher - lower) * (delta / g) * math.exp(-beta * higher))

    upper = 1.0
    while difference(upper) <= 0:
        upper *= 2
    return float(brentq(difference, 0.0, upper, xtol=1e-12))


def after_pulse_state_gap_bound(elapsed, state_gap, pipeline_gap, *, g, delta, beta, kappa):
    """Uniform analytic bound after the policy paths return to the same control."""
    if not (elapsed >= 0 and g > 0 and delta >= 0 and kappa > 0):
        raise ValueError("Invalid elapsed time or response primitives")
    slow_rate = g * math.exp(min(0, beta)) + delta
    fast_rate = g * math.exp(max(0, beta))
    gap_between_rates = abs(slow_rate - kappa)
    convolution = elapsed if gap_between_rates == 0 else -math.expm1(-gap_between_rates * elapsed) / gap_between_rates
    return (abs(state_gap) * math.exp(-slow_rate * elapsed)
            + abs(beta) * fast_rate * abs(pipeline_gap) * math.exp(-min(slow_rate, kappa) * elapsed) * convolution)
