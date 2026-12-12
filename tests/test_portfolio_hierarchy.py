import numpy as np
import pytest

from weaponized.rare_earths.portfolio_hierarchy import (
    OXIDE_METAL_FRACTION, ProcessCase, pool_bound, recipe_requirements,
    recovered_budgets, replacement_path, verify_route_lp,
)


def test_generic_process_yield_is_a_serial_mass_fraction():
    assert ProcessCase(machining=.6).serial_yield == pytest.approx(.54240668486)
    assert ProcessCase().serial_yield == pytest.approx(.81361002729)
    assert all(0 < fraction < 1 for fraction in OXIDE_METAL_FRACTION)


def test_reference_four_element_ceiling_and_no_credit_from_removed_owner():
    case = ProcessCase()
    required, _ = recipe_requirements(.295, .258, .042, .25, case)
    effective = recovered_budgets(840, 1857, 19, case)
    result, binding = pool_bound(effective.sum(axis=0), required)
    assert result == pytest.approx(577.259555)
    assert binding == "Dy"
    assert pool_bound(recovered_budgets(840, 0, 0, case).sum(axis=0), required)[0] == 0


def test_explicit_tb_requirement_cannot_draw_on_dy_mass():
    case = ProcessCase(dy_share=1, high_tb_substitution=.5)
    required, _ = recipe_requirements(.295, .258, .042, .25, case)
    effective = recovered_budgets(840, 1857, 19, case)
    assert pool_bound(effective.sum(axis=0), required) == (0., "Tb")


def test_pooling_and_finite_complement_change_feasible_flow():
    budgets = np.array([[20., 0., 0., 0.], [0., 20., 1., 0.]])
    required = np.array([.1, .1, .01, 0.])
    complement = .79
    pooled = verify_route_lp(budgets, required, complement, 1000., 39.5, False)
    separate = verify_route_lp(budgets, required, complement, 1000., 39.5, True)
    assert pooled[:2] == (50., "complement")
    assert separate[0] == 0


def test_inventory_admission_changes_first_crossing_and_preserves_balance():
    settings = dict(receipts=(0., 5., 10., 17.), qualification_quarter=2, opening_stock=0.,
                    inventory_limit=20., route_open=True, recovery=.9, machining=.9,
                    demand=1000., demand_dy_share=.25 * .042)
    held, requirement = replacement_path(**settings, retain_unqualified=True)
    unheld, _ = replacement_path(**settings, retain_unqualified=False)
    assert requirement == pytest.approx(14.81136159)
    assert not held[1]["reaches_ninety_percent"] and held[2]["reaches_ninety_percent"]
    assert not unheld[2]["reaches_ninety_percent"] and unheld[3]["reaches_ninety_percent"]
    for row in held + unheld:
        assert row["opening_oxide_t"] + row["receipt_oxide_t"] == pytest.approx(
            row["used_oxide_t"] + row["uncredited_oxide_t"] + row["closing_oxide_t"]
        )


def test_unqualified_route_cannot_serve_demand_from_stock():
    rows, _ = replacement_path(
        (0., 100.), qualification_quarter=0, opening_stock=15., inventory_limit=20.,
        retain_unqualified=True, route_open=False, recovery=.9, machining=.9,
        demand=1000., demand_dy_share=.25 * .042,
    )
    assert [r["uniform_service_fraction"] for r in rows] == [0., 0.]
    assert rows[-1]["closing_oxide_t"] == 20.


def test_invalid_inventory_and_material_inputs_rejected():
    with pytest.raises(ValueError, match="nonnegative"):
        recovered_budgets(-1., 5., 10., ProcessCase())
    with pytest.raises(ValueError, match="registered"):
        ProcessCase(machining=.99)
