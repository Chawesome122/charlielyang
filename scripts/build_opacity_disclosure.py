"""Build the isolated historical licensing disclosure evidence audit."""
import csv
from datetime import date
import json
from pathlib import Path

from weaponized.opacity.disclosure_evidence import (one_text, parse_annual_report,
                                                     read_snapshot, selected_policy_lead_times)


ROOT = Path(__file__).resolve().parents[1]
FREEZE = date(2026, 10, 11)
CLAIMS = {
    "OP-INFO-LAW-GOV": [
        ("general_licensing_information", "#UCAP-CONTENT p", "（五）办理行政许可和其他对外管理服务事项的依据、条件、程序以及办理结果", True, None),
        ("non_disclosure_exceptions", "#UCAP-CONTENT p", "第十四条 依法确定为国家秘密", True, None),
        ("specified_departments_annual_calendar", "#UCAP-CONTENT p", "第四十九条 县级以上人民政府部门", True, 31),
        ("annual_reporting_content", "#UCAP-CONTENT p", "第五十条 政府信息公开工作年度报告应当包括", True, None),
    ],
    "OP-DUAL-USE-792-GOV": [
        ("decision_clock_working_days", "#UCAP-CONTENT p", "第十七条 国务院商务主管部门应当自受理", True, 45),
        ("high_level_approval_exception", "#UCAP-CONTENT p", "对国家安全和利益有重大影响的两用物项出口", True, None),
        ("review_time_excluded", "#UCAP-CONTENT p", "所需时间不计算在本条第一款规定的出口许可审查期限内", False, None),
    ],
    "OP-DUAL-USE-GUIDE": [
        ("maximum_certificates_per_split_application", "p", "为便利出口经营者分批出口，一份申请表可申请分领多个许可证，最多不超过12个", False, 12),
        ("returned_application_clock_restart", "p", "审查时间自商务部收到符合规定的完整材料之日起开始计算", False, None),
    ],
    "OP-DUAL-USE-LICENSE-PAGE": [
        ("service_page_decision_clock_working_days", "tr", "办结时限 45个工作日", True, 45),
    ],
}


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_rows(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def claim(source, role, quote, locator, native_quantity=None):
    return dict(
        claim_id=f"{source['source_id']}:{role}", evidence_role=role, source_id=source["source_id"],
        source_sha256=source["sha256"], source_url=source["source_url"],
        info_public_date=source["info_public_date"], locator=locator, quote=quote,
        native_quantity=native_quantity, headline_score_admitted=False,
    )


def build(root=ROOT):
    sources = json.loads((root / "metadata/opacity_disclosure_sources.json").read_text())
    evidence = root / "data/processed/opacity_disclosure"
    evidence.mkdir(parents=True, exist_ok=True)
    claims, annual, clocks = [], [], []
    for source in sources:
        soup, raw_clock = read_snapshot(root, source, FREEZE)
        clocks.append(dict(source_id=source["source_id"], source_sha256=source["sha256"],
                           source_url=source["source_url"], clock_field=source["clock_meta"], raw_clock=raw_clock,
                           visible_public_timestamp=source.get("visible_public_timestamp"),
                           info_public_date=source["info_public_date"], original_at_vintage_bytes_certified=False))
        if "report_year" in source:
            annual_row = parse_annual_report(soup, source["report_year"], source["info_public_date"])
            count_claim = claim(source, "annual_agency_licensing_decisions", annual_row["quote"],
                                "HTML Part II, Article 20 (5), administrative licensing table row",
                                annual_row["agency_wide_administrative_licensing_decisions"])
            period_claim = claim(source, "reported_period", annual_row["period_quote"], "HTML report opening paragraph")
            claims.extend([count_claim, period_claim])
            annual.append(annual_row | {key: count_claim[key] for key in
                                         ("source_id", "source_sha256", "source_url", "info_public_date", "locator", "claim_id")})
        else:
            for role, selector, token, prefix, native_quantity in CLAIMS[source["source_id"]]:
                quote = one_text(soup, selector, token, prefix=prefix)
                if native_quantity is not None and str(native_quantity) not in quote:
                    raise ValueError(f"Native count or clock missing from claim text: {role}")
                claims.append(claim(source, role, quote, f"HTML {selector}", native_quantity))
    parent = root / "data/processed/china_ree_legal"
    clauses = {row["claim_id"]: row for row in read_rows(parent / "clauses.csv")}
    leads = selected_policy_lead_times(read_rows(parent / "phases.csv"), clauses, FREEZE)
    suspension = clauses["CHINA-REE:70:enumerated_suspension"]
    affected = [row for row in leads if row["suspension_claim_id"] == suspension["claim_id"]]
    if (not affected or {row["suspension_public_date"] for row in affected} != {suspension["info_public_date"]}
            or len({row["notice_number"] for row in affected}) != 6):
        raise ValueError("Suspension phase links and source clock disagree")
    amendments = [dict(
        intervention_id="MOFCOM-2025-70", source_id=suspension["source_id"],
        source_sha256=suspension["source_sha256"], source_url=suspension["source_url"],
        info_public_date=suspension["info_public_date"], effective_date=suspension["info_public_date"],
        claim_id=suspension["claim_id"], quote=suspension["quote"], locator=suspension["locator"],
        affected_notices=len({row["notice_number"] for row in affected}),
        affected_phases=len(affected), confirmed_distinct_interventions=1,
        selected_change="suspension", complete_rolling_amendment_count=False,
        adverse_reversal_admitted=False, daily_o10_admitted=False,
    )]
    for name, data in {
        "claims": claims, "agency_annual_reporting": annual, "source_clocks": clocks,
        "selected_policy_lead_times": leads, "selected_amendments": amendments,
    }.items():
        write_rows(evidence / f"{name}.csv", data)
    rare_earth = [row for row in leads if row["selected_announcement_o4_rubric"] is not None]
    validation = dict(
        passed=True, freeze=FREEZE.isoformat(), source_snapshots=len(sources), source_claims=len(claims),
        agency_annual_reports=len(annual),
        agency_wide_reported_decisions=[row["agency_wide_administrative_licensing_decisions"] for row in annual],
        agency_report_days_after_period_end=[row["days_after_period_end"] for row in annual],
        selected_phases=len(leads), selected_rare_earth_phases=len(rare_earth),
        selected_rare_earth_same_day_phases=sum(row["announced_lead_days"] == 0 for row in rare_earth),
        selected_rare_earth_suspended_before_activation=sum(row["suspended_before_activation"] for row in rare_earth),
        selected_suspension_interventions=len(amendments),
        report_calendar_for_rare_earth_sector_identified=False,
        published_rare_earth_license_reporting_denominator_identified=False,
        actual_rare_earth_license_outcome_observed=False,
        event_search_universe_adjudicated=False, independent_blinded_coding_completed=False,
        empirical_indicator_cells_admitted=0, headline_spoi_identified=False,
    )
    out = root / "outputs/diagnostics/opacity_disclosure_validation.json"
    out.write_text(json.dumps(validation, indent=2) + "\n")
    return validation


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
