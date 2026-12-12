import json
from pathlib import Path

from weaponized.forecast.australian_cohort import (
    compare_endpoints,
    endpoint_bounds,
    harmonized_roster,
    project_key,
    rare_earth_product_forms,
    read_edition,
    start_target_revisions,
)
from weaponized.io.ooxml import Workbook


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = json.loads((ROOT / "metadata/australian_cohort_sources.json").read_text())


def test_xlsx_original_rows_and_snapshot_clocks():
    sources = {item["edition"]: item for item in REGISTRY}
    assert all(source["exact_workbook_public_date"] is None for source in sources.values())
    assert sources[2025]["workbook_core_created_utc"].startswith("2026-07-22")
    wb = Workbook(ROOT / sources[2025]["archive_path"])
    assert {s.name for s in wb.sheets} >= {"Consolidated", "Completed Stage", "Critical minerals"}
    assert wb.external_parts and not any(sheet.path.startswith("xl/externalLinks") for sheet in wb.sheets)
    assert dict(wb.rows("Consolidated"))[77] == dict(wb.rows("Consolidated"))[92]


def test_name_key_preserves_phase_and_state():
    assert project_key("  Mount WELD   Stage 1 ", "WA") == ("mount weld stage 1", "wa")
    assert project_key("Mine (Stage 1)", "NT") != project_key("Mine (Stage 2)", "NT")
    assert project_key("Mine", "WA") != project_key("Mine", "NT")
    assert rare_earth_product_forms("Mixed rare earth oxides, mixed rare earths concentrate, xenotime mineral concentrate") == "concentrate|oxide"


def test_workbooks_reproduce_links_and_partial_identification():
    old, new = [read_edition(ROOT, source)[0] for source in REGISTRY]
    baseline, dup_old = harmonized_roster(old)
    followup, dup_new = harmonized_roster(new)
    assert (len(old), len(new), len(baseline), len(followup)) == (476, 433, 407, 432)
    assert not dup_old and [row["duplicate_source_row"] for row in dup_new] == [92]
    panel = compare_endpoints(baseline, followup)
    assert sum(bool(row["baseline_row"] and row["followup_row"]) for row in panel) == 348
    rare = [row for row in panel if row["baseline_lexical_rare_earth"]]
    bins = {row["endpoint"]: (row["lower"], row["upper"])
            for row in endpoint_bounds(rare, "rare") if row["initial_stage"] == "all_active"}
    assert bins == {"higher_reporting_stage": (.05, .20), "reported_completed_stage": (0, .15)}
    more = [row for row in rare if row["relation"] == "baseline_only" and row["baseline_stage"] != "completed"]
    assert len(more) == 3
    assert not any(row["eligible_for_physical_hazard"] or row["censoring_verified"] for row in panel)
    targets = [row for row in start_target_revisions(panel) if row["both_exact_year_targets"]]
    assert len(targets) == 110 and sum(row["revision"] == "later" for row in targets) == 30
    nolans, = [row for row in targets if row["project"] == "Nolans Project"]
    assert nolans["target_change_calendar_years"] == 4
    assert not nolans["actual_commissioning_delay_verified"]


def test_any_missing_followup_outcome_forces_worst_case_bounds():
    rows = [
        {"baseline_stage": "committed", "followup_stage": "completed", "relation": "advanced"},
        {"baseline_stage": "committed", "followup_stage": "", "relation": "baseline_only"},
    ]
    reported = endpoint_bounds(rows, "test")
    assert len(reported) == 4
    assert all(row["lower"] == .5 and row["upper"] == 1 for row in reported)
