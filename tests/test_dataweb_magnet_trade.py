"""Regression checks for the supplied DataWeb extract and its admissible uses."""

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/dataweb_magnet_trade"


def table(name):
    with (DATA / f"{name}.csv").open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def test_supplied_dataweb_and_annual_un_sources_match_registry():
    records = json.loads((ROOT / "metadata/dataweb_magnet_trade_sources.json").read_text())
    assert len(records) == 4
    for row in records:
        payload = (ROOT / row["archive_path"]).read_bytes()
        assert len(payload) == row["bytes"]
        assert hashlib.sha256(payload).hexdigest() == row["sha256"]
    uploaded = next(r for r in records if r["source_role"] == "user_supplied_export")
    assert uploaded["sha256"] == "af759efee600609d271140d9928448f78c7c83e1fa237af7f993c025900b4cdd"
    assert uploaded["info_public_date"] is None


def test_native_cell_axes_balanced_and_units_separate():
    raw = table("native_cells")
    params = {row["row"]: row["native_value"] for row in table("query_parameters")}
    assert params["3"] == "General Imports"
    assert params["11"] == "Annual"
    assert params["18"] == "8505110070"
    assert len(raw) == len({row["cell"] for row in raw}) == 423
    assert {row["native_unit_label"] for row in raw} == {"number", "kilograms", "Value for: number"}
    assert sum(row["suppression"] == "0" for row in raw) == 282
    assert sum(row["suppression"] == "" for row in raw) == 141


def test_period_mass_and_customs_do_not_enter_frozen_monthly_series():
    r = table("period_rollups")
    assert [int(x["mass_kg"]) for x in r] == [6477871, 6141276, 3683874]
    assert [int(x["customs_value_usd"]) for x in r] == [246670623, 225107602, 158206105]
    assert all(x["historic_mass_admitted"] == "False" for x in r)
    assert all(all(x[k] == "False" for k in ("eligible_at_freeze", "monthly_kg_identified", "quarterly_kg_identified"))
               for x in table("vintage_admission"))


def test_january_july_exact_overlap_is_valuation_and_count_match_only():
    r, = table("comtrade_reconciliation")
    assert r["dataweb_items"] == r["un_items"] == "218976068"
    assert r["dataweb_customs_value_usd"] == r["un_customs_candidate_fob_usd"] == "158206105"
    assert r["un_primary_cif_usd"] == "161953285"
    assert r["un_positive_weight_records"] == "0"
    rows = table("comtrade_country_reconciliation")
    assert len(rows) == 47
    assert sum(r["matched_items_and_fob"] == "True" for r in rows) == 41
    assert sum(int(r["dataweb_mass_kg"]) > 0 and r["matched_items_and_fob"] != "True" for r in rows) == 0


def test_annual_un_discrepancies_are_retained_and_decomposed():
    a, b = table("comtrade_annual_screen")
    assert a["un_rows"] == "379" and a["un_repeated_projected_partner_keys"] == "338"
    assert a["un_items"] == "" and a["complete_un_mass_admitted"] == "False"
    assert b["un_minus_dataweb_items"] == "-3185823"
    assert b["un_minus_dataweb_fob_usd"] == "-1854970"
    countries = table("comtrade_annual_country_reconciliation")
    assert len(countries) == 37
    assert sum(int(r["item_difference"]) for r in countries) == int(b["un_minus_dataweb_items"])
    assert sum(int(r["fob_minus_customs"]) for r in countries) == int(b["un_minus_dataweb_fob_usd"])
    canada = next(r for r in countries if r["country"] == "Canada")
    assert canada["item_difference"] == canada["fob_minus_customs"] == "0"
    assert canada["un_reported_positive_net_weight_kg"] == "158" and canada["dataweb_kg"] == "5797"
