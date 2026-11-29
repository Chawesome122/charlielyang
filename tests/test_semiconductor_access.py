from datetime import date
from decimal import Decimal
import json
from pathlib import Path

import pytest

from weaponized.semiconductors.issuer_access import (
    compare_printed_quantities,
    load_observations,
    replay_access,
)


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def evidence():
    sources = json.loads((ROOT / "metadata/semiconductor_access_sources.json").read_text())
    specs = json.loads((ROOT / "codebooks/semiconductor_access_claims.json").read_text())
    return load_observations(ROOT, {row["source_id"]: row for row in sources}, specs)


def _product(evidence, day, product):
    rows, _ = evidence
    return next(row for row in replay_access(rows, day) if row["product"] == product)


def test_h200_licence_grant_zero_revenue_and_later_shipments_have_distinct_clocks(evidence):
    before = _product(evidence, date(2026, 2, 24), "H200")
    initial = _product(evidence, date(2026, 2, 25), "H200")
    july = _product(evidence, date(2026, 8, 25), "H200")
    august = _product(evidence, date(2026, 8, 26), "H200")
    assert before["latest_licence_evidence"] is None
    assert initial["latest_licence_evidence"] == "SCA:h200_license"
    assert initial["latest_program_revenue_native"] == 0
    assert initial["latest_program_shipment_statement_positive"] is None
    assert july["latest_program_revenue_evidence"] == "SCA:h200_zero_revenue_may"
    assert july["latest_program_shipment_evidence"] is None
    assert august["latest_program_shipment_statement_positive"] is True
    assert august["latest_program_revenue_share_evidence"] == "SCA:h200_platform_revenue_share"
    assert august["target_access_score"] is None
    assert august["confirmed_import_units"] is None


def test_mi308_issuer_sales_forecast_never_overrides_observed_china_revenue(evidence):
    q3 = _product(evidence, date(2025, 11, 5), "MI308")
    exhibit = _product(evidence, date(2026, 2, 3), "MI308")
    filing = _product(evidence, date(2026, 2, 4), "MI308")
    assert q3["latest_licence_evidence"] == "SCA:mi308_license"
    assert q3["latest_observed_china_sales_native"] == 0
    assert q3["latest_program_shipment_statement_positive"] is None
    assert exhibit["latest_observed_china_sales_native"] == 390
    assert exhibit["latest_program_shipment_evidence"] is None
    assert filing["latest_program_shipment_statement_positive"] is True
    assert filing["latest_observed_china_sales_evidence"] == "SCA:mi308_china_revenue_q4"


def test_h20_cumulative_revenue_remains_distinct_from_restriction_and_comparator(evidence):
    on_license = _product(evidence, date(2025, 8, 27), "H20")
    november = _product(evidence, date(2025, 11, 19), "H20")
    august = _product(evidence, date(2026, 8, 26), "H20")
    assert on_license["latest_program_revenue_native"] == 0
    assert on_license["latest_program_shipment_statement_positive"] is False
    assert on_license["latest_observed_china_sales_native"] == 0
    assert november["latest_program_revenue_native"] == 50
    assert august["latest_program_revenue_native"] == 60
    assert august["latest_issuer_import_evidence"] == "SCA:h20_import_constraint_report"


def test_numerical_checks_preserve_units_scope_and_strict_bound(evidence):
    rows, _ = evidence
    upper, accounting = compare_printed_quantities(rows)
    assert upper["calculated_native"] == Decimal("890.23")
    assert upper["relation"] == "<"
    assert upper["native_unit"] == "USD_million"
    assert accounting["calculated_native"] == accounting["reported_native"] == 440
    bad = [
        row | {"event_date_upper": "2025-07-27"} if row["claim_id"] == "SCA:nvidia_global_data_center_q2" else row
        for row in rows
    ]
    with pytest.raises(ValueError, match="expected scopes"):
        compare_printed_quantities(bad)


def test_post_freeze_amd_filing_does_not_enter_the_replay(evidence):
    rows, clocks = evidence
    assert len(clocks) == 26
    assert all(row["source_id"] != "AMD-2026-Q3" for row in clocks)
    with pytest.raises(ValueError, match="before the freeze"):
        replay_access(rows, date(2026, 11, 4))
    mi325 = _product(evidence, date(2026, 10, 11), "MI325")
    assert mi325["latest_licence_evidence"] == "SCA:mi325_license"
    assert mi325["latest_issuer_import_evidence"] == "SCA:mi325_import_unknown_aug"
    assert mi325["latest_program_shipment_evidence"] is None
