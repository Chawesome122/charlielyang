from datetime import date
from decimal import Decimal

import pytest

from weaponized.rare_earths.white_mesa_bridge import SALE, STOCK, as_of_replay, native_report_bridge


def _endpoint(key, event_date, public_date, stock, sales):
    common = dict(source_id=key, event_date_upper=event_date, info_public_date=public_date,
                  native_unit="tonnes")
    return (
        dict(**common, claim_id=f"{key}_stock", event_date_lower=event_date,
             evidence_role=STOCK, product="separated_ndpr_native_form_unspecified",
             native_quantity=Decimal(stock)),
        dict(**common, claim_id=f"{key}_sales", event_date_lower="2025-01-01",
             evidence_role=SALE, product="ndpr_native_form_unspecified",
             native_quantity=Decimal(sales)),
    )


def test_report_bridge_keeps_residual_out_of_physical_ledger():
    open_stock, start_sales = _endpoint("q3", "2025-09-30", "2025-11-03", "37", "1.2")
    close_stock, end_sales = _endpoint("fy", "2025-12-31", "2026-02-26", "34", "1.7")
    row = native_report_bridge(open_stock, close_stock, start_sales, end_sales)
    assert row["reported_stock_change"] == Decimal(-3)
    assert row["cumulative_sampling_sales_difference"] == Decimal("0.5")
    assert row["stock_change_plus_sampling_sales_difference"] == Decimal("-2.5")
    assert row["information_public_by"] == "2026-02-26"
    assert row["admitted_physical_stock"] is None
    assert row["admitted_physical_non_sales_flow"] is None


def test_report_bridge_rejects_distinct_mass_basis_or_period():
    open_stock, start_sales = _endpoint("q3", "2025-09-30", "2025-11-03", "37", "1.2")
    close_stock, end_sales = _endpoint("fy", "2025-12-31", "2026-02-26", "34", "1.7")
    with pytest.raises(ValueError, match="Incompatible report arithmetic"):
        native_report_bridge(open_stock, close_stock, start_sales, end_sales | {"product": "ndpr_oxides"})
    with pytest.raises(ValueError, match="Mismatched periods"):
        native_report_bridge(open_stock, close_stock, start_sales, end_sales | {"event_date_lower": "2025-10-01"})


def test_replay_masks_release_and_preserves_conflicting_annual_values():
    old_stock, old_sales = _endpoint("q3", "2025-09-30", "2025-11-03", "37", "1.2")
    close_stock, end_sales = _endpoint("fy", "2025-12-31", "2026-02-26", "34", "1.7")
    scheme_stock, scheme_sales = _endpoint("scheme", "2025-12-31", "2026-05-18", "34", "1.2")
    claims = [old_stock, old_sales, close_stock, end_sales, scheme_stock, scheme_sales]
    before, annual, scheme = as_of_replay(claims, [date(2026, 2, 25), date(2026, 2, 26), date(2026, 5, 18)])
    assert before["latest_dated_stock_asof"] == "2025-09-30"
    assert before["annual_sales_reported_values"] == ""
    assert annual["annual_sales_reported_values"] == "1.7"
    assert scheme["annual_sales_reported_values"] == "1.7|1.2"
    assert scheme["exact_qty_aligned_across_annual_sources"] is False
    assert scheme["admitted_opening_stock"] is None
    with pytest.raises(ValueError, match="cutoff"):
        as_of_replay(claims, [date(2026, 10, 12)])
