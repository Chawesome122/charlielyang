"""Release-aware methods for a small reported-output forecasting exercise."""

from collections import defaultdict
from fractions import Fraction
from math import ceil, isfinite
from statistics import mean

import numpy as np

from weaponized.forecast.scoring import crps_ensemble


METHODS = ("last_published", "history_mean", "linear_trend", "equal_weight")
LEVELS = (0.50, 0.80, 0.95)


def select_training(observations, origin, target, quarter_index):
    """Use the latest visible version of each completed production quarter."""
    visible = defaultdict(list)
    for row in observations:
        if row["period_end"] <= origin and row["public_date"] <= origin and row["period_end"] < target:
            visible[quarter_index(row["period_end"])].append(row)
    result = {}
    for period, candidates in sorted(visible.items()):
        latest = max(row["public_date"] for row in candidates)
        versions = [row for row in candidates if row["public_date"] == latest]
        if len({row["value"] for row in versions}) != 1:
            raise ValueError("Disagreeing output values in the same release-day vintage")
        result[period] = min(versions, key=lambda row: row["claim_id"])
    return result


def point_predictions(training, target_index):
    """OLS fits completed vintages in calendar-quarter indices; clip negative output."""
    periods = list(training)
    if len(periods) < 4 or periods != sorted(periods) or target_index <= periods[-1]:
        raise ValueError("Four ordered training quarters and a later output target are required")
    values = [training[period]["value"] for period in periods]
    x = np.asarray(periods, dtype=float) - periods[-1]
    y = np.asarray(values, dtype=float)
    if not np.all(np.isfinite(y)) or np.any(y < 0) or values[-1] <= 0:
        raise ValueError("Nonnegative values and a positive last known scale are required")
    slope = np.dot(x - x.mean(), y - y.mean()) / np.sum((x - x.mean()) ** 2)
    prediction = float(y.mean() + slope * (target_index - periods[-1] - x.mean()))
    core = dict(last_published=values[-1], history_mean=mean(values), linear_trend=max(0., prediction))
    return core | {"equal_weight": mean(core.values())}


def calibration_blocks(forecast, all_forecasts, issuers):
    """Prior-as-issued signed residuals, keyed by complete calendar target blocks."""
    known = defaultdict(dict)
    for row in all_forecasts:
        if (row["target_end"] < forecast["target_end"] and row["method"] == forecast["method"]
                and row["target_public_date"] <= forecast["origin"] and row["issuer"] in issuers):
            if row["issuer"] in known[row["target_end"]]:
                raise ValueError("The same issuer and target appears twice in a calibration block")
            known[row["target_end"]][row["issuer"]] = row
    return {
        target: [block[issuer] for issuer in issuers]
        for target, block in sorted(known.items())
        if set(block) == set(issuers)
    }


def rank_interval(center, scale, absolute_errors, level):
    """Finite-rank envelope with an explicit unbounded upper tail if k exceeds n.

    No marginal coverage theorem applies to the observed dependent replay.
    """
    scores = sorted(absolute_errors)
    if (not 0 < level < 1 or not isfinite(center) or center < 0 or not isfinite(scale) or scale <= 0
            or any(not isfinite(score) or score < 0 for score in scores)):
        raise ValueError("Invalid level, prediction, scale or absolute errors")
    rank = ceil((len(scores) + 1) * Fraction(str(level)))
    if rank > len(scores):
        return 0., None, rank
    radius = scale * scores[rank - 1]
    return max(0., center - radius), center + radius, rank


def interval_score(low, high, actual, level):
    if not 0 < level < 1 or not 0 <= low <= high or actual < 0:
        raise ValueError("Invalid interval, level or outcome")
    return (high - low) + 2. / (1. - level) * (max(0., low - actual) + max(0., actual - high))


def distribution_scores(center, scale, actual, blocks):
    """Draw equal-weight, standardized signed errors from equally sized blocks."""
    errors = [row["scaled_error"] for block in blocks.values() for row in block]
    if not errors:
        return None, None
    draws = np.maximum(0., center + scale * np.asarray(errors))
    return crps_ensemble(draws, actual), len(draws)
