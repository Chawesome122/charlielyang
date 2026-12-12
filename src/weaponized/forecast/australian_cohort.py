"""Reconstruct reported project endpoints from two Australian workbook editions."""

from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
import re
import unicodedata

from weaponized.io.ooxml import Workbook


NATIVE_COLUMNS = {
    "A": ("commodity_group", "Commodity Group"),
    "B": ("project", "Project"),
    "C": ("company", "Company"),
    "D": ("state", "State"),
    "E": ("latitude", "Latitude"),
    "F": ("longitude", "Longitude"),
    "G": ("project_type", "Type"),
    "H": ("stage_printed", "Status"),
    "I": ("annual_new_capacity_printed", "Annual Estimated New Capacity"),
    "J": ("capacity_unit_printed", "Capacity Unit"),
    "K": ("resource_printed", "Resource"),
    "L": ("construction_employment_printed", "Construction Employment Estimate"),
    "M": ("operating_employment_printed", "Operating Employment Estimate"),
    "N": ("cost_aud_million_printed", "Cost Estimate $Am"),
    "O": ("estimated_start_printed", "Estimated Start Commercial Operation"),
    "P": ("critical_mineral_printed", "Critical mineral"),
}
ORDER = ("announced", "feasibility", "committed", "completed")
RANK = dict(zip(ORDER, range(len(ORDER))))
STAGE_NAMES = {
    "publicly announced": "announced", "publicly_announced": "announced",
    "definitive feasibility": "feasibility", "advanced feasibility": "feasibility",
    "committed": "committed", "completed": "completed",
}
RARE_EARTH = re.compile(r"\brare[\s-]*earth", re.IGNORECASE)
EXACT_TARGET_YEAR = re.compile(r"20[0-9]{2}\Z")
OUTPUT_FORMS = (
    ("concentrate", re.compile(r"\b(?:rare[\s-]*earths?|NdPr|xenotime)(?:\s+mineral)?\s+concentrate", re.IGNORECASE)),
    ("carbonate", re.compile(r"\brare[\s-]*earths?\s+carbonate", re.IGNORECASE)),
    ("oxide", re.compile(r"\brare[\s-]*earths?\s+oxide", re.IGNORECASE)),
    ("magnet", re.compile(r"\b(?:NdFeB|rare[\s-]*earths?)\s+(?:permanent\s+)?magnets?\b", re.IGNORECASE)),
)
EXCEL_EPOCH = date(1899, 12, 30)
STATES = {"NSW", "NT", "QLD", "SA", "TAS", "VIC", "WA"}


def normalize(label):
    return " ".join(unicodedata.normalize("NFKC", label).casefold().split())


def project_key(project, state):
    # Retain punctuation and numerals so phases and changed names remain distinct.
    return normalize(project), normalize(state)


def rare_earth_name_or_resource(row):
    return bool(RARE_EARTH.search(f"{row['project']} {row['resource_printed']}"))


def rare_earth_product_forms(resource):
    """Identify explicit product descriptions, with no operational stage inference."""
    return "|".join(form for form, pattern in OUTPUT_FORMS if pattern.search(resource))


def _project_rows(rows, bindings, sheet, critical_view):
    header = dict(rows)[7]
    expected = {key: caption for key, (_, caption) in NATIVE_COLUMNS.items() if not (critical_view and key == "P")}
    if {key: value.strip() for key, value in header.items()} != expected:
        raise ValueError(f"Unexpected project columns in {sheet}")
    for number, cells in rows:
        if number <= 7 or not cells.get("B"):
            continue
        row = {field: cells.get(key, "") for key, (field, _) in NATIVE_COLUMNS.items()}
        if not row["commodity_group"] or row["state"] not in STATES:
            raise ValueError(f"Unclassified commodity or state in {sheet} row {number}")
        yield dict(
            **bindings, sheet=sheet, source_row=number, **row,
            stage=STAGE_NAMES[normalize(row["stage_printed"])],
            lexical_rare_earth=rare_earth_name_or_resource(row),
            explicit_rare_earth_product_forms=rare_earth_product_forms(row["resource_printed"]),
        )


