"""Nested, conditional magnet bounds from separated products to delivery."""

from dataclasses import dataclass
from math import prod

import numpy as np
from scipy.optimize import linprog

ELEMENTS = ("Nd", "Pr", "Dy", "Tb")
ATOMIC_MASS = (144.242, 140.90766, 162.500, 158.92535)
OXIDE_METAL_FRACTION = np.array([
    a * n / (a * n + 15.999 * o)
    for a, (n, o) in zip(ATOMIC_MASS, ((2, 3), (6, 11), (2, 3), (4, 7)))
])
PROCESS_STEPS = (
    ("strip casting", .97, .97),
    ("hydrogen decrepitation", .99, .99),
    ("jet milling", .99, .99),
    ("pressing in magnetic field", .99, .99),
    ("sintering and heat treatment", .98, .98),
    ("machining", .60, .90),
    ("plating", .99, .99),
    ("magnetization", .99, .99),
)


@dataclass(frozen=True)
class ProcessCase:
    dy_share: float = .5
    mp_nd_share: float = .75
    lynas_nd_share: float = .75
    grade_nd_share: float = .75
    recovery: float = .9
    machining: float = .9
    high_tb_substitution: float = 0.
    heavy_saving: float = 0.
    low_grade_dy: float = 0.

    def __post_init__(self):
        if not all(0 <= value <= 1 for value in vars(self).values()):
            raise ValueError("Process fractions must belong to [0,1]")
        if not .60 <= self.machining <= .90 or self.low_grade_dy > .005:
            raise ValueError("Case is outside the registered manufacturing or reference-grade range")

    @property
    def serial_yield(self):
        return self.machining * prod(low for name, low, _ in PROCESS_STEPS if name != "machining")


def recovered_budgets(mp, lynas, heavy, case):
    """Effective element budgets per owner after hypothetical uniform losses."""
    if min(mp, lynas, heavy) < 0:
        raise ValueError("Product budgets must be nonnegative")
    native = np.array([
        [mp * case.mp_nd_share, mp * (1 - case.mp_nd_share), 0, 0],
        [lynas * case.lynas_nd_share, lynas * (1 - case.lynas_nd_share),
         heavy * case.dy_share, heavy * (1 - case.dy_share)],
    ])
    # These stoichiometries assume the stated pure oxide proxies for each
    # separated component. The native mixed product masses are unchanged.
    return native * OXIDE_METAL_FRACTION * case.recovery * case.serial_yield


def recipe_requirements(low_ndpr, high_ndpr, high_dy, high_share, case):
    """Element and complementary-content fractions of one delivered bundle."""
    if not 0 <= high_share <= 1:
        raise ValueError("High-grade share must belong to [0,1]")
    light = (1 - high_share) * low_ndpr + high_share * high_ndpr
    high_heavy = high_share * high_dy * (1 - case.heavy_saving)
    amounts = np.array([light * case.grade_nd_share, light * (1 - case.grade_nd_share),
                        (1 - high_share) * case.low_grade_dy + high_heavy * (1 - case.high_tb_substitution),
                        high_heavy * case.high_tb_substitution])
    if low_ndpr <= 0 or high_ndpr <= 0 or high_dy < 0 or amounts.sum() > 1:
        raise ValueError("A bundle requires positive light content and admissible total material")
    return amounts, 1 - amounts.sum()


def pool_bound(budgets, requirements):
    valid = requirements > 0
    ratios = budgets[valid] / requirements[valid]
    optimum = min(ratios)
    binding = "+".join(name for name, used, budget in zip(ELEMENTS, requirements, budgets)
                       if used and abs(budget / used - optimum) <= 1e-8)
    return float(optimum), binding


def verify_route_lp(budgets, required, complement, route_cap, complement_budget, segregated):
    """Check exact conservation formulas with finite, per-route material rows."""
    pools = budgets if segregated else budgets.sum(axis=0, keepdims=True)
    elementary = [pool_bound(pool, required) for pool in pools]
    processing = sum(result[0] for result in elementary)
    caps = [processing, route_cap, complement_budget / complement if complement else np.inf]
    expected = min(caps)
    route_count = len(pools)
    constraints = np.vstack((np.kron(np.eye(route_count), required.reshape(-1, 1)),
                              np.ones((1, route_count)), np.full((1, route_count), complement)))
    rhs = np.r_[pools.flatten(), route_cap, complement_budget]
    result = linprog(-np.ones(route_count), A_ub=constraints, b_ub=rhs, method="highs")
    if not result.success or abs(-result.fun - expected) > 1e-7:
        raise ArithmeticError(f"LP allocation deviates from the closed form: {result.message}")
    bind_names = ("+".join(result[1] for result in elementary), "route ceiling", "complement")
    binding = "/".join(name for name, cap in zip(bind_names, caps) if abs(cap - expected) < 1e-8)
    return expected, binding, float(abs(-result.fun - expected))


def replacement_path(receipts, *, qualification_quarter, opening_stock, inventory_limit,
                     retain_unqualified, route_open, recovery, machining, demand, demand_dy_share):
    """Conserve finite pure Dy2O3 stock with a stated receiver scenario.

    New receipts become accessible when qualified. Prequalification receipts
    can enter bounded storage only when that separate option is specified.
    """
    if (qualification_quarter < 0 or demand <= 0 or not 0 < demand_dy_share <= 1
            or min(opening_stock, inventory_limit, *receipts) < 0 or opening_stock > inventory_limit):
        raise ValueError("Invalid stock, qualification or demand scenario")
    process = ProcessCase(recovery=recovery, machining=machining)
    recovered_dy_per_tonne = OXIDE_METAL_FRACTION[2] * recovery * process.serial_yield
    if recovered_dy_per_tonne == 0:
        raise ValueError("The replacement scenario requires positive metal recovery")
    stock = opening_stock
    rows = []
    for quarter, receipt in enumerate(receipts):
        qualified = route_open and quarter >= qualification_quarter
        available = stock + receipt
        used = min(available, demand * demand_dy_share / recovered_dy_per_tonne) if qualified else 0.
        remaining = available - used
        closing = min(remaining, inventory_limit) if qualified or retain_unqualified else stock
        rejected = remaining - closing
        service = used * recovered_dy_per_tonne / demand_dy_share / demand
        rows.append(dict(quarter_index=quarter, opening_oxide_t=stock, receipt_oxide_t=receipt,
                         used_oxide_t=used, uncredited_oxide_t=rejected, closing_oxide_t=closing,
                         eligible_route=qualified, uniform_service_fraction=service,
                         reaches_ninety_percent=bool(service >= .9 - 1e-12)))
        stock = closing
    return rows, .9 * demand * demand_dy_share / recovered_dy_per_tonne
