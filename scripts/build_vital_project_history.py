"""Reconstruct the North T campaign and the original Saskatoon project disclosures."""

import csv
from datetime import date
import json
from pathlib import Path

from weaponized.io.original_text import verify_original_quote

ROOT = Path(__file__).resolve().parents[1]
MODULE = "vital_project_history"


def read_claims(root, specifications, sources, freeze):
    claims = {}
    for spec in specifications:
        key = spec["claim_id"]
        source = sources[spec["source_id"]]
        lower = spec["event_date_lower"]
        upper = spec["event_date_upper"]
        public = source["info_public_date"]
        upper_bound_id = spec.get("upper_bound_claim_id", "")
        if upper_bound_id:
            bound = claims[upper_bound_id]
            if upper or bound["scope"] != spec["scope"] or bound["info_public_date"] > public:
                raise ValueError(f"Invalid narrowing claim at {key}")
            upper = bound["event_date_upper"]
        for field in filter(None, (lower, upper, public)):
            date.fromisoformat(field)
        target = spec["kind"].startswith("target_")
        if (key in claims or not upper or not public <= freeze
                or (lower and lower > upper)
                or (target and (not lower or public > lower))
                or (not target and upper > public)
                or (target and spec["state"])):
            raise ValueError(f"Invalid {MODULE} claim clock, type or ID at {key}")
        archive = root / source["archive_path"]
        if not verify_original_quote(archive, source["sha256"], spec["quote"], spec["pdf_page"]):
            raise ValueError(f"Missing original-page evidence at {key}")
        claims[key] = spec | {field: source[field] for field in (
            "source_url", "info_public_date", "retrieved_utc", "clock_basis"
        )} | dict(source_sha256=source["sha256"], locator=f"PDF page {spec['pdf_page']}",
                  event_date_upper=upper, upper_bound_claim_id=upper_bound_id,
                  evidence_role="historical_issuer_target" if target else "historical_issuer_reported")
    return claims


def calendar_windows(specs, claims):
    rows = []
    for key, entry_id, outcome_id, basis in specs:
        start = claims[entry_id]
        end = claims[outcome_id]
        if basis == "publication_to_publication":
            start_lo = start_hi = start["info_public_date"]
            end_lo = end_hi = end["info_public_date"]
        else:
            start_lo, start_hi = start["event_date_lower"], start["event_date_upper"]
            end_lo, end_hi = end["event_date_lower"], end["event_date_upper"]
        available = max(start["info_public_date"], end["info_public_date"])
        if not start_lo or not end_lo or not start_lo <= start_hi < end_lo <= end_hi <= available:
            raise ValueError(f"Unidentified or unordered date window at {key}")
        days_min = (date.fromisoformat(end_lo) - date.fromisoformat(start_hi)).days
        days_max = (date.fromisoformat(end_hi) - date.fromisoformat(start_lo)).days
        rows.append(dict(comparison_id=key, from_claim_id=entry_id, to_claim_id=outcome_id,
                         clock_basis=basis, from_date_lower=start_lo, from_date_upper=start_hi,
                         to_date_lower=end_lo, to_date_upper=end_hi, info_public_date=available,
                         minimum_calendar_days=days_min, maximum_calendar_days=days_max,
                         first_exit_risk_spell_admitted=False))
    return rows


def replay(claims, windows, freeze):
    """Apply the earliest source-supported clock to a fixed case's milestones."""
    rows = []
    origins = {claim["info_public_date"] for claim in claims.values()} | {freeze}
    for origin in sorted(origins):
        known = {key for key, row in claims.items() if row["info_public_date"] <= origin}
        pause = "VT12" in known
        owner_exit = "VT16" in known
        rows.append(dict(
            origin_date=origin, visible_claim_ids=";".join(sorted(known)), visible_claims=len(known),
            construction_snapshot_visible="VT04" in known, dms_feed_visible="VT07" in known,
            dms_feed_lower_bound_visible="VT23" in known, initial_carbonate_target_visible="VT06" in known,
            qualification_target_visible="VT09" in known, plans_rescoped_visible="VT10" in known,
            construction_pause_visible=pause, verified_demobilization_report_visible="VT14" in known,
            owner_exit_visible=owner_exit, local_bankruptcy_date_visible="VT17" in known,
            old_stockpile_delivery_to_src_visible="VT18" in known,
            visible_duration_comparisons=sum(row["info_public_date"] <= origin for row in windows),
            physical_state_continuity_established=False, qualified_commercial_output_admitted=False,
        ))
    return rows


