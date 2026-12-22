"""Conditional intertemporal envelopes for a single grade-matched magnet bundle."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix


@dataclass(frozen=True)
class CapacityPath:
    """Receipts are recovered element tonnes or separate finished-magnet tonnes."""

    recovered_receipts: np.ndarray
    requirement_per_tonne: np.ndarray
    plant_cap: np.ndarray
    direct_arrivals: np.ndarray
    demand: np.ndarray
    element_stock_cap: np.ndarray
    finished_stock_cap: float

    def __post_init__(self):
        periods, elements = self.recovered_receipts.shape
        if not periods or not elements:
            raise ValueError("The path needs nonempty period and element sets")
        for array, size in (
            (self.requirement_per_tonne, elements),
            (self.plant_cap, periods),
            (self.direct_arrivals, periods),
            (self.demand, periods),
            (self.element_stock_cap, elements),
        ):
            if array.shape != (size,):
                raise ValueError("Mismatched period or element dimensions")
        quantities = np.r_[self.recovered_receipts.ravel(), self.requirement_per_tonne,
                           self.plant_cap, self.direct_arrivals, self.demand,
                           self.element_stock_cap, self.finished_stock_cap]
        if not np.isfinite(quantities).all() or min(quantities) < 0 or min(self.demand) <= 0:
            raise ValueError("All quantities need finite nonnegative values and positive demand")
        if not 0 < self.requirement_per_tonne.sum() <= 1:
            raise ValueError("The registered bundle needs positive element content below unit mass")


@dataclass(frozen=True)
class SolvedPath:
    level: float
    produced: np.ndarray
    direct_used: np.ndarray
    delivered: np.ndarray
    finished_stock: np.ndarray
    element_stock: np.ndarray
    unused_element: np.ndarray


def qualification_receipts(schedule, release_period, keep_stock, stock_cap):
    """Gate early oxide receipts with a finite holding cap, zero opening stock.

    Queued receipts join new receipts in the first qualified period. Later
    unspent recovered elements are handled by the delivery model.
    """
    source = np.asarray(schedule, dtype=float)
    if (source.ndim != 1 or not source.size or not np.isfinite(source).all() or min(source) < 0
            or not isinstance(release_period, (int, np.integer)) or release_period < 0
            or not np.isfinite(stock_cap) or stock_cap < 0):
        raise ValueError("Invalid replacement schedule or qualification gate")
    ready = np.zeros_like(source)
    if release_period < len(source):
        ready[release_period:] = source[release_period:]
        if keep_stock:
            ready[release_period] += min(sum(source[:release_period]), stock_cap)
    return ready


def solve_service(path, *, eligible_share=0., window=None, required_service=None):
    """Maximize one common service floor or minimize the needed arrival multiplier.

    The inverse diagnostic may exceed one. Such a number signifies infeasibility
    using the observed basket. It is never interpreted as physical access.
    """
    n, elements = path.recovered_receipts.shape
    window = tuple(range(n)) if window is None else tuple(window)
    if (not window or not all(isinstance(t, (int, np.integer)) for t in window)
            or min(window) < 0 or max(window) >= n or len(set(window)) != len(window)):
        raise ValueError("Target window must be a nonempty set of periods in the model")
    if not 0 <= eligible_share <= 1 or (required_service is not None and not 0 <= required_service <= 1):
        raise ValueError("Shares and targets must lie in [0,1]")
    inverse = required_service is not None
    # In each period use production, admitted direct receipt, delivery, finished
    # closing stock and one closing inventory per element. The last variable is
    # the common service fraction (or the minimum arrival multiplier).
    block = 4 + elements
    total_vars = block * n + 1
    level = total_vars - 1
    objective = np.zeros(total_vars)
    objective[level] = 1 if inverse else -1
    upper = lil_matrix((n * elements + (n if inverse else 0) + len(window), total_vars))
    rhs_upper = np.zeros(upper.shape[0])
    equal = lil_matrix((n, total_vars))
    rhs_equal = np.zeros(n)
    bounds = []
    for t in range(n):
        j = t * block
        bounds.extend([
            (0, path.plant_cap[t]),
            (0, None if inverse else eligible_share * path.direct_arrivals[t]),
            (0, path.demand[t]),
            (0, path.finished_stock_cap),
            *((0, limit) for limit in path.element_stock_cap),
        ])
        equal[t, j:j + 4] = [1, 1, -1, -1]
        if t:
            equal[t, j - block + 3] = 1
        for e in range(elements):
            k = t * elements + e
            upper[k, j] = path.requirement_per_tonne[e]
            upper[k, j + 4 + e] = 1
            if t:
                upper[k, j - block + 4 + e] = -1
            rhs_upper[k] = path.recovered_receipts[t, e]
        if inverse:
            k = n * elements + t
            upper[k, j + 1] = 1
            upper[k, level] = -path.direct_arrivals[t]
    offset = n * (elements + int(inverse))
    for count, t in enumerate(window):
        k = offset + count
        upper[k, t * block + 2] = -1
        if inverse:
            rhs_upper[k] = -required_service * path.demand[t]
        else:
            upper[k, level] = path.demand[t]
    bounds.append((0, None if inverse else 1))
    constraints = dict(A_ub=upper.tocsr(), b_ub=rhs_upper,
                       A_eq=equal.tocsr(), b_eq=rhs_equal, bounds=bounds, method="highs")
    result = linprog(objective, **constraints)
    if not result.success:
        if inverse and result.status == 2:
            return None
        raise ArithmeticError(f"Service LP failed: {result.message}")
    # Prefer the least use of direct imports at the same primary optimum.
    # Removing surplus deliveries and terminal stock is feasible by reducing
    # nonnegative upstream flows. Outside the target window the witness makes
    # no service commitment. A zero there says nothing about actual access.
    primary = max(0., float(result.x[-1]))
    bounds[-1] = (primary, primary)
    target = required_service if inverse else primary
    for t in range(n):
        service = target * path.demand[t] if t in window else 0.
        bounds[t * block + 2] = (service, service)
    bounds[(n - 1) * block + 3] = (0., 0.)
    objective[:] = 0.
    objective[1:level:block] = 1.
    result = linprog(objective, **constraints)
    if not result.success:
        raise ArithmeticError(f"Import minimization failed: {result.message}")
    if min(result.slack.min(), result.lower.residual.min(), result.upper.residual.min()) < -1e-7:
        raise ArithmeticError("A service target, capacity, inventory or admission limit was violated")
    profiles = result.x[:-1].reshape(n, block)
    production, direct, delivered, finished = profiles[:, :4].T
    element_stock = profiles[:, 4:]
    opening_elements = np.vstack([np.zeros(elements), element_stock[:-1]])
    unused_elements = path.recovered_receipts + opening_elements - production[:, None] * path.requirement_per_tonne - element_stock
    opening_finished = np.r_[0., finished[:-1]]
    if (min(unused_elements.ravel()) < -1e-7
            or np.max(abs(production + direct + opening_finished - delivered - finished)) > 1e-7):
        raise ArithmeticError("Extraction did not conserve registered stocks")
    return SolvedPath(primary, production, direct, delivered, finished,
                      element_stock, np.maximum(0, unused_elements))


def two_period_service(production, demand, masses, allowed, share):
    """Sharp no-storage upper floor with uncertain timing, checked by flow LP.

    A source can allocate its mass to either allowed period. Surplus can stay
    unused. The only cuts are the two singleton windows and their union.
    """
    production, demand, masses = (np.asarray(q, dtype=float) for q in (production, demand, masses))
    allowed = np.asarray(allowed, dtype=bool)
    if (production.shape != (2,) or demand.shape != (2,) or masses.ndim != 1
            or allowed.shape != (len(masses), 2) or not 0 <= share <= 1 or min(demand) <= 0
            or not np.isfinite(np.r_[production, demand, masses]).all() or min(np.r_[production, masses]) < 0):
        raise ValueError("Invalid two-period arrivals, caps or demand")
    limits = [1.]
    for periods in ([0], [1], [0, 1]):
        available = masses[allowed[:, periods].any(axis=1)].sum()
        limits.append((production[periods].sum() + share * available) / demand[periods].sum())
    # Each allowed origin-to-quarter quantity carries one shared origin budget.
    count = len(masses)
    matrix = np.zeros((count + 2, 2 * count + 1))
    bounds = []
    for i, row in enumerate(allowed):
        for t in range(2):
            matrix[i, 2 * i + t] = 1.
            matrix[count + t, 2 * i + t] = -share
            bounds.append((0., None if row[t] else 0.))
    matrix[count:, -1] = demand
    fit = linprog(np.r_[np.zeros(2 * count), -1.], A_ub=matrix, b_ub=np.r_[masses, production],
                  bounds=bounds + [(0., 1.)], method="highs")
    if not fit.success or abs(-fit.fun - min(limits)) > 1e-8:
        raise ArithmeticError("Two-period origin-mass LP and cut bound disagree")
    return tuple(limits)


def relaxed_mix_bound(light, heavy, low_light, high_light, high_dy):
    """Annual ceiling when the buyer could choose either reference grade.

    Each high-grade tonne saves low_light - high_light of the scarce light
    input. Spend at most the independent Dy cut, then issue the rest as low
    grade. No substitution between Nd/Pr and Dy is allowed.
    """
    if (not np.isfinite([light, heavy, low_light, high_light, high_dy]).all()
            or min(light, heavy) < 0 or not 0 < high_light < low_light <= 1 or not 0 < high_dy <= 1 - high_light):
        raise ValueError("Invalid reference grade or annual budget")
    high_t = min(heavy / high_dy, light / high_light)
    upper = (light + (low_light - high_light) * high_t) / low_light
    result = linprog([-1., -1.], A_ub=[[low_light, high_light], [0., high_dy]],
                     b_ub=[light, heavy], method="highs")
    if not result.success or abs(-result.fun - upper) > 1e-7:
        raise ArithmeticError("Relaxed grade LP and joint analytic cut disagree")
    return upper, high_t
