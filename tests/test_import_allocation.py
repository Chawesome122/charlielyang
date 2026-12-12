from fractions import Fraction

import pytest

from weaponized.rare_earths.import_allocation import OriginMass, china_share_endpoints, mass_endpoints


def test_sharp_endpoints():
    origins = [OriginMass(5, frozenset("a"), True), OriginMass(11, frozenset("ab"), False),
               OriginMass(7, frozenset("bc"), False)]
    assert mass_endpoints(origins, set("a")) == (5, 16)
    assert mass_endpoints(origins, set("bc")) == (7, 18)
    assert mass_endpoints(origins, set("abc")) == (23, 23)


def test_ratio_with_conditional_positive_total():
    assert china_share_endpoints((4, 8), (2, 6)) == (Fraction(2, 5), Fraction(4, 5))
    assert china_share_endpoints((0, 8), (0, 6)) == (0, 1)
    assert china_share_endpoints((0, 8), (0, 0)) == (1, 1)
    assert china_share_endpoints((0, 0), (0, 0)) == (None, None)
    with pytest.raises(ValueError, match="possible month"):
        OriginMass(1, frozenset(), False)
