"""Focused measurement, release mask, and aggregation tests for tariff-line data."""

import csv
from decimal import Decimal
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/magnet_tariff_trade"
BUILDER = runpy.run_path(str(ROOT / "scripts/build_magnet_tariff_trade.py"))


def table(name, key):
    with (OUT / f"{name}.csv").open(newline="") as source:
        return {row[key]: row for row in csv.DictReader(source)}


def test_source_scope_and_numeric_reconciliation_for_archived_june_2025():
    monthly = table("month_admission", "period")
    month = monthly["202506"]
    assert month["reported_rows"] == month["distinct_partners"] == "21"
    assert month["safe_partner_rollup"] == "True"
    assert Decimal(month["reported_tariff_items"]) == Decimal("18667350")
    assert Decimal(month["recorded_china_items"]) == Decimal("16856200")
    assert month["info_public_date"] == "2025-08-10"
    assert month["rows_with_positive_net_weight"] == "0"
    assert month["reported_tariff_weight_kg"] == ""
    assert month["grade_demand_admitted"] == "False"
    assert table("classification_claims", "national_tariff_code")["8505110070"]["pdf_page"] == "19"


def test_positive_weight_remains_bound_to_rows_when_partner_keys_repeat():
    monthly = table("month_admission", "period")
    jan = monthly["202401"]
    assert jan["rows_with_positive_net_weight"] == "121"
    assert jan["unresolved_extra_rows_at_partner_key"] == "100"
    assert jan["reported_tariff_weight_kg"] == jan["reported_tariff_items"] == ""
    assert jan["safe_partner_rollup"] == "False"
    assert table("quarter_rollups", "quarter")["2024Q1"]["complete_partner_rollup"] == "False"


def test_admission_masks_latest_revision_and_preview_cap():
    source = {"source_id": "test", "sha256": "test"}
    row = {"partner_code": 156, "netWgt": 32, "qty_unit_code": 5, "qty": 80, "primaryValue": 100}
    clock = {"first_release": "2026-09-27", "last_release": "2026-10-12"}
    late = BUILDER["monthly_record"](202608, source, clock, [row])
    assert late["reported_tariff_weight_kg"] is None
    assert late["reported_tariff_items"] is None
    assert late["info_public_date"] == ""
    assert late["dataset_first_release"] == "2026-09-27"

    clock["last_release"] = "2026-10-11"
    accepted = BUILDER["monthly_record"](202608, source, clock, [row])
    assert accepted["reported_tariff_weight_kg"] == 32
    limited = BUILDER["monthly_record"](202608, source, clock, [dict(row, partner_code=i) for i in range(1, 501)])
    assert limited["response_at_preview_cap"]
    assert limited["reported_tariff_items"] is None


def test_quarter_is_disclosed_on_last_public_month_and_masked_at_earlier_origins():
    quarters = table("quarter_rollups", "quarter")
    q2 = quarters["2024Q2"]
    assert q2["complete_partner_rollup"] == "True"
    assert q2["info_public_date"] > "2024-06-30"
    assert q2["complete_rollup_already_public_at_quarter_end"] == "False"
    assert q2["reported_tariff_weight_kg"] == ""
    replay = table("origin_replay", "origin")
    assert replay["2024-06-30"]["complete_quarters_visible"] == "0"
    assert int(replay["2024-09-30"]["complete_quarters_visible"]) >= 1


def test_response_count_mismatch_and_failed_preview_cannot_be_empty_trade_observations():
    with pytest.raises(ValueError, match="count"):
        BUILDER["envelope"]({"data": [{}], "count": 2})
    with pytest.raises(ValueError, match="Invalid UN"):
        BUILDER["envelope"]({"data": [], "count": 0, "error": "quota failure"})


def test_year_on_year_uses_matching_complete_quarters_and_keeps_units():
    q2 = table("quarter_yoy", "quarter")["2025Q2"]
    assert q2["prior_quarter"] == "2024Q2"
    assert q2["info_public_date"] == "2025-08-10"
    assert Decimal(q2["reported_items_change_fraction"]) == Decimal("-0.46056449")
    assert Decimal(q2["recorded_china_value_share_change_pp"]) == Decimal("-8.91606600")
    assert q2["causal_effect_identified"] == "False"


def test_actual_august_release_and_missing_september_supply_no_quarter_rollup():
    months = table("month_admission", "period")
    august = months["202608"]
    assert august["dataset_last_release"].startswith("2026-10-30")
    assert int(august["reported_rows"]) > 0
    assert august["eligible_archive_vintage"] == "False"
    assert august["reported_tariff_items"] == ""
    september = months["202609"]
    assert september["data_response_archived"] == "True"
    assert september["reported_rows"] == "0"
    assert september["dataset_last_release"] == september["reported_tariff_items"] == ""
    quarter = table("quarter_rollups", "quarter")["2026Q3"]
    assert quarter["release_safe_months"] == "1"
    assert quarter["reported_tariff_items"] == ""
