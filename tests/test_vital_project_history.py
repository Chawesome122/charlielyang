import csv
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/vital_project_history"
BUILDER = runpy.run_path(str(ROOT / "scripts/build_vital_project_history.py"))


def rows(name, key):
    with (OUT / f"{name}.csv").open(newline="") as stream:
        return {row[key]: row for row in csv.DictReader(stream)}


def test_later_corroboration_and_local_legal_clock_stay_out_of_earlier_origins():
    replay = rows("origin_replay", "origin_date")
    june = replay["2022-06-17"]
    assert june["dms_feed_visible"] == "True"
    assert june["dms_feed_lower_bound_visible"] == "False"
    assert replay["2022-07-28"]["dms_feed_lower_bound_visible"] == "True"
    april = replay["2023-04-19"]
    assert april["construction_pause_visible"] == "True"
    assert april["verified_demobilization_report_visible"] == "False"
    sept = replay["2023-09-29"]
    assert sept["owner_exit_visible"] == "True"
    assert sept["local_bankruptcy_date_visible"] == "False"
    assert replay["2024-09-30"]["local_bankruptcy_date_visible"] == "True"


def test_campaign_duration_excludes_unknown_risk_exposure_and_release_gaps_are_distinct():
    bounds = rows("case_duration_bounds", "comparison_id")
    expected = {
        "north_t_first_ore_to_campaign_end": (94, 124),
        "construction_entry_to_pause_retrospective": (456, 838),
        "dms_feed_to_construction_pause": (288, 383),
        "pause_to_bankruptcy_local": (162, 180),
        "pause_to_bankruptcy_disclosures": (163, 163),
    }
    assert set(bounds) == set(expected)
    for key, row in bounds.items():
        assert tuple(int(row[name]) for name in ("minimum_calendar_days", "maximum_calendar_days")) == expected[key]
        assert row["first_exit_risk_spell_admitted"] == "False"
    assert bounds["pause_to_bankruptcy_local"]["info_public_date"] == "2024-09-30"
    claims = rows("claims", "claim_id")
    with pytest.raises(ValueError, match="Unidentified or unordered"):
        BUILDER["calendar_windows"]([["bad", "VT07", "VT12", "physical"]], claims)


def test_adjacent_processing_and_old_stockpile_do_not_promote_integrated_capability():
    claims = rows("claims", "claim_id")
    projects = rows("project_snapshots", "record_id")
    assert claims["VT09"]["evidence_role"] == "historical_issuer_target"
    assert "VT09" not in projects
    assert projects["VT07"]["activity_id"] != projects["VT12"]["activity_id"]
    assert projects["VT02"]["activity_id"] != projects["VT21"]["activity_id"]
    assert projects["VT16"]["state"] == "X" and projects["VT16"]["project_id"] == "Vital_Saskatoon"
    assert claims["VT05"]["scope"] == "north_t_to_vital"
    assert claims["VT18"]["scope"] == "north_t_to_src"
    assert all(row["commercial_network_ready"] == "False" for row in projects.values())
