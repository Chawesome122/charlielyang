"""Rebuild a reviewed endpoint crosswalk and a separate prospective route.

No extra stage is inferred from an issuer statement. The reported administrative
endpoint always comes from the second workbook, including in sensitivity runs.
"""
import csv
from collections import Counter
from datetime import date
import json
from pathlib import Path

from weaponized.forecast.australian_cohort import RANK, endpoint_bounds, start_target_revisions
from weaponized.io.original_text import verify_original_quote

ROOT = Path(__file__).resolve().parents[1]
MODULE = "australian_endpoint_followup"
COHORT = ROOT / "data/processed/australian_cohort"
OUT = ROOT / "data/processed" / MODULE
DIAG = ROOT / "outputs/diagnostics" / f"{MODULE}_validation.json"
FREEZE = date(2026, 10, 11)

# The decisions concern roster identity only. Names, sponsor, year and stage
# are never imputed from investor reporting. 2026 updates are follow-up evidence.
DECISIONS = {
    (410, 356): (True, "phase_3_refinery_same_project_despite_oxide_description_change",
                 "E-fid|E-circuit|E-works"),
    (417, 368): (False, "staged_reconfiguration_combined_carbonate_to_concentrate",
                 "G-base|G-staged"),
    (417, 367): (False, "expansion_combined_carbonate_to_concentrate",
                 "G-base|G-staged"),
    (474, 431): (True, "concentrate_first_phase_despite_change_in_participation",
                 "Y-phase|Y-jv"),
    (474, 432): (False, "downstream_carbonate_expansion_distinct_from_concentrate",
                 "Y-phase|Y-jv"),
}
FINGERPRINT = (
    "state", "latitude", "longitude", "project_type", "annual_new_capacity_printed", "capacity_unit_printed",
    "construction_employment_printed", "operating_employment_printed", "cost_aud_million_printed",
)


def read(name):
    with (COHORT / f"{name}.csv").open(newline="", encoding="utf8") as src:
        return list(csv.DictReader(src))