def _completed_rows(rows, bindings):
    expected = ["Project", "Company", "State", "Capital expenditure ($m)", "Resource", "Completed in the 12 Months Prior to:"]
    if list(dict(rows)[7].values()) != expected:
        raise ValueError("Unexpected rolling completion table columns")
    for number, record in rows:
        if number > 7 and record.get("A"):
            date_upper = EXCEL_EPOCH + timedelta(days=int(record["F"]))
            yield dict(
                **bindings, sheet="Completed Stage", source_row=number,
                project=record["A"], company=record.get("B", ""), state=record["C"],
                cost_aud_million_printed=record.get("D", ""), resource_printed=record.get("E", ""),
                window_end=date_upper.isoformat(),
                window_begin_previous_year=date_upper.replace(year=date_upper.year - 1).isoformat(),
                event_definition="publisher_rolling_completed_stage_not_exact_physical_event",
            )


def read_edition(root, registry):
    path = root / registry["archive_path"]
    if sha256(path.read_bytes()).hexdigest() != registry["sha256"]:
        raise ValueError("Australian workbook archive bytes differ from the registered upload")
    if registry["info_public_date"] is not None or registry["exact_workbook_public_date"] is not None:
        raise ValueError("The original public clocks for these exact workbooks are unresolved")
    source_year = registry["edition"]
    b = Workbook(path)
    if b.properties["created"] != registry["workbook_core_created_utc"] or b.properties["modified"] != registry["workbook_core_modified_utc"]:
        raise ValueError("Australian workbook core times no longer match the registered upload")
    binding = dict(edition=source_year, source_id=registry["source_id"], source_sha256=registry["sha256"],
                   observation_snapshot_date=registry["snapshot_date"], evidence_public_clock="",
                   eligible_forecast_origin=False)
    sheets = {s.name: list(b.rows(s.name)) for s in b.sheets}
    if set(sheets["About"][0][1]) != {"F"} or "Commonwealth of Australia" not in sheets["About"][0][1]["F"]:
        raise ValueError("Missing expected workbook attribution")
    if ("Hydrogen" in sheets) != (source_year == 2024):
        raise ValueError("Workbook commodity coverage no longer matches the registered editions")
    records = list(_project_rows(sheets["Consolidated"], binding, "Consolidated", False))
    critical = list(_project_rows(sheets["Critical minerals"], binding, "Critical minerals", True))
    completed = list(_completed_rows(sheets["Completed Stage"], binding))
    summary = [row for _, row in sheets["Summary"] if row.get("B") in {"Grand Total", "Total"}]
    if len(summary) != 1:
        raise ValueError("Missing unique printed Summary total")
    summary_by_stage = dict(zip(ORDER, (int(summary[0][key]) for key in ("C", "D", "F", "H"))))
    inventory = []
    for she in b.sheets:
        cells = sheets[she.name]
        role = {
            "Table of Contents": "navigation",
            "About": "licence_attribution_disclaimer",
            "Summary": "cached_admin_aggregates",
            "Consolidated": "primary_project_roster",
            "Critical minerals": "overlapping_subset",
            "Completed Stage": "separate_rolling_windows",
        }.get(she.name, "overlapping_commodity_view")
        inventory.append(dict(**binding, sheet=she.name, worksheet_member=she.path,
                              sheet_state=she.state, role=role, nonempty_rows=len(cells),
                              nonempty_cells=sum(len(row) for _, row in cells),
                              first_nonempty_row=cells[0][0], last_nonempty_row=cells[-1][0],
                              external_parts_present=len(b.external_parts), external_parts_followed=False))
    return records, critical, completed, inventory, summary_by_stage


def harmonized_roster(records):
    registry, duplicates = {}, []
    for row in records:
        if row["commodity_group"] == "Hydrogen":
            continue
        key = project_key(row["project"], row["state"])
        if key in registry:
            previous = registry[key]
            columns = [column for column, _ in NATIVE_COLUMNS.values()]
            if any(previous[column] != row[column] for column in columns):
                raise ValueError(f"Ambiguous within-edition identity key {key!r}")
            duplicates.append(dict(edition=row["edition"], project=row["project"], state=row["state"],
                                   retained_source_row=previous["source_row"], duplicate_source_row=row["source_row"],
                                   exact_native_cell_duplicate=True))
            continue
        registry[key] = row
    return registry, duplicates


