"""Verify the supplied monthly export against original cells and both comparison series."""

from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/monthly_magnet_trade"


def table(name, folder=DATA):
    with (folder / f"{name}.csv").open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def test_original_export_cells_and_quantity_flags():
    sources = json.loads((ROOT / "metadata/monthly_magnet_trade_sources.json").read_text())
    for s in sources:
        raw = (ROOT / s["archive_path"]).read_bytes()
        assert (len(raw), sha256(raw).hexdigest()) == (s["bytes"], s["sha256"])
    source = sources[0]
    assert source["sha256"] == "f012c75be098c93c56560de8d2106d55fb8424ff3c32187e07c19d7dc23e41f1"
    with ZipFile(ROOT / source["archive_path"]) as archive:
        strings = ["".join(e.itertext()) for e in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        cells = {}
        for cell in ET.fromstring(archive.read("xl/worksheets/sheet2.xml")).findall(".//{*}c"):
            text = cell.findtext("{*}v")
            if cell.get("t") == "inlineStr":
                text = "".join(cell.itertext())
            if text is not None:
                cells[cell.get("r")] = strings[int(text)] if cell.get("t") == "s" else text
    axes = {r["row"]: r["native_value"] for r in table("query_parameters")}
    assert [axes[k] for k in ("3", "9", "10", "11", "15", "18")] == [
        "General Imports", "01/2024", "07/2026", "Monthly", "Break Out Countries", "8505110070"]
    native = table("native_rows")
    assert len(native) == len({r["amount_cell"] for r in native}) == 2172
    assert sum(r["suppression_indicator"] == "0" for r in native) == 1448
    assert sum(not r["suppression_indicator"] for r in native) == 724
    for r in native:
        assert cells[r["amount_cell"]] == r["native_value"]
        assert cells["B"+r["row"]] == r["country"]
        if r["suppression_cell"]:
            assert Decimal(cells[r["suppression_cell"]]) == int(r["suppression_indicator"])
    panel = table("country_month")
    assert len(panel) == len({(r["partner_code"], r["month"]) for r in panel}) == 724
    assert len({r["country"] for r in panel}) == 47
    for r in panel:
        for col, loc in (("mass_kg", "mass_cell"), ("items", "item_cell"), ("customs_value_usd", "value_cell")):
            assert Decimal(cells[r[loc]].replace(",", "")) == int(r[col])
    assert sum(int(r["customs_value_usd"]) for r in panel) == int(cells["H2180"].replace(",", "")) == 629984330
    assert sum(r["mass_kg"] == r["items"] == r["customs_value_usd"] == "0" for r in panel) == 4


def test_annual_and_quarterly_mass_scope():
    prior = table("country_period", DATA.parent / "dataweb_magnet_trade")
    old = {(r["period"] if r["period"].isdigit() else "2026", r["country"]): r for r in prior}
    groups = defaultdict(list)
    for r in table("country_month"):
        groups[r["month"][:4], r["country"]].append(r)
    assert set(groups) <= set(old) and len(old) == len(prior) == 141
    for key, expected in old.items():
        for col in ("items", "mass_kg", "customs_value_usd"):
            assert sum(int(r[col]) for r in groups[key]) == int(expected[col])
    assert [r["mass_kg"] for r in table("national_reconciliation")] == ["6477871", "6141276", "3683874"]
    quarters = table("quarterly_rollups")
    assert len(quarters) == 11 and sum(r["quarter_complete"] == "True" for r in quarters) == 10
    assert quarters[-1]["months_observed"] == "1" and quarters[-1]["month_end"] == "2026-07-31"
    assert [int(r["mass_kg"]) for r in quarters if r["quarter"].endswith("Q2")] == [1860728, 1201413, 1633708]
    paired = table("yoy_comparisons")
    assert len(paired) == 25 and sum(r["period_kind"] == "quarter" for r in paired) == 6
    assert "2026Q3" not in {r["current_period"] for r in paired}
    for r in paired:
        v = float(r["nominal_value_change_from_mass_usd"]) + float(r["nominal_value_change_from_unit_value_usd"])
        assert v == pytest.approx(int(r["value_change_usd"]), abs=1e-7)


def test_weight_vintage_and_reconciliation():
    rows = table("un_monthly_reconciliation")
    assert len(rows) == len(table("vintage_admission")) == 31
    assert not table("historical_country_month")
    assert all(r["eligible_at_freeze"] == "False" for r in table("country_month"))
    assert all(not r["underlying_usitc_first_public_date"] and r["historical_usitc_monthly_mass_admitted"] == "False"
               for r in table("vintage_admission"))
    safe = [r for r in rows if r["comparable_un_partner_rollup"] == "True"]
    assert len(safe) == 25 and all(r["un_positive_weight_rows"] == "0" for r in safe)
    assert all(not r["un_items"] and not r["item_difference"] for r in rows if r not in safe)
    assert [r["month"] for r in safe if r["item_difference"] == r["customs_minus_un_fob_usd"] == "0"] == [
        f"2026-0{i}" for i in range(1, 8)]
    origins = table("un_origin_reconciliation")
    assert len(origins) == 597 and sum(r["present_both"] == "True" for r in origins) == 591
    assert sum(r["present_both"] == "True" and r["item_difference"] == r["customs_minus_un_fob_usd"] == "0"
               for r in origins) == 560
    for r in safe:
        for k in ("item_difference", "customs_minus_un_fob_usd"):
            assert sum(int(o[k]) for o in origins if o["month"] == r["month"]) == int(r[k])


def test_origin_concentration_and_exclusion_threshold():
    for row in table("quarterly_rollups"):
        shares = [float(r["share_total_mass"]) for r in table("origin_shares") if r["period"] == row["quarter"]]
        assert sum(shares) == pytest.approx(1)
        assert sum(s*s for s in shares) == pytest.approx(float(row["mass_hhi"]))
    influence = table("origin_exclusion_sensitivity")
    q = [r for r in influence if r["current_period"] == "2025Q2"]
    assert len(q) == 34 and all(float(r["total_yoy_after_exclusion"]) < 0 for r in q)
    germany, = [r for r in q if r["sign_reverses_after_exclusion"] == "True"]
    assert germany["excluded_origin"] == "Germany"
    x = float(germany["share_tie_common_retention"])
    assert 1516162/(1516162+91608+252958*x) == pytest.approx(1066513/(1066513+112460+22440*x))
    q = [r for r in influence if r["current_period"] == "2026Q2"]
    assert len(q) == 37 and all(float(r["china_share_change_pp_after_exclusion"]) < 0 for r in q)
    row, = [r for r in table("origin_exposure") if r["period"] == "2026Q2" and r["excluded_group"] == "china"
            and r["assumed_qualified_independent_fraction"] == "1.0"]
    assert row["removed_additional_origin"] == "Japan" and row["after_additional_origin_mass_kg"] == "143393"
    assert row["empirical_qualified_independence_identified"] == "False"


def test_event_windows_exclude_mixed_dates_and_do_not_claim_causality():
    dates = {r["event"]: r["event_date"][:7] for r in table("event_timing")}
    windows = table("policy_windows")
    assert len(dates) == 3 and len(windows) == 12
    for r in windows:
        assert dates[r["event"]] not in r["months"].split(";")
        assert r["causal_effect_identified"] == "False"
    may, = [r for r in windows if r["months"] == "2025-05;2025-06;2025-07"]
    assert float(may["china_mass_yoy"]) == pytest.approx(1097152/1463573-1)
    single, comparison = table("design_screen")
    assert single["design_rank"] == "15" and comparison["pre_april_2025_months"] == "3"