def project_snapshots(activities, claims):
    rows = []
    for claim in claims.values():
        if not claim["state"]:
            continue
        lower = claim["event_date_lower"]
        upper = claim["event_date_upper"]
        rows.append(dict(
            record_id=claim["claim_id"], **activities[claim["scope"]], site_country="CAN",
            owner_parent="Vital Metals (historical sponsor; separate Canadian subsidiaries)",
            control_group_uncertainty="Trustee assignment concerns Vital Metals Canada Ltd, not Cheetah Resources.",
            state=claim["state"], state_evidence=claim["interpretation"],
            event_date_lower=lower, event_date_upper=upper,
            exact_event_date=lower if lower == upper else "", valid_date=upper,
            info_public_date=claim["info_public_date"], date_precision="day" if lower == upper else "interval",
            first_public_date_verified=False, publication_basis=claim["clock_basis"],
            capacity_native=None, native_unit=None,
            feedstock_origin="partial North T precursor route" if claim["scope"] in {"saskatoon", "vital_dms"} else "mine activity",
            financing="no observed continuing funding inferred", routes="historical transfers, eligible lot quantities unknown",
            process_yield="unobserved", utilization="unobserved", source_id=claim["source_id"],
            source_sha256=claim["source_sha256"], locator=claim["locator"], quote=claim["quote"],
            eligible_for_asof=True, commercial_network_ready=False,
            cancelled_projects_coverage="issuer scope only; broader failure discovery incomplete",
            evidence_role="issuer_reported_project_history", interpretation=claim["interpretation"],
            observation_kind=claim["kind"], state_entry_event_verified=False, pdf_page=claim["pdf_page"],
        ))
    return rows


def build(root=ROOT):
    config = json.loads((root / f"codebooks/{MODULE}.json").read_text())
    source_rows = json.loads((root / f"metadata/{MODULE}_sources.json").read_text())
    sources = {row["source_id"]: row for row in source_rows}
    freeze = config["freeze"]
    if len(sources) != len(source_rows) or freeze != "2026-10-11":
        raise ValueError("Duplicate Vital source ID or wrong information cutoff")
    claims = read_claims(root, config["claims"], sources, freeze)
    windows = calendar_windows(config["windows"], claims)
    history = replay(claims, windows, freeze)
    snapshots = project_snapshots(config["activities"], claims)
    out = root / f"data/processed/{MODULE}"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("claims", list(claims.values())), ("case_duration_bounds", windows),
                       ("origin_replay", history), ("project_snapshots", snapshots)):
        with (out / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    validation = dict(
        passed=True, information_cutoff=freeze, source_originals=len(sources),
        original_page_checks=len(claims), dated_case_windows=len(windows), information_origins=len(history),
        project_snapshots=len(snapshots), projects=len({x["project_id"] for x in snapshots}),
        activities=len({x["activity_id"] for x in snapshots}),
        matched_route_receipts_with_measured_mass=0, firmwide_bankruptcy_inferred=False,
        qualified_capacity_admitted=False, physical_first_exit_spells_admitted=0,
        future_reuse_of_site_identified=False, competing_risk_fit_admitted=False,
    )
    (root / f"outputs/diagnostics/{MODULE}_validation.json").write_text(json.dumps(validation, indent=2) + "\n")
    print(json.dumps(validation, indent=2))
    return validation


if __name__ == "__main__":
    build()
