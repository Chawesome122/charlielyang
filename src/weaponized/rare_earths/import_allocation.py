"""Sharp marginal mass bounds from origin totals and eligible months."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class OriginMass:
    kilograms: int
    allowed_months: frozenset[str]
    recorded_china: bool

    def __post_init__(self):
        if self.kilograms < 0 or not self.allowed_months:
            raise ValueError("An origin needs nonnegative mass and at least one possible month")


def mass_endpoints(origins, months):
    """Sharp lower and upper sums over the per-origin allocation simplexes."""
    return (sum(o.kilograms for o in origins if o.allowed_months <= months),
            sum(o.kilograms for o in origins if o.allowed_months & months))


def china_share_endpoints(china, other):
    """Sharp China mass share conditional on positive total in the window."""
    if china[1] + other[1] == 0:
        return None, None
    if china[1] == 0:
        return Fraction(0), Fraction(0)
    if other[1] == 0:
        return Fraction(1), Fraction(1)
    return Fraction(china[0], china[0] + other[1]), Fraction(china[1], china[1] + other[0])
