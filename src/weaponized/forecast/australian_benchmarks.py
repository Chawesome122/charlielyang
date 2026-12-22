"""Does administrative stage predict completion beyond the printed target date?"""

from itertools import product
from math import comb

import numpy as np
from scipy.special import expit

from .australian_progression import fit_logit


def target_group(printed):
    """Three groups fixed by the baseline record alone."""
    if printed.isdigit() and 2000 <= int(printed) <= 2099:
        return "due" if int(printed) <= 2025 else "later"
    return "inexact"


def losses(y, p):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return (p - y)**2, -(y * np.log(p) + (1 - y) * np.log1p(-p))


def held_out(design, y, folds, penalty):
    """Out-of-fold predictions. An intercept-only design gives training means."""
    x, y = np.asarray(design, float), np.asarray(y, float)
    p = np.empty(len(y))
    for f in np.unique(folds):
        train = folds != f
        if x.shape[1] == 1 or not 0 < y[train].sum() < train.sum():
            p[~train] = y[train].mean()
        else:
            p[~train] = expit(x[~train] @ fit_logit(x[train], y[train], penalty).coefficients)
    return p


def sponsor_partitions(groups, count, repeats, seed):
    """Outcome-blind random partitions of intact sponsor labels."""
    unique, index = np.unique(np.asarray(groups), return_inverse=True)
    rng = np.random.default_rng(seed)
    return [(rng.permutation(len(unique)) % count)[index] for _ in range(repeats)]


def cluster_interval(values, groups, draws, seed):
    """Sponsor-resampled percentile range for a mean paired loss difference."""
    unique, index = np.unique(np.asarray(groups), return_inverse=True)
    sums, sizes = np.bincount(index, weights=values), np.bincount(index)
    pick = np.random.default_rng(seed).integers(len(unique), size=(draws, len(unique)))
    return np.quantile(sums[pick].sum(1) / sizes[pick].sum(1), [.025, .975])


def stratified_exact(tables):
    """Exact conditional test of a common odds ratio of one.

    Each table is (events in A, n in A, events in B, n in B). Given stratum
    margins, events in A are independent hypergeometrics under the null.
    """
    pmf = {0: 1.0}
    for a, n1, b, n2 in tables:
        m = a + b
        total = comb(n1 + n2, m)
        step = {k: comb(n1, k) * comb(n2, m - k) / total for k in range(max(0, m - n2), min(n1, m) + 1)}
        new = {}
        for (i, p), (k, q) in product(pmf.items(), step.items()):
            new[i + k] = new.get(i + k, 0) + p * q
        pmf = new
    seen = sum(t[0] for t in tables)
    upper = sum(p for k, p in pmf.items() if k >= seen)
    two = sum(p for p in pmf.values() if p <= pmf[seen] * (1 + 1e-9))
    return min(1., upper), min(1., two)


def mantel_haenszel(tables):
    """Common odds ratio and risk difference, pooled over nondegenerate strata."""
    num = den = rd = weight = 0.
    for a, n1, b, n2 in tables:
        n = n1 + n2
        if min(n1, n2) == 0:
            continue
        num += a * (n2 - b) / n
        den += b * (n1 - a) / n
        rd += (a * n2 - b * n1) / n
        weight += n1 * n2 / n
    return num / den if den else float("inf"), rd / weight


def composition_split(rate_a, share_a, rate_b, share_b):
    """Kitagawa split of a rate gap into target composition and within-target gaps."""
    composition = sum((share_a[g] - share_b[g]) * (rate_a[g] + rate_b[g]) / 2 for g in share_a)
    within = sum((rate_a[g] - rate_b[g]) * (share_a[g] + share_b[g]) / 2 for g in share_a)
    return composition, within


def loss_gap_bounds(y_known, p_known, q_known, p_missing, q_missing):
    """Mean Brier(p) - Brier(q) over every assignment of missing outcomes.

    Predictions stay fixed. Each missing term is linear in its binary outcome,
    so its extremes are attained at zero or one.
    """
    known = np.sum((p_known - y_known)**2 - (q_known - y_known)**2)
    ends = np.array([(p_missing - y)**2 - (q_missing - y)**2 for y in (0, 1)]).reshape(2, -1)
    n = len(y_known) + len(p_missing)
    return (known + ends.min(0).sum()) / n, (known + ends.max(0).sum()) / n


def rank_accuracy(y, p):
    """Probability that an event outranks a nonevent, ties counted as half."""
    a, b = p[y == 1], p[y == 0]
    return float(np.mean((a[:, None] > b) + .5 * (a[:, None] == b)))
