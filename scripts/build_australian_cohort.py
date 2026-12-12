"""Rebuild audited administrative progression using the two supplied originals."""

from collections import Counter
import csv
import json
from pathlib import Path

from weaponized.forecast.australian_cohort import (
    ORDER,
    compare_endpoints,
    descriptive_transitions,
    endpoint_bounds,
    harmonized_roster,
    project_key,
    read_edition,
    start_target_revisions,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/australian_cohort"
DIAG = ROOT / "outputs/diagnostics/australian_cohort_validation.json"
FREEZE = "2026-10-11"
CANDIDATES = (
    ("Eneabba Rare Earths Processing Plant", "Eneabba Rare Earths Refinery", "WA", "similar_site_with_changed_label"),
    ("Goschen Rare Earths and Mineral Sands Project (Stages 1 and 1A)",
     "Goschen Rare Earths and Mineral Sands Project (Stage 1)", "VIC", "phase_scope_differs"),
    ("Goschen Rare Earths and Mineral Sands Project (Stages 1 and 1A)",
     "Goschen Rare Earths and Mineral Sands (Stage 2)", "VIC", "phase_scope_differs"),
    ("Yangibana", "Yangibana (Stage 1)", "WA", "unphased_baseline_to_phase"),
    ("Yangibana", "Yangibana (Stage 2)", "WA", "unphased_baseline_to_phase"),
)


def write_csv(name, records):
    if not records:
        raise ValueError(f"Registered cohort artifact has no rows: {name}")
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def compare_completed_windows(completed, before, after):
    linked = []
    for row in completed:
        key = project_key(row["project"], row["state"])
        earlier = before.get(key, {})
        current = after.get(key, {})
        linked.append(dict(**row, baseline_named_match=bool(earlier), followup_named_match=bool(current),
                           baseline_stage=earlier.get("stage", ""), followup_stage=current.get("stage", ""),
                           baseline_lexical_rare_earth=earlier.get("lexical_rare_earth", ""),
                           followup_lexical_rare_earth=current.get("lexical_rare_earth", ""),
                           physical_commissioning_admitted=False))
    return linked


def screen_candidate_links(before, after):
    rows = []
    for name, candidate, state, reason in CANDIDATES:
        old_row = before.get(project_key(name, state))
        new_row = after.get(project_key(candidate, state))
        if old_row is None or new_row is None:
            raise ValueError("Reviewed name-change candidate no longer matches the registered scope")
        rows.append(dict(baseline_project=name, followup_candidate=candidate, recorded_state=state,
                         baseline_source_row=old_row["source_row"], followup_source_row=new_row["source_row"],
                         baseline_company=old_row["company"], followup_company=new_row["company"],
                         baseline_resources=old_row["resource_printed"], followup_resources=new_row["resource_printed"],
                         baseline_stage=old_row["stage"], followup_stage=new_row["stage"],
                         adjudication=reason, accepted_exact_identity_link=False))
    return rows


def main():
    source_registry = json.loads((ROOT / "metadata/australian_cohort_sources.json").read_text())
    sources = {source["edition"]: source for source in source_registry}
    if set(sources) != {2024, 2025} or len(source_registry) != 2:
        raise ValueError("Exactly the two registered workbook editions are required")
    loaded = {year: read_edition(ROOT, record) for year, record in sources.items()}
    panel, duplicate_rows, scope = {}, [], []
    for year, (records, critical, completed, _, printed_totals) in loaded.items():
        panel[year], duplicates = harmonized_roster(records)
        duplicate_rows.extend(duplicates)
        stage_counts = Counter(row["stage"] for row in records)
        hydrogen = [row for row in records if row["commodity_group"] == "Hydrogen"]
        selected = list(panel[year].values())
        cleaned_counts = Counter(row["stage"] for row in selected)
        expected_summary_counts = Counter(stage_counts)
        for dup in duplicates:
            expected_summary_counts[next(row["stage"] for row in records if row["source_row"] == dup["duplicate_source_row"])] -= 1
        if expected_summary_counts != printed_totals:
            raise ValueError("Duplicate-corrected counts disagree with the original Summary cells")
        scope.append(dict(
            edition=year, reporting_period=f"{year - 1}-11 through {year}-10",
            snapshot=sources[year]["snapshot_date"], raw_consolidated_rows=len(records),
            raw_consolidated_columns=16, critical_view_rows=len(critical), rolling_completed_rows=len(completed),
            hydrogen_rows_outside_common_scope=len(hydrogen), exact_duplicates_removed=len(duplicates),
            harmonized_roster_rows=len(selected), harmonized_active_rows=sum(row["stage"] != "completed" for row in selected),
            raw_summary_stage_counts=json.dumps(printed_totals, separators=(",", ":")),
            harmonized_stage_counts=json.dumps({stage: cleaned_counts[stage] for stage in ORDER}, separators=(",", ":")),
            harmonized_rows_by_state=json.dumps(dict(sorted(Counter(row["state"] for row in selected).items())),
                                                separators=(",", ":")),
            lexical_rare_earth_rows=sum(row["lexical_rare_earth"] for row in selected),
            report_selection_rule="estimated_capex_at_least_AUD50m_and_potential_FID_within_five_years",
            representative_physical_risk_set=False,
        ))
    before, after = panel[2024], panel[2025]
    comparisons = compare_endpoints(before, after)
    rare_only = [row for row in comparisons if row["baseline_lexical_rare_earth"] or row["followup_lexical_rare_earth"]]
    rare_baseline = [row for row in rare_only if row["baseline_lexical_rare_earth"]]
    bounds = endpoint_bounds(comparisons, "harmonized_roster") + endpoint_bounds(rare_baseline, "baseline_lexical_rare_earth")
    transitions = descriptive_transitions(comparisons, "harmonized_roster") + descriptive_transitions(
        rare_baseline, "baseline_lexical_rare_earth")
    active_rare = [row for row in rare_baseline if row["baseline_stage"] != "completed"]
    completed_links = compare_completed_windows(loaded[2025][2], before, after)
    latest_end = max(row["window_end"] for row in completed_links)
    latest = [row for row in completed_links if row["window_end"] == latest_end]
    vintage = [
        dict(
            **source,
            cutoff=FREEZE,
            allowed_for_retrospective_administrative_description=True,
            included_in_historical_forecast_origins=False,
            reason="exact_byte_publication_clock_unverified_independent_of_report_publication",
        )
        for source in sources.values()
    ]
    candidate_links = screen_candidate_links(before, after)
    revisions = start_target_revisions(comparisons)
    OUT.mkdir(parents=True, exist_ok=True)
    tables = {
        "native_project_rows": loaded[2024][0] + loaded[2025][0],
        "critical_mineral_view": loaded[2024][1] + loaded[2025][1],
        "completed_stage_rows": loaded[2024][2] + loaded[2025][2],
        "sheet_inventory": loaded[2024][3] + loaded[2025][3],
        "scope": scope,
        "duplicates": duplicate_rows,
        "coverage_links": comparisons,
        "rare_earth_links": rare_only,
        "completed_window_links": completed_links,
        "candidate_links": candidate_links,
        "progression_bounds": bounds,
        "stage_transitions": transitions,
        "start_target_revisions": revisions,
        "vintage_admission": vintage,
    }
    for name, rows in tables.items():
        write_csv(name, rows)

    counts = Counter(row["relation"] for row in comparisons)
    rare_counts = Counter(row["relation"] for row in active_rare)
    observed_target_changes = Counter(row["revision"] for row in revisions if row["both_exact_year_targets"])
    rare_target_changes = Counter(row["revision"] for row in revisions
                                  if row["both_exact_year_targets"] and row["baseline_lexical_rare_earth"])
    report = dict(
        passed=True, workbooks_admitted_for_administrative_description=2, research_freeze=FREEZE,
        exact_workbook_bytes_verified_public_by_freeze=0, eligible_forecast_origin_rows=0,
        native_consolidated_rows=len(tables["native_project_rows"]), inspected_sheets=len(tables["sheet_inventory"]),
        comparable_roster_2024=len(before), comparable_roster_2025=len(after),
        exact_name_state_links=sum(counts[k] for k in ("unchanged", "advanced", "receded")),
        administrative_distinct_name_state_union=len(comparisons), harmonized_endpoint_counts=dict(sorted(counts.items())),
        rare_earth_screen_2024=scope[0]["lexical_rare_earth_rows"],
        rare_earth_screen_2025=scope[1]["lexical_rare_earth_rows"],
        rare_earth_active_baseline=len(active_rare), rare_earth_exact_name_state_links=len(active_rare) - rare_counts["baseline_only"],
        rare_earth_active_endpoint_counts=dict(sorted(rare_counts.items())),
        rarity_endpoint_bounds=[row for row in bounds if row["cohort"] == "baseline_lexical_rare_earth"
                                and row["initial_stage"] == "all_active"],
        matched_active_rows_with_two_printed_exact_year_targets=sum(observed_target_changes.values()),
        target_revision_counts=dict(sorted(observed_target_changes.items())),
        rare_earth_target_revision_counts=dict(sorted(rare_target_changes.items())),
        verified_actual_commissioning_delays_from_target_revisions=0,
        reviewed_candidate_links_excluded=len(candidate_links),
        latest_2025_workbook_completed_stage_window_end=latest_end, latest_window_rows=len(latest),
        latest_window_exact_baseline_matches=sum(row["baseline_named_match"] for row in latest),
        latest_window_exact_active_baseline_matches_absent_followup_roster=sum(
            row["baseline_stage"] in ORDER[:-1] and not row["followup_named_match"] for row in latest
        ),
        verified_physical_first_exit_spells=0, verified_project_failures_from_disappearance=0,
        verified_physical_censorings=0,
    )
    DIAG.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
