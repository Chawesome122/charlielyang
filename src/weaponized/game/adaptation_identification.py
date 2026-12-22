"""What retained leverage can and cannot reveal about the adaptation response."""

import math


def fixed_action_path(g, delta, beta, action, start, t):
    """Capability at a constant action with a settled pipeline."""
    grow = g * math.exp(beta * action)
    rate = grow + delta
    rest = grow / rate
    return rest + (start - rest) * math.exp(-rate * t)


def equivalent_growth(g, beta, action, other_beta):
    """Baseline growth that gives the same path under another response at this action."""
    return g * math.exp((beta - other_beta) * action)


def response_from_two_actions(total_rate_1, total_rate_2, delta, action_1, action_2):
    """Recover the response from decay rates at two known constant actions."""
    if action_1 == action_2:
        raise ValueError("One action level leaves the response unidentified")
    if min(total_rate_1, total_rate_2) <= delta:
        raise ValueError("Each rate must exceed depreciation")
    return math.log((total_rate_1 - delta) / (total_rate_2 - delta)) / (action_1 - action_2)


def adaptation_part(kept_without, kept_with):
    """Share of observed erosion that disappears when the response is zero."""
    return (kept_without - kept_with) / (1 - kept_with)
