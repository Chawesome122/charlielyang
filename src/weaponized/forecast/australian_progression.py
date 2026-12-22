"""Fixed-roster administrative estimands and compact retrospective logit fits."""

from dataclasses import dataclass

import numpy as np
from scipy.special import expit, logit


@dataclass(frozen=True)
class RidgeFit:
    coefficients: np.ndarray
    max_gradient: float


def fit_logit(design, outcome, penalty=4.0):
    """Solve a ridge-penalized binary logit with an unpenalized intercept."""
    x = np.asarray(design, dtype=float)
    y = np.asarray(outcome, dtype=float)
    if x.ndim != 2 or len(x) != len(y) or not 0 < y.sum() < len(y) or penalty < 0:
        raise ValueError("Need two outcome levels, conformable predictors, and a nonnegative penalty")
    weights = np.full(x.shape[1], penalty)
    weights[0] = 0
    b = np.zeros(x.shape[1])
    b[0] = logit(y.mean())

    def objective(coef):
        eta = x @ coef
        return np.sum(np.logaddexp(0, eta) - y * eta) + 0.5 * np.dot(weights, coef**2)

    for _ in range(100):
        p = expit(x @ b)
        grad = x.T @ (p - y) + weights * b
        remainder = np.max(abs(grad))
        if remainder < 1e-8:
            return RidgeFit(b, float(remainder))
        hessian = x.T @ ((p * (1 - p))[:, None] * x) + np.diag(weights)
        delta = np.linalg.solve(hessian, grad)
        old = objective(b)
        scale = 1.0
        for _ in range(30):
            proposal = b - scale * delta
            if objective(proposal) <= old + 1e-13:
                b = proposal
                break
            scale *= 0.5
        else:
            raise ArithmeticError("Ridge Newton step did not improve the objective")
    raise ArithmeticError("Ridge solution did not converge")


def score_binary(outcomes, probabilities):
    p = np.clip(probabilities, 1e-12, 1 - 1e-12)
    y = np.asarray(outcomes)
    return dict(brier=np.mean((p-y)**2), log_score=-np.mean(y*np.log(p)+(1-y)*np.log1p(-p)))


def grouped_folds(groups, outcome, count=5):
    """Assign intact reported-sponsor labels and balance sparse events by fold."""
    grouped = {}
    for idx, group in enumerate(groups):
        grouped.setdefault(group, []).append(idx)
    y = np.asarray(outcome)
    folds = np.empty(len(groups), dtype=int)
    counts = np.zeros((count, 2), dtype=int)
    target = np.maximum(np.array([y.sum(), len(y)-y.sum()]) / count, 1)
    classes = {}
    for group, idx in grouped.items():
        positive = int(sum(y[idx]))
        classes[group] = np.array([positive, len(idx)-positive])
    ordered = sorted(grouped, key=lambda key: (-max(classes[key] / target), -len(grouped[key]), key))
    for group in ordered:
        idx = grouped[group]
        added = classes[group]
        increments = np.sum((2 * counts * added + added**2) / target**2, axis=1)
        fold = min(range(count), key=lambda f: (increments[f], counts[f].sum(), f))
        folds[idx] = fold
        counts[fold] += added
    if len(np.unique(folds)) != count:
        raise ValueError("Too few distinct sponsor groups for the requested folds")
    return folds


def cross_validate(design, outcome, groups, penalty):
    x, y = np.asarray(design), np.asarray(outcome)
    fold_indices = grouped_folds(groups, y)
    predictions = np.empty(len(y))
    for fold in np.unique(fold_indices):
        train = fold_indices != fold
        fit = fit_logit(x[train], y[train], penalty)
        predictions[~train] = expit(x[~train] @ fit.coefficients)
    sizes = np.bincount(fold_indices)
    events = np.bincount(fold_indices, weights=y)
    return score_binary(y, predictions) | dict(
        min_fold_size=int(sizes.min()), max_fold_size=int(sizes.max()),
        min_fold_events=int(events.min()), max_fold_events=int(events.max()),
    )


def bootstrap_coefficients(design, outcome, groups, penalty, draws=300, seed=89216):
    """Resample reported-sponsor labels with all their project rows."""
    group_to_rows = {}
    for idx, group in enumerate(groups):
        group_to_rows.setdefault(group, []).append(idx)
    rng = np.random.default_rng(seed)
    samples = []
    values = [np.array(group_to_rows[key]) for key in sorted(group_to_rows)]
    x, y = np.asarray(design), np.asarray(outcome)
    for _ in range(draws):
        draw = np.concatenate([values[i] for i in rng.integers(len(values), size=len(values))])
        if np.unique(y[draw]).size == 2:
            samples.append(fit_logit(x[draw], y[draw], penalty).coefficients)
    if not samples:
        raise ValueError("No bootstrap draw contained both outcome levels")
    interval = np.quantile(samples, [.025, .975], axis=0)
    return interval, len(samples), len(values)


def identified_bounds(n, positives, unknown):
    """Sharp count bounds when each missing binary endpoint is unrestricted."""
    if not 0 <= positives <= n or not 0 <= unknown <= n-positives or n == 0:
        raise ValueError("Invalid fixed-roster counts")
    return positives/n, (positives+unknown)/n


def odds_shift_sensitivity(positives, n, missing_predictions, odds_factor):
    """Anchor observed endpoint counts and shift only the unresolved cases."""
    if not np.isfinite(odds_factor) or odds_factor <= 0:
        raise ValueError("A positive finite odds factor is required")
    p = np.asarray(missing_predictions)
    return float((positives + sum(expit(logit(p)+np.log(odds_factor)))) / n)


def nested_probabilities(completed, partial_given_incomplete, lower_given_no_advance,
                         committed, announced, odds_factor=1.):
    """Completed, partial advance, same, lower. Use an odds tilt for both advance logits."""
    if not np.isfinite(odds_factor) or odds_factor <= 0:
        raise ValueError("Invalid selection tilt")

    def tilt(p):
        return odds_factor * p / (1 + (odds_factor-1)*p)

    p, a, d = (np.asarray(v, dtype=float) for v in (completed, partial_given_incomplete, lower_given_no_advance))
    if not all(np.all(np.isfinite(v) & (v >= 0) & (v <= 1)) for v in (p, a, d)):
        raise ValueError("Invalid conditional probabilities")
    p = tilt(p)
    partial = (1-p)*np.where(committed, 0., tilt(a))
    remaining = (1-p)-partial
    down = remaining*np.where(announced, 0., d)
    return np.column_stack((p, partial, remaining-down, down))
