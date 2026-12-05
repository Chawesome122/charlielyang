"""Rebuild the China rare-earth warning-time and missing-information analysis."""

import csv
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from weaponized.opacity.warning import (
    WarningPhase, majority_weight_breakpoint, missing_binary_bounds,
    score_interval_one_known, weighted_mean_bounds,
)

ROOT = Path(__file__).resolve().parents[1]
FREEZE = date(2026, 10, 11)
OCTOBER = date(2025, 10, 9)
SUSPENSION = date(2025, 11, 7)
LEADS = Path("data/processed/opacity_disclosure/selected_policy_lead_times.csv")
INTERVENTIONS = Path("data/processed/opacity_disclosure/selected_amendments.csv")
SELECTED_NOTICES = {"18", "56", "57", "61", "62"}


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_rows(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_phase_records(root):
    source_rows = [row for row in read_rows(root / LEADS)
                   if row["notice_number"] in SELECTED_NOTICES
                   and row["evidence_scope"] == "selected_rare_earth_licensing_measure"]
    amendment_rows = [row for row in read_rows(root / INTERVENTIONS)
                      if row["intervention_id"] == "MOFCOM-2025-70"]
    if (len(amendment_rows) != 1 or len(source_rows) != 6 or len({r["phase_id"] for r in source_rows}) != 6
            or {r["notice_number"] for r in source_rows} != SELECTED_NOTICES):
        raise ValueError("Selected warning-event corpus or suspension is missing or duplicated")
    amendment = amendment_rows[0]
    if (amendment["info_public_date"], amendment["effective_date"]) != (str(SUSPENSION), str(SUSPENSION)):
        raise ValueError("Public and legal-effect clocks for the suspension disagree with the registered scope")
    phases, evidence = [], []
    for row in source_rows:
        published = date.fromisoformat(row["info_public_date"])
        announced_effect = date.fromisoformat(row["printed_effective_date"])
        suspension = date.fromisoformat(row["suspension_public_date"]) if row["suspension_public_date"] else None
        if (suspension is not None
                and (row["suspension_claim_id"], str(suspension)) != (amendment["claim_id"], str(SUSPENSION))):
            raise ValueError(f"Invalid selected suspension evidence at {row['phase_id']}")
        phase = WarningPhase(row["phase_id"], row["notice_number"], published, announced_effect, suspension)
        result = phase.observed_path(FREEZE)
        reported_lead = int(row["announced_lead_days"])
        if (reported_lead != result["announced_warning_days"]
                or (result["state_at_cutoff"] == "suspended_before_printed_effect")
                != (row["suspended_before_activation"] == "True")):
            raise ValueError(f"Derived chronology disagrees with source-bound lead ledger at {phase.phase_id}")
        phases.append(phase)
        evidence.append(dict(
            phase_id=phase.phase_id, notice_number=phase.notice_number,
            announcement_public_date=published, printed_effective_date=announced_effect,
            documented_suspension_public_date=suspension,
            announcement_claim_id=row["effect_claim_id"], announcement_source_sha256=row["source_sha256"],
            suspension_claim_id=row["suspension_claim_id"],
            suspension_source_sha256=amendment["source_sha256"] if suspension else None,
            **result, role="selected_issued_legal_chronology",
            licensing_or_behavioral_outcome_identified=False,
        ))
    return phases, evidence


def asof_replay(phases):
    origins = {FREEZE}
    for p in phases:
        origins.update(day for event in (p.publication, p.effective, p.suspension) if event
                       for day in (event - timedelta(days=1), event) if day <= FREEZE)
    counts = []
    for origin in sorted(origins):
        known = [p for p in phases if p.publication <= origin]
        states = [p.as_of(origin) for p in known]
        pending = [p for p, state in zip(known, states, strict=True) if state == "announced_future_effect"]
        counts.append(dict(
            as_of_public_date=origin,
            disclosed_selected_phases=len(known),
            reached_printed_effect=states.count("printed_effect_reached"),
            reached_printed_effect_and_suspended=states.count("printed_effect_then_suspension"),
            future_effect_pending=len(pending),
            suspended_before_printed_effect=states.count("suspended_before_printed_effect"),
            shortest_pending_printed_lead_days=min(((p.effective - origin).days for p in pending), default=None),
            longest_pending_printed_lead_days=max(((p.effective - origin).days for p in pending), default=None),
            evidence_class="selected_public_legal_schedule_replay",
            complete_policy_event_universe_admitted=False,
        ))
    return counts


def missing_event_sensitivity(evidence):
    reached = [row for row in evidence if row["operative_warning_days"] is not None]
    short = sum(int(row["operative_warning_days"] < 7) for row in reached)
    outputs = []
    for cap in (0, 1, 2, 3, 6, 12):
        lower, upper = missing_binary_bounds(short, len(reached), cap)
        outputs.append(dict(
            selected_activated_phases=len(reached), selected_short_warning_activations=short,
            short_warning_threshold_days_exclusive=7, assumed_maximum_omitted_activations=cap,
            sharp_lower_share=float(lower), sharp_upper_share=float(upper),
            evidence_class="conditional_event_omission_bound",
            majority_robust=lower > Fraction(1, 2), coverage_assumption_empirically_verified=False,
        ))
    return outputs


def scheme_sensitivity(evidence):
    output = []
    for cohort, rows in (("all_selected_notices", evidence),
                         ("october_9_selected_notices", [r for r in evidence if r["announcement_public_date"] == OCTOBER])):
        flags = [int(row["state_at_cutoff"] == "suspended_before_printed_effect") for row in rows]
        notices = {}
        for row, flag in zip(rows, flags, strict=True):
            notices.setdefault(row["notice_number"], []).append(flag)
        balanced = [Fraction(sum(positions), len(positions)) for positions in notices.values()]
        for unit, values in (("phase", flags), ("notice_within_notice_equal_phase", balanced)):
            breakpoint = majority_weight_breakpoint(values)
            for ratio in (Fraction(1), Fraction(3, 2), Fraction(2), Fraction(4)):
                lower, upper = weighted_mean_bounds(values, ratio)
                output.append(dict(
                    cohort=cohort, weighting_unit=unit, units=len(values), maximum_relative_weight=float(ratio),
                    sharp_lower_preentry_suspension_share=float(lower), sharp_upper_preentry_suspension_share=float(upper),
                    break_even_relative_weight_for_majority=float(breakpoint) if breakpoint is not None else None,
                    evidence_class="conditional_policy_weight_bound",
                    strict_majority_robust=lower > Fraction(1, 2), empirical_exposure_weights_used=False,
                ))
    return output


def complete_score_envelopes(evidence):
    # A same-day printed-effect observation at its own first disclosure is a
    # conditional maximum-O4 anchor. All the other nine scores remain unknown.
    event_dates = {r["announcement_public_date"] for r in evidence if r["operative_warning_days"] == 0}
    outputs = []
    for issue in sorted(event_dates):
        for weights, coefficient in (
            ("blueprint_full_ten_item_weights", Fraction(35, 300)),
            ("equal_pillars", Fraction(1, 9)),
            ("equal_indicators", Fraction(1, 10)),
        ):
            lo, hi = score_interval_one_known(4, coefficient)
            outputs.append(dict(
                public_issue_date=issue, weighting=weights, conditional_o4=4, other_unknown_indicator_values=9,
                minimum_complete_score_if_all_indicators_definable=float(lo),
                maximum_complete_score_if_all_indicators_definable=float(hi),
                evidence_class="conditional_complete_score_bound", headline_score_admitted=False,
            ))
    return outputs


def build(root=ROOT):
    phases, evidence = build_phase_records(root)
    replay = asof_replay(phases)
    omissions = missing_event_sensitivity(evidence)
    weights = scheme_sensitivity(evidence)
    envelopes = complete_score_envelopes(evidence)
    folder = root / "data/processed/opacity_warning"
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in (("selected_phase_paths", evidence), ("vintage_replay", replay),
                       ("omitted_event_sensitivity", omissions), ("policy_weight_sensitivity", weights),
                       ("conditional_score_envelopes", envelopes)):
        write_rows(folder / f"{name}.csv", rows)
    delayed = [p for p in evidence if p["waiting_days_before_suspension"] is not None]
    short = [p for p in evidence if p["operative_warning_days"] == 0]
    status = dict(
        passed=True, information_cutoff=str(FREEZE), selected_phase_count=len(evidence),
        no_notice_days_between_publication_and_printed_effect=len(short),
        mean_announced_warning_days=sum(p["announced_warning_days"] for p in evidence) / len(evidence),
        pre_effect_suspension_count=len(delayed),
        scheduled_phase_days_before_suspension=sum(p["waiting_days_before_suspension"] for p in delayed),
        remaining_announced_days_at_suspension=sorted(p["planned_days_remaining_at_suspension"] for p in delayed),
        vintage_origins=len(replay), omitted_event_sensitivity_rows=len(omissions),
        weighting_sensitivity_rows=len(weights), conditional_score_envelopes=len(envelopes),
        source_table_sha256={str(path): sha256((root / path).read_bytes()).hexdigest() for path in (LEADS, INTERVENTIONS)},
        independently_coded=False, policy_event_universe_complete=False,
        headline_spoi_identified=False, project_effect_estimated=False,
    )
    report = json.dumps(status, indent=2) + "\n"
    (root / "outputs/diagnostics/opacity_warning_validation.json").write_text(report)
    print(report, end="")
    return status


if __name__ == "__main__":
    build()
