"""Refresh the resumable research ledger from executed machine-readable evidence."""
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]


def main():
    execution_date=datetime.now(timezone.utc).date().isoformat()
    summary=json.loads((ROOT/"outputs/research_summary.json").read_text())
    endpath=ROOT/"outputs/diagnostics/end_to_end_replication.json"
    end=json.loads(endpath.read_text()) if endpath.exists() else {}
    containerpath=ROOT/"outputs/diagnostics/container_validation.json"
    container=json.loads(containerpath.read_text()) if containerpath.exists() else {}
    extensionpath=ROOT/"outputs/diagnostics/container_extension_validation.json"
    extension=json.loads(extensionpath.read_text()) if extensionpath.exists() else {}
    def page_count(name):
        info=subprocess.run(["pdfinfo",str(ROOT/f"manuscript/{name}.pdf")],capture_output=True,text=True)
        match=re.search(r"^Pages:\s+(\d+)",info.stdout,re.M)
        return int(match[1]) if match else "unknown"
    audit=pd.read_csv(ROOT/"audit/blueprint_requirements.csv").fillna("")
    marker=" Final current-instance verification:"
    for i,row in audit.iterrows():
        old=str(row.executed_evidence).split(marker)[0]
        audit.loc[i,"executed_evidence"]=old+marker+f" {summary['tests']} tests, {summary['test_failures']} failures; outputs/diagnostics/pytest.xml."
    def update(key,status,paths,evidence,remaining,expected_requirement=None):
        mask=audit.requirement_id.eq(key)
        if mask.sum() != 1 or (expected_requirement is not None and audit.loc[mask,"requirement"].iloc[0] != expected_requirement):
            raise ValueError(f"Audit identifier/requirement mismatch:{key}")
        audit.loc[mask,["status","evidence_paths","executed_evidence","remaining_requirement"]]=[status,paths,evidence,remaining]
    update("C39","VERIFIED","manuscript/main.tex;manuscript/main.pdf;manuscript/claims.json;outputs/diagnostics/manuscript_build.log;outputs/diagnostics/manuscript_convergence.json;outputs/diagnostics/final_release_validation.json",
           f"Prescribed sections and technical appendices written; {page_count('main')}-page PDF compiled. Evidence-limited draft, explicitly not publication-ready.",
           "Empirical gaps and specialist review still block publication under14-25/14-O5, rather than being fabricated in results sections.")
    update("C37","VERIFIED","outputs/run_manifest.json;metadata/claims_to_sources.csv;manuscript/claims.json;scripts/report.py",
           "Machine-readable source/config/code/output hashes and principal manuscript claim links generated from actual files.",
           "Independent-machine release verification remains C38; no self-hash is claimed.")
    full_container=container.get("passed") and container.get("scope")=="clean_container_full_recomputation"
    update("T15","PARTIAL" if container.get("passed") else "BLOCKED",  # the full container recomputation belongs to an earlier release
           "Dockerfile;scripts/build_container.py;outputs/diagnostics/container_build.json;outputs/diagnostics/container_validation.json;outputs/diagnostics/end_to_end_replication.json",
           f"Qualified by release on 2026-12-23. An earlier release passed a full clean-container recomputation (scope={container.get('scope','not completed')}). The current release passed={end.get('passed',False)} on the host and reruns only its extension steps in a disconnected container on the same machine.",
           "A full clean-container recomputation of every manuscript exhibit at the current release, and a second machine.")
    if full_container:
        update("C36","VERIFIED","pyproject.toml;uv.lock;Dockerfile;scripts/build_container.py;outputs/diagnostics/container_build.json;outputs/diagnostics/container_validation.json",
               "Python3.12.14 base pulled by verified digest; uv0.12.23 installed; frozen resolved dependencies and noneditable src wheel built; full network-disabled clean-container computation and133tests passed.",
               "OS package build versions are recorded; a second independent machine remains C38, not implied by this result.")
    if end.get("passed"):
        update("14-O1","PARTIAL","scripts/replicate.py;outputs/diagnostics/end_to_end_replication.json;manuscript/main.pdf",
               f"Offline end-to-end pipeline executed successfully:scope={end.get('scope')}. It regenerates evidence, validation/scenarios, exhibits and manuscript; no missing empirical coefficient is manufactured.",
               "Full hierarchical empirical transition fit, measured x/y and complete physical/demand network still unavailable.")
    update("C04","PARTIAL","data/processed/rare_earths/project_state_evidence.csv;data/processed/industrial_evidence/project_milestones.csv;outputs/diagnostics/evidence_coverage_validation.json",
           f"{summary['project_evidence_records']} source-checked records across {summary['project_count']} projects/{summary['activity_count']} activities. Includes unsuccessful histories and additional downstream disclosures; counterparty roles, target/operation distinctions and two-clock histories retained.",
           "Discovery roster is nonrepresentative. Complete historical eligibility/cohort, original state entries/exits, ownership dependence and independent qualification remain unresolved; no empirical hazards fitted.")
    update("C05","PARTIAL","src/weaponized/rare_earths/history.py;data/processed/project_histories;outputs/diagnostics/project_observation_audit.json;tests/test_history_observations.py",
           f"{summary['project_history_versions']} source-checked history versions preserve changed targets, disjoint completion windows and undated commissioning pause. {summary['observed_state_pairs']} state pairs audited; {summary['first_exit_spells_admissible']} first-exit spells admitted. Quarterly source-disclosure inventory preserves missing physical survival counts and partial freeze quarter.",
           "Representative entry cohort, verified risk spells, first-exit surveillance, reporting-delay mechanism, interval/event-definition adjudication and independent coding remain missing.",
           expected_requirement="Right/interval censoring and delayed public reporting")
    update("14-21","PARTIAL","data/processed/finance_material;data/processed/publication_extension;data/processed/source_integrity;outputs/diagnostics/original_quote_validation.json;metadata/claims_to_sources.csv",
           f"Finite-batch/grade/source checks retained. {summary['resolved_issuer_clocks']} exact-link issuer clocks resolved; {summary['unresolved_issuer_clocks']} undated annual links remain unresolved. {summary['finance_material_claims']} claims separate cash, book additions, commitments, credit, reserve attributes and prospective feed-dependent products; two-source report/clock traceability and accounting identities executed. Fresh-original snapshot and PDF page checks executed; auxiliary dates and link aliases rejected; actual look-ahead claim counts audited.",
           "Original-at-vintage binary certification, independent engineering review, complete issuer/failure discovery and four remaining annual-report public clocks remain unresolved. No undrawn credit, reserves, targets or observed native quantities are interpreted as qualified end-to-end service.")
    update("14-03","PARTIAL","data/processed/semiconductors/legal_events.csv;data/processed/legal_provisions;data/processed/entity_schedules;codebooks/entity_entry_actions.csv;outputs/diagnostics/entity_schedules_validation.json;docs/entity_schedules_review.md",
           f"{summary['legal_event_rows']} reviewed phases;41additional originals scope-screened. {summary['entity_schedule_versions']} printed entry versions from nine complete selected schedules preserve aliases, eight address entries, exact review branches and reported filing/effective/publication clocks. Numbered instructions support {summary['entity_added_entries']} additions and {summary['entity_revised_entries']} revisions; one spelling-discrepancy candidate remains provisional. Original XML insertion markers retained. {summary['selected_legal_provisions']} prior clauses/{summary['structured_legal_bounds']} bounds unchanged; no access-loss scores. VEU extension: {summary['veu_clause_checks']} exact clauses, {summary['veu_permission_entries']} facility/item permission entries and {summary['veu_removal_entries']} removals preserve announced-versus-effective phases and exclusions; no observed individual license outcomes.",
           "Term-limited corpus, unresolved name variant and XML source-format anomalies; unique company/sector/transaction mapping, published PDF corroboration, intervening amendments/current law, China/Japan coverage, actual licenses and independent legal review remain missing.",
           expected_requirement="As-of October 11, 2026 policy chronology; Chinese suspended versus active rules")
    update("14-O3","PARTIAL","outputs/empirical/rare_earths/lynas_quarterly_baseline_scores.csv;outputs/empirical/rare_earths/lynas_quarterly_baseline_predictions.csv;outputs/empirical/rare_earths/baseline_scores.csv;tests/test_reported_output.py;tests/test_producer_measurement.py;outputs/empirical/rare_earths/mp_quarterly_baseline_scores.csv",
           "Eight publication-safe quarterly origins per Lynas product; three naive baselines; six exact annual/quarterly reconciliations. Two earlier MP annual origins retained. MP quarterly extension adds nine common-support origin/metric pairs (one to three origins per metric), 27 forecasts and a 76-pair eligibility audit. Later-comparative perturbation leaves earlier predictions unchanged; no skill claim.",
           "Small dependent single-issuer output exercises do not establish structural forecasting skill, system-service calibration or identifiable population project hazards.")
    update("14-04","PARTIAL","src/weaponized/rare_earths/lp.py;data/processed/engineering_inputs;data/processed/white_mesa;outputs/diagnostics/white_mesa_validation.json",
           f"Existing conserving multi-commodity LP and synthetic fixtures retained. {summary['white_mesa_claims']} source-linked plant disclosures add finite period feed/output statements, dated stock versus WIP, shared-front-end requirements and three conditional capacity identities. Three unsupported oxide labels corrected; native quantities/public clocks unchanged. MP native cells and definitions separate overlapping output, oxide-equivalent/internal sales and currency inventories; no physical stock or service inferred.",
           "Complete element assays, product-form reconciliation, measured recoveries, current stocks/flow bridges, processing schedules, qualified rates/routes and demand remain missing; no empirical end-to-end LP service solved.")
    update("C01","PARTIAL","data/processed/white_mesa/basis_corrections.csv;data/processed/white_mesa/product_form_versions.csv;src/weaponized/rare_earths/plant_ledger.py;data/processed/engineering_inputs;data/processed/mp_measurement;tests/test_producer_measurement.py",
           "Three generic NdPr research labels corrected from assumed oxide to unconfirmed native form. Oxalate versus oxide source versions retained, with no invented mass conversion. Generic tons and rounded glossary relation remain distinct from exact metric units. Joint REO/concentrate and resource/reserve bases retained. MP source-vintaged conversion conventions, internal transfers, N/A/dash cells and monetary inventory units remain distinct from engineering yields or physical stocks.",
           "Independent native-form/oxide-equivalent and ton-standard adjudication, assays/recoveries and complete downstream recipes remain unresolved.", expected_requirement="Element identities Nd/Pr/Dy/Tb and native forms/units preserved")
    update("14-10","PARTIAL","data/processed/smic_operations;outputs/empirical/semiconductors/smic_revenue_decompositions.csv;outputs/diagnostics/smic_operations_validation.json;configs/semiconductors.yaml",
           f"{summary['smic_operating_observations']} native observations and {summary['smic_definition_claims']} source definitions from four original releases; {summary['smic_operating_quarters']} selected quarters, four page-1 release clocks and source-vintaged equivalent-wafer/utilization wording. Revenue shares, monthly rates reported for a quarter, shipments and monetary inputs remain separate. Eight executed accounting decompositions do not identify target capability, foreign access or a policy effect.",
           "Fixed target expert approval, node/product yield and qualification, equipment origin/installed access and a comparison panel remain missing. Generic/standard-logic conversion history and actual adoption dates require adjudication. No z/f/a score or game x assigned.", expected_requirement="Semiconductor legal exposure versus foreign access versus actual domestic capability")
    update("C18","PARTIAL","data/processed/smic_operations;outputs/empirical/semiconductors/smic_operations_analysis.json;tests/test_smic_operations.py",
           "Source-native operating/monetary evidence and nominal scale/revenue accounting executed. Sparse selected quarters, one consolidated firm, incomplete target/item classifications and no untreated comparator preclude an immediate-access or lagged-capability causal estimate.",
           "Need pre-policy product/input exposures, qualified target outcomes and credible comparison groups with anticipation, policy spillover, cycle, subsidy and selection checks.", expected_requirement="Credible immediate access and lagged capability empirical estimands")
    mask=audit.requirement.str.contains("HJB|equilibrium",case=False,regex=True) & audit.status.eq("PARTIAL")
    for i in audit.index[mask]:
        audit.loc[i,"executed_evidence"] = str(audit.loc[i,"executed_evidence"]).split(" Additional unchanged-threshold")[0] + f" Additional unchanged-threshold 17^4 starts: {summary['additional_negative_not_solved']} not solved; outputs/scenario/negative_beta_extension. Nine constant-commitment scenarios pass restricted concavity/contraction and numerical checks; not feedback or unrestricted open-loop Nash; outputs/scenario/constant_controls."
        audit.loc[i,"evidence_paths"] = str(audit.loc[i,"evidence_paths"]).split(";docs/constant_controls_review.md")[0] + ";docs/constant_controls_review.md;docs/negative_beta_extension_review.md"
    update("C02","PARTIAL","data/processed/operating_origin_extension;docs/operating_origin_extension_review.md;outputs/diagnostics/operating_origin_extension_validation.json",
           f"{summary['operating_origin_claims']} original claims separate Vietnam location, 49/51 reported equity, Shenghe operator/procurement links, May divestiture and internal feed. Five origin/ownership/route admission cases admit zero complete physical routes; full bloc/demand/recipe and legal-control evidence are not inferred.",
           "Frozen bloc/grade demand weights, all-input origin, current ownership, measured route throughput/rights, inventories and recipes/recoveries remain missing.", expected_requirement="Freeze consuming bloc, ownership/control and material origin separately")
    update("C29","PARTIAL","src/weaponized/game/dynamic_deviation_audit.py;outputs/scenario/dynamic_deviation_audit;outputs/scenario/safeguarded_analysis;docs/dynamic_deviation_audit_review.md;docs/safeguarded_game_review.md",
           f"{summary['dynamic_deviation_audits']} fixed-opponent discounted MDP audits independently recomputed. Exact residual/discount comparison derived; ordinary floating-point bounds show small regret for positive17/21 and profitable feedback deviations for two failed negative17 archives. Separately registered accelerated search: {summary['safeguarded_attempts']} attempts, {summary['safeguarded_coarse_candidates']} coarse candidates and {summary['safeguarded_not_solved']} fine failures; original criteria unchanged.",
           "Exact zero-induced-response feedback has a separate analytical proof. General nonzero-response existence, fine-grid action failures, off-grid residuals and empirical calibration remain unresolved.", expected_requirement="HJB residuals and full continuous-control unilateral diagnostics")
    supplied_note=(f" Supplied-copy continuation: {summary['supplied_sources']} identity/clock-checked PDFs, "
                   f"{summary['supplied_claims']} documentary claims and {summary['supplied_smic_cells']} SMIC cells; "
                   "MP Q1 2026 convention adoption explicitly dated, Upton formal demonstration versus end-to-end target separated, "
                   "two White Mesa design discrepancies preserved and selected published legal anomalies corroborated. "
                   "No historical-byte certificate, population hazard, target capability or full physical-service result.")
    for rid in ['14-04','14-07','14-10','14-21','C01','C02','C04','C18','C19','C35']:
        idx=audit.index[audit.requirement_id.eq(rid)][0]
        audit.loc[idx,'executed_evidence']=str(audit.loc[idx,'executed_evidence']).split(' Supplied-copy continuation:')[0]+supplied_note
        prior=str(audit.loc[idx,'evidence_paths']).split(';docs/supplied_evidence_review.md')[0]
        audit.loc[idx,'evidence_paths']=prior+';docs/supplied_evidence_review.md;data/processed/supplied_evidence;outputs/diagnostics/supplied_evidence_validation.json'
    donald_note=(f" Donald continuation: {summary['donald_source_claims']} exact supplied-byte claims; "
                 f"{summary['donald_finite_feed_LP_checks']} normalized finite-feed four-element LP checks, "
                 f"{summary['donald_vintage_checks']} vintage checks; March FID target missed by at least "
                 f"{summary['donald_missed_FID_lower_bound_days']} days through June 30, known August 5. "
                 "HM-nested oxide grades, separate model contexts, current/contingent equity and conditional routes preserved; no operating yield or physical service inferred.")
    for rid in ['14-04','14-07','14-21','C01','C02','C04','C05']:
        idx=audit.index[audit.requirement_id.eq(rid)][0]
        audit.loc[idx,'executed_evidence']=str(audit.loc[idx,'executed_evidence']).split(' Donald continuation:')[0]+donald_note
        prior=str(audit.loc[idx,'evidence_paths']).split(';docs/donald_review.md')[0]
        audit.loc[idx,'evidence_paths']=prior+';docs/donald_review.md;data/processed/donald;outputs/diagnostics/donald_validation.json'
    followup = summary["rare_earth_followup"]
    followup_note = (
        f" Rare-earth follow-up: {followup['source_claims']} claims, {followup['capacity_native_cells']} source "
        "capacity cells and eight Donald information origins. White Mesa design versions diverge, "
        "Upton documents separate pre- and post-rework milestones, and a dated ASM transaction changes "
        "reported ownership. The September 1 original announcement documents reported Donald REEC export approval. "
        "White Mesa oxide customer-qualification evidence remains separate from stable throughput. "
        "No representative first-exit spells admitted."
    )
    for rid in ["14-04", "14-07", "14-08", "14-21", "C01", "C02", "C04", "C05"]:
        idx = audit.index[audit.requirement_id.eq(rid)][0]
        previous = str(audit.loc[idx, "executed_evidence"]).split(" Rare-earth follow-up:")[0]
        audit.loc[idx, "executed_evidence"] = previous + followup_note
        previous = str(audit.loc[idx, "evidence_paths"]).split(";docs/rare_earth_followup_review.md")[0]
        audit.loc[idx, "evidence_paths"] = previous + (
            ";docs/rare_earth_followup_review.md;data/processed/rare_earth_followup"
            ";outputs/diagnostics/rare_earth_followup_validation.json"
        )
    kmp = summary["kmp_shipments"]
    kmp_note = (
        f" KMP release: {kmp['source_claims']} page-bound claims from {kmp['source_quarterly_reports']} quarterly "
        "reports, four native comparisons and seven named route episodes. Reported dispatch and receipt clocks, "
        "actual shipments and orders, and mixed metal and alloy scope are distinct. No complete qualified route, "
        "opening stock, yield or service admitted."
    )
    for rid in ["14-04", "14-08", "14-21", "C01", "C02"]:
        idx = audit.index[audit.requirement_id.eq(rid)][0]
        prior = str(audit.loc[idx, "executed_evidence"]).split(" KMP release:")[0]
        audit.loc[idx, "executed_evidence"] = prior + kmp_note
        prior = str(audit.loc[idx, "evidence_paths"]).split(";docs/kmp_shipments_review.md")[0]
        audit.loc[idx, "evidence_paths"] = prior + (
            ";docs/kmp_shipments_review.md;data/processed/kmp_shipments"
            ";outputs/diagnostics/kmp_shipments_validation.json"
        )
    evidence = summary["new_primary_evidence"]
    additions = {
        "lynas_heavy_supply": (["14-04", "C01", "C02"], "lynas_heavy_supply_review",
            f"Four Lynas quarterlies yield {evidence['lynas_heavy_supply']['fiscal_year_sum_native_tonnes']} native combined sale-ready Dy/Tb tonnes in FY2026. JARE terms preserve firm and conditional quantities without implying delivery."),
        "emt_material": (["14-04", "14-08", "C01", "C02"], "emt_material_review",
            "The first EM&T NdPr receipt has conflicting explicitly metric quantities across issuer originals. No opening stock or qualified finished route is inferred."),
        "kmp_receivers": (["14-04", "14-21", "C02"], "kmp_receivers_review",
            "Neo reports first Narva commercial deliveries. Receiver-side review found no matched KMP input or input-to-magnet lot."),
        "project_population": (["14-07", "14-08", "C04", "C05"], "project_population_review",
            f"DOE source lists identify {evidence['project_population']['named_selection_rows']} bounded selection rows, of which two explicitly describe rare earths. Zero first-exit spells or award commitments admitted."),
        "china_ree_legal": (["14-03", "14-10", "14-21"], "china_ree_legal_review",
            f"{evidence['china_ree_legal']['issued_phase_count']} selected Chinese legal phases separate operative, delayed and suspended rules through the freeze. Actual licences and full current law remain open."),
        "mountain_pass_flows": (["14-04", "14-21", "C01", "C02"], "mountain_pass_flows_review",
            f"SEC originals recover {evidence['mountain_pass_flows']['reported_months']} observed concentrator months and four-element drill-assay scope. Concentrate streams reconcile, with preserved feed and recovery discrepancies. Separated output, matched lot and inventory remain open."),
        "magnet_demand": (["14-04", "14-06", "C02", "C03"], "magnet_demand_review",
            "The archived DOE study supplies an annual 16.1 kt selected U.S. demand estimate, reproduced by Commerce. Direct imports and global element demand have distinct scopes. Zero grade/bloc/quarter cells are eligible."),
        "magnet_tariff_trade": (["14-04", "14-06", "14-08", "14-21", "C02", "C03"], "magnet_tariff_trade_review",
            "The U.S. sintered NdFeB tariff-line panel replays UN publication dates and measures reported item counts and value shares. A source-field coverage break and unresolved repeated partner keys prevent a continuous weight series. Zero grade demand cells are admitted."),
        "permit_surveillance": (["14-07", "14-08", "C04", "C05"], "permit_surveillance_review",
            "Six bounded permit episodes include a documented withdrawal, five dated entries and three endpoints. Zero physical first-exit spells enter the project estimator."),
        "semiconductor_access": (["14-10", "C14", "C16", "C18"], "semiconductor_access_review",
            "Original SEC filings document product-specific licensed H200 and MI308 shipments. Units, buyer deployment, approval denominators, target usability and causal identification remain open."),
        "opacity_disclosure": (["14-12", "C20", "C21", "C22"], "opacity_disclosure_review",
            "Agency-wide licence totals, procedural rules and selected legal lead times are now archived. A sector reporting denominator, full event universe and independent coding remain open. Zero headline cells are admitted."),
        "white_mesa_bridge": (["14-04", "14-08", "C01", "C02"], "white_mesa_bridge_review",
            "White Mesa's original 2025 quarter-end separated stock statements and POSCO sampling quantities support three reported-disclosure comparisons. Native basis differences and missing physical movements preclude a freeze stock or route ledger."),
        "independence_route": (["14-04", "14-08", "14-21", "C01", "C02", "C03"], "independence_route_review",
            "Independence reported NdPr metal sales to GM and later qualification deliveries. An internal oxide link, three prepayment reconciliation snapshots and two rounded changes are verified. Physical receipts, operating grade tonnes and grade-matched demand remain unmeasured."),
        "mp_separation_ramp": (["14-07", "14-08", "14-21", "C10", "C34"], "mp_separation_ramp_review",
            "Twelve contemporary finished oxide observations yield seven held-out origins for a fixed five-method output comparison. Grid boundary and target-omission diagnostics bound the interpretation. Population completion and service forecast requirements remain open."),
        "vital_project_history": (["14-07", "14-08", "14-21", "C04", "C05", "C06"], "vital_project_history_review",
            "The North T demonstration campaign, Saskatoon unit testing, full-plant pause and demobilization, and corporate exit have separate scopes and clocks. Calendar bounds use verified original pages; cohort surveillance and usable censoring remain open."),
    }
    for module, (requirements, review, description) in additions.items():
        label = f" Evidence from {review}:"
        paths = [f"docs/{review}.md", f"data/processed/{module}", f"outputs/diagnostics/{module}_validation.json"]
        for requirement in requirements:
            idx = audit.index[audit.requirement_id.eq(requirement)][0]
            previous = str(audit.loc[idx, "executed_evidence"])
            if label not in previous:
                audit.loc[idx, "executed_evidence"] = previous + label + " " + description
            previous_paths = str(audit.loc[idx, "evidence_paths"]).split(";")
            audit.loc[idx, "evidence_paths"] = ";".join(dict.fromkeys(previous_paths + paths))
    reassessment = summary["strategic_reassessment"]
    new_results = [
        (["14-04", "14-06", "14-21", "C02", "C03", "C34"],
         "docs/monthly_magnet_trade_review.md", "data/processed/monthly_magnet_trade",
         "The subsequent monthly export supplies 31 months and ten complete quarters. All 141 origin-period "
         "triples tie. Zero historical weight versions enter forecasts. The Q2 2025 China share rise reverses excluding Germany."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06"],
         "docs/australian_endpoint_followup_review.md", "data/processed/australian_endpoint_followup",
         "Two additional same-phase matches raise rare-earth coverage to 19 of 20 and tighten administrative "
         "advancement to 5–10 percent and completion to 0–5 percent. Goschen remains unresolved by phase."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06"],
         "docs/australian_progression_review.md", "outputs/empirical/australian_progression",
         "Fixed 386 active baseline, coherent nested administrative transition fit, sponsor-held-out comparisons "
         "and planned-date regressions. The models have no verified physical risk interval or historical forecast origin."),
        (["14-04", "14-05", "14-06", "14-07", "C01", "C02", "C03", "C07", "C09", "C34"],
         "docs/rare_earth_service_envelopes_review.md", "outputs/conditional/rare_earths/service_envelopes",
         "Quarterly arrivals tighten a joint two-quarter physical ceiling from 67.33 to 51.34 percent under full "
         "assumed eligibility. Conditional Goschen light and heavy cuts and 48 forward paths leave 0/12 empirical cells."),
        (["14-01", "14-10", "14-21", "C14", "C15", "C16", "C18", "C19"],
         "docs/semiconductor_longitudinal_review.md", "data/processed/semiconductor_longitudinal",
         "Eighteen issuer quarters and 17 comparative checks. ASML China ship-to net system sales of ArFi plus EUV "
         "fell by at least EUR 392.4925m from 2024Q2 to 2026Q2 under nearest-display assumptions. Usable installed tools unknown."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C32", "C33", "C34"],
         "docs/joint_feedback_correction_review.md", "outputs/scenario/joint_feedback_correction",
         "Coupled first-order feedback gives locally fourth-order unilateral regret with invariant-box rational "
         "certificates, lower bounds and signed counterexamples. Exact general nonzero feedback remains open."),
        (["14-01", "14-12", "14-16", "14-O4", "C20", "C31", "C32", "C33", "C34"],
         "docs/relative_leverage_review.md", "outputs/scenario/relative_leverage",
         "Settled normalized leverage ranking criterion and legal delay sensitivity. Eight same-season measured "
         "margin comparisons include date alignment sensitivity. No common welfare scale or empirical beta inferred."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06"],
         "docs/australian_cohort_review.md", "data/processed/australian_cohort",
         "Two original Australian workbooks with 348 linked reporting endpoints. Seventeen of 20 active baseline "
         "rare-earth rows link. The unresolved endpoints bound advancement at 5–20 percent and completed status "
         "at 0–15 percent. Forecast-origin eligibility and verified physical first exits or censorings remain zero."),
        (["14-04", "14-06", "14-21", "C02", "C03", "C34"],
         "docs/dataweb_magnet_trade_review.md", "data/processed/dataweb_magnet_trade",
         "The supplied annual-aggregation query identifies 6.478m and 6.141m kg in full years 2024 and 2025 "
         "and 3.684m kg in January–July 2026. Exact overlap is for UN pieces and FOB only. The annual export alone leaves "
         "monthly weights unresolved. The later monthly release is separately audited."),
        (["14-04", "14-05", "14-06", "C01", "C02", "C03", "C07", "C09", "C34"],
         "docs/portfolio_hierarchy_review.md", "outputs/conditional/rare_earths/portfolio_hierarchy",
         "Conditional process, separately conserved elements, route and qualification layers produce distinct "
         "physical ceilings. Finite stock and lag scenarios give replacement path sensitivities. "
         "All empirical grade demand, replacement dates and service forecast cells remain open."),
        (["14-10", "14-21", "C14", "C15", "C16", "C18", "C19"],
         "docs/semiconductor_target_bounds_review.md", "data/processed/semiconductor_target_bounds",
         "Fixed inference workload points and fiscal H20 issuer accounting now quantify specific target and access "
         "margins. Independently qualified usable shipments, domestic layer coverage and adaptation remain unmeasured."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C31", "C32", "C33", "C34"],
         "docs/feedback_best_response_review.md", "outputs/scenario/feedback_best_response",
         "Original-game fixed-opponent nested control search and local correction bound the strategic comparison "
         "at signed response. A separate global stage-feedback stability theorem and double-crossing regime "
         "analysis give closed-loop and fixed-policy results. General exact nonzero equilibrium remains open."),
        (["14-04", "14-05", "14-06", "C01", "C02", "C03", "C34"],
         "docs/portfolio_material_bounds.md", "outputs/conditional/rare_earths/portfolio_material_bounds",
         "Named portfolio, two independent owners, conditional grade-mix and recipe-change cuts. "
         "Both empirical bloc-service identification regions remain [0,1]."),
        (["14-08", "14-21", "14-O3", "C10", "C34"],
         "docs/ndpr_output_replay_review.md", "data/processed/ndpr_output_replay",
         "Two issuers share seven calendar output targets and five empirical out-of-sample distribution targets. "
         "There are zero finite 95 percent rank intervals, eligible first-exit spells or empirical service forecasts."),
        (["14-10", "14-21", "C16", "C18"],
         "docs/semiconductor_revenue_bounds_review.md", "data/processed/semiconductor_revenue_bounds",
         "Direct-customer location recast is release-masked. More than USD 3004.77 million of the displayed "
         "geographic rebound is outside the named H200 programme on the reported accounting scale."),
        (["14-12", "C20", "C23"],
         "docs/opacity_warning_review.md", "data/processed/opacity_warning",
         "Selected publications yield 87 scheduled but inactive phase-days plus omitted-event and "
         "weighting sensitivity. No headline index or independent coding is inferred."),
        (["14-16", "14-17", "14-O4", "C29", "C31", "C32", "C33", "C34"],
         "docs/leverage_reversals_review.md", "outputs/scenario/leverage_reversals",
         "Exact stable continuous feedback equilibrium at zero induced response under contraction. "
         "Uniform analytical unilateral regret is quadratic for weak nonzero signed response. "
         "Hypothetical time-path deviations, signed-response comparisons and reversal cases executed. "
         "General nonzero-response existence, unrestricted uniqueness and empirical calibration remain open."),
        (["14-04", "14-06", "14-21", "C02", "C03"],
         "docs/magnet_diversification_review.md", "outputs/empirical/magnet_diversification",
         "Matched January to July imports in 2024, 2025 and 2026 with every origin retained, 28 windows, bounded anomalous German "
         "mass and an origin decomposition. The 2024 to 2026 mass share fall depends on Japan. Qualified independent supply is unidentified."),
        (["14-01", "14-10", "14-21", "C14", "C16", "C18"],
         "docs/china_system_sales_review.md", "outputs/empirical/china_system_sales",
         "Total ASML China ship-to system sales bounded in every quarter beside the ArFi and EUV intersection. Orderings against "
         "magnet retention are reported where they survive and where they fail. No controlled-tool or installed-access inference."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06"],
         "docs/australian_stage_challenge_review.md", "outputs/empirical/australian_stage_challenge",
         "Target date explains most held-out administrative completion skill. The further stage gain is unresolved across sponsors "
         "and under missing outcomes. No physical hazard, stage effect or out-of-time validation."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C33", "C34"],
         "docs/response_continuation_review.md", "outputs/scenario/response_continuation",
         "Computer-assisted exact interior feedback equilibria on printed invariant boxes at 15 of 16 registered common responses, "
         "including .7. This supersedes earlier entries that call every nonzero case open. Response -.7, asymmetric responses, "
         "uniqueness, clipping, fine-grid action failures and calibration remain open."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C33", "C34"],
         "docs/feedback_certificates_review.md", "outputs/scenario/feedback_certificates",
         "Standalone exact certificates give interior feedback equilibria for every response pair in [-.7, .7] squared, with a corrected "
         "inverse argument, a general sufficient condition and certified comparative statics. This settles -.7 and unequal responses. "
         "Global uniqueness, calibration and outside review remain open."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C33", "C34"],
         "docs/equilibrium_branch_review.md", "outputs/scenario/feedback_certificates/branch.json",
         "The 139 cells carry one connected analytic branch. Thirteen retention ties are bracketed with certified signs. An earlier search over 32 second-order rest-state "
         "equations is withdrawn, because those equations omit the rival's policy curvature. Global uniqueness is not proved."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C33", "C34"],
         "docs/binding_action_theorem.md", "outputs/scenario/binding_actions",
         "Exact equilibria with an action at its upper limit are certified at complementarity .4 for all response pairs in [-.2, .2] squared, at "
         "(+-.3, +-.3), (.4, .4) and (.4, -.4) from capability zero, and at (.5, .5) from .1. An independent AI referee found the global construction incomplete. It was rebuilt, two AI workers inside the project then found a circular order of steps, and it was repaired again. A third found that the printed conditions left out a bound that the program checks. No certificate changed. No outside reader has seen the present proof. Lower limits, "
         "(.7, .7) with binding limits and outside review remain open."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C31", "C33", "C34"],
         "docs/weak_response_theorem.md", "outputs/scenario/weak_response",
         "A closed form gives the first-order effect of adaptation on equilibrium leverage, for exact equilibria that a written proof provides near zero response. A sign rule says when the effect turns along the analytic family, and certified cases exist on both sides. Where a controller wants a stronger target and bears no pipeline damage, a continuum of other equilibria exists near zero response. Exact programs show one attracting rest state per certified policy "
         "and certified signs for long-run leverage on the whole square. Parameters are hypothetical. Outside review remains open."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C31", "C33", "C34"],
         "docs/weak_response_theorem.md", "outputs/scenario/retaliation_reading",
         "One alternative payoff was examined: retaliation as the cost of a disproportionate answer. The first-order sign rule keeps its form (Corollary 2). Room for promoting trade selects the family of Theorem 4 among smooth "
         "strategies in the case of Theorem S3, not among strategies that jump. No other form of retaliation was examined. Checked only by AI systems inside the project. Parameters are hypothetical."),
        (["14-16", "14-17", "14-O4", "T13", "C29", "C31", "C33", "C34"],
         "docs/uncoupled_theorem.md", "outputs/scenario/uncoupled",
         "Without complementarity a hand proof covers all positive parameters: wherever play settles, a stronger positive response lowers long-run leverage. More than half of the log loss is the "
         "controller's own withdrawal if its action starts below the limit, and none while it stays there. Existence, settling and uniqueness among continuous own-target strategies hold for responses up to cost over gain. "
         "Equilibrium is not unique among all strategies: at zero response a second one is given for short decision periods. Its first rule was refuted by an outside AI review and is corrected. The direction also holds for other growth, gain and cost functions under a printed condition. Checked only by AI systems inside the project. Parameters are hypothetical."),
        (["14-16", "14-21", "C31", "C34"],
         "docs/response_design_theorem.md", "outputs/scenario/response_design",
         "Sharp identified sets under drift, interval intensity and ordinal indices, and the bias when policy reacts to capability. No response is estimated."),
        (["14-16", "14-21", "C31", "C34"],
         "docs/leverage_erosion_theorem.md", "outputs/scenario/erosion_theorem",
         "Leverage loss splits exactly into catch-up, adaptation and withdrawal. The observation design states when the response sign is identified. No parameter is estimated."),
        (["14-10", "14-21", "C14", "C15"],
         "docs/equipment_trade_review.md", "outputs/empirical/equipment_trade",
         "China's recorded imports of chip-making machines rose 3 percent in 2025 while U.S. origin fell 35 percent. Malaysian origin rose by more than the U.S. fall. "
         "The controlling producer is not observed. Value is not capability."),
        (["14-10", "14-21", "C14", "C15"],
         "docs/two_channels_review.md", "outputs/empirical/two_channels",
         "One construction for both channels. Over the periods used first, about two thirds of the rise under one other origin label would undo the fall in the restrictor's share. "
         "Both flows fit every response studied. No control, capability or response is identified."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06", "C07"],
         "docs/schedule_risk_review.md", "outputs/empirical/schedule_risk",
         "Bounds on administrative completion for plans that need several projects, under any dependence. No commissioning is observed."),
        (["14-10", "14-21", "C14", "C15"],
         "docs/equipment_peer_panel_review.md", "outputs/empirical/equipment_peer_panel",
         "All four chosen peers are read for the registered contrast, two from a supervisor transcription without original bytes. The rule, applied to sales, gives an ASML-specific "
         "decline. Other periods give a multi-firm decline, and China's share of revenue fell at all five firms. No common factor or licensing effect is identified. No series measures controlled tools or capability."),
        (["14-04", "14-06", "14-21", "C02", "C03"],
         "docs/japan_attribution_review.md", "outputs/empirical/japan_attribution",
         "The share decline is cancelled if 62 t of the recorded Japanese flow is Chinese-made, and is secure only if more than 132 t match direct shipments that were not. An earlier reversed bound is corrected. Route, manufacture and melt origin stay unidentified."),
        (["14-04", "14-06", "14-21", "C02", "C03"],
         "docs/china_exports_review.md", "outputs/empirical/china_exports",
         "China's annual exports to the U.S. moved closer to U.S.-recorded Chinese origin in 2025. Only Japan and Vietnam among eleven trading partners received more "
         "Chinese magnets. No route is identified."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06"],
         "docs/australian_calibration_review.md", "outputs/empirical/australian_calibration",
         "Held-out-state forecasts are consistent with calibration, with wide ranges. Between 26 and 33 percent of projects due by 2025 were reported completed."),
        (["14-04", "14-06", "14-21", "C02", "C03"],
         "docs/japan_mechanism_review.md", "outputs/empirical/japan_mechanism",
         "Japan's added mass is piece weight. At grade UH the first quarter of 2026 needs slightly more dysprosium oxide than Lynas's whole combined Dy and Tb output, so feasibility turns on unreported stock. "
         "Grades, input lots and buyer qualification were not obtained."),
        (["14-04", "14-06", "14-21", "C02", "C03"],
         "docs/japan_exports_review.md", "outputs/empirical/japan_exports",
         "Japan's reported direct exports fell while U.S. records of Japanese origin doubled, August to December 2024 to 2025. Mixed shipping times can still reconcile the totals (outputs/empirical/lag_allocation). "
         "The route, plant and melt origin of the added flow are not identified, and no misdeclaration is shown."),
        (["14-10", "14-21", "C14", "C15"],
         "docs/equipment_peers_review.md", "outputs/empirical/equipment_peers",
         "One of four chosen peers was readable, so the rule fixed in advance gives no classification. Tokyo Electron's China sales fell "
         "about 5 percent in the first half of 2026 against 27 to 35 percent for ASML. Neither series measures controlled tools or capability."),
        (["14-07", "14-08", "14-21", "C04", "C05", "C06"],
         "docs/australian_locked_forecast_review.md", "outputs/empirical/australian_locked_forecast",
         "Cross-state scoring repeats the target-date result. Predictions for the next roster are fixed and hashed before it is opened. "
         "These are administrative labels and fill no registered national forecast cell."),
        (["14-16", "14-21", "C31", "C34"],
         "docs/adaptation_signal_review.md", "outputs/scenario/adaptation_signal",
         "One constant outside intensity with a settled pipeline cannot identify the response. The modelled two-year adaptation effect lies inside documented "
         "measurement ambiguity. No structural parameter is estimated."),
    ]
    for ids, document, result_path, description in new_results:
        for key in ids:
            index = audit.index[audit.requirement_id.eq(key)][0]
            label = f" Strategic reassessment ({document}):"
            before = str(audit.loc[index, "executed_evidence"]).split(label)[0]
            audit.loc[index, "executed_evidence"] = before + label + " " + description
            paths = str(audit.loc[index, "evidence_paths"]).split(";")
            audit.loc[index, "evidence_paths"] = ";".join(dict.fromkeys(paths + [document, result_path]))
    # Lowered after the independent AI review of commit 78773f8: a withdrawn root search had been labelled as evidence on multiplicity.
    audit.loc[audit.requirement_id.eq("14-17"), ["status", "remaining_requirement"]] = [
        "PARTIAL", "Lowered on 2026-12-23. A rest-state search over an incomplete equation system had been reported as evidence on multiplicity and stability and is withdrawn. "
        "The proof for binding limits was incomplete and has been rebuilt. An independent reading of the corrected statements is needed before this is verified again. Global uniqueness is not claimed."]
    audit.to_csv(ROOT/"audit/blueprint_requirements.csv",index=False)
    counts=audit.status.value_counts().to_dict()
    text=f"""# Research status — resumable execution ledger

Information freeze: **2026-10-11**. Research execution date: {execution_date} (UTC). Methodological attachment:49pages. The task began from an empty, unborn Git checkout. The continuation request authorizes Git push; no journal submission has occurred.

## Implemented and executed

- The [monthly customs export](docs/monthly_magnet_trade_review.md) supplies **31 months**, 724 origin-months and ten complete quarters. All 141 origin-period triples reconcile. The annual export alone could not recover monthly mass. No original weight vintage is certified. The 2025Q2 China share rise reverses if Germany is excluded.
- [Two reviewed links](docs/australian_endpoint_followup_review.md) yield 19 of 20 rare-earth follow-ups and bound advancement at 5–10% and administrative completion at 0–5%. [Nested estimates](docs/australian_progression_review.md) and schedule revisions retain the fixed 386 baseline. No physical risk interval is identified.
- [Conditional physical paths](docs/rare_earth_service_envelopes_review.md) tighten the two-quarter common ceiling from 67.33% to 51.34% with strong eligibility assumptions. The Goschen contract permits an input threshold comparison. Measured qualified delivery and the 12 original empirical service forecasts remain open.
- [ASML issuer margins](docs/semiconductor_longitudinal_review.md) span 18 quarters. The minimum 2024Q2 to 2026Q2 combined ship-to sales decline is EUR 392.4925m under the stated rounding model. This leaves usable equipment and domestic capability unmeasured.
- [Matched January to July imports](docs/magnet_diversification_review.md): China's mass share fell from 87.43% to 81.97% between 2024 and 2026 with all origins retained. The fall depends on Japan. Qualified independent supply remains unidentified.
- [Total ASML China system sales](docs/china_system_sales_review.md) fell EUR 1,345m to 1,473m from 2024Q2 to 2026Q2 after a 2025Q4 level near the 2024 peak. The ordering against magnet retention holds in most same-quarter tests and reverses in one.
- [Australian model challenge](docs/australian_stage_challenge_review.md): target dates explain most held-out completion skill. Stage adds an unresolved gain.
- [Exact feedback for every response pair](docs/feedback_certificates_review.md) between -.7 and .7, on printed boxes, with a [standalone verifier](certificates/README.md). This corrects a gap in the [first-iteration proof](docs/response_continuation_review.md) and settles -.7. The 139 cells form [one connected branch](docs/equilibrium_branch_review.md). Each policy has one attracting rest state, a stronger target response lowers long-run leverage everywhere on the square, and the retention ties form one increasing curve.
- [Equilibria with a binding limit](docs/binding_action_theorem.md) are certified at complementarity .4 for every response pair between -.2 and .2, at larger and unequal responses up to .4 from capability zero, and at .5 from capability .1. The written proof was rebuilt after an independent AI referee found a gap, repaired again after two internal reviews, and awaits outside review. The registered complementarity scenario is certified too. Its limits do not bind, which corrects the second iteration.
- [A formula for how adaptation changes leverage](docs/weak_response_theorem.md): direct, reaction and restraint in advance. More than half is the actor's own withdrawal at the baseline. If the rival's answer hurts the actor much more than its own restriction gains, the actor can want a stronger target. If that motive is strong enough the sign turns, and in the examples both sides restrict more. [Certified equilibria](certificates/stronger_response.json.gz) show it for every response up to .4, .3 and .7 in three examples. In a fourth it does not last. [Other equilibria](docs/weak_response_theorem.md#other-equilibria-theorem-s3) can lie next to these, some with less leverage. This is proved for small responses without pipeline damage to the controller, and the sign then depends on which is played.
- [Erosion without complementarity](docs/uncoupled_theorem.md): wherever play settles, a stronger positive response lowers long-run leverage. More than half of the loss, in logs, is the controller's own withdrawal if its restriction starts below the limit, and none while it stays at the limit. Play settles for responses up to cost over gain. The direction also holds for other gain and cost functions, and for growth functions that do not flatten too much. The half needs quadratic cost. At zero response a second equilibrium with a threat shows that equilibrium is not unique in general. An outside AI review refuted its first rule, and the [corrected one](docs/uncoupled_theorem.md#not-unique-among-all-strategies) has a proof for every start that only the author's side has checked.
- [Independent checks](certificates/README.md) of the new theorem claims and trade corrections run with one command and refuse false variants. They were written by AI agents inside the project. The [theorem map](docs/theorem_map.md) shows what depends on what.
- [Which magnet conclusion needs which assumption](docs/magnet_assumption_ladder.md): labels changed. Supply shares, routes and independence are not established.
- [What could reveal adaptation](docs/response_design_theorem.md): if policy reacts to capability, the raw relation is biased against finding it.
- [Leverage loss has three parts](docs/leverage_erosion_theorem.md): catch-up, adaptation and withdrawal. Adaptation is the smallest at every certified point from low capability.
- [Japan's added magnets](docs/japan_mechanism_review.md) are weight per piece, priced near Chinese product. If all of grade UH, the first quarter of 2026 would need 8.1 t of dysprosium oxide against 8 t of combined Dy and Tb from Lynas. Opening stock is not reported.
- [Japan's export records do not show the gain](docs/japan_exports_review.md). From August to December 2024 to the same months of 2025, U.S. records of Japanese-origin sintered magnets rose 100% by mass. Japan's exports to the U.S. under the wider heading fell 22%. With shipping times of one and two months mixed, direct exports could still cover the whole U.S. line. No route is identified. China, Vietnam and Taiwan have no matched monthly record.
- [All four equipment peers](docs/equipment_peer_panel_review.md) are read for the registered contrast. Three of four grew while ASML fell 27% to 35%. Two other periods give the opposite wording. China's share of revenue fell at all five firms. ASML kept less of its China sales than each peer in every 2026 comparison. How much is common to the industry is not identified.
- [Chip-making machines imported by China](docs/equipment_trade_review.md): total value rose 3% in 2025 while U.S. origin fell 35% and Malaysian origin more than doubled. Trade records do not show who controls a maker.
- [Schedule risk](docs/schedule_risk_review.md): a plan needing two average projects both reported complete by October 31, 2025 holds with probability at most one third, under any dependence.
- [Both chokepoints on one construction](docs/two_channels_review.md): about two thirds of the rise under one other origin label would undo the fall in the restrictor's share over the periods used first, 64% for magnets and 67% for machines. [Other periods and units](docs/attribution_windows_review.md) give 17% to 236%, and since 2021 the Malaysian label alone cannot undo the fall for machines. Both flows fit every response studied.
- [Integrated paper](manuscript/revised_paper.pdf) and its [supplement](manuscript/revised_supplement.pdf), the [claim records](docs/evidence_to_claims.md), a [proof packet](manuscript/proof_packet.pdf) and [overview for economists](docs/economics_reader_overview.md) for reviewers, and the [two paths to completion](docs/publication_path_assessment.md).
- [Attribution bounds for Japan](docs/japan_attribution_review.md): 62 t of Chinese-made flow under the Japanese label would cancel the fall in China's share. It is secure only if more than 132 t match direct shipments that were not Chinese-made. The fall in Chinese tonnage from early 2024 to early 2026 survives any reattribution of that label.
- [China's own export records](docs/china_exports_review.md) for 2025, released before the cutoff, give no sign of more direct shipments recorded under another origin. Among eleven trading partners only Japan and Vietnam received more Chinese magnets.
- [Identification map](docs/identification_map_review.md): no measured margin identifies the sign of the response.
- [Tokyo Electron's China sales](docs/equipment_peers_review.md) fell about 5% in the first half of 2026 from a year earlier, against 27% to 35% for ASML. Swapping the supplier changes three of eight equipment and magnet rankings.
- [Locked Australian predictions](docs/australian_locked_forecast_review.md) for 411 projects precede any look at the next roster. Resolving stage against date would need about 9,200 project-years.
- [Observed erosion cannot reveal adaptation](docs/adaptation_signal_review.md) from one constant outside intensity. The modelled two-year effect is smaller than the ambiguity in the magnet records.
- [Joint policy correction](docs/joint_feedback_correction_review.md) gives fourth-order local regret on checked invariant domains and a strict counterexample to uniform improvement. [Reciprocal leverage](docs/relative_leverage_review.md) connects exposure timing, an analytical crossing rule and the sensitivity of relative observed margins to date alignment. [Measurement bridge](docs/empirical_strategic_bridge.md)

- The strategic reassessment proves and checks an exact stable pure feedback MPE at zero induced adaptation. It bounds any unilateral improvement in discounted payoff from the same stage-feedback policy quadratically in small signed targeted adaptation, then executes signed strategic and gross-leverage reversal comparisons. See `docs/leverage_reversals_review.md`. Exact equilibria at listed nonzero responses are now proved separately in `docs/response_continuation_review.md`.
- Four aligned reported quarters support a conditional material envelope with whole-owner outages. Dysprosium binds at low high-grade shares in the optimistic named portfolio. Bloc China-free and N-1 service remain unidentified over [0,1]. See `docs/portfolio_material_bounds.md`.
- Two separate issuer output series have **{reassessment['ndpr_output_replay']['shared_calendar_targets']}** common point targets and **{reassessment['ndpr_output_replay']['scored_distribution_target_quarters']}** distribution targets. No finite 95% interval was supported by the source-vintage sample. See `docs/ndpr_output_replay_review.md`.
- On the headquarters basis, more than USD 3.00477 billion of NVIDIA's displayed China/Hong Kong rebound lies outside the named H200 programme. This is an accounting restriction. Usable access, domestic capability and causal effects remain open. See `docs/semiconductor_revenue_bounds_review.md`.
- The bounded opacity replay measures **{reassessment['opacity_warning']['scheduled_phase_days_before_suspension']}** scheduled but inactive phase-days. The selected phase results and coverage sensitivity leave the historical headline index unmeasured. See `docs/opacity_warning_review.md`.
- The independent original and revised completion criteria are linked in `docs/revised_acceptance_framework.md`, `audit/research_feasibility.csv`, `RESEARCH_HANDOFF.md` and `ACTION_REQUIRED.md`.

- UN Comtrade national tariff-line sources now supply **{evidence['magnet_tariff_trade']['count_rollup_months']} months** and **{evidence['magnet_tariff_trade']['complete_count_quarters']} quarters** of aggregate U.S. reported sintered NdFeB import item counts. The release mask preserves the newest available dataset clock and the data description uses a pre-freeze Commerce original. Counts, nominal value and observed weight fields retain separate meanings. See `docs/magnet_tariff_trade_review.md`.

- Vital Metals records now add **{evidence['vital_project_history']['project_snapshots']} industrial snapshots** from two projects, with **{evidence['vital_project_history']['original_page_checks']} source claim checks**, **{evidence['vital_project_history']['dated_case_windows']} case timing comparisons**, and **{evidence['vital_project_history']['information_origins']} publication origins**. The integrated Saskatoon facility was paused and contractors demobilized after a single unit had been fed for commissioning. The corporate exit and the North T mining campaign stay separate. Canadian portfolio downloads and independent permit and trustee sources remain unavailable in this workspace. The population hazard still needs a representative roster with independent physical surveillance. See `docs/vital_project_history_review.md`.

- Mountain Pass separation now has **{evidence['mp_separation_ramp']['quarter_observations']} contemporary quarterly releases** and **{evidence['mp_separation_ramp']['eligible_origins']} common held-out quarters**. The linear and exponential ramp comparisons evaluate reported finished oxide, with no inferred qualified capacity, physical first-exit or service probabilities. See `docs/mp_separation_ramp_review.md`.

- The Independence route continuation verifies **{evidence['independence_route']['original_claims']} original-source observations** and three precursor contract snapshots. GM is named for precursor sales. Bill-and-hold custody, internal Mountain Pass oxide supply, manufacturing and qualification deliveries stay separate. Zero finished grade quantities are admitted. See `docs/independence_route_review.md`.

- Full-paper measurement work adds **{evidence['mountain_pass_flows']['reported_months']} Mountain Pass concentrator months**, four dated White Mesa inventory endpoints, **{evidence['permit_surveillance']['administrative_episodes']} permit episodes**, annual magnet-demand benchmarks, realized H200 and MI308 shipments, and MOFCOM agency-wide disclosure comparisons. Eligible grade demand, physical risk spells and historical opacity score cells remain zero. See `audit/remaining_requirements.md` for exact evidence and observation gates.

- New operating and legal evidence adds four Lynas heavy-output quarters, EM&T mass versions, downstream receiver milestones, a 16-row DOE discovery stratum and nine selected Chinese legal phases. The physical panel still has no complete lot-linked route or matched grade demand. The DOE rows add no at-risk observations. See `docs/paper_readiness.md` for the writing boundary and `audit/remaining_requirements.md` for the exact blockers.

- KMP physical disclosures add **{kmp['source_claims']} source claims from {kmp['source_quarterly_reports']} archived ASX releases** and **{kmp['distinct_route_episodes']} named shipment or receipt episodes**. The July 2026 filing reports about 36 tonnes of alloy and about nine tonnes of mixed Nd and NdPr metal dispatched in Q2. Changes in dispatch mix, customer receipts and purchase orders have separate clocks. See `docs/kmp_shipments_review.md`.

- Rare-earth follow-up verified **{followup['source_clocks']} source clocks / {followup['source_claims']} quotations / {followup['capacity_native_cells']} native table cells** and added {followup['dated_project_snapshots']} project observations. Upton issuer updates document initial shakedown followed by modification and phased operations. White Mesa Phase 1 construction was public by July 29, and its August filing preserves divergent capacity values. Energy Fuels reported closing the ASM acquisition on August 28. Astron revised its Phase 1 FID target to Q4 on September 30. See `docs/rare_earth_followup_review.md`.

- Supplied-source continuation: **{summary['supplied_sources']} PDFs / {summary['supplied_claims']} cited claims / {summary['supplied_smic_cells']} native SMIC cells**; {summary['supplied_numerical_checks']} numerical comparisons, {summary['supplied_vintage_checks']} information-origin checks and {summary['supplied_legal_pdf_checks']} legal-PDF checks executed. MP explicitly dates the 1.20-to-1.25 KPI change to Q1 2026 without recasting; Upton's March demonstration start remains distinct from the Q3 end-to-end target. Two White Mesa prose/table capacity differences are retained. All eleven document requests have readable copies. Seven SEC copies are later browser prints, not certified historical bytes. See `docs/supplied_evidence_review.md`.
- Added nine source-visible project-stage snapshots, including Wheat Ridge, Blacksburg and Donald, while retaining development, demonstration and construction distinctions. SMIC's within-quarter issuer guidance has **{summary['supplied_issuer_guidance_outcomes']} correlated outcomes / {summary['supplied_issuer_guidance_targets']} target quarter**: both realized values exceed stated upper ranges; both midpoint errors are smaller than a known-at-issuance persistence baseline. This establishes neither statistical/model forecasting skill nor probability-interval calibration; the research model did not issue that guidance.

- Donald final-document continuation: **{summary['donald_source_claims']} source claims**, four nested Nd/Pr/Dy/Tb constraints, four conditional financial-model compositions, **{summary['donald_finite_feed_LP_checks']} normalized finite-feed LP solves**, six numerical identities/stoichiometry checks, six historical origins and six route/permit readiness records. The original March FID target was missed by at least **{summary['donald_missed_FID_lower_bound_days']} days through June 30**, established only from the August 5 filing; the later Q3 target is not an actual FID. Reported EF equity rises from 9.48% to 12.7%; 49% remains contingent. No reserve volume, storage capacity or nameplate is admitted as available stock. Details: `docs/donald_review.md`.
- Locked Python3.12 package; immutable archives/checksums; schemas; two-clock as-of selection; unit, vintage and provenance validation.
- Rare-earth primary-data extraction: **{summary['rare_earth_versioned_observations']} versioned numerical records**, {summary['rare_earth_latest_observations']} latest observations, **{summary['lynas_annual_observations']} additional Lynas annual output observations** and **{summary['lynas_quarterly_versions']} quarterly KPI versions**; {summary['project_evidence_records']} project-state records across **{summary['project_count']}projects/{summary['activity_count']}activities** in a nonexhaustive documented subset. Suspended, cancelled and delayed cases retained. Native units preserved.
- Semiconductor primary chronology: **{summary['legal_event_rows']} legal-event phases**, separately dated and classified; **{summary['financial_input_rows']} SMIC nominal investment-input observations**. These are not target-capability scores or causal effects.
- Entity schedules: **{summary['entity_schedule_versions']} printed entry versions** across {summary['entity_schedule_rules']} selected original rules, {summary['entity_source_rows']} source table rows and 27 printed destinations; {summary['entity_china_heading_entries']} under the China heading, eight address entries. Exact instructions support {summary['entity_added_entries']} additions and {summary['entity_revised_entries']} revisions; one name-variant addition candidate is provisional. No unique new-firm count, current-law consolidation or access effect is identified.
- Additional industrial evidence: **{summary['industrial_project_records']} project records and {summary['industrial_technical_claims']} technical claims**. Documentation coverage: {summary['documentary_coverage']['public_clock_eligible']} source-public clocks and {summary['documentary_coverage']['annual_native_capacity_documented']} native annual capacity mentions among {summary['activity_count']} activities. No complete recipe, finite route-capacity, independent stable-rate or matched-demand evidence is verified.
- Archived SEC cash-flow inputs: **{summary['mp_cash_ppe_versions']} MP filing vintages over {summary['mp_cash_ppe_durations']} reported durations**, with six first-half observations and three exact quarter/H1 reconciliations. They are nominal consolidated cash payments, not project allocation, physical capacity or a causal restriction response.
- Project-history extension: **{summary['project_history_versions']} source-checked versions** from three RER filings; {summary['history_disjoint_windows']} disjoint reported completion window. The full roster has {summary['observed_state_pairs']} adjacent observation pairs and {summary['first_exit_spells_admissible']} admissible first-exit spells. A quarterly disclosure inventory records unknown physical survival exposure explicitly.
- Finance/material extension: **{summary['finance_material_claims']} issuer claims**, {summary['resolved_issuer_clocks']} resolved exact-link publication clocks and {summary['unresolved_issuer_clocks']} unresolved annual-report clocks. Cash/additions and facility identities checked; cash, credit, commitments, reserves and prospective product figures remain separate. Original-at-vintage web/PDF bytes are not independently certified.
- Engineering extension: **{summary['engineering_source_claims']} claims**, four conditional grouped-oxide constraints and twelve normalized finite-feed LP checks. Resource/reserve assumptions and product bases remain separate; measured operating yield, stock, Nd/Pr split, annual output and China-free service remain unknown.
- White Mesa extension: **{summary['white_mesa_claims']} claims** from three original filings. Bulk feeds, native product/contained-TREO outputs, sampling sales, separated stocks, WIP, conditional capacity components and commissioning definitions are distinct. {summary['white_mesa_stock_checks']} stock/origin checks admit no verified current opening stock; missing stock is not zero. {summary['white_mesa_basis_corrections']} unsupported research oxide labels corrected without altering native amounts or public clocks.
- MP measurement extension: **{summary['mp_native_cell_versions']} native cell versions** and **{summary['mp_definition_claims']} definitions** from three originals. Fourteen numerical quarter/annual and twelve monetary inventory identities reconcile; four quarter/annual comparisons remain incomplete. Nine eligible quarterly origin/metric pairs span only three calendar origins; no skill or physical-stock estimate follows.
- SMIC operations extension: **{summary['smic_operating_observations']} source-vintaged observations**, {summary['smic_definition_claims']} unit/denominator definitions and four original page-1 release clocks; {summary['smic_operating_quarters']} selected quarters. 24 revenue-share identities, four capacity presentation checks and eight nominal accounting decompositions execute. Two comparative definition-wording changes remain unreconstructed; no advanced-target or access scores assigned.
- Commercial origin extension: **{summary['operating_origin_claims']} original MP disclosures** separate reported Vietnam equity/management, China sales, reagent/material procurement, divestiture and internal oxide feed. {summary['operating_origin_route_cases']} admission cases yield {summary['operating_origin_routes_admitted']} complete routes; nominal purchases and location do not certify all-input independence.
- VEU scope extension: **{summary['veu_clause_checks']} exact clauses**, {summary['veu_permission_entries']} facility/item permission entries and {summary['veu_removal_entries']} named removals. 2025 publication/filing-to-effect leads are 120/124 days; neither notice nor removal measures a rejected license or technology access.
- Original-source trust chain: **{summary['original_quote_checks']} quote/table checks** across {summary['original_quote_tables']} tables and {summary['original_quote_sources']} originals; single immutable-byte snapshot extraction, derivative exclusion and explicit PDF page enforcement. Present archived-byte support is not historical-release certification.
- Publication extension: **{summary['rejected_auxiliary_date_candidates']} auxiliary date candidates rejected**; four annual clocks remain unknown. Actual event-date-only look-ahead counts are 15 at December 2025 and 12 at June 2026. Reports-page arrow/title link conflicts are preserved.
- Selected legal provisions: **{summary['selected_legal_provisions']} claims**, 65 operative XML elements and **{summary['structured_legal_bounds']} technical bounds** from three originals. Four parameter links do not certify full supersession/current law or numerical access.
- All 41 additional archived legal originals scope-screened; 4 documents add 5 reviewed phases. Eight procedural records do not add export requirements. Current-law consolidation and numerical access effects remain unverified.
- Multi-commodity multi-quarter LP, joint products, finite feeds/resources/stocks, origin/control tags, consistent supplier N-1, primal/dual diagnostics; exact blueprint and richer synthetic fixtures executed.
- Competing-risk laws and pooled rate estimator, exact/right/interval first-exit likelihoods, ramp models, common shocks, proper scores, censor/release/persistence guards;10,000synthetic network paths and parameter-recovery experiment executed.
- Two extra MP mine-output retrospective baseline origins computed with source-vintage masks; n=2 is descriptive and does not establish forecasting skill.
- Eight publication-safe quarterly origins per Lynas product compare persistence, seasonal and available-history-mean baselines; six complete quarter/annual totals reconcile exactly. These are descriptive company-output results, not system-service forecasts.
- All ten SPOI rubrics, obligations/events, 90-day rules, daily/quarter coverage, missing/NA distinction, reliability and specification sensitivities implemented and tested. Historical index remains missing.
- Bounded ODEs, logistic folds/degeneracy, four-state payoffs/dynamics, nine constrained Nash regimes, singular continua and constant-policy root **{summary['constant_control_root']:.10f}** verified.
- Sparse4D HJB evaluation/improvement, six policy starts,17/21node refinement, global discrete unilateral tests, off-grid diagnostics and feedback stability checks executed. Latest independent archive audit: **{summary['finite_grid_candidate_runs']} accepted finite-grid runs**, **{summary['not_solved_runs']} not-solved runs**; the grid solver gives **no continuous MPE certificate**. The certified equilibria come from other programs (above).
- Additional negative-adaptation robustness: **{summary['additional_negative_attempts']}** 17^4 zero/one/random starts each executed 160 iterations with unchanged thresholds; **{summary['additional_negative_not_solved']} not solved**, {summary['additional_negative_accepted_candidates']} accepted. Separate saved-array independent checks pass, but the Nash thresholds do not. Failure does not establish nonexistence.
- Reciprocal constant-commitment benchmark: **{summary['constant_commitment_scenarios']} hypothetical scenarios / {summary['constant_commitment_starts']} starts** satisfy sufficient concavity/contraction bounds within the constant-path strategy class. Full original four-state payoff crosschecks: {summary['constant_commitment_full_payoff_crosschecks']}; maximum refined gradient KKT residual {summary['constant_commitment_max_kkt_error']:.3g}. Not feedback or unrestricted open-loop equilibrium; ordinary numerical ODE integration is not interval certified.
- Fixed-opponent dynamic audit: **{summary['dynamic_deviation_audits']} unilateral discounted-control solves / {summary['dynamic_deviation_sources']} original archives**, all converged. Ordinary floating-point comparison bounds leave positive17/21 regret below 5.35e-10 and show explicit gains for failed negative17 policies, maximizing over model grid states, not empirical probabilities.
- Safeguarded negative-response iteration: **{summary['safeguarded_attempts']} registered attempts**, {summary['safeguarded_coarse_candidates']} accepted coarse candidates, {summary['safeguarded_fine_candidates']} accepted fine candidates and {summary['safeguarded_not_solved']} fine failures. Original gain/action/linear conditions preserved; source-hashed archives separately audited.
- Current paper: **manuscript/revised_paper.pdf ({page_count('revised_paper')} pages)** with **manuscript/revised_supplement.pdf ({page_count('revised_supplement')} pages)**. Full record, partly superseded: manuscript/main.pdf ({page_count('main')} pages). Bibliography, claims-to-source links, reproducible empirical/scenario figures and requirement audit exist.
- Suite of the last full pipeline run: **{summary['tests']} tests passed; {summary['test_failures']} failures**. Evidence:`outputs/diagnostics/pytest.xml`.

## Replication outcome

- Current-instance end-to-end passed:{end.get('passed',False)}{' (the only failure is the absent R02 original)' if end.get('complete_except_absent_original') and not end.get('passed') else ''}. Scope:{end.get('scope','not yet executed')}. Exact command exits/logs:`outputs/diagnostics/end_to_end_replication.json`.
- Earlier full clean-container passed:{container.get('passed',False)}. Scope:{container.get('scope','not yet executed')}. The continuation's additional empirical extraction is separately covered by current-instance replication and `outputs/diagnostics/container_extension_validation.json` when present. A current-host container is not an independent second machine.
- Earlier/current extension clean-container passed:{extension.get('passed',False)}. Scope:{extension.get('scope','not yet executed')}. {len(extension.get('tables_byte_identity', []))} registered data/document/table artifacts compared byte for byte; consult its code/input hashes to distinguish the current extension from an earlier run. Large games are audited, not re-solved in this check.
- Environment setup is recorded separately from research publication. Git push is authorized; remote branch history records the actual released commit.

## Actual empirical findings

- Selected Entity List schedules contain 126 mixed denial/case-by-case review cells, 19 unresolved review cross-references and one case-by-case-only entry (Sichuan University). These are exact legal-text categories across multiple destinations/sectors, not numerical approval probabilities or China-wide access loss. Three rules report filing before effect; six publication dates follow effect. All 488 citation cells retain insertion markers; one address-date token and one instruction/table name discrepancy remain flagged, without source correction or SPOI inference.
- MP reported NdPr oxide output200/1294/2599metrictonnes in2023/24/25, distinct from REO-in-concentrate or magnets.
- Lynas reported NdPr product-family5655/6558/7260tonnes in fiscal2024/25/26. Calendar/product definitions are retained, with no cross-company physical-service sum.
- Primary disclosures demonstrate project-state heterogeneity and important nonadditivity: combined expansions, mixed-output capacities, finite demonstration campaigns, shared processing and four-year offtake quantities.
- Lynas reports the Texas HRE facility will no longer proceed; its exact cancellation decision date remains unknown. Dy/Tb first production in May/June2025 and two observed Australian--Malaysian material links remain distinct from stable qualified output and complete physical feasibility.
- Energy Fuels reports approximately 1.2 tonnes NdPr oxide converted into 3.0 tonnes automotive-qualified magnets in a finite Korean-processed batch. These are issuer claims, with unknown production interval, unnamed processor and incomplete auxiliary-input origins; not annual capacity, elemental recovery or complete China-free service. Aggregate mass accounting requires approximately 1.8 tonnes or more other inputs, conditional on reported masses and nonnegative other outputs.
- SMIC reports Q4 2025 shipments of 2,514,970 standard-logic 8-inch equivalents, reported monthly capacity of 1,058,750 equivalents and quarterly utilization of 95.7%, distinct from the 93.5% annual/annualized summary. Within its current-source comparative, shipments grew 26.3% while reconstructed wafer-attributed nominal revenue grew 12.6%; the nominal revenue/equivalent ratio fell 10.8%. This is rounded-share accounting, not a quality-adjusted price or evidence of policy causation, target yield or indigenous-tool substitution.
- SMIC's reported capex and Q4R&D vary over2022–25; no causal restriction response or successful substitution is identified.
- MP's tagged first-half cash PPE payments are USD 59.473 million in 2025 and USD 307.711 million in 2026, according to the archived SEC facts. This is an investment-input observation, not a measured gain in magnet resilience or evidence of policy causation.
- Upton's FY2024 report places substantial construction completion in late 2024; FY2025 places it in late 2025 and reports a commissioning pause/rework before demonstration operations in early 2026. Changed definitions or rework require adjudication; neither year silently overwrites the other. FY2024 pairs the planned total 10 tons with approximately 9.1 tonnes, without establishing achieved output or an annual rate.
- Pensana reports USD 15.998614 million Jul–Dec 2025 cash payments for PPE/intangibles, distinct from USD 10.998722 million additions and a USD 4.999892 million capital-working-capital adjustment. Iluka reports AUD 897.5 million drawn and AUD 752.5 million undrawn against a base AUD 1,650 million EFA facility at June 30. Credit conditions and accounting objects remain distinct from deployed project cash or physical output.
- Eneabba's prospective stockpile-only figures of 3,500 NdPr / 170 combined DyTb tonnes compare with 5,500 / 750 using additional feedstocks, subject to assemblage. Ratios are descriptive comparisons of plans, not observed service, annual rates or an Nd/Pr/Dy/Tb recipe. Iluka's notice is dated June 22; the exact issuer link is dated June 23. Take-or-pay covers 90% of the stated 1,200-tonne four-year volume, not an unconditional guaranteed physical supply or received revenue.

- Source-reported MP reserve-model Ce/La assumptions change from 11.5/75.0% in FY2024 to 8.9/74.9% in FY2025; resource assumptions do not change. The conditional PrNd-group coefficient is 0.0844974 tonne REO equivalent per native concentrate tonne, not an observed operating yield or industrial feed availability.
- White Mesa's FY2023 source reports 184/95 tonnes processed monazite / contained TREO in RE carbonate for 2022 and 326/260 for 2023. These native-basis comparisons are not chemical recoveries. Generic 2021 tons remain unconverted. Its 2024 run is described as 500 tonnes feed / 38 tonnes oxalate in one filing and oxide in the next; both are retained without a conversion. FY2025 reports 34 tonnes separated NdPr stock explicitly at 2025-12-31 and 1.7 tonnes sampling sales; 26 tonnes NdPr plus 4 tonnes Sm+ carbonate in solution have no independently stated measurement date and are not finished stock. Expected capacity components reconcile 6562 NdPr / 60 Tb / 200 Dy native tpa; they do not establish operating rates or magnet service.
- Selected HBM original clauses distinguish classification density >2 from exception density <3.3 GB/s/mm² plus additional conditions. January 2026 case-by-case review retains strict TPP/bandwidth bounds and all nine certifications; no approval, physical access or domestic capability is observed.

## Failed checks and repairs preserved

- The first integrated rare-earth follow-up run stopped in the coverage builder because it lacked the new source registry. The builder now verifies those archives through the same hash path as earlier observations. The stopped run and traceback are retained in `outputs/diagnostics/rare_earth_followup_initial/`.

- The initial Donald container pipeline passed 477 tests and all scientific checks, but its extended byte comparison failed on `manuscript/claims.json`: five held-out game-audit runtime values changed the audit's exact SHA256. The failed comparison and both payloads are preserved in `outputs/diagnostics/donald_initial_container_comparison/`. The repaired checker retains both per-run exact hashes, checks every claim/evidence digest, permits only the five explicitly located finite performance clocks, and requires all other scientific fields to match exactly. Adversarial tests reject changed residuals, certificates, ordinary data, forged hashes and invalid clocks. No numerical criterion is relaxed.
- Donald review preserved an initial 476-test passing pipeline, then removed an unverified wet-basis label from the source's 8% moisture assumption (native value unchanged; never used in a conversion). A new adversarial joint-mass test exposed acceptance of four individually conserving but collectively impossible input coefficients totaling 1.2 tonnes per ore tonne. The actual failing test is retained in `outputs/diagnostics/donald_joint_mass_initial_failure.log`; the new guard rejects it. Curated source coefficients and the 25-file original numerical core are unchanged. Full replication is rerun after both repairs.
- Historical acquisition failures below predate the eleven supplied copies now admitted by the separate upload workflow. Failed HTTP requests remain failures; the supplied-copy manifest, exact checksums and historical statement clocks identify the new evidence. The first supplied extraction rejected a parenthesized negative-change percentage token; the strict parser was repaired without changing native values or relaxing source/cell checks. The failed log is retained in `outputs/diagnostics/supplied_evidence_initial_build.log`.

- The first combined manuscript build failed on pdfTeX font expansion at newly added section-symbol references; all 407 tests and 8,786 validation checks had passed. Source/log/test evidence is preserved under `outputs/diagnostics/origin_veu_initial_manuscript_failure/`. Replaced the prose section symbols with the equivalent word section, retaining the legal section numbers; did not disable font expansion or warning checks. A transient quote-edit syntax failure in the figure/table generator was reverted and its failed/corrected logs preserved. The standalone repaired manuscript converged; the final full rerun identifies release completion.
- Independent operating-origin review found source-date and country-label validation bypasses, without finding false curated numerical observations. Repaired exact month/quarter/year and comparative currency/year bindings, publication order, reviewed country aliases and strict missing/boolean semantics. Removed one unsupported Q4 interval from an end-of-year manufacturing statement; native wording/value/report index retained. The expanded focused suite has 30 passing tests; initial findings and earlier runs remain preserved.
- Safeguarded-search provenance review found stale initial source snapshots in current experiment directories. Current executed snapshots now match the final registered method/runner; earlier versions remain byte-identical in their historical archive. All twelve final-source attempts were actually re-executed and independently rechecked; nine fine-grid failures remain failures.
- The two new exact-link official PDF requests (public inspection and paginated published original) failed CONNECT 403; `metadata/entity_schedule_acquisitions.jsonl` preserves the distinct evidence targets and failures. They supply no PDF contents or source corrections. The first analysis invocation had a syntax error, retained in `entity_schedules_initial_analysis_failure.log`; repaired before execution. An initial setup test selection named nonexistent files (zero tests), then the corrected existing suite executed 31 passing tests; the zero-test invocation was not counted as a pass.
- Primary-source proxy/CDN denials and challenge pages remain logged; USGS full data/PDF and China/Japan legal coverage remain incomplete.
- Current continuation attempted 8 additional rare-earth issuer sites; all failed at the proxy with CONNECT 403. Exact attempts are in`metadata/rare_earth_expansion_acquisitions.jsonl`; no source or observation is claimed from them.
- Exact Q2 2026 SEC filing requests for MP, Energy Fuels and USA Rare Earth also failed with CONNECT 403. Filing pointers/public dates come from archived submission metadata; the inaccessible texts are not treated as read. The pre-existing MP company-facts archive provides a distinct financial-data fallback.
- The additional RER Q2 2026 original also failed with CONNECT 403; `metadata/project_history_acquisitions.jsonl` preserves the exact accession URL. New history claims come from existing archived annual filings, not the inaccessible quarterly text.
- The additional Iluka half-year presentation request failed with CONNECT 403; exact URL and error are in `metadata/finance_material_acquisitions.jsonl`. New finance/material evidence comes from existing hashed reports and issuer pages. Four annual-report dates remain missing; signatures, filenames and page-modification dates are not substituted as public clocks.
- Three new official annual-release index requests also failed CONNECT 403; `metadata/publication_extension_acquisitions.jsonl` preserves exact URLs/errors. No new source download or publication date is claimed.
- Original-source review repaired editable text-aid trust, a hash/extraction path-replacement race and omitted page-locator enforcement. Snapshot-mutation and explicit-page regression checks executed; original economic observations remain unchanged.
- Exact incorporated Vara Mada and Donald technical-report requests failed CONNECT 403; metadata/white_mesa_acquisitions.jsonl preserves their original SEC URLs. Those HTTP attempts supplied no contents; later separately admitted uploads now support conditional engineering analysis. The source oxalate/oxide descriptions and Q2 engineering versus Q3 accounting completion definitions remain unadjudicated; the research coding error is corrected separately.
- MP exact incorporated technical-report request failed CONNECT 403; `metadata/mp_measurement_acquisitions.jsonl` retains the original link. Initial all-numeric reconciliation requirement failed on four source-N/A cases; diagnostic retained and audit repaired to classify these as incomplete, without imputation or tolerance changes.
- Two exact-link SMIC 2026 quarterly PDF candidates failed CONNECT 403; no contents/publication clocks admitted. Source attempts are in `metadata/smic_operations_acquisitions.jsonl`. An initial legacy R&D crosscheck incorrectly paired different years; repaired to require source and current reporting year, preserving all comparative source values. Financial release clocks now require date support on PDF page 1.
- The initial SMIC clean-container release failed exact manuscript text comparison: 13 stale table-of-contents page numbers despite latexmk exiting zero. Body text and 68 compared artifacts matched. The failed PDF/logs and release report are preserved under `outputs/diagnostics/smic_operations_initial_container/` and `smic_operations_initial_release_failure.json`. The build now forces actual final TeX passes until auxiliary hashes stabilize and final warning checks pass; current evidence is `manuscript_convergence.json`, its container counterpart and `final_release_validation.json`.
- Incorrect attempted legacy company identifier rejected; premerger SPAC records excluded from industrial history.
- Independent review repaired inventory reuse/NaN in a stateless bridge, unauditable forecast-input vintages and false stability at nonsmooth interpolation knots.
- A real BiCGSTAB stagnation was repaired by recorded GMRES recovery without disabling verification or relaxing residual tolerances.
- Four positive fine-grid starts originally hit an80-iteration budget; original attempts preserved and budget extended to120with unchanged thresholds. Negative-beta fine-grid nonlinear failures remain unresolved.
- The first iteration's existence proof inferred surjectivity from a lower norm bound. That step was incomplete. A Neumann-series argument from the same checked quantities closes it, and all 15 earlier polynomials pass the new verifier.
- Wider atlas cells, three six-parameter regions near the corners and the complementarity scenario were refused. Subdivision replaced every refused atlas cell. A weighted norm later certified the complementarity scenario.
- Four binding-limit cases were refused: (-.3, -.3), (.3, -.3), (-.3, .3) and (.4, .4). The bounds were too wide. Sharper bounds and a weighted norm certified all four in the fourth iteration. (.6, .6), (.7, 0), (0, .7) and (.7, .7) were refused there. Nonexistence is not shown. See `outputs/scenario/binding_actions/search_log.csv` and `search_log_wide.csv`.
- The first version of the binding proof said that discounting dominates because derivative bounds are finite. That does not follow. A finite-time formula replaced it, and three smaller gaps were closed.
- The revised binding verifier first refused two older certificates because a new optional bound divided by a rate that can be zero. The bound is now dropped where its rate is not positive.
- All refusals stay in `outputs/scenario/feedback_certificates/search_log_*.csv`.
- After the user allowed the hosts, Japan's trade records and Tokyo Electron's reports were obtained. The Australian site closed the connection twice and was not tried again. NBER, SEC and the Applied Materials site refused the automated request (HTTP 403). No value was taken from search summaries.
- In the third iteration the user allowed eight more hosts. KLA's filings and the UN annual files were obtained. Applied Materials and Lam refused the request (HTTP 403). China's customs site has a certificate that cannot be verified. Vietnam's and Taiwan's sites closed the connection. data.gov.au links only to the 2025 Australian edition. KLA's server cut four downloads short without an error, so the fetcher now accepts complete pages only.
- The first full runs of the publication candidate (commit 04e05f3, 26 December 2026) failed on host and in the container. All tests passed and all compared outputs matched, but the paper and the supplement were built with unresolved citations: four entries had been added by hand to the generated `manuscript/references.bib`. Record: `outputs/diagnostics/release_attempts/2026-12-26_04e05f3_failed.json`. The entries now stand in `manuscript/primary_sources.bib`, and `tests/test_bibliography.py` guards both files.
- Initial Docker setup failed because its default config path was read-only and proxy DNS was unavailable inside Docker. Supported writable configuration, the same proxy route and the platform-provided public CA were used; TLS verification was never disabled.

## Unresolved scientific requirements

**No empirical China-free magnet-service series or2028/2031/2035probabilities; no population completion hazards; no causal semiconductor substitution effect; no coverage-valid historical SPOI; no identified national utility coefficients; feedback existence beyond responses of .7, and with binding actions beyond the certified cases, remain open. Feedback equilibrium is not unique in general, and the only selection known among the continuum of Theorem S3, backward induction from a distant end, is fragile.**

Full requirements:`audit/remaining_requirements.md`. The85-row acceptance ledger currently records:{counts}. A VERIFIED mathematical item is not empirical validation. The manuscript is **not publication-ready**.

## User inputs that would help

No action is required simply to prompt another continuation. All eleven requested PDFs have now been admitted and analyzed. No further upload from that list is needed; `docs/INPUTS_NEEDED.md` lists the remaining independent measurements. Working public-source access and the specific physical/target/risk measurements in the remaining-requirements audit would advance separate gates. Four quarterly filing clocks are rechecked from SEC submission bytes; no missing document contents or historical-byte certificates are invented.

## Exact next milestone

1. Obtain a differential-games reading of Theorems 1 to 4 and of the existence argument behind Theorem 5. Theorem S1 on binding limits comes last, because nothing depends on it. No human specialist has read any proof.
2. Match one grade-specific lot, origin ledger, operating yield and buyer acceptance with demand. Preserve zero empirical service cells until the forecast scope is identified. Seek archived weight vintages only for genuine historical evaluation.
3. Extend administrative comparisons into a second post-redesign interval where a compatible 2023 roster is available. Seek physical surveillance with independently dated adverse outcomes. No physical commissioning probability follows from a roster alone.
4. Reconcile product-level equipment clearance, installation and operating evidence with ASML sales bounds. Obtain independent engineering review and blinded disclosure coding before national or causal claims.
5.Run`uv sync --frozen` then`uv run python scripts/replicate.py`; inspect each diagnostic and the manuscript claim manifest. Use`--full` when changing game primitives/solvers or independently recomputing the numerical release.

Use the existing isolated checkout, not a new worktree. Every unfinished input stays missing rather than being replaced with a synthetic coefficient.
"""
    for old,new in {
        'date:2026':'date: 2026','attachment:49pages':'attachment: 49 pages','Python3.12':'Python 3.12',
        ';21project-state':'; 21 project-state',f"{summary['project_count']}projects/{summary['activity_count']}activities":f"{summary['project_count']} projects / {summary['activity_count']} activities",
        ';10,000synthetic':'; 10,000 synthetic','Sparse4D':'Sparse 4D',',17/21node':', 17/21 node',
        '21pages':'21 pages','0failures':'0 failures','133tests':'133 tests',
        'oxide output200/1294/2599metrictonnes in2023/24/25':'oxide output 200/1294/2599 metric tonnes in 2023/24/25',
        'product-family5655/6558/7260tonnes in fiscal2024/25/26':'product-family 5655/6558/7260 tonnes in fiscal 2024/25/26',
        'Q4R&D':'Q4 R&D','over2022–25':'over 2022–25','an80-iteration':'an 80-iteration','to120with':'to 120 with',
        'series or2028/2031/2035probabilities':'series or 2028/2031/2035 probabilities','The85-row':'The 85-row',
        '1.Read':'1. Read','2.Obtain':'2. Obtain','3.Establish':'3. Establish','4.Fit':'4. Fit','5.Run':'5. Run',
    }.items():text=text.replace(old,new)
    (ROOT/"RESEARCH_STATUS.md").write_text(text)
    by_category = {
        category: part.status.value_counts().to_dict()
        for category, part in audit.groupby("category")
    }
    audit_summary = dict(
        requirements=len(audit), counts=counts, by_category=by_category,
        requirements_not_fully_verified=len(audit) - counts.get("VERIFIED", 0),
        publication_ready=False,
    )
    (ROOT / "audit/summary.json").write_text(json.dumps(audit_summary, indent=2) + "\n")
    print(json.dumps(counts,indent=2))


if __name__=="__main__":main()