def write(name, records):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf8") as dest:
        writer = csv.DictWriter(dest, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def adjudicate(candidates, native, evidence):
    indexed = {(int(r["edition"]), int(r["source_row"])): r for r in native}
    if len(indexed) != len(native):
        raise ValueError("Duplicate source coordinate")
    reviewed = []
    for row in candidates:
        before, after = key = int(row["baseline_source_row"]), int(row["followup_source_row"])
        a = indexed[2024, before]
        b = indexed[2025, after]
        if (a["project"], b["project"], a["stage"], b["stage"]) != (
            row["baseline_project"], row["followup_candidate"], row["baseline_stage"], row["followup_stage"]
        ):
            raise ValueError("Administrative fields drifted")
        strict, rationale, quotes = DECISIONS[key]
        if set(quotes.split("|")) - evidence:
            raise ValueError("Issuer support missing")
        mismatch = [k for k in FINGERPRINT if a[k] != b[k] or not a[k]]
        if strict and (mismatch or a["explicit_rare_earth_product_forms"] != b["explicit_rare_earth_product_forms"]):
            raise ValueError("Re-review changed project fingerprint")
        reviewed.append(dict(**row, strict_link=strict, reason=rationale, evidence_ids=quotes,
                             fingerprint_discrepancies="|".join(mismatch), product_text_changed=(
                                 a["resource_printed"] != b["resource_printed"]),
                             baseline_workbook_sha256=a["source_sha256"], followup_workbook_sha256=b["source_sha256"],
                             baseline_start=a["estimated_start_printed"], followup_start=b["estimated_start_printed"],
                             same_physical_output_verified=False))
    if len(reviewed) != len(DECISIONS) or len(set((r["baseline_source_row"], r["followup_source_row"])
                                                  for r in reviewed)) != len(reviewed):
        raise ValueError("Reviewed pairs missing or duplicated")
    return reviewed


def panel(links, reviewed, scope):
    active = [r for r in links if r["baseline_stage"] and r["baseline_stage"] != "completed"]
    observed = {r["followup_row"] for r in links if r["baseline_row"] and r["followup_row"]}
    results = []
    for base in active:
        options = [r for r in reviewed if r["baseline_source_row"] == base["baseline_row"] and
                   (r["strict_link"] or (scope == "lineage" and base["baseline_row"] == "417"))]
        result = dict(base, followup_project=base["project"] if base["followup_row"] else "",
                      method="exact" if base["followup_row"] else "unresolved",
                      scope=scope, forecast_origin_eligible=False)
        if options:
            if base["followup_row"] or any(r["followup_source_row"] in observed for r in options):
                raise ValueError("Duplicate assignment")
            if len({r["followup_stage"] for r in options}) != 1:
                raise ValueError("Cannot collapse inconsistent administrative stages")
            observed.update(r["followup_source_row"] for r in options)
            follow = options[0]
            shift = RANK[follow["followup_stage"]] - RANK[base["baseline_stage"]]
            result.update(
                followup_row="|".join(r["followup_source_row"] for r in options),
                followup_project="|".join(r["followup_candidate"] for r in options),
                followup_company=follow["followup_company"], followup_stage=follow["followup_stage"],
                followup_estimated_start_printed=follow["followup_start"] if len(options) == 1 else "",
                followup_source_id="AU-REMP-2025-SUPPLIED-XLSX", followup_lexical_rare_earth="True",
                reported_company_text_differs=follow["followup_company"] != base["baseline_company"],
                method="reviewed_one_to_one" if len(options) == 1 else "common_stage_lineage_only",
                relation="advanced" if shift > 0 else "receded" if shift < 0 else "unchanged",
            )
        results.append(result)
    return results


def contract_constraints(evidence):
    required = {"G-quantity", "E-quantity", "E-rate", "G-term", "G-delivery", "E-conditions", "G-max",
                "E-suspension", "G-assemblage", "G-grade", "G-composition", "G-ndpr", "G-projection", "E-feed"}
    if required - evidence:
        raise ValueError("Binding and projection source excerpts required")
    return dict(route="Goschen_REC_to_Eneabba", info_public_date="2026-07-02",
                vhm_original_quantity_t=145620, iluka_rounded_concentrate_kt=146,
                iluka_rounded_contained_reo_kt=86, term_approx_years=18,
                average_concentrate_tpa_approx=8320, average_contained_reo_tpa_approx=4900,
                projection_public_date="2026-03-26", projected_reo_assemblage_dy_pct=2.0,
                projected_reo_assemblage_tb_pct=0.4, projected_reo_assemblage_ndpr_pct=20.3,
                projected_concentrate_reo_grade_pct=58.9, projected_ndpr_tpa=992,
                projected_dytb_tpa=116, max_annual_quantity_t="",
                contract_gates="FID|funding|approvals|Goschen_commercial_production|Eneabba_financier_approval",
                conditional_suspension=True, realized_deliveries_t="", qualified_supply_t="",
                forecast_origin_eligible=False, evidence_ids="|".join(sorted(required)))


# claim id, source, PDF page (None for visible HTML), event date or period,
# evidence type, verbatim passage. PDF tables preserve pdftotext row ordering.
SPECS = (
    ("E-fid", "ILUKA-FID", 1, "2022-04-03", "board_approval",
     "Board approval of the Eneabba Rare Earths Refinery (Phase 3)"),
    ("E-process", "ILUKA-FID", 1, "2022-04-03", "design",
     "Phase 3 will deliver a fully integrated refinery for the production of separated rare earth oxides at Eneabba"),
    ("E-circuit", "ILUKA-FID", 1, "2022-04-03", "design",
     "TREO plant capacity is 23ktpa with all circuits fully utilised. Modelled plant capacity based on various feed blends is 17.5ktpa."),
    ("E-owner", "ILUKA-FID", 1, "2022-04-03", "planned_structure",
     "Phase 3 will be owned and operated by an Iluka wholly-owned Special Purpose Entity"),
    ("E-works", "ILUKA-Q3-25", 4, "2025Q3", "site_progress",
     "Site works accelerated in Q3 with the continued ramp up of the concrete placement rates. Piling activities completed"),
    ("E-status", "ILUKA-VHM26", 1, "2026-07-02", "construction_and_target",
     "It is now more than 50% complete, with commissioning to occur in mid-2027."),
    ("Y-phase", "HAST-AR24", None, "FY2024_report", "concentrate_phase",
     "de-couple our Project into two stages, with stage one being the production of a rare earth concentrate"),
    ("Y-jv", "HAST-AR25", None, "2025-09-21", "transaction",
     "the transaction was completed on 21 September 2025 upon execution of the Joint Venture Agreement"),
    ("Y-works", "HAST-AR25", None, "2025-06-30", "reported_construction",
     "As at 30 June 2025, construction of the flagship Yangibana Project was approximately 38% complete"),
    ("Y-scope", "HAST-AR25", None, "FY2025", "progress_scope",
     "Progress during the year was primarily directed towards non-process infrastructure and the procurement of longlead equipment"),
    ("Y-interests", "HAST-AR26", None, "2025-09-21", "ownership",
     "Wyloo acquired a 60% participating interest and was appointed manager and operator of the joint venture. Hastings retained a 40% participating interest"),
    ("Y-main", "HAST-AR26", None, "FY2026", "works_scope",
     "preparation of an updated Definitive Feasibility Study rather than the commencement of main construction works"),
    ("Y-design", "HAST-AR26", None, "2026-07-13", "updated_DFS",
     "peak concentrate production of approximately 37,000 tonnes per annum at 27% total rare earth oxides"),
    ("Y-sale", "HAST-AR26", None, "FY2026_report", "pending_change",
     "No binding agreement for the sale of Wyloo’s interest had been announced at the date of this report."),
    ("G-base", "VHM-JUN24", 1, "2024-06-17", "base_plant",
     "Goschen Phase 1 consists of a 5 Million tonnes per annum (Mtpa) throughput mine to produce two concentrate products"),
    ("G-staged", "VHM-PATH", 1, "2025-01-22", "staging_plan",
     "processing 1.5mtpa of Rare Earths and Mineral Sands, ramping up to the approved 5mtpa project over a 3-year period"),
    ("G-consent", "VHM-WORK", 1, "2025-11-28", "regulatory_progress",
     "Government has formally approved the Work Plan for the Goschen Rare Earths and Mineral Sands Project"),
    ("G-revised", "VHM-SCALE26", 1, "2026-03-23", "revised_plan",
     "at its permitted processing capacity of 5 million tonnes per annum (5Mtpa). This replaces the previously announced staged development approach that commences at 1.5Mtpa"),
    ("G-owner", "VHM-ILU26", 3, "2026-07-02", "ownership",
     "VHM owns 100% of the Goschen Project."),
    ("G-progress", "VHM-PLAN26", 1, "2026-09-04", "financing_status",
     "With all major on-site and off-site project development consents secured, the focus is now on closing project funding and project execution planning."),
    ("G-assemblage", "VHM-ELEMENTS26", 5, "2026-03-26", "chart_headings",
     "Goschen REO assemblage1 Goschen REO basket value2"),
    ("G-composition", "VHM-ELEMENTS26", 5, "2026-03-26", "left_chart_projected_REO_composition",
     "Tb 0.4% Dy 2.0%"),
    ("G-ndpr", "VHM-ELEMENTS26", 5, "2026-03-26", "left_chart_projected_REO_composition",
     "Nd-Pr 20.3%"),
    ("G-grade", "VHM-ELEMENTS26", 5, "2026-03-26", "projected_grade",
     "Goschen Rare Earth Mineral Concentrate has an average REO grade of 58.9%."),
    ("G-projection", "VHM-ELEMENTS26", 4, "2026-03-26", "projected_LOM_average",
     "NdPr (in concentrate) 992 tpa DyTb (in concentrate) 116 tpa"),
    ("G-quantity", "VHM-ILU26", 4, "2026-07-02", "original_product",
     "Iluka to purchase all 145,620 tonnes of rare earth product from the Goschen"),
    ("G-term", "VHM-ILU26", 4, "2026-07-02", "approximate_term",
     "Until delivery of the Total Quantity from the Goschen Project, being approximately 18 years."),
    ("G-delivery", "VHM-ILU26", 4, "2026-07-02", "destination",
     "Product to be delivered by VHM to Iluka at the Eneabba Rare Earth Refinery"),
    ("G-max", "VHM-ILU26", 4, "2026-07-02", "unspecified_annual_maximum",
     "up to a maximum annual quantity per year, including where Eneabba has not achieved commercial production."),
    ("E-quantity", "ILUKA-VHM26", 3, "2026-07-02", "rounded_contract",
     "146kt rare earths concentrate containing 86kt REO in total over 18 years."),
    ("E-rate", "ILUKA-VHM26", 1, "2026-07-02", "approximate_rate",
     "approximately 8,320tpa of rare earth concentrate; containing ~4,900tpa of total rare earth oxides"),
    ("E-feed", "ILUKA-VHM26", 1, "2026-07-02", "bottleneck",
     "Overall refinery production levels will be dependent on the optimal blend of internal and external feedstocks and circuit capacity constraints."),
    ("E-conditions", "ILUKA-VHM26", 3, "2026-07-02", "conditions",
     "Goschen reaching final investment decision, being fully funded, obtaining necessary approvals and reaching commercial production; and approval by Iluka’s project financier."),
    ("E-suspension", "ILUKA-VHM26", 3, "2026-07-02", "conditional_suspension",
     "The parties may temporarily suspend the sale and purchase of Product if Iluka’s weighted average realised selling price falls below a prescribed level for two consecutive quarters."),
)


def claims(sources):
    for source in sources.values():
        public = date.fromisoformat(source["info_public_date"])
        path = ROOT / source["archive_path"]
        if path.suffix == ".pdf":
            stamp = public.strftime("%d %B %Y")
            valid = any(verify_original_quote(path, source["sha256"], token, 1)
                        for token in (stamp, stamp.lstrip("0")))
        else:
            stamp = public.strftime("Released %d %b %Y")
            valid = verify_original_quote(path, source["sha256"], stamp)
        if not valid or public > FREEZE:
            raise ValueError("Issuer document release clock mismatch")
    records = []
    for key, name, page, event, kind, phrase in SPECS:
        source = sources[f"AUE-{name}"]
        public = date.fromisoformat(source["info_public_date"])
        path = ROOT / source["archive_path"]
        if public > FREEZE or (page is None) != (path.suffix == ".html"):
            raise ValueError(f"Clock or locator out of scope for {key}")
        if not verify_original_quote(path, source["sha256"], phrase, page):
            raise ValueError(f"Evidence mismatch for {key}")
        records.append(dict(claim_id=key, source_id=source["source_id"], source_sha256=source["sha256"],
                            pdf_page=page, locator=f"PDF page {page}" if page else "Visible issuer HTML annual report excerpt",
                            source_url=source["source_url"], event_or_report_period=event,
                            info_public_date=public.isoformat(), retrieved_utc=source["retrieved_utc"],
                            issuer_measure=kind, quote=phrase, original_at_vintage_bytes_certified=False))
    return records


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = {r["source_id"]: r for r in json.loads((ROOT / f"metadata/{MODULE}_sources.json").read_text())}
    evidence = claims(sources)
    ids = {r["claim_id"] for r in evidence}
    pairs = adjudicate(read("candidate_links"), read("native_project_rows"), ids)
    route = contract_constraints(ids)
    write("claims", evidence)
    write("adjudications", pairs)
    write("contract_constraints", [route])
    results, bounds, runs = [], [], {}
    for scope in ("strict", "lineage"):
        active = panel(read("coverage_links"), pairs, scope)
        rare = [r for r in active if r["baseline_lexical_rare_earth"] == "True"]
        runs[scope] = dict(rare_counts=dict(Counter(r["relation"] for r in rare)),
                           active_counts=dict(Counter(r["relation"] for r in active)),
                           planned_revisions=dict(Counter(r["revision"] for r in start_target_revisions(active))))
        results.extend(rare)
        bounds.extend(endpoint_bounds(active, "all_" + scope))
        bounds.extend(endpoint_bounds(rare, "rare_" + scope))
    write("resolved_panel", results)
    write("endpoint_bounds", bounds)
    passed = (len(evidence) == len(ids) and {r["source_id"] for r in evidence} == set(sources) and
              runs["strict"]["rare_counts"] == dict(unchanged=17, receded=1, advanced=1, baseline_only=1) and
              runs["lineage"]["rare_counts"] == dict(unchanged=18, receded=1, advanced=1) and
              runs["strict"]["active_counts"]["baseline_only"] == 37)
    summary = dict(passed=passed, source_count=len(sources), verified_claims=len(evidence),
                   cutoff=FREEZE.isoformat(), candidate_pairs=len(pairs),
                   strict_links_added=sum(r["strict_link"] for r in pairs), runs=runs,
                   physical_hazard_intervals_admitted=0, forecast_origins_admitted=0, realized_flow_verified=False)
    DIAG.write_text(json.dumps(summary, indent=2) + "\n")
    if not passed:
        raise ValueError("Review scope, source or match changes")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