def compare_endpoints(baseline, followup):
    """Classify level snapshots without inferring physical transitions or exits."""
    rows = []
    for key in sorted(baseline.keys() | followup.keys()):
        old, new = baseline.get(key), followup.get(key)
        anchor = old or new
        if old and new:
            shift = RANK[new["stage"]] - RANK[old["stage"]]
            classification = "advanced" if shift > 0 else "receded" if shift < 0 else "unchanged"
        else:
            classification = "baseline_only" if old else "followup_only"
        rows.append(dict(project=anchor["project"], state=anchor["state"],
                         baseline_row=old["source_row"] if old else "",
                         baseline_source_id=old["source_id"] if old else "",
                         baseline_stage=old["stage"] if old else "",
                         baseline_lexical_rare_earth=old["lexical_rare_earth"] if old else "",
                         baseline_company=old["company"] if old else "",
                         baseline_estimated_start_printed=old["estimated_start_printed"] if old else "",
                         followup_row=new["source_row"] if new else "",
                         followup_source_id=new["source_id"] if new else "",
                         followup_stage=new["stage"] if new else "",
                         followup_lexical_rare_earth=new["lexical_rare_earth"] if new else "",
                         followup_company=new["company"] if new else "",
                         followup_estimated_start_printed=new["estimated_start_printed"] if new else "",
                         reported_company_text_differs=bool(old and new and normalize(old["company"]) != normalize(new["company"])),
                         relation=classification, physical_transition_verified=False,
                         event_date_verified=False, failure_or_suspension_verified=False, censoring_verified=False,
                         eligible_for_physical_hazard=False))
    return rows


def start_target_revisions(rows):
    """Compare unchanged exact-year data types among matched active endpoints."""
    results = []
    for row in rows:
        if row["baseline_stage"] not in ORDER[:-1] or row["followup_stage"] not in ORDER[:-1]:
            continue
        old, new = (row[key].strip() for key in ("baseline_estimated_start_printed", "followup_estimated_start_printed"))
        exact = bool(EXACT_TARGET_YEAR.fullmatch(old) and EXACT_TARGET_YEAR.fullmatch(new))
        delta = int(new) - int(old) if exact else None
        relation = ({-1: "earlier", 0: "same", 1: "later"}[(delta > 0) - (delta < 0)]
                    if delta is not None else "incomparable_or_missing")
        results.append(dict(
            project=row["project"], state=row["state"], baseline_row=row["baseline_row"], followup_row=row["followup_row"],
            baseline_lexical_rare_earth=row["baseline_lexical_rare_earth"], baseline_estimated_start_printed=old,
            followup_estimated_start_printed=new, both_exact_year_targets=exact,
            target_change_calendar_years=delta, revision=relation, actual_commissioning_delay_verified=False,
        ))
    return results


def endpoint_bounds(rows, cohort):
    """Finite-roster identification regions; all unmatched endpoints are free."""
    qualifying = [row for row in rows if row["baseline_stage"] in ORDER[:-1]]
    cases = [("all_active", qualifying)]
    cases += [(stage, [row for row in qualifying if row["baseline_stage"] == stage]) for stage in ORDER[:-1]]
    out = []
    for initial_stage, cohort_rows in cases:
        n = len(cohort_rows)
        if n == 0:
            continue
        missing = sum(row["relation"] == "baseline_only" for row in cohort_rows)
        outcomes = (
            ("higher_reporting_stage", lambda row: row["relation"] == "advanced"),
            ("reported_completed_stage", lambda row: row["followup_stage"] == "completed"),
        )
        for endpoint, occurred in outcomes:
            known = sum(occurred(row) for row in cohort_rows)
            out.append(dict(cohort=cohort, initial_stage=initial_stage, endpoint=endpoint,
                            denominator_baseline_rows=n, linked_endpoints=n - missing,
                            observed_at_endpoint=known, unresolved_followup=missing,
                            lower=int(known) / n, upper=(known + missing) / n,
                            assumptions="finite_baseline_roster_unresolved_outcomes_unrestricted",
                            confidence_interval=False, physical_hazard_estimated=False))
    return out


def descriptive_transitions(rows, cohort):
    """Quantify reported stage endpoints, retaining missingness in denominators."""
    raw = Counter((row["baseline_stage"], row["followup_stage"] or "unresolved")
                  for row in rows if row["baseline_stage"])
    included = Counter(row["baseline_stage"] for row in rows if row["baseline_stage"])
    return [dict(cohort=cohort, baseline_stage=a, followup_stage=b, registered_rows=raw[a, b],
                 baseline_rows=included[a], observed_cell_share=raw[a, b] / included[a],
                 physical_transition_probability=False)
            for a in ORDER if included[a] for b in (*ORDER, "unresolved")]
