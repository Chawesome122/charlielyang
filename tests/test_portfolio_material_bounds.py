import csv
from fractions import Fraction
from pathlib import Path

import pytest

from weaponized.rare_earths.portfolio_bounds import (
    GradeRecipe, MaterialBudget, break_even_dy_fraction, mass_ceiling, solver_ceiling,
    surviving_budget, switch_share, weighted_dy_requirement,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/conditional/rare_earths/portfolio_material_bounds"
SH = GradeRecipe(Fraction(".295"), Fraction(".258"), Fraction(".042"))
OWNERS = {"MP Materials": MaterialBudget(Fraction(840), Fraction(0)),
          "Lynas": MaterialBudget(Fraction(1857), Fraction(19))}


def test_exact_mass_cut_switch_at_tied_constraints():
    budget = surviving_budget(OWNERS)
    pivot = switch_share(budget, SH)
    assert 0 < pivot < 1
    epsilon = Fraction(".001")
    assert mass_ceiling(budget, SH.mixed_requirement(pivot))[1] == "Nd+Pr and Dy"
    assert mass_ceiling(budget, SH.mixed_requirement(pivot - epsilon))[1] == "Nd+Pr"
    assert mass_ceiling(budget, SH.mixed_requirement(pivot + epsilon))[1] == "Dy"
    endpoint = MaterialBudget(SH.high_ndpr, SH.high_dy)
    assert switch_share(endpoint, SH) == 1


def test_mp_loss_irrelevant_to_active_dy_cut_but_lynas_loss_breaks_positive_mix():
    quarter = Fraction(1, 4)
    requirements = SH.mixed_requirement(quarter)
    normal = mass_ceiling(surviving_budget(OWNERS), requirements)[0]
    assert normal == Fraction(38000, 21)
    assert mass_ceiling(surviving_budget(OWNERS, "MP Materials"), requirements)[0] == normal
    assert mass_ceiling(surviving_budget(OWNERS, "Lynas"), requirements)[0] == 0
    assert mass_ceiling(surviving_budget(OWNERS, "Lynas"), SH.mixed_requirement(Fraction(0)))[0] > 0
    lp_result, dual_gap, balance_error = solver_ceiling(OWNERS, SH, quarter, "Lynas")
    assert lp_result == pytest.approx(0.0, abs=1e-8)
    assert max(dual_gap, balance_error) < 1e-8


def test_break_even_is_a_necessary_recipe_change_holding_ndpr_fixed():
    share = Fraction(1, 4)
    budget = surviving_budget(OWNERS)
    break_even = break_even_dy_fraction(budget, SH, share)
    assert 100 * float(break_even) == pytest.approx(.8052280311)
    adapted = GradeRecipe(SH.low_ndpr, SH.high_ndpr, break_even)
    assert mass_ceiling(budget, adapted.mixed_requirement(share))[1] == "Nd+Pr and Dy"
    with pytest.raises(ValueError, match="positive high-grade share"):
        break_even_dy_fraction(budget, SH, Fraction(0))


def test_weighted_service_can_be_positive_even_when_common_grade_fill_vanishes():
    high_weight = Fraction(1, 4)
    demand = Fraction(1000)
    assert weighted_dy_requirement(Fraction(".75"), high_weight, demand, SH.high_dy) == 0
    assert weighted_dy_requirement(Fraction(".90"), high_weight, demand, SH.high_dy) == Fraction("25.2")
    assert weighted_dy_requirement(Fraction(1), high_weight, demand, SH.high_dy) == 42


def test_original_quarter_alignment_and_release_mask():
    with (OUT / "source_inputs.csv").open(newline="", encoding="utf-8") as source:
        inputs = list(csv.DictReader(source))
    assert len(inputs) == 12
    assert {r["native_mass_token"] for r in inputs if r["quarter"] == "2026Q2"} == {"840", "1857", "19.0"}
    assert all(r["period_end"] < r["info_public_date"] <= "2026-10-11" for r in inputs)
    assert len({r["source_sha256"] for r in inputs}) == 8
    with (OUT / "mass_frontiers.csv").open(newline="", encoding="utf-8") as source:
        assert {r["info_public_date"] for r in csv.DictReader(source) if r["quarter"] == "2026Q2"} == {"2026-08-06"}
