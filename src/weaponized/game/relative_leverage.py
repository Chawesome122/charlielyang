"""Scale-free comparisons of reciprocal gross-leverage persistence."""

import math


def settled_retention(plateau, rate, t):
    """Vulnerability relative to its initial value at a settled pipeline."""
    return 1 + (1 - plateau) * math.expm1(-rate * t)


def settled_ranking(plateau_1, rate_1, plateau_2, rate_2):
    """Order normalized leverage losses for two deteriorating settled paths."""
    if not (0 <= plateau_1 < 1 and 0 <= plateau_2 < 1 and min(rate_1, rate_2) > 0):
        raise ValueError("Positive rates and eroding normalized-leverage paths are required")
    initial_loss_1 = rate_1 * (1 - plateau_1)
    initial_loss_2 = rate_2 * (1 - plateau_2)
    derivative_gap = initial_loss_2 - initial_loss_1
    plateau_gap = plateau_1 - plateau_2
    if derivative_gap * plateau_gap < 0:
        return "one_crossing"
    if derivative_gap == 0 and plateau_gap == 0:
        return "identical"
    return "first_at_least_second" if max(derivative_gap, plateau_gap) > 0 else "first_at_most_second"


def discounted_retention(plateau, rate, discount):
    """Own initial-normalized leverage averaged at an exponential horizon."""
    if min(rate, discount) <= 0:
        raise ValueError("Positive average-horizon and convergence rates are required")
    return 1 - (1 - plateau) * rate / (discount + rate)


def delayed_activation_bound(growth, depreciation, beta, adjustment, jump, delay_years, initial_vulnerability):
    """Uniform difference in normalized vulnerability across onset schedules."""
    if not (min(growth, adjustment, initial_vulnerability) > 0 and depreciation >= 0
            and 0 <= jump <= 1 and delay_years >= 0):
        raise ValueError("Invalid delayed activation inputs")
    damping = growth * math.exp(min(beta, 0)) + depreciation
    pipeline_gap = jump * -math.expm1(-adjustment * delay_years)
    rate_gap = growth * abs(beta) * math.exp(max(beta, 0)) * pipeline_gap
    return rate_gap * max(1., depreciation / (initial_vulnerability * damping)) / damping


def zero_response_feedback_retention(own_now, rival_now, own_initial, rival_initial, own_loading,
                                    rival_loading, rival_own_cost, interaction):
    """Closed form for the interior zero-beta stage-equilibrium retention."""
    scaled_own = rival_own_cost * own_loading
    scaled_rival = interaction * rival_loading
    current = scaled_own * own_now + scaled_rival * rival_now
    initial = scaled_own * own_initial + scaled_rival * rival_initial
    if own_initial <= 0 or initial <= 0 or current < 0:
        raise ValueError("Requires positive initial leverage and an interior branch")
    return (own_now / own_initial) * (current / initial)


def bounded_month_slice(mass, included_days, month_days, daily_cap=None):
    """Sharp continuous mass range given a monthly total and optional peak/mean limit."""
    if not 0 <= included_days <= month_days or month_days < 1 or mass < 0:
        raise ValueError("Invalid monthly mass or reporting window")
    if daily_cap is not None and daily_cap < 1:
        raise ValueError("Daily peak cap must permit the monthly mean")
    if included_days == 0:
        return 0, 0
    if included_days == month_days:
        return mass, mass
    if daily_cap is None:
        return 0, mass
    return (mass * max(0, month_days - daily_cap * (month_days - included_days)) / month_days,
            mass * min(month_days, daily_cap * included_days) / month_days)


def relative_margin_bounds(first_before, first_after, second_before, second_after):
    """Ratio ranges and threshold for a relative conversion-factor change.

    The two measures are normalized separately. Positive effective weights can
    change through time. First retention is necessarily smaller if its weight
    growth relative to the second is strictly below the returned threshold.
    """
    for lower, upper in (first_before, first_after, second_before, second_after):
        if not 0 <= lower <= upper:
            raise ValueError("Expected a nonnegative ordered support")
    if min(first_before[0], second_before[0], first_after[1]) <= 0:
        raise ValueError("Missing positive normalizer or positive first upper endpoint")
    first = first_after[0] / first_before[1], first_after[1] / first_before[0]
    second = second_after[0] / second_before[1], second_after[1] / second_before[0]
    return first, second, second[0] / first[1]
