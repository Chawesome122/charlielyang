"""China's annual exports: vintage, signs and scope."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/china_exports"


def test_every_annual_file_was_released_before_the_cutoff():
    sources = json.loads((ROOT / "metadata/annual_magnet_exports_sources.json").read_text())
    assert {s["last_released"] <= "2026-10-11" for s in sources if s["period"]} == {True}
    assert not any(s["original_at_vintage_bytes_certified"] for s in sources)


def test_differences_and_destinations_follow_from_the_saved_rows():
    a = json.loads((OUT / "analysis.json").read_text())
    with (OUT / "mirror.csv").open() as f:
        rows = {r["year"]: r for r in csv.DictReader(f)}
    for r in rows.values():
        gap = float(r["china_exports_to_us_usd_million"]) - float(r["us_imports_of_chinese_origin_usd_million"])
        assert abs(gap - float(r["difference_usd_million"])) < .002
    assert a["difference_change_usd_million"] < 0 < a["japanese_origin_gain_usd_million"]
    assert rows["2024"]["china_mass_estimated"] == "True"
    with (OUT / "destination_changes.csv").open() as f:
        hubs = {r["hub"] for r in csv.DictReader(f) if r["hub"] and float(r["change_t"]) > 0}
    assert hubs == set(a["hubs_with_more_chinese_magnets"]) == {"Japan", "Vietnam"}


def test_no_route_or_misdeclaration_is_claimed():
    a = json.loads((OUT / "analysis.json").read_text())
    assert not any(a[k] for k in ("dispatch_route_identified", "misdeclaration_shown", "misdeclaration_excluded", "china_content_identified", "hub_list_fixed_before_data"))
