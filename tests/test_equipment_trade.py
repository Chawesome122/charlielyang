"""Chip-making machine trade: archived bytes, cutoff, accounting identities and the registered wording."""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_equipment_trade as et  # noqa: E402

OUT = ROOT / "outputs/empirical/equipment_trade"


def rows(name):
    return list(csv.DictReader((OUT / f"{name}.csv").open()))


def test_every_file_is_archived_and_released_by_the_cutoff():
    record = json.loads((ROOT / "metadata/equipment_trade_sources.json").read_text())
    for s in record["sources"]:
        assert sha256((ROOT / s["archive_path"]).read_bytes()).hexdigest() == s["sha256"]
        if s["series"] == "annual":
            assert s["last_released"] <= "2026-10-11" and "848620" in s["source_url"]
            body = json.loads((ROOT / s["archive_path"]).read_text())
            assert {str(d["period"]) for d in body["data"]} == {s["period"]} and {d["cmdCode"] for d in body["data"]} == {"848620"}
    assert all(x["last_released"] > "2026-10-11" or x["last_released"] == "none" for x in record["not_admitted"])
    assert {(x["reporter"], x["period"]) for x in record["not_admitted"]} == {(528, 2024), (528, 2025), (276, 2024), (458, 2025)}


@pytest.mark.parametrize("total,origins,wording", [(-.06, [.1, .1, .1], "aggregate_decline"), (.0, [.2, -.11, .2], "origin_specific"), (-.04, [-.09, -.05, .3], "no_decline")])
def test_registered_wording(total, origins, wording):
    assert et.classify(total, origins) == wording


def test_results_follow_from_the_files():
    a = json.loads((OUT / "analysis.json").read_text())
    assert set(a["registered_wording"].values()) == {"origin_specific"} and not a["capability_identified"] and not a["control_behind_origin_identified"]
    change = {r["origin"]: r for r in rows("changes") if (r["from_year"], r["to_year"]) == ("2024", "2025")}
    assert float(change["All origins"]["china_records_percent"]) > 0 > float(change["United States"]["china_records_percent"])
    assert change["United States"]["sign_robust"] == "True" and change["Malaysia"]["exporter_records_percent"] == ""
    x = a["exploratory"]
    assert x["share_of_gain_that_cancels_us_origin_fall"] == pytest.approx(x["us_origin_lost_2025_usd_million"] / x["malaysian_origin_gained_2025_usd_million"])
    assert .5 < x["share_of_gain_that_cancels_us_origin_fall"] < 1 < x["share_of_gain_that_restores_three_origin_share"]
    for y in {r["year"] for r in rows("china_imports_by_origin")}:
        assert sum(float(r["share_percent"]) for r in rows("china_imports_by_origin") if r["year"] == y) == pytest.approx(100, abs=.01)
