"""Stage-output rolling forecasts using only the originally dated oxide KPI."""

from datetime import date
from itertools import product

import numpy as np
import pandas as pd

from weaponized.forecast.origins import vintage_rows
from weaponized.rare_earths.ramps import RampSpec


def period_end(period):
    return pd.Period(period, freq='Q-DEC').end_time.date()


def training_panel(versions, origin):
    grouped = {}
    for row in vintage_rows(versions, origin):
        if row['period_kind'] != 'quarter' or row['value'] is None or date.fromisoformat(row['period_end']) > origin:
            continue
        previous = grouped.get(row['period'])
        if previous is not None and previous['value'] != row['value']:
            raise ValueError(f"Inconsistent visible values for {row['period']}")
        if previous is None or row['info_public_date'] > previous['info_public_date']:
            grouped[row['period']] = row
    return sorted(grouped.values(), key=lambda row: row['period'])


def spec_grid(book):
    """Fixed shape grid. A four-tonne annual scale gives unit quarter output."""
    def span(key):
        row = book[key]
        return np.linspace(row['start'], row['stop'], row['count'])

    speeds = span('speed_grid_per_quarter')
    midpoints = span('logistic_midpoint_grid_quarters')
    exp = [RampSpec(4, kind='exponential', speed_per_quarter=float(speed),
                    initial_age_offset=book['fixed_exponential_initial_age_offset_quarters']) for speed in speeds]
    logistic = [RampSpec(4, kind='logistic', speed_per_quarter=float(speed), logistic_midpoint_quarters=float(mid))
                for speed, mid in product(speeds, midpoints)]
    return {'exponential': (exp, (len(speeds),)), 'logistic': (logistic, (len(speeds), len(midpoints)))}


def hindcast_predictions(ages, values, target_age, shapes):
    x = np.asarray(ages, dtype=float)
    y = np.asarray(values, dtype=float)
    if len(x) < 2 or not np.all(np.diff(x) > 0) or target_age <= x[-1]:
        raise ValueError('A future target and distinct ordered observations are required')
    if not np.all(np.isfinite(y)) or (y < 0).any():
        raise ValueError('Production must be finite and nonnegative')
    slope = (x - x.mean()) @ (y - y.mean()) / np.sum((x - x.mean()) ** 2)
    out = {
        'last_observed': dict(prediction=float(y[-1])),
        'historical_mean_step': dict(prediction=float(y.mean()), fitted_quarterly_scale=float(y.mean())),
        'nonnegative_linear': dict(prediction=max(0.0, y.mean() + (target_age-x.mean())*slope)),
    }
    for method, (specs, grid_shape) in shapes.items():
        basis = np.array([[p.output_capacity(int(age), 0) for age in ages] for p in specs])
        scales = np.maximum(0.0, np.sum(basis * y, axis=1) / np.sum(basis ** 2, axis=1))
        errors = basis * scales[:, None] - y
        best = int(np.argmin(np.sum(errors ** 2, axis=1)))
        location = np.unravel_index(best, grid_shape)
        spec = specs[best]
        out[method] = dict(
            prediction=float(scales[best] * spec.output_capacity(target_age, 0)),
            fitted_quarterly_scale=float(scales[best]), fitted_speed=spec.speed_per_quarter,
            fitted_midpoint=spec.logistic_midpoint_quarters if method == 'logistic' else None,
            shape_touches_grid_boundary=any(i == 0 or i == n-1 for i, n in zip(location, grid_shape, strict=True)),
        )
    return out


def rolling_quarter_hindcast(versions, book):
    freeze = date.fromisoformat(book['information_freeze'])
    released = [row for row in vintage_rows(versions, freeze) if row['period_kind'] == 'quarter' and row['value'] is not None]
    actuals = {}
    for row in sorted(released, key=lambda row: row['info_public_date']):
        actuals.setdefault(row['period'], row)
    first, last = (pd.Period(book[k], freq='Q-DEC') for k in ('first_target_candidate', 'last_target_candidate'))
    grid = spec_grid(book)
    results, audit = [], []
    for target in pd.period_range(first, last):
        origin = (target - 1).end_time.date()
        observed = actuals.get(str(target))
        training = training_panel(versions, origin)
        outcome_public = date.fromisoformat(observed['info_public_date']) if observed else None
        info = dict(target=str(target), origin=origin.isoformat(), n_train=len(training),
                    training_claim_ids='|'.join(row['claim_id'] for row in training),
                    outcome_info_public_date=outcome_public.isoformat() if outcome_public else '')
        if outcome_public is None or not target.end_time.date() <= outcome_public <= freeze:
            audit.append(info | dict(scoreable=False, reason='target_release_unavailable'))
            continue
        if len(training) < book['minimum_contiguous_training_quarters']:
            audit.append(info | dict(scoreable=False, reason='fewer_than_registered_training_quarters'))
            continue
        base = pd.Period(training[0]['period'], freq='Q-DEC').ordinal
        ages = [pd.Period(row['period'], freq='Q-DEC').ordinal-base for row in training]
        if ages != list(range(len(training))) or training[0]['value'] <= 0:
            audit.append(info | dict(scoreable=False, reason='incomplete_or_unanchored_observed_production_path'))
            continue
        audit.append(info | dict(scoreable=True, reason='eligible_common_support'))
        target_age = target.ordinal-base
        forecasts = hindcast_predictions(ages, [row['value'] for row in training], target_age, grid)
        if list(forecasts) != book['methods']:
            raise ValueError('Unregistered forecast methods')
        for method, forecast in forecasts.items():
            error = forecast['prediction'] - observed['value']
            results.append(info | dict(
                method=method, target_claim_id=observed['claim_id'], actual=observed['value'],
                max_training_public_date=max(row['info_public_date'] for row in training),
                last_training_period=training[-1]['period'], quarters_from_last_training=target_age-ages[-1],
                error=error, abs_error=abs(error), square_error=error**2,
            ) | forecast)
    return results, audit
