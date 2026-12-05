"""Conservation ceilings for a closed, named separated-product portfolio.

The two budgets pool contained Nd and Pr and allow the full reported combined
Dy/Tb product mass to count toward Dy. This is an optimistic outer relaxation,
not a physical assay, conversion process, or estimate of service in the bloc.
"""

from dataclasses import dataclass
from fractions import Fraction

from weaponized.rare_earths.lp import Activity, Commodity, Demand, ExternalFeed, Facility, Network, solve_network


@dataclass(frozen=True)
class MaterialBudget:
    ndpr: Fraction
    dy: Fraction

    def __post_init__(self):
        if self.ndpr < 0 or self.dy < 0:
            raise ValueError("Material budgets must be nonnegative")


@dataclass(frozen=True)
class GradeRecipe:
    low_ndpr: Fraction
    high_ndpr: Fraction
    high_dy: Fraction

    def __post_init__(self):
        if not (0 < self.low_ndpr <= 1 and 0 < self.high_ndpr <= 1
                and 0 < self.high_dy <= 1 - self.high_ndpr):
            raise ValueError("Grade mass fractions must be positive and physically admissible")

    def mixed_requirement(self, high_share: Fraction) -> MaterialBudget:
        """Material per tonne in a delivery bundle with a fixed grade mix."""
        if not 0 <= high_share <= 1:
            raise ValueError("High-grade share must be in the unit interval")
        return MaterialBudget(self.low_ndpr * (1 - high_share) + self.high_ndpr * high_share,
                              self.high_dy * high_share)


def surviving_budget(owners: dict[str, MaterialBudget], failed_owner: str | None = None) -> MaterialBudget:
    if not owners or (failed_owner is not None and failed_owner not in owners):
        raise ValueError("Register named owner budgets and a valid outage")
    return MaterialBudget(sum(row.ndpr for owner, row in owners.items() if owner != failed_owner),
                          sum(row.dy for owner, row in owners.items() if owner != failed_owner))


def mass_ceiling(budget: MaterialBudget, required: MaterialBudget) -> tuple[Fraction, str]:
    """Return the sharp relaxed output ceiling and its binding conservation cut."""
    if required.ndpr <= 0:
        raise ValueError("The registered magnet bundle needs positive Nd+Pr")
    light_limit = budget.ndpr / required.ndpr
    if required.dy == 0:
        return light_limit, "Nd+Pr"
    heavy_limit = budget.dy / required.dy
    if light_limit == heavy_limit:
        return light_limit, "Nd+Pr and Dy"
    return (light_limit, "Nd+Pr") if light_limit < heavy_limit else (heavy_limit, "Dy")


def switch_share(budget: MaterialBudget, recipe: GradeRecipe) -> Fraction | None:
    """Interior or endpoint mix equality; no switch if Nd+Pr always binds strictly."""
    if budget.ndpr == 0 or budget.dy > budget.ndpr * recipe.high_dy / recipe.high_ndpr:
        return None
    return budget.dy * recipe.low_ndpr / (
        budget.ndpr * recipe.high_dy + budget.dy * (recipe.low_ndpr - recipe.high_ndpr)
    )


def break_even_dy_fraction(budget: MaterialBudget, recipe: GradeRecipe, high_share: Fraction) -> Fraction:
    """Largest high-grade Dy fraction that leaves the light-mass ceiling attainable."""
    if budget.ndpr <= 0 or high_share <= 0:
        raise ValueError("A positive light budget and positive high-grade share are required")
    required = recipe.mixed_requirement(high_share)
    return budget.dy * required.ndpr / (budget.ndpr * high_share)


def weighted_dy_requirement(target: Fraction, high_weight: Fraction, high_demand: Fraction,
                            high_dy_fraction: Fraction) -> Fraction:
    """Necessary Dy for weighted service even with low-grade service at one."""
    if not (0 <= target <= 1 and 0 < high_weight <= 1 and high_demand > 0
            and 0 < high_dy_fraction <= 1):
        raise ValueError("Invalid service, weight, grade demand, or material fraction")
    return max(Fraction(0), (target - (1 - high_weight)) / high_weight) * high_demand * high_dy_fraction


def solver_ceiling(owners: dict[str, MaterialBudget], recipe: GradeRecipe, high_share: Fraction,
                   failed_owner: str | None = None) -> tuple[float, float, float]:
    """Verify the closed form in the existing finite-feed LP and its dual audit."""
    budget = surviving_budget(owners)
    surviving_budget(owners, failed_owner)
    requirement = recipe.mixed_requirement(high_share)
    # The artificial demand cap lies strictly above every attainable material
    # ceiling when the light budget is positive, so it cannot hide a broken cut.
    demand_cap = float(2 * budget.ndpr / requirement.ndpr + 1)
    other = 1 - requirement.ndpr - requirement.dy
    required_inputs = (("ndpr_pool", "Nd+Pr", requirement.ndpr),
                       ("dy_pool", "Dy", requirement.dy),
                       ("other_constituents", "other", other))
    inputs = {key: float(value) for key, _, value in required_inputs if value}
    composition = {element: float(value) for _, element, value in required_inputs if value}
    feeds = tuple(
        ExternalFeed(f"{owner}:{key}", "hypothetical_pool", key, float(value), frozenset({owner}))
        for owner, row in sorted(owners.items())
        for key, value in (("ndpr_pool", row.ndpr), ("dy_pool", row.dy)) if value
    )
    if other:
        feeds += (ExternalFeed("comparison_only_other_inputs", "hypothetical_pool", "other_constituents",
                               demand_cap * float(other)),)
    network = Network(
        tuple(Commodity(key, "assumed pool", {element: 1.}) for key, element, _ in required_inputs)
        + (Commodity("mathematical_bundle", "magnet", composition),),
        (Facility("hypothetical_pool"),),
        (Activity("perfect_lossless_conversion", "hypothetical_pool", inputs, {"mathematical_bundle": 1.},
                  demand_cap),), (), feeds,
        (Demand("fixed_mix_bundle", "hypothetical_pool", {"mathematical_bundle": 1.}, demand_cap, 1.),),
        label="conditional_separated_product_mass_relaxation",
    )
    result = solve_network(network, failed_groups={failed_owner} if failed_owner else set())
    return (result.diagnostics["primary_optimum"] * demand_cap,
            result.diagnostics["primal_dual_gap"], result.diagnostics["max_abs_balance_residual"])
