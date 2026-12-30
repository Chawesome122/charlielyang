#!/usr/bin/env python3
"""Generate manuscript inputs from executed results and immutable source tables."""
import argparse
import json
import os
os.environ.setdefault("MPLCONFIGDIR","/tmp/weaponized-matplotlib")
os.environ.setdefault("XDG_CACHE_HOME","/tmp/weaponized-cache")
from pathlib import Path
import xml.etree.ElementTree as ET
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from weaponized.reporting.manifest import write_manifest
from weaponized.io.archive import sha256_file
from weaponized.reporting.research_evidence import CLAIM_TABLES, CONTINUATION_DIAGNOSTICS, research_sources

ROOT=Path(__file__).resolve().parents[1]


def figure_output(fig, name):
    folder=ROOT/"outputs/empirical/rare_earths"
    for ext in ["pdf","png"]:
        fig.savefig(folder/f"{name}.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def generate_exhibits():
    frame=pd.read_csv(ROOT/"data/processed/rare_earths/observations_asof_freeze.csv")
    lynas=pd.read_csv(ROOT/"data/processed/rare_earths_additional/lynas_annual_production.csv")
    yearly=frame[(frame.entity_id=="MP_MountainPass_separation")&(frame.variable=="reported_output_year")&frame.value.notna()].copy()
    yearly["year"]=pd.to_datetime(yearly.valid_date).dt.year
    ly=lynas[lynas.product_basis=="NdPr_oxide_product_family"].copy()
    ly["year"]=pd.to_datetime(ly.period_end).dt.year
    fig,axes=plt.subplots(1,2,figsize=(10,3.6))
    for ax,data,x,y,title in [(axes[0],yearly,"year","value","MP Materials: calendar-year output"),(axes[1],ly,"year","value","Lynas: fiscal years ended June")]:
        data=data.sort_values(x)
        ax.plot(data[x],data[y],"o-",color="#236a8a")
        ax.set(title=title,xlabel="Year",ylabel="Reported NdPr oxide/product-family tonnes")
        ax.grid(alpha=.2)
    fig.suptitle("Observed company-reported production; distinct native product definitions",fontsize=11)
    fig.text(.5,-.04,"No element-mass conversion, cross-company sum, magnet equivalence or China-free service inference.",ha="center",fontsize=8)
    fig.tight_layout()
    figure_output(fig,"reported_ndpr_output")
    # Diagram shows the model's required constraints, not an empirical flow solve.
    fig,ax=plt.subplots(figsize=(10,2.6));ax.set_axis_off()
    labels=["Mine / finite feed\nNd, Pr, Dy, Tb assay", "Separated oxides\nJoint recovery recipes", "Metal and alloy\nShared processing limits", "Qualified magnets\nGrade-specific demand"]
    for i,label in enumerate(labels):
        x=.12+.25*i
        ax.text(x,.58,label,ha="center",va="center",transform=ax.transAxes,bbox=dict(boxstyle="round,pad=.6",fc="#edf3f6",ec="#236a8a"),fontsize=9)
        if i<3:ax.annotate("",xy=(x+.16,.58),xytext=(x+.10,.58),xycoords="axes fraction",arrowprops=dict(arrowstyle="->",color="#236a8a"))
    ax.text(.5,.15,"Every arrow requires a valid route, ownership/origin tags and conserved material.\nEmpirical recipes, route limits and final-grade demand are incomplete.",ha="center",transform=ax.transAxes,fontsize=9)
    figure_output(fig,"stage_constraints")
    # Clear sample selection: states here are reported snapshots in a purposive roster.
    states=pd.read_csv(ROOT/"data/processed/rare_earths/project_state_evidence.csv")
    current=states[states.eligible_for_asof].sort_values(["info_public_date","event_date_upper"],na_position="first").drop_duplicates("activity_id",keep="last")
    counts=pd.crosstab(current.stage,current.state).reindex(["mine","separation","metal_alloy","magnet"],fill_value=0)
    fig,ax=plt.subplots(figsize=(7,3.7));counts.plot.bar(stacked=True,ax=ax,colormap="tab20c",rot=0)
    ax.set(title="Documented activity subset: reported states, not a population risk set",ylabel="Activities",xlabel="Production stage")
    ax.legend(title="A planned; F development; C construction; Q commissioning; O operating; X cancelled",fontsize=7,title_fontsize=7,bbox_to_anchor=(.5,-.18),loc="upper center",ncol=6)
    figure_output(fig,"documented_activity_states")
    counts.to_csv(ROOT/"outputs/empirical/rare_earths/documented_activity_state_counts.csv")
    trade = pd.read_csv(ROOT / "data/processed/magnet_tariff_trade/month_admission.csv", parse_dates=["month_end"])
    fig, ax = plt.subplots(figsize=(8.6, 3.25))
    ax.plot(trade["month_end"], 100 * trade["recorded_china_item_share"], "o-", ms=3, color="#236a8a",
            label="Reported item count")
    ax.plot(trade["month_end"], 100 * trade["recorded_china_value_share"], "s-", ms=3, color="#ae552d",
            label="Reported nominal value")
    ax.set(ylabel="China share (%)", xlabel="Month of import", ylim=(0, 100))
    ax.grid(axis="y", alpha=.22)
    ax.legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    figure_output(fig, "magnet_tariff_trade")


def source_registry():
    records=[]
    for line in (ROOT/"metadata/rare_earth_acquisitions.jsonl").read_text().splitlines():
        rec=json.loads(line);rec["group"]="rare_earths";records.append(rec)
    normalized={}
    for row in records:
        key=row["source_id"]
        if row["status"]=="downloaded" or key not in normalized:normalized[key]=row
    derived=json.loads((ROOT/"data/processed/rare_earths/source_index.json").read_text())
    for sid,record in normalized.items():
        resolved=derived.get(sid,{})
        if resolved.get("public_clock_source_id"):
            record["acquisition_publication_date"]=record.get("publication_date")
            for key in ["publication_date","publication_basis","public_clock_source_id","public_clock_source_sha256"]:
                record[key]=resolved[key]
    for supplied in json.loads((ROOT/'metadata/user_supplied_sources.json').read_text()):
        normalized[supplied['source_id']]=supplied|dict(group='user_supplied_public_source_copy',publication_date=supplied['info_public_date'])
    for source in json.loads((ROOT / "metadata/rare_earth_followup_sources.json").read_text()):
        normalized[source["source_id"]] = source | dict(
            group="rare_earth_followup", publication_date=source["info_public_date"]
        )
    for source in json.loads((ROOT / "metadata/kmp_shipments_sources.json").read_text()):
        normalized[source["source_id"]] = source | dict(
            group="kmp_shipments", publication_date=source["info_public_date"]
        )
    for source in research_sources(ROOT):
        normalized[source["source_id"]] = source
    (ROOT/"metadata/source_registry.json").write_text(json.dumps(list(normalized.values()),indent=2))
    trace=[]
    for row in pd.read_csv(ROOT/"data/processed/rare_earths/observations.csv").to_dict("records"):
        trace.append(dict(claim_id=row["record_version_id"],evidence_class=row["evidence_class"],source_id=row["source_id"],sha256=row["source_sha256"],locator=row["locator"],table="data/processed/rare_earths/observations.csv"))
    for file in ["data/processed/semiconductors/legal_claims.csv","data/processed/semiconductors/reported_financial_inputs.csv","data/processed/rare_earths_additional/lynas_annual_production.csv", "data/processed/rare_earths_additional/lynas_project_history.csv", "data/processed/rare_earths_additional/lynas_quarterly_production_versions.csv", "data/processed/industrial_evidence/technical_claims.csv", "data/processed/industrial_evidence/project_milestones.csv", "data/processed/industrial_evidence/mp_cash_ppe_versions.csv", "data/processed/project_histories/milestone_versions.csv"]:
        data=pd.read_csv(ROOT/file)
        for i,row in enumerate(data.to_dict("records")):
            trace.append(dict(claim_id=row.get("claim_id",row.get("observation_id",row.get("record_id",f"LYNAS-{i}"))),evidence_class="empirical_reported",source_id=row["source_id"],sha256=row["source_sha256"],locator=row.get("source_locator",row.get("locator")),table=file))
    for row in pd.read_csv(ROOT/"data/processed/finance_material/observations.csv").to_dict("records"):
        trace.append(dict(claim_id=row["claim_id"],evidence_class="empirical_issuer_reported_"+row["event_kind"],source_id=row["source_id"],sha256=row["source_sha256"],locator=row["locator"],table="data/processed/finance_material/observations.csv",public_clock_source_id=row["public_clock_source_id"],public_clock_source_sha256=row["public_clock_source_sha256"]))
    for row in pd.read_csv(ROOT/"data/processed/engineering_inputs/observations.csv").to_dict("records"):
        trace.append(dict(claim_id=row["claim_id"],evidence_class=row["evidence_class"]+"_"+row["classification"],source_id=row["source_id"],sha256=row["source_sha256"],locator=row["locator"],table="data/processed/engineering_inputs/observations.csv"))
    for row in pd.read_csv(ROOT/"data/processed/legal_provisions/provisions.csv").to_dict("records"):
        trace.append(dict(claim_id=row["claim_id"],evidence_class="primary_legal_original_issuance_not_current_law",source_id=row["source_id"],sha256=row["source_sha256"],locator=row["legal_locator"],table="data/processed/legal_provisions/provisions.csv",metadata_source_id=row["metadata_source_id"],metadata_sha256=row["metadata_sha256"]))
    for row in pd.read_csv(ROOT/"data/processed/white_mesa/observations.csv").to_dict("records"):
        trace.append(dict(claim_id=row["claim_id"],evidence_class="empirical_issuer_disclosure_"+row["quantity_role"],source_id=row["source_id"],sha256=row["source_sha256"],locator=row["locator"],table="data/processed/white_mesa/observations.csv"))
    for table in ["native_cell_versions.csv","definitions.csv"]:
        file="data/processed/mp_measurement/"+table
        for row in pd.read_csv(ROOT/file).to_dict("records"):
            trace.append(dict(claim_id=row["claim_id"],evidence_class="empirical_native_producer_reporting",source_id=row["source_id"],sha256=row["source_sha256"],locator=row["locator"],table=file))
    for table in ["observations.csv","definitions.csv","source_clocks.csv"]:
        file="data/processed/smic_operations/"+table
        for row in pd.read_csv(ROOT/file).to_dict("records"):
            trace.append(dict(claim_id=row.get("claim_id",row["source_id"]+":release_clock"),evidence_class="issuer_reported_semiconductor_scale_or_definition",source_id=row["source_id"],sha256=row["source_sha256"],locator=row["locator"],table=file))
    for name in ["entries","source_rows","table_notes","amendatory_instructions","source_clocks"]:
        file=f"data/processed/entity_schedules/{name}.csv"
        for i,row in enumerate(pd.read_csv(ROOT/file).fillna("").to_dict("records")):
            trace.append(dict(claim_id=row["entry_id"] if name=="entries" else f"{row['source_id']}:{name}:{i}",evidence_class="primary_legal_printed_entry_or_XML_evidence_not_consolidated_law",source_id=row["source_id"],sha256=row["source_sha256"],locator=row.get("xpath",row.get("start_xpath")),table=file))
    for folder,locator in [("operating_origin_extension","locator"),("veu_extension","xpath")]:
        file=f"data/processed/{folder}/"+("observations.csv" if folder=="operating_origin_extension" else "clauses.csv")
        for row in pd.read_csv(ROOT/file).to_dict("records"):
            trace.append(dict(claim_id=row["claim_id"],evidence_class="empirical_reported_or_primary_issued_text_not_service_or_access",source_id=row["source_id"],sha256=row["source_sha256"],locator=row[locator],table=file))
    for name in ['claims','smic_quarterly_versions']:
        file=f'data/processed/supplied_evidence/{name}.csv'
        for row in pd.read_csv(ROOT/file).to_dict('records'):
            trace.append(dict(claim_id=row.get('claim_id',row.get('record_version_id')),evidence_class='source_reported_supplied_copy_not_historical_byte_certificate',source_id=row['source_id'],sha256=row['source_sha256'],locator=row['locator'],table=file))
    file = "data/processed/rare_earth_followup/claims.csv"
    for row in pd.read_csv(ROOT / file).to_dict("records"):
        trace.append(dict(
            claim_id=row["claim_id"], evidence_class=row["evidence_role"], source_id=row["source_id"],
            sha256=row["source_sha256"], locator=row["locator"], table=file,
            public_clock_source_id=row["public_clock_source_id"],
            public_clock_source_sha256=row["public_clock_sha256"],
        ))
    file = "data/processed/rare_earth_followup/capacity_native_cells.csv"
    for row in pd.read_csv(ROOT / file).to_dict("records"):
        trace.append(dict(
            claim_id=f"{row['source_id']}:{row['phase']}:{row['element']}",
            evidence_class="reported_design_capacity_cell", source_id=row["source_id"],
            sha256=row["source_sha256"], locator=row["locator"], table=file,
            public_clock_source_id=row["public_clock_source_id"],
            public_clock_source_sha256=row["public_clock_sha256"],
        ))
    file = "data/processed/kmp_shipments/claims.csv"
    for row in pd.read_csv(ROOT / file).to_dict("records"):
        trace.append(dict(
            claim_id=row["claim_id"], evidence_class=row["evidence_role"], source_id=row["source_id"],
            sha256=row["source_sha256"], locator=row["locator"], table=file,
            public_clock_source_id=row["public_clock_source_id"],
            public_clock_source_sha256=row["public_clock_sha256"],
        ))
    for module, tables in CLAIM_TABLES.items():
        for table in tables:
            file = f"data/processed/{module}/{table}.csv"
            for row in pd.read_csv(ROOT / file, keep_default_na=False).to_dict("records"):
                trace.append(dict(
                    claim_id=row["claim_id"], evidence_class=row.get("evidence_role", module),
                    source_id=row["source_id"], sha256=row["source_sha256"], locator=row["locator"], table=file,
                    public_clock_source_id=row.get("public_clock_source_id", row.get("parent_source_id")),
                    public_clock_source_sha256=row.get("public_clock_sha256", row.get("parent_source_sha256")),
                ))
    pd.DataFrame(trace).to_csv(ROOT/"metadata/claims_to_sources.csv",index=False)


def summary_and_tables():
    read=lambda p:json.loads((ROOT/p).read_text())
    rare=read("outputs/empirical/rare_earths/summary.json")
    game=read("outputs/scenario/game/independent_saved_candidate_audit.json")
    semiconductor=read("outputs/empirical/semiconductors/summary.json")
    opacity=read("outputs/empirical/opacity/status.json")
    benchmark=read("outputs/scenario/game/constant_control_benchmark.json")
    tests=ET.parse(ROOT/"outputs/diagnostics/pytest.xml").getroot()
    suites=list(tests.iter("testsuite"))
    test_count=sum(int(s.attrib.get("tests",0)) for s in suites)
    failures=sum(int(s.attrib.get("failures",0))+int(s.attrib.get("errors",0)) for s in suites)
    projects=pd.read_csv(ROOT/"data/processed/rare_earths/project_state_evidence.csv")
    lynas=pd.read_csv(ROOT/"data/processed/rare_earths_additional/lynas_annual_production.csv")
    financial=pd.read_csv(ROOT/"data/processed/semiconductors/reported_financial_inputs.csv")
    quarterly=pd.read_csv(ROOT/"data/processed/rare_earths_additional/lynas_quarterly_production_versions.csv")
    industrial=read("outputs/diagnostics/industrial_evidence_validation.json")
    coverage=read("outputs/diagnostics/evidence_coverage_validation.json")
    batch=read("outputs/empirical/rare_earths/finite_batch_evidence.json")
    investment=read("outputs/diagnostics/mp_investment_validation.json")
    history=read("outputs/diagnostics/project_history_validation.json")
    observation=read("outputs/diagnostics/project_observation_audit.json")
    finance=read("outputs/diagnostics/finance_material_validation.json")
    clocks=read("outputs/diagnostics/publication_clock_validation.json")
    engineering=read("outputs/diagnostics/engineering_inputs_validation.json")
    provisions=read("outputs/diagnostics/legal_provisions_validation.json")
    original_quotes=read("outputs/diagnostics/original_quote_validation.json")
    publication=read("outputs/diagnostics/publication_extension_validation.json")
    white=read("outputs/diagnostics/white_mesa_validation.json")
    mp_measurement=read("outputs/diagnostics/mp_measurement_validation.json")
    mp_analysis=read("outputs/empirical/rare_earths/mp_measurement_analysis.json")
    smic_ops=read("outputs/diagnostics/smic_operations_validation.json")
    smic_analysis=read("outputs/empirical/semiconductors/smic_operations_analysis.json")
    entity=read("outputs/diagnostics/entity_schedules_validation.json")
    entity_analysis=read("outputs/empirical/semiconductors/entity_schedules_analysis.json")
    commitment=read("outputs/scenario/constant_controls/analysis.json")
    negative=read("outputs/scenario/negative_beta_extension/analysis.json")
    safeguarded=read("outputs/scenario/safeguarded_analysis/analysis.json")
    origin=read("outputs/diagnostics/operating_origin_extension_validation.json")
    veu=read("outputs/diagnostics/veu_extension_validation.json")
    dynamic=read("outputs/scenario/dynamic_deviation_audit/analysis.json")
    supplied=read('outputs/diagnostics/supplied_evidence_validation.json')
    supplied_analysis=read('outputs/empirical/supplied_evidence/analysis.json')
    guidance=read('outputs/empirical/supplied_evidence/guidance_analysis.json')
    donald=read('outputs/diagnostics/donald_validation.json')
    followup = read("outputs/diagnostics/rare_earth_followup_validation.json")
    result=dict(freeze="2026-10-11",tests=test_count,test_failures=failures,
                rare_earth_versioned_observations=rare["versioned_observations"], rare_earth_latest_observations=rare["latest_observations"],
                lynas_annual_observations=len(lynas),lynas_quarterly_versions=len(quarterly),project_evidence_records=len(projects),project_count=projects.project_id.nunique(),activity_count=projects.activity_id.nunique(),
                industrial_technical_claims=industrial["technical_claims"], industrial_project_records=industrial["project_records"],
                mp_cash_ppe_versions=investment["versioned_records"], mp_cash_ppe_durations=investment["distinct_reported_durations"],
                project_history_versions=history["milestone_versions"], history_disjoint_windows=history["disjoint_reported_milestones"],
                observed_state_pairs=observation["observed_pairs"], first_exit_spells_admissible=observation["first_exit_spells_admissible"],
                finance_material_claims=finance["claims"], resolved_issuer_clocks=clocks["resolved"], unresolved_issuer_clocks=clocks["unresolved"],
                engineering_source_claims=engineering["source_claims"], engineering_conditional_constraints=engineering["conditional_constraints"],
                selected_legal_provisions=provisions["selected_provision_claims"], structured_legal_bounds=provisions["structured_technical_bounds"],
                original_quote_checks=original_quotes["checks"], rejected_auxiliary_date_candidates=publication["rejected_auxiliary_date_candidates"],
                white_mesa_claims=white["source_claims"], white_mesa_stock_checks=white["stock_origin_checks"], white_mesa_basis_corrections=white["legacy_basis_corrections"],
                mp_native_cell_versions=mp_measurement["native_cell_versions"],mp_definition_claims=mp_measurement["definition_claims"],
                mp_numeric_quarter_annual_identities=mp_measurement["numeric_quarter_annual_identities"],
                mp_incomplete_quarter_comparisons=mp_measurement["incomplete_numeric_comparisons"],
                mp_baseline_origin_metric_pairs=mp_analysis["eligible_origin_metric_pairs"],
                smic_operating_observations=smic_ops["source_claims"],smic_operating_quarters=smic_ops["distinct_quarterly_periods"],
                smic_definition_claims=smic_ops["definition_claims"],smic_operating_source_clocks=smic_ops["verified_source_clocks"],
                smic_operating_identity_checks=smic_analysis["accounting_decompositions"],
                smic_definition_wording_changes=smic_ops["comparative_definition_wording_changes"],
                original_quote_tables=original_quotes["tables"], original_quote_sources=original_quotes["original_sources"],
                documentary_coverage=coverage["documentation_counts"],
                legal_event_rows=semiconductor["verified_legal_event_rows"],financial_input_rows=len(financial),
                valid_opacity_quarters=opacity["valid_quarters"],valid_opacity_days=opacity["valid_days"],
                finite_grid_candidate_runs=game["claimed_candidate_count"],not_solved_runs=game["not_solved_count"],
                all_saved_candidates_verified=game["all_claimed_candidates_pass"],continuous_mpe_certified=False,
                constant_control_root=benchmark["policy"], empirical_threshold_probabilities_available=False,
                causal_adaptation_effects_identified=False, publication_ready=False)
    result.update(entity_schedule_versions=entity["printed_entry_versions"],entity_schedule_rules=entity["original_rules"],
                  entity_source_rows=entity["original_table_rows"],entity_address_entries=entity["printed_address_entries"],
                  entity_china_heading_entries=entity_analysis["china_heading_entries"],
                  entity_mixed_review_entries=entity["review_categories"]["mixed_denial_and_case_by_case"],
                  entity_unresolved_review_entries=entity["review_categories"]["cross_referenced_review_unresolved"],
                  entity_added_entries=entity["unambiguously_added_entry_versions"],entity_revised_entries=entity["revised_entry_versions"],
                  entity_unresolved_entry_actions=entity["mixed_document_entry_actions_unresolved"])
    result.update(constant_commitment_scenarios=commitment["certificate_checks"],
                  constant_commitment_starts=commitment["start_checks"],
                  constant_commitment_full_payoff_crosschecks=commitment["full_payoff_crosschecks"],
                  constant_commitment_max_kkt_error=commitment["max_refined_gradient_kkt_error"],
                  additional_negative_attempts=negative["registered_attempts"],
                  additional_negative_not_solved=negative["not_solved"],
                  additional_negative_accepted_candidates=negative["accepted_finite_grid_candidates"])
    result.update(operating_origin_claims=origin["source_claims"],operating_origin_sources=origin["original_sources"],
                  operating_origin_route_cases=origin["route_admission_cases"],operating_origin_routes_admitted=origin["full_route_data_admitted"],
                  veu_clause_checks=veu["primary_quote_checks"],veu_permission_entries=veu["printed_permission_entries"],veu_removal_entries=veu["explicit_removal_entries"],
                  dynamic_deviation_audits=dynamic["unilateral_policy_audits"],dynamic_deviation_sources=dynamic["source_array_checks"])
    result.update(safeguarded_attempts=safeguarded["registered_attempts"],safeguarded_coarse_candidates=safeguarded["accepted_coarse_candidates"],
                  safeguarded_fine_candidates=safeguarded["accepted_fine_candidates"],safeguarded_not_solved=safeguarded["not_solved"])
    result.update(supplied_sources=supplied['sources'],supplied_claims=supplied['claims'],supplied_smic_cells=supplied['smic_native_cells'],
                  supplied_numerical_checks=supplied_analysis['numerical_checks'],supplied_vintage_checks=supplied_analysis['vintage_checks'],
                  supplied_legal_pdf_checks=supplied['legal_pdf_checks'],supplied_unfulfilled_requests=len(supplied['unfulfilled_request_ranks']))
    result.update(supplied_issuer_guidance_outcomes=guidance['related_outcomes'],supplied_issuer_guidance_targets=guidance['target_quarters'])
    result.update(donald_source_claims=donald['source_claims'],donald_finite_feed_LP_checks=donald['finite_feed_LP_checks'],donald_vintage_checks=donald['vintage_checks'],donald_missed_FID_lower_bound_days=donald['missed_initial_FID_target_lower_bound_days'])
    result["rare_earth_followup"] = followup
    result["kmp_shipments"] = read("outputs/diagnostics/kmp_shipments_validation.json")
    result["new_primary_evidence"] = {
        module: read(f"outputs/diagnostics/{module}_validation.json") for module in CLAIM_TABLES
    }
    result["strategic_reassessment"] = {
        module: read(f"outputs/diagnostics/{module}_validation.json")
        for module in ("portfolio_material_bounds", "ndpr_output_replay", "semiconductor_revenue_bounds", "opacity_warning")
    } | {"leverage_reversals": read("outputs/scenario/leverage_reversals/analysis.json")}
    result["empirical_strategic_continuation"] = {
        name: read(path) for name, path in CONTINUATION_DIAGNOSTICS.items()
    }
    (ROOT/"outputs/research_summary.json").write_text(json.dumps(result,indent=2))
    macros={"TestCount":test_count,"RareObs":rare["versioned_observations"],"LynasObs":len(lynas),"ProjectCount":projects.project_id.nunique(),"ActivityCount":projects.activity_id.nunique(),"LegalRows":semiconductor["verified_legal_event_rows"],"FinancialRows":len(financial),"GameCandidates":game["claimed_candidate_count"],"GameFailures":game["not_solved_count"],"BenchmarkRoot":f"{benchmark['policy']:.10f}"}
    tariff = result["new_primary_evidence"]["magnet_tariff_trade"]
    trade_yoy = pd.read_csv(ROOT / "data/processed/magnet_tariff_trade/quarter_yoy.csv").set_index("quarter")
    yoy = trade_yoy.loc["2025Q2"]
    macros.update(TariffMonths=tariff["count_rollup_months"], TariffQuarters=tariff["complete_count_quarters"],
                  TariffObservedWeightRows=tariff["eligible_rows_reporting_positive_weight"],
                  TariffItemChange=f"{100 * yoy['reported_items_change_fraction']:.1f}",
                  TariffValueChange=f"{100 * yoy['reported_value_change_fraction']:.1f}",
                  TariffChinaValueShareChange=f"{yoy['recorded_china_value_share_change_pp']:.1f}",
                  TariffNextItemChange=f"{100 * trade_yoy.at['2026Q2', 'reported_items_change_fraction']:.1f}")
    macros.update(ProjectRecords=len(projects), PublicClockActivities=coverage["documentation_counts"]["public_clock_eligible"],
                  AnnualCapacityActivities=coverage["documentation_counts"]["annual_native_capacity_documented"],
                  BatchOxideInput=f"{batch['oxide_input_tonnes']:.1f}", BatchMagnetOutput=f"{batch['magnet_output_tonnes']:.1f}",
                  BatchAdditionalInput=f"{batch['minimum_additional_input_mass_tonnes']:.1f}", BatchProductRatio=f"{batch['magnet_to_oxide_product_mass_ratio']:.1f}")
    macros.update(MPCashVersions=investment["versioned_records"], MPCashDurations=investment["distinct_reported_durations"],
                  MPCashPrevious=f"{investment['halfyear_values_usd']['2025']/1e6:.3f}", MPCashCurrent=f"{investment['halfyear_values_usd']['2026']/1e6:.3f}")
    macros.update(HistoryVersions=history["milestone_versions"], ObservedPairs=observation["observed_pairs"],
                  RepeatPairs=observation["pair_classes"].get("same_state_reobservation",0),
                  SkippedPairs=observation["pair_classes"].get("unobserved_intermediate_states_or_definition_change",0),
                  MissingPairWindows=observation["pairs_missing_event_windows"])
    plan_ratios={r["product_basis"]:r["stockpile_only_to_expanded_ratio"] for r in finance["prospective_product_comparisons"]}
    macros.update(FinanceMaterialClaims=finance["claims"],ResolvedIssuerClocks=clocks["resolved"],
                  NdPrPlannedRatio=f"{100*plan_ratios['NdPr_oxide_family']:.1f}",DyTbPlannedRatio=f"{100*plan_ratios['DyTb_oxide_combined']:.1f}")
    macros.update(EngineeringClaims=engineering["source_claims"], LegalProvisions=provisions["selected_provision_claims"],
                  LegalBounds=provisions["structured_technical_bounds"], OriginalQuoteChecks=original_quotes["checks"],
                  RejectedDateCandidates=publication["rejected_auxiliary_date_candidates"])
    macros.update(WhiteMesaClaims=white["source_claims"], StockOriginChecks=white["stock_origin_checks"],
                  QuoteAuditTables=original_quotes["tables"], QuoteAuditSources=original_quotes["original_sources"])
    macros.update(MPNativeCells=mp_measurement["native_cell_versions"],MPDefinitions=mp_measurement["definition_claims"],
                  MPNumericIdentities=mp_measurement["numeric_quarter_annual_identities"],MPBaselinePairs=mp_analysis["eligible_origin_metric_pairs"])
    latest_smic=smic_analysis["latest_source_YoY_comparison"]
    macros.update(SMICOperatingObs=smic_ops["source_claims"],SMICOperatingQuarters=smic_ops["distinct_quarterly_periods"],
                  SMICOperatingDefinitions=smic_ops["definition_claims"],SMICOperatingIdentities=smic_analysis["accounting_decompositions"],
                  SMICShipmentChange=f"{latest_smic['source_native_shipments_change_pct']:.1f}",
                  SMICWaferRevenueChange=f"{latest_smic['source_native_wafer_revenue_change_pct']:.1f}",
                  SMICUnitRevenueChange=f"{latest_smic['source_native_revenue_per_equivalent_shipment_change_pct']:.1f}")
    macros.update(EntityEntryVersions=entity["printed_entry_versions"],EntityRuleCount=entity["original_rules"],
                  EntityChinaEntries=entity_analysis["china_heading_entries"],EntityMixedReview=entity["review_categories"]["mixed_denial_and_case_by_case"],
                  EntityCrossReview=entity["review_categories"]["cross_referenced_review_unresolved"],
                  EntityAddressEntries=entity["printed_address_entries"],EntityUnknownActions=entity["mixed_document_entry_actions_unresolved"],
                  EntityAddedEntries=entity["unambiguously_added_entry_versions"],EntityRevisedEntries=entity["revised_entry_versions"])
    macros.update(CommitmentScenarios=commitment["certificate_checks"],CommitmentStarts=commitment["start_checks"],
                  CommitmentProfiles=commitment["deviation_profile_points"],NegativeExtraAttempts=negative["registered_attempts"],
                  NegativeExtraFailures=negative["not_solved"])
    macros.update(OperatingOriginClaims=origin["source_claims"],VEUClauses=veu["primary_quote_checks"],DynamicDeviationAudits=dynamic["unilateral_policy_audits"])
    macros.update(SafeguardedAttempts=safeguarded["registered_attempts"],SafeguardedFailures=safeguarded["not_solved"],SafeguardedCoarse=safeguarded["accepted_coarse_candidates"])
    (ROOT/"manuscript/results.tex").write_text("% Automatically generated by scripts/report.py\n"+"\n".join(f"\\newcommand{{\\{key}}}{{{value}}}" for key,value in macros.items())+"\n")
    rows=[]
    for run in game["runs"]:
        rows.append({k:run[k] for k in ["scenario","grid_size","start","reported_status","max_unilateral_gain","best_response_action_residual"]}|{"max_hjb_residual":max(run["hjb_residuals"])})
    pd.DataFrame(rows).to_csv(ROOT/"outputs/tables/game_diagnostics.csv",index=False)
    pd.DataFrame(game["grid_refinement"]).to_csv(ROOT/"outputs/tables/grid_refinement.csv",index=False)
    table=[r"\begin{tabular}{lrrrrl}",r"\toprule Scenario & Grid & HJB sup & Gain sup & Action error & Status \\",r"\midrule"]
    diag=pd.DataFrame(rows)
    for (scenario,size),part in diag.groupby(["scenario","grid_size"]):
        if scenario not in ["adaptation_positive","adaptation_zero","adaptation_negative"]:continue
        status="candidate" if (part.reported_status=="verified_finite_grid_candidate").all() else "not solved"
        table.append(f"{scenario.replace('adaptation_','').replace('_',' ')} & {size} & {part.max_hjb_residual.max():.2e} & {part.max_unilateral_gain.max():.2e} & {part.best_response_action_residual.max():.2e} & {status}"+r" \\")
    table += [r"\bottomrule",r"\end{tabular}"]
    (ROOT/"manuscript/game_table.tex").write_text("\n".join(table)+"\n")
    import yaml
    config=yaml.safe_load((ROOT/"configs/game.yaml").read_text())
    registry=[]
    for name,value in config["parameters"].items():
        unit="year^-1" if name.startswith(("g_","delta_","kappa_","rho_")) else "dimensionless" if name.startswith("beta_") else "normalized payoff/year"
        registry.append(dict(parameter=name,value=value,unit=unit,classification="hypothetical_scenario",empirically_identified=False,source="configs/game.yaml",uncertainty="registered alternative scenarios; no empirical confidence interval"))
    donald_inputs=pd.read_csv(ROOT/'data/processed/donald/source_claims.csv')
    model_inputs={'donald_reserve_hm','donald_financial_treo_grade'} | {
        'donald_'+prefix+e for prefix in ['reserve_','pit_recovery_','financial_distribution_']
        for e in ['nd','pr','dy','tb']}
    for row in donald_inputs[donald_inputs.variable.isin(model_inputs)].to_dict('records'):
        registry.append(dict(parameter=row['variable'],value=row['value'],unit=row['native_unit'],
                             classification='source_reported_design_assumption_not_operating_estimate',
                             empirically_identified=False,source=row['claim_id']+';data/processed/donald/source_claims.csv',
                             uncertainty='source precision and unmatched model contexts; no empirical confidence interval'))
    pd.DataFrame(registry).to_csv(ROOT/"metadata/parameter_registry.csv",index=False)
    claims=[dict(claim="Donald source-nested reserve grades and pit-design recoveries supply conditional four-element constraints; 16 finite-feed diagnostic LP solves conserve material without measured feed or end-to-end service. An explicit no-FID observation implies the March target was missed by at least 91 days through June 30, only known from August 5.",classification="source_reported_target_miss_and_conditional_engineering_not_supply_forecast",evidence="outputs/diagnostics/donald_validation.json"),
            dict(claim="Twelve separately registered safeguarded search attempts produce three accepted coarse candidates and nine fine-grid failures under unchanged full-game criteria; no continuum MPE or nonexistence claim follows",classification="hypothetical_numerical_method_robustness",evidence="outputs/scenario/safeguarded_analysis/analysis.json"),
            dict(claim="MP source-vintaged Vietnam equity, Shenghe commercial links, divestiture and reagent disclosures do not establish a fully China-independent supply route",classification="actual_issuer_commercial_origin_disclosures",evidence="outputs/diagnostics/operating_origin_extension_validation.json"),
            dict(claim="Two selected VEU issued instruments retain facility/item exceptions and three later general-authorization removals; no observed license denial or access loss is identified",classification="primary_issued_legal_scope_not_consolidated_law",evidence="outputs/diagnostics/veu_extension_validation.json"),
            dict(claim="Eight fixed-opponent discounted-MDP audits verify numerical finite-state regret bounds and profitable deviations for failed negative policies; no continuum or full-game label is promoted",classification="hypothetical_dynamic_deviation_verification",evidence="outputs/scenario/dynamic_deviation_audit/analysis.json"),
            dict(claim="All nine hypothetical constant-commitment scenarios pass sufficient restricted uniqueness bounds and numerical unilateral checks; neither feedback MPE nor unrestricted open-loop equilibrium is certified",classification="restricted_strategy_theoretical_scenario",evidence="outputs/scenario/constant_controls/analysis.json"),
            dict(claim="Three additional 17^4 negative-adaptation starts reach 160 iterations without meeting unchanged Nash thresholds; no nonexistence conclusion follows",classification="numerical_solver_failure",evidence="outputs/scenario/negative_beta_extension/analysis.json"),
            dict(claim="Nine selected issued Entity List schedules contain 488 destination-specific entry versions, not unique newly restricted firms; exact review exceptions and unresolved references remain separate",classification="primary_legal_printed_schedule_descriptive",evidence="data/processed/entity_schedules/entries.csv"),
            dict(claim="Official reported filing, legal effective and Federal Register publication dates are distinct; printed datelines do not independently certify historical binaries or globally earliest disclosure",classification="primary_legal_reported_documentary_clocks",evidence="data/processed/entity_schedules/source_clocks.csv"),
            dict(claim="Unfilled XML citation placeholders and one embedded rule-date token remain uncorrected source-format flags, not policy-opacity observations",classification="primary_source_quality_audit",evidence="outputs/empirical/semiconductors/entity_source_quality_flags.csv"),
            dict(claim="MP NdPr oxide annual output 200/1294/2599 tonnes in calendar2023/24/25",classification="company_reported_empirical",evidence="data/processed/rare_earths/observations_asof_freeze.csv"),
            dict(claim="Lynas NdPr family 5655/6558/7260 tonnes in fiscal2024/25/26",classification="company_reported_empirical",evidence="data/processed/rare_earths_additional/lynas_annual_production.csv"),
            dict(claim="Issuer reports Texas HRE facility will no longer proceed; first Dy/Tb production is not stable qualified throughput",classification="company_reported_empirical",evidence="data/processed/rare_earths_additional/lynas_project_history.csv"),
            dict(claim="Six quarterly/annual native-product totals reconcile exactly for FY2024-2026",classification="empirical_accounting_check",evidence="data/processed/rare_earths_additional/lynas_quarterly_annual_reconciliation.csv"),
            dict(claim="Eight-origin issuer-output baseline comparisons are descriptive, not system forecasting skill",classification="empirical_descriptive_hindcast",evidence="outputs/empirical/rare_earths/lynas_quarterly_baseline_scores.csv"),
            dict(claim="Issuer reports finite1.2tonne oxide to3.0tonne magnet batch; no annual capacity or complete China-free service inferred",classification="empirical_issuer_reported_finite_batch",evidence="outputs/empirical/rare_earths/finite_batch_evidence.json"),
            dict(claim="Documentation attrition counts distinguish annual nameplates from campaign totals and missing engineering inputs",classification="empirical_archive_coverage",evidence="outputs/empirical/rare_earths/evidence_coverage_by_stage.csv"),
            dict(claim="MP first-half2026 cash PPE payments307.711millionUSD vs59.473million in2025; consolidated nominal inputs, not physical output or causal effects",classification="empirical_SEC_cashflow_input",evidence="outputs/empirical/rare_earths/mp_halfyear_cash_ppe.csv"),
            dict(claim="Forty-one additional legal originals screened; procedural notices do not create control events; complete current law remains unverified",classification="primary_legal_scope_screen",evidence="data/processed/semiconductors/legal_discovery_screening.csv"),
            dict(claim="Upton filings report different substantial-completion years and a commissioning pause; both source vintages retained without silent adjudication",classification="empirical_issuer_reported_history_versions",evidence="data/processed/project_histories/milestone_versions.csv"),
            dict(claim="Observed state pairs and disclosure inventory do not establish first-exit survival exposure or a representative hazard sample",classification="empirical_observation_protocol_audit",evidence="outputs/diagnostics/project_observation_audit.json"),
            dict(claim=f"{clocks['resolved']} issuer report clocks resolved by exact dated links; undated annual links remain unresolved",classification="primary_publication_clock_evidence",evidence="data/processed/finance_material/publication_clock_audit.csv"),
            dict(claim="Issuer cash/addition and credit-balance identities reconcile; finance categories and currencies are not physical output or causal effects",classification="empirical_reported_finance_inputs",evidence="outputs/diagnostics/finance_material_validation.json"),
            dict(claim="Eneabba stockpile-only/additional-feedstock ratios compare prospective same-product figures; not observed output, annual rates or China-free service",classification="empirical_issuer_planned_product_comparison",evidence="data/processed/finance_material/prospective_product_comparisons.csv"),
            dict(claim="Source-reported concentrate composition and pit-model recovery assumptions define conditional oxide constraints, not actual industrial feed or operating yields",classification="source_calibrated_engineering_constraints",evidence="data/processed/engineering_inputs/conditional_oxide_constraints.csv"),
            dict(claim="Selected original 3A090/HBM/licensing clauses retain strict inequalities, separate compliance clocks and conditional review without current-law/access certification",classification="primary_legal_issued_provision_extract",evidence="data/processed/legal_provisions/provisions.csv"),
            dict(claim="Auxiliary dates and report-link aliases do not resolve four annual clocks; event-date-only selection leaks retrospective claim versions",classification="actual_data_historical_information_audit",evidence="data/processed/publication_extension/claim_origin_masking.csv"),
            dict(claim="Legacy quotes and quarterly cells rechecked against immutable hash-verified original byte snapshots with PDF page enforcement",classification="original_source_integrity_audit",evidence="data/processed/source_integrity/original_quote_audit.csv"),
            dict(claim="White Mesa source versions distinguish bulk feed, contained TREO, separated forms and in-process stocks; the 2024 run's oxalate/oxide descriptions require adjudication",classification="empirical_issuer_native_basis_audit",evidence="data/processed/white_mesa/product_form_versions.csv"),
            dict(claim="Twenty dated stock-origin checks admit no current opening stock; unknown dates/form and missing stock-flow bridges remain missing, not zero supply",classification="actual_data_stock_admission_audit",evidence="data/processed/white_mesa/stock_origin_audit.csv"),
            dict(claim="Three legacy oxide labels corrected without changing native amounts or source public dates; research coding correction is not an issuer revision",classification="documented_research_basis_correction",evidence="data/processed/white_mesa/basis_corrections.csv"),
            dict(claim="MP native production/sales and monetary inventories remain separate; N/A and displayed dashes do not become measured zeros or physical stocks",classification="empirical_native_producer_reporting",evidence="data/processed/mp_measurement/native_cell_versions.csv"),
            dict(claim="MP source definitions retain overlapping stage production, illustrative versus assumed sales conversion and Q4 2025 internal sales; no realized recovery inferred",classification="primary_measurement_definition_audit",evidence="data/processed/mp_measurement/definitions.csv"),
            dict(claim="MP quarterly baselines have one to three eligible dependent origins per metric in the archived subset; no statistical skill established",classification="empirical_descriptive_hindcast",evidence="outputs/empirical/rare_earths/mp_quarterly_baseline_scores.csv"),
            dict(claim="SMIC investment spending is an input, not identified substitution",classification="descriptive_empirical",evidence="data/processed/semiconductors/reported_financial_inputs.csv"),
            dict(claim="SMIC native operating cells retain quarter/year windows, source clocks, wafer-equivalent wording and revenue-share denominators; no target capability or foreign access score assigned",classification="issuer_reported_operating_scale",evidence="data/processed/smic_operations/observations.csv"),
            dict(claim="Eleven supplied copies add cited quarterly/technical/legal observations without historical-byte certification; MP sales-convention adoption is Q1 2026, Upton demonstration differs from its end-to-end target, and White Mesa design versions conflict",classification="source_reported_documentary_and_measurement_versions",evidence="data/processed/supplied_evidence/claims.csv"),
            dict(claim="One quarter of SMIC within-quarter issuer guidance missed both stated outcome ranges; midpoint evaluation beats a known-at-issuance persistence baseline on two correlated outcomes without establishing model skill or interval probabilities",classification="actual_issuer_guidance_evaluation_not_structural_model_forecast",evidence="outputs/empirical/supplied_evidence/smic_guidance_evaluation.csv"),
            dict(claim="SMIC Q1/Q2 2026 native operating cells and four within-release accounting decompositions identify descriptive scale, not indigenous target capability or a causal effect",classification="issuer_reported_descriptive_accounting",evidence="outputs/empirical/supplied_evidence/smic_accounting_decompositions.csv"),
            dict(claim="Unchanged historical SMIC comparative numbers can have different shipment/utilization definition wording; no historical conversion or adoption date inferred",classification="primary_measurement_vintage_audit",evidence="data/processed/smic_operations/comparative_vintages.csv"),
            dict(claim="SMIC wafer revenue changes decompose into reported shipment scale and nominal revenue per equivalent; accounting identities do not identify price, advanced capability or a causal control effect",classification="empirical_descriptive_accounting",evidence="outputs/empirical/semiconductors/smic_revenue_decompositions.csv"),
            dict(claim="Constant-control root approximately0.4655712319",classification="analytical_scenario",evidence="outputs/scenario/game/constant_control_benchmark.json"),
            dict(claim="Finite-grid candidates do not certify a continuum MPE; negative beta fine grids failed",classification="numerical_scenario",evidence="outputs/scenario/game/independent_saved_candidate_audit.json")]
    claims.extend([
        dict(claim="White Mesa reported by July 29 that Phase 1 heavy-circuit construction was underway. August prose and table retain different Tb and Dy design figures, and the prior July combined NdPr differs from the August table.",
             classification="issuer_reported_construction_and_design_versions",
             evidence="data/processed/rare_earth_followup/capacity_comparisons.csv"),
        dict(claim="Astron revised the Phase 1 FID target to Q4 on September 30. The revision and pre-FID work do not identify an actual FID date by the freeze.",
             classification="as_of_issuer_milestone_revision",
             evidence="data/processed/rare_earth_followup/donald_target_vintages.csv"),
        dict(claim="Archived issuer sources distinguish Upton initial shakedown, upgrades and phased operations, and a completed ASM acquisition from the proposed VAC acquisition and future material flows.",
             classification="source_reported_event_definition_and_ownership_evidence",
             evidence="data/processed/rare_earth_followup/claims.csv"),
    ])
    claims.extend([
        dict(claim="KMP quarterly native dispatches and production establish opposite movements for alloy and mixed metal in 2026 Q2 and signed production-minus-dispatch comparisons in 2025 Q3. Opening stocks and yields are unobserved.",
             classification="issuer_reported_dispatch_and_production_comparisons",
             evidence="data/processed/kmp_shipments/native_comparisons.csv"),
        dict(claim="The issuer identified named KMP dispatch and receipt episodes including the same VAC shipment crossing quarter end and two distinct metals in one reported Narva shipment.",
             classification="documented_downstream_shipping_and_delivery_episodes",
             evidence="data/processed/kmp_shipments/route_episodes.csv"),
    ])
    claims.append(dict(
        claim="Astron reported an export approval to the United States on September 1. Earlier issuer announcements distinguish White Mesa initial Dy benchmarks from its Tb customer qualification. These observations leave stable qualified route capacity unmeasured.",
        classification="vintaged_issuer_permit_and_customer_acceptance",
        evidence="data/processed/rare_earth_followup/qualification_and_export_vintages.csv",
    ))
    claims.extend([
        dict(claim="Four Lynas FY2026 quarters sum to 62 reported tonnes of combined sale-ready Dy and Tb. Dashes and earlier source versions remain distinct.",
             classification="source_native_quarterly_measurements", evidence="data/processed/lynas_heavy_supply/production_versions.csv"),
        dict(claim="Lynas and JARE published firm and conditional availability terms with different quantities and scopes. No customer dispatch allocation follows.",
             classification="documented_contract_terms", evidence="data/processed/lynas_heavy_supply/jare_contract_terms.csv"),
        dict(claim="The EM&T first NdPr receipt has printed five-metric-ton and four-metric-ton descriptions. The archive preserves both and their separate clocks.",
             classification="conflicting_source_native_shipment_mass", evidence="data/processed/emt_material/mass_versions.csv"),
        dict(claim="Neo reports commercial Narva magnet deliveries. The receiver-side review finds no matched KMP input lot through final magnet deliveries.",
             classification="producer_and_receiver_scope_audit", evidence="data/processed/kmp_receivers/episode_audit.csv"),
        dict(claim="Three DOE releases identify 16 selections for negotiations, including two with explicit project-level rare-earth scope.",
             classification="bounded_admin_discovery_stratum", evidence="data/processed/project_population/selection_rows.csv"),
        dict(claim="Within the selected China instruments, the No.70 suspension preserves the No.18 distinction and intervenes before five delayed phases and after two immediate phases.",
             classification="selected_issued_legal_chronology", evidence="data/processed/china_ree_legal/phase_replay.csv"),
        dict(claim="The Mountain Pass technical exhibit publishes 21 monthly contained TREO concentrate partitions, with 13,700 and 18,158 tonnes of roasted work in progress in the two printed periods.",
             classification="source_native_operating_stage_quantities", evidence="data/processed/mountain_pass_flows/concentrator_flows.csv"),
        dict(claim="DOE estimates 16.1 kt of NdFeB for selected U.S. applications in 2020. Commerce reproduces the cells without adding an independent estimate. This is an annual selected estimate with no grade split.",
             classification="reproduced_published_historical_demand_estimate", evidence="data/processed/magnet_demand/application_reproduction.csv"),
        dict(claim="The U.S. sintered NdFeB tariff-line archive supports release-masked item-count and nominal-value comparisons. Repeated projected partner keys and missing net weight prevent a continuous mass series.",
             classification="reported_tariff_trade_scope_and_coverage", evidence="data/processed/magnet_tariff_trade/month_admission.csv"),
        dict(claim="Bilateral item and value shares change across same-quarter year-on-year comparisons. Aggregation uses only complete sets of eligible months and preserves the latest release clock.",
             classification="descriptive_quarterly_trade_composition", evidence="data/processed/magnet_tariff_trade/quarter_yoy.csv"),
        dict(claim="Six bounded administrative episodes supply five dated public entries and three documented endpoints. No episode supplies an admitted physical first-exit spell.",
             classification="bounded_administrative_stage_measurement", evidence="data/processed/permit_surveillance/administrative_spells.csv"),
        dict(claim="Original issuer disclosures document licensed H200 and MI308 shipments. A strict H200 issuer revenue bound is derived without assigning an approval or quantity fraction.",
             classification="realized_product_shipment_and_revenue_scope", evidence="data/processed/semiconductor_access/measurement_checks.csv"),
        dict(claim="Two MOFCOM annual reports give agency-wide administrative licence totals. The counts leave the required product-sector licensing denominator unobserved.",
             classification="agency_disclosure_comparator", evidence="data/processed/opacity_disclosure/agency_annual_reporting.csv"),
        dict(claim="White Mesa separated NdPr stock reports have dated endpoints for four 2025 quarters. Sampling-sales versions and the finite returned intermediate magnet block remain distinct from a physical balance and qualified delivery.",
             classification="source_vintaged_stock_and_sampling_comparisons", evidence="data/processed/white_mesa_bridge/stock_sales_bridges.csv"),
        dict(claim="Independence NdPr precursor sales to GM, an internal Mountain Pass oxide link and qualification deliveries have different scopes and publication clocks. No finished-grade lot or quantified service is established.",
             classification="source_vintaged_upstream_and_downstream_route_scope", evidence="data/processed/independence_route/qualification_scope.csv"),
        dict(claim="GM precursor sales and remaining obligations reconcile to the published USD 150 million prepayment. Rounded endpoint changes are compatible with the separate quarterly revenue rows.",
             classification="issuer_reported_monetary_reconciliation", evidence="data/processed/independence_route/contract_balance.csv"),
        dict(claim="Twelve original contemporary quarterly releases establish the selected Mountain Pass finished oxide output panel without borrowing later annual clocks.",
             classification="contemporaneous_reported_stage_output", evidence="data/processed/mp_separation_ramp/archived_quarters.csv"),
        dict(claim="Seven common release-safe output forecasts compare five methods for one activity. Linear and exponential mean absolute errors are close.",
             classification="descriptive_one_activity_quarterly_hindcast", evidence="data/processed/mp_separation_ramp/scores.csv"),
        dict(claim="The lowest mean absolute error shifts from linear to exponential in two target-omission comparisons.",
             classification="descriptive_target_sample_sensitivity", evidence="data/processed/mp_separation_ramp/leave_one_target_out.csv"),
        dict(claim="Vital reported first ore feed into one Saskatoon unit, an integrated plant construction pause and physical demobilization, and later exit of the original sponsor. The North T mining campaign was separate.",
             classification="issuer_reported_physical_and_corporate_events", evidence="data/processed/vital_project_history/claims.csv"),
        dict(claim="Five case timing comparisons use bounded physical event dates and distinguish a corporate filing and a disclosure gap. None is entered in the population likelihood.",
             classification="descriptive_project_calendar_bounds", evidence="data/processed/vital_project_history/case_duration_bounds.csv"),
    ])
    claims.extend([
        dict(claim="The named portfolio's conditional conservation frontier switches from NdPr to Dy at low positive mass shares of the legacy SH recipe.",
             classification="conditional_physical_portfolio_ceiling", evidence="outputs/conditional/rare_earths/portfolio_material_bounds/grade_mix_switches.csv"),
        dict(claim="Removing a whole named owner changes the physical constraint only when it removes the binding input or enough of another input. These conditional thresholds leave bloc service unestimated.",
             classification="conditional_owner_outage_requirement", evidence="outputs/conditional/rare_earths/portfolio_material_bounds/inverse_service_thresholds.csv"),
        dict(claim="Two issuer output series share seven calendar targets and separately preserve their native reported products. Distribution scoring uses five target quarters with prior public residuals.",
             classification="empirical_vintage_safe_stage_output_forecast", evidence="data/processed/ndpr_output_replay/distribution_scores.csv"),
        dict(claim="Available prequential rank scores never yield a finite nominal 95 percent interval. Pooling has a measurable interval-width cost.",
             classification="empirical_forecast_uncertainty_diagnostic", evidence="data/processed/ndpr_output_replay/interval_scores.csv"),
        dict(claim="Changing the location basis changes NVIDIA's measured quarterly decline and the headquarters comparator enters the historical information set only when its source components are public.",
             classification="observed_issuer_reporting_basis_and_vintage", evidence="data/processed/semiconductor_revenue_bounds/origin_replay.csv"),
        dict(claim="More than USD 3004.77 million of the comparable reported revenue rebound remains outside the named H200 licence programme at the displayed accounting scale.",
             classification="empirical_accounting_attribution_bound", evidence="data/processed/semiconductor_revenue_bounds/attribution_bounds.csv"),
        dict(claim="Three selected October phases accumulated 87 scheduled but inactive phase-days before suspension. The replay preserves the actual published, effective and suspended paths.",
             classification="bounded_observed_warning_and_suspension_trajectory", evidence="data/processed/opacity_warning/selected_phase_paths.csv"),
        dict(claim="October pre-effect suspension shares are sensitive to phase weights and counts. Unknown policy coverage precludes a universe-level estimate.",
             classification="conditional_disclosure_weight_sensitivity", evidence="data/processed/opacity_warning/policy_weight_sensitivity.csv"),
        dict(claim="At zero induced adaptation and under the stage contraction conditions the pointwise policy is a globally verified pure feedback equilibrium of the unchanged four-state game.",
             classification="theoretical_exact_feedback_special_case", evidence="outputs/scenario/leverage_reversals/zero_beta_feedback.csv"),
        dict(claim="A profitable time-varying deviation from the restricted constant equilibrium is verified for both players in the zero-response benchmark.",
             classification="hypothetical_time_path_deviation", evidence="outputs/scenario/leverage_reversals/zero_beta_time_path_deviations.csv"),
        dict(claim="With weak signed adaptation and a small-gain condition, deviations from the instantaneous stage feedback can improve original discounted payoff by at most a bound quadratic in the actor-targeted response near zero.",
             classification="theoretical_uniform_feedback_regret_with_scenario_checks", evidence="outputs/scenario/leverage_reversals/feedback_regret_bounds.csv"),
        dict(claim="Relative to zero adaptation, increasing the targeted response from zero reduces the initiating action in matched contractive positive-response scenarios; the rival action depends on slope.",
             classification="theoretical_comparative_statics_with_scenario_checks", evidence="outputs/scenario/leverage_reversals/unilateral_adaptation.csv"),
        dict(claim="A temporary restriction can leave a post-pulse gross leverage effect of the opposite sign to induced adaptation. The comparison holds other controls fixed and uses hypothetical primitives.",
             classification="theoretical_pulse_sign_with_scenario_checks", evidence="outputs/scenario/leverage_reversals/restriction_pulse.csv"),
        dict(claim="For two positive fixed restrictions, a unique positive induced-response threshold switches their limiting gross-leverage ordering under positive growth and depreciation.",
             classification="theoretical_long_run_reversal_with_scenario_checks", evidence="outputs/scenario/leverage_reversals/permanent_reversal_frontier.csv"),
        dict(claim="Unknown daily allocation at the issuer quarter boundary can undo an ordering of measured retention ratios.",
             classification="conditional_aggregation_sensitivity", evidence="outputs/scenario/relative_leverage/matched_margin_retention.csv"),
        dict(claim="Policy-specific value corrections bound regret at the registered start and over invariant boxes.",
             classification="theoretical_unilateral_gain_brackets", evidence="outputs/scenario/joint_feedback_correction/regret_brackets.csv"),
        dict(claim="A projected concentrate mix can bind at light inputs even with sufficient heavy-element conversion.",
             classification="conditional_supply_gate", evidence="outputs/conditional/rare_earths/service_envelopes/goschen_thresholds.csv"),
        dict(claim="Monthly origin totals for pieces, kilograms and customs value agree with all three periods of the earlier DataWeb extract.",
             classification="retrospective_trade_reconciliation", evidence="data/processed/monthly_magnet_trade/annual_reconciliation.csv"),
        dict(claim="Second-quarter recorded mass concentration rose in 2025 and fell in 2026.",
             classification="retrospective_trade_exposure", evidence="data/processed/monthly_magnet_trade/quarterly_rollups.csv"),
        dict(claim="The May through July 2025 same-month decline admits competing explanations.",
             classification="noncausal_policy_window", evidence="data/processed/monthly_magnet_trade/policy_windows.csv"),
        dict(claim="Two adjudicated phase links tighten rare-earth administrative advancement to 5–10 percent.",
             classification="retrospective_endpoint_bounds", evidence="data/processed/australian_endpoint_followup/endpoint_bounds.csv"),
        dict(claim="Committed labels exceed announced labels in administrative completion even under worst-case missing assignments.",
             classification="finite_roster_identification", evidence="outputs/empirical/australian_progression/stratified_endpoint_contrasts.csv"),
        dict(claim="Later reported target years predict lower odds of administrative completion and of postponement in distinct selected samples.",
             classification="retrospective_penalized_association", evidence="outputs/empirical/australian_progression/model_coefficients.csv"),
        dict(claim="Sponsor-grouped validation compares pooled, stage and extended baseline models.",
             classification="retrospective_validation", evidence="outputs/empirical/australian_progression/model_validation.csv"),
        dict(claim="The monthly import margin lowers conditional ceilings in 2026Q1 and 2026Q2.",
             classification="conditional_qualified_import_sensitivity", evidence="outputs/conditional/rare_earths/service_envelopes/retrospective_mass_impact.csv"),
        dict(claim="Under specified physical constraints some replacement paths admit a four-quarter 90 percent service window.",
             classification="conditional_replacement_trajectory", evidence="outputs/conditional/rare_earths/service_envelopes/forward_windows.csv"),
        dict(claim="ASML reports preparing for magnet supply risks and shifting some EUV revenue into installed-base revenue.",
             classification="issuer_reported_input_and_recognition", evidence="data/processed/semiconductor_longitudinal/annual_context.csv"),
        dict(claim="Overlapping ship-to and technology sales margins restrict changes in the issuer equipment accounting exposure.",
             classification="bounded_semiconductor_accounting", evidence="data/processed/semiconductor_longitudinal/quarterly_bounds.csv"),
        dict(claim="The coupled feedback correction has fourth-order regret ceilings locally on specified invariant interior domains.",
             classification="theoretical_continuous_feedback_certificate", evidence="outputs/scenario/joint_feedback_correction/certificate.csv"),
        dict(claim="Nested offsets evaluate unilateral incentives against a corrected state-dependent opponent.",
             classification="numerical_feasible_deviation", evidence="outputs/scenario/joint_feedback_correction/deviation_search.csv"),
        dict(claim="Relative retention can reverse once on settled eroding paths when initial and limiting rankings differ.",
             classification="conditional_comparative_dynamics", evidence="outputs/scenario/relative_leverage/settled_comparisons.csv"),
        dict(claim="The sign of induced response orders the state effects of hypothetical earlier activation.",
             classification="conditional_calendar_sensitivity", evidence="outputs/scenario/relative_leverage/advance_notice_sensitivity.csv"),
        dict(claim="The harmonized Australian government rosters provide observed administrative stage endpoints and retain unmatched baseline outcomes.",
             classification="observed_administrative_roster_endpoints", evidence="data/processed/australian_cohort/stage_transitions.csv"),
        dict(claim="The active Australian rare-earth cohort gives finite-roster endpoint ranges for advancement and completion with no inferred events from disappearance.",
             classification="retrospective_partial_identification", evidence="data/processed/australian_cohort/progression_bounds.csv"),
        dict(claim="The supplied DataWeb export measures two whole years and one partial year of direct import mass by recorded origin.",
             classification="retrospective_observed_import_mass", evidence="data/processed/dataweb_magnet_trade/period_rollups.csv"),
        dict(claim="An exact item and FOB value match across seven months leaves wide plausible quarterly weights from the aggregate mass.",
             classification="conditional_customs_weight_bounds", evidence="outputs/conditional/rare_earths/import_mass_allocation/conditional_mass_bounds.csv"),
        dict(claim="Excluding recorded origins in the fixed direct-import basket yields conditional ceilings on potentially eligible mass.",
             classification="conditional_recorded_origin_removal", evidence="outputs/conditional/rare_earths/import_mass_allocation/recorded_origin_removal.csv"),
        dict(claim="Explicit conversion, route, ownership and qualification constraints progressively narrow the named material envelope.",
             classification="conditional_material_limits", evidence="outputs/conditional/rare_earths/portfolio_hierarchy/hierarchy.csv"),
        dict(claim="The specified replacement scenarios distinguish the first threshold crossing from persistent service and separate opening stocks and qualification.",
             classification="hypothetical_replacement_timelines", evidence="outputs/conditional/rare_earths/portfolio_hierarchy/replacement_summary.csv"),
        dict(claim="A fixed developer-reported inference workload reveals latency-throughput tradeoffs, alongside a separate issuer-specific H20 accounting share.",
             classification="observed_workload_and_accounting_arithmetic", evidence="data/processed/semiconductor_target_bounds/results.csv"),
        dict(claim="Independent fixed-opponent control search produces attainable numerical gains below the analytical ceilings under the original reciprocal game.",
             classification="hypothetical_numerical_unilateral_payoff_gains", evidence="outputs/scenario/feedback_best_response/nested_search.csv"),
        dict(claim="A signed-response small-gain condition gives global exponential convergence of the specified instantaneous stage profile.",
             classification="theoretical_stage_profile_global_stability", evidence="outputs/scenario/stage_feedback_stability/certificates.csv"),
        dict(claim="Two crossings can occur under the original fixed-action adaptation dynamics despite a positive limiting ranking gap.",
             classification="theoretical_with_hypothetical_regime_checks", evidence="outputs/scenario/strategic_regimes/timing_cases.csv"),
        dict(claim="The empirical evidence operates at activity, physical and product scopes with a defined missing bridge to nationally calibrated game states.",
             classification="audited_empirical_strategic_scope", evidence="metadata/empirical_state_bridge.csv"),
        dict(claim="With every origin retained, China's January to July share of direct magnet imports fell from 2024 to 2026 by mass and value.",
             classification="retrospective_observed_import_mass", evidence="outputs/empirical/magnet_diversification/january_july_levels.csv"),
        dict(claim="Japan's recorded gain exceeds the whole net increase outside China, and the mass share decline reverses without Japan.",
             classification="retrospective_origin_decomposition", evidence="outputs/empirical/magnet_diversification/origin_decomposition.csv"),
        dict(claim="The sign of the 2024 to 2026 share change survives any true mass for two anomalous German cells between zero and the record.",
             classification="retrospective_partial_identification", evidence="outputs/empirical/magnet_diversification/disputed_mass_bounds.csv"),
        dict(claim="Rounded issuer margins bound total system sales shipped to China in each quarter, with a late-2025 level near the 2024 peak.",
             classification="issuer_margin_partial_identification", evidence="outputs/empirical/china_system_sales/quarterly_intervals.csv"),
        dict(claim="The broad sales ordering against magnet retention survives most same-quarter tests and reverses for 2024Q4 to 2025Q4.",
             classification="conditional_calendar_sensitivity", evidence="outputs/empirical/china_system_sales/relative_retention_summary.csv"),
        dict(claim="Baseline target dates account for most held-out completion skill, and stage adds an unresolved gain beyond them.",
             classification="retrospective_administrative_prediction", evidence="outputs/empirical/australian_stage_challenge/paired_gains.csv"),
        dict(claim="Stage differences within the imminent-target cohort are not resolved at the observed sample size.",
             classification="retrospective_small_sample_test", evidence="outputs/empirical/australian_stage_challenge/stratified_stage_tests.csv"),
        dict(claim="Exact interior feedback equilibria exist on printed invariant boxes at fifteen of sixteen registered common responses, including .7.",
             classification="theoretical_computer_assisted_existence", evidence="outputs/scenario/response_continuation/existence_certificates.csv"),
        dict(claim="Exact interior feedback equilibria exist for every pair of responses between -.7 and .7 on printed invariant boxes.",
             classification="theoretical_computer_assisted_existence", evidence="outputs/scenario/feedback_certificates/certificates.csv"),
        dict(claim="Certified response slopes give the signs of start actions and discounted payoffs across the response square.",
             classification="theoretical_computer_assisted_comparative_statics", evidence="outputs/scenario/feedback_certificates/response_slopes.csv"),
        dict(claim="Leverage erodes or grows under the same response depending on where the target's capability starts.",
             classification="hypothetical_equilibrium_paths", evidence="outputs/scenario/adaptation_signal/equilibrium_signal.csv"),
        dict(claim="One constant intensity set from outside cannot identify the adaptation response at any sample length once the pipeline has settled and growth is unknown.",
             classification="theoretical_nonidentification", evidence="outputs/scenario/adaptation_signal/observational_twins.csv"),
        dict(claim="Japan's added recorded magnet mass is average piece weight, not pieces.",
             classification="retrospective_observed_import_mass", evidence="outputs/empirical/japan_mechanism/log_splits.csv"),
        dict(claim="In the first quarter of 2026 Japan's added flow, if all of grade UH, would need 8.1 tonnes of dysprosium oxide against 8 tonnes of combined Dy and Tb from Lynas in that quarter, so feasibility depends on unreported opening stock.",
             classification="conditional_material_bound", evidence="outputs/empirical/japan_mechanism/quarterly_balance.csv"),
        dict(claim="With shipping times of one and two months mixed and no export used twice, Japan's direct exports could cover the whole late-2025 U.S. sintered line, which no single common lag allows.",
             classification="feasible_allocation_not_a_route", evidence="outputs/empirical/lag_allocation/coverage.csv"),
        dict(claim="If monthly mass and value must both match, lags of one and two months are infeasible by exact certificate at stated unit-value ranges, and adding same-month direct shipments is feasible for unit values of USD 10 to 175 but not of USD 20 to 100 per kilogram.",
             classification="conditional_feasibility_on_estimated_weights", evidence="outputs/empirical/lag_allocation/mass_and_value.csv"),
        dict(claim="U.S. records of Japanese-origin sintered magnets doubled between the last five months of 2024 and 2025 while Japan's reported direct exports to the U.S. fell 22 percent by mass.",
             classification="retrospective_observed_trade_records", evidence="outputs/empirical/japan_exports/window_levels.csv"),
        dict(claim="At one common shipping lag, with no displacement and no earlier Japanese content, rises in other reporting countries' exports to the U.S. are smaller than the Japanese-origin gain missing from Japan's direct exports.",
             classification="retrospective_trade_screen_assuming_no_displacement", evidence="outputs/empirical/japan_exports/third_country_screen.csv"),
        dict(claim="Tokyo Electron's China sales fell about 5 percent in the first half of 2026 from a year earlier, against 27 to 35 percent for ASML.",
             classification="retrospective_observed_issuer_sales", evidence="outputs/empirical/equipment_peers/contrasts.csv"),
        dict(claim="The ranking of equipment and magnet retention changes with the equipment supplier in three of eight same-quarter comparisons.",
             classification="retrospective_descriptive_ranking", evidence="outputs/empirical/equipment_peers/supplier_ranking.csv"),
        dict(claim="Target dates predict reported completion when each state is forecast from the others, and stage adds an unresolved gain.",
             classification="retrospective_administrative_prediction", evidence="outputs/empirical/australian_locked_forecast/state_gains.csv"),
        dict(claim="Predictions for the next Australian roster were fixed before it was opened.",
             classification="prospective_administrative_prediction", evidence="outputs/empirical/australian_locked_forecast/predictions.csv"),
        dict(claim="All 139 certified cells carry one connected real-analytic equilibrium branch over the response square.",
             classification="theoretical_computer_assisted_continuation", evidence="outputs/scenario/feedback_certificates/connection.json"),
        dict(claim="At thirteen levels of China's response, certified signs bracket a U.S. response at which both sides keep equal long-run leverage shares.",
             classification="theoretical_computer_assisted_comparative_statics", evidence="outputs/scenario/feedback_certificates/tie_brackets.csv"),
        dict(claim="Second-order equations at a rest state do not close: at responses of .7 the rival's policy curvature changes 15 of 20 of them by a certified nonzero amount.",
             classification="theoretical_correction_of_a_withdrawn_result", evidence="outputs/scenario/feedback_certificates/omitted_curvature.csv"),
        dict(claim="Feedback equilibria exist in which a restriction sits at its upper limit, at complementarity .4 and every response pair between -.2 and .2.",
             classification="theoretical_computer_assisted_existence", evidence="outputs/scenario/binding_actions/binding_certificates.csv"),
        dict(claim="With a binding upper limit at complementarity .4, equilibria are certified from capability zero at equal responses of .4 and at unequal responses of .4 and -.4, and from capability .1 at .5.",
             classification="theoretical_computer_assisted_existence", evidence="outputs/scenario/binding_actions/search_log_wide.csv"),
        dict(claim="Each certified policy on the response square has one rest state in its box and all paths from the box approach it.",
             classification="theoretical_computer_assisted_stability", evidence="outputs/scenario/rest_state/analysis.json"),
        dict(claim="On the whole response square a stronger response by the target lowers long-run leverage against it and the share kept, and the retention tie is one increasing curve.",
             classification="theoretical_computer_assisted_comparative_statics", evidence="outputs/scenario/rest_state/signs.csv"),
        dict(claim="To first order in the responses, the equilibrium leverage loss from adaptation is a closed form in the primitives with direct, reaction and restraint parts.",
             classification="theoretical_closed_form", evidence="outputs/scenario/weak_response/decomposition.csv"),
        dict(claim="Without complementarity and at all positive parameters, a stronger positive response lowers long-run leverage in own-target equilibria whose paths settle. More than half of the log loss is the controller's own withdrawal if its action starts below the upper limit, and none while it stays at the limit.",
             classification="theoretical_closed_form_checked_by_ai_only", evidence="outputs/scenario/uncoupled/rest_states.csv"),
        dict(claim="Without complementarity and for responses between zero and cost over gain there is exactly one equilibrium in continuous own-target strategies, and all its paths settle.",
             classification="theoretical_written_proof_checked_by_ai_only", evidence="outputs/scenario/independent_checks/analysis.json"),
        dict(claim="Without complementarity the direction of erosion holds for other growth, gain and cost functions if the foresight term never falls in the response. At least gamma/(gamma+epsilon) of the log loss is then the lower restriction. If the marginal response fades, even over a range, leverage can rise.",
             classification="theoretical_hand_proof_and_counterexample", evidence="outputs/scenario/uncoupled/functional_forms.csv"),
        dict(claim="With complementarity a controller can gain from a more capable target near zero response. This requires that one percent more restriction by the rival does it more harm than one percent more of its own brings in gross gain. That motive must be stronger still before it restricts more, and stronger again before leverage rises.",
             classification="theoretical_hand_proof_at_first_order", evidence="outputs/scenario/weak_response/turning.csv"),
        dict(claim="At the baseline with zero response and no complementarity a second equilibrium exists in discontinuous Markov strategies, in play with short decision periods: both sides refrain while no pipeline is in use and full values favour restraint for both from then on. No deviation gains more than a constant times the period, from any start. The rule printed until December 27, 2026 is refuted.",
             classification="theoretical_written_proof_by_the_lead_after_an_outside_ai_refuted_the_first_rule", evidence="outputs/scenario/review_corrections/restraint_failure.csv"),
        dict(claim="Near zero response exact interior equilibria exist under a stated bound on the interaction, and leverage falls in the response if the loss flow to the rival is at most 9/4 of the own gain flow and the rival is hurt at the margin.",
             classification="theoretical_written_proof_checked_by_ai_only", evidence="outputs/scenario/weak_response/turning.csv"),
        dict(claim="In three certified families of exact equilibria near zero response a stronger response by the target raises long-run leverage against it.",
             classification="theoretical_computer_assisted_counterexample", evidence="outputs/scenario/independent_checks/analysis.json"),
        dict(claim="In three hypothetical games exact equilibria exist for every response from 0 to .4, .3 and .7. In each, long-run leverage and both restrictions rise strictly with the response, and log leverage ends at least .047, .047 and .097 above its level without a response.",
             classification="theoretical_computer_assisted_counterexample", evidence="outputs/scenario/independent_checks/analysis.json"),
        dict(claim="By numerical solution along the analytic family, without pipeline damage to the controller, leverage goes on rising up to a response of .7 in Examples 1, 2 and 4. In Example 3 it peaks near .1 and is below its level without a response from .25 on.",
             classification="numerical_continuation_at_hypothetical_parameters", evidence="outputs/scenario/weak_response/one_controller.csv"),
        dict(claim="Where a controller without pipeline damage wants a stronger target and only its own target responds, infinitely many smooth equilibria lie near that of Theorem 4 for every small response. Their long-run leverages fill an interval, so the sign of the effect depends on which equilibria are compared.",
             classification="theoretical_written_proof_checked_by_ai_only", evidence="outputs/scenario/weak_response/many_equilibria.csv"),
        dict(claim="If retaliation is read as the cost of departing from an answer in proportion to the rival's restriction, best replies stay and only the harm of being restricted grows. The first-order effect of the response keeps its formula with the changed marginal effect of the rival's restriction, and at the baseline and in four examples its sign is the same.",
             classification="theoretical_written_proof_checked_by_ai_only", evidence="outputs/scenario/retaliation_reading/readings.csv"),
        dict(claim="If trade could also be promoted far enough, the equilibrium of Theorem 4 is, for small responses, the only one nearby on the wider range with continuously differentiable values that ignore the rival's pipeline and steer inward at both ends. This needs one responding target and no pipeline damage to its controller, and it fails for strategies that may jump.",
             classification="theoretical_written_proof_checked_by_ai_only", evidence="outputs/scenario/retaliation_reading/promotion.csv"),
        dict(claim="With short decision periods and a last date after which nothing is earned, the static equilibrium is the only one at zero response. If only one target responds, its controller bears no pipeline damage and the response is small, there is one equilibrium, and as the end recedes and the periods shrink its long-run leverage tends to that of Theorem 4.",
             classification="theoretical_written_proof_last_step_rewritten_by_the_lead_and_not_yet_checked_by_others", evidence="outputs/scenario/review_corrections/backward_step.csv"),
        dict(claim="Solved backwards numerically with an end 40 years away, such games come within .0001 of the family of Theorem 4 in long-run log leverage, extrapolated to short periods, in four examples and at the baseline up to a response of .7, without pipeline damage to the controller.",
             classification="numerical_continuation_at_hypothetical_parameters", evidence="outputs/scenario/weak_response/last_date.csv"),
        dict(claim="That selection is fragile. To first order a kink of size one millionth, rounded over .03, in what is left at the end destroys concavity within 18 periods of a tenth in all four examples. At the baseline it dies out, but one rounded over .002 does not.",
             classification="numerical_continuation_at_hypothetical_parameters", evidence="outputs/scenario/weak_response/last_kink.csv"),
        dict(claim="If all twenty primitives move independently by up to 2.5 percent around the baseline and responses are at most .1125 in size, exact equilibria with one attracting rest state exist and a stronger target response lowers long-run leverage.",
             classification="theoretical_computer_assisted_robustness", evidence="outputs/scenario/independent_checks/analysis.json"),
        dict(claim="On the whole response square each side's value at the start falls in its target's response, rises in its own, and rises when both responses rise together.",
             classification="theoretical_computer_assisted_comparative_statics", evidence="outputs/scenario/independent_checks/second_verifier.csv"),
        dict(claim="In 52 numerical equilibria under directions fixed in advance, a stronger target response lowers long-run and discounted leverage.",
             classification="numerical_robustness_at_hypothetical_parameters", evidence="outputs/scenario/parameter_directions/cases.csv"),
        dict(claim="When policy reacts to capability, the raw relation of capability to restriction is negative without any adaptation.",
             classification="theoretical_nonidentification", evidence="outputs/scenario/response_design/endogenous_bias.csv"),
        dict(claim="With drifting growth the response sign is revealed exactly when the capability index moves by more than the drift bound.",
             classification="theoretical_partial_identification", evidence="outputs/scenario/response_design/drift_sets.csv"),
        dict(claim="The registered complementarity scenario has an exact interior equilibrium at responses of .7.",
             classification="theoretical_computer_assisted_existence", evidence="outputs/scenario/binding_actions/analysis.json"),
        dict(claim="Long-run leverage loss splits exactly into catch-up, adaptation and withdrawal, and adaptation is the smallest part at every certified point from low capability.",
             classification="theoretical_decomposition_at_hypothetical_parameters", evidence="outputs/scenario/erosion_theorem/decomposition.csv"),
        dict(claim="The sign of the response can be read from capability at two settled intensities only if the log-odds gap exceeds other drift and reading error.",
             classification="theoretical_observation_design", evidence="outputs/scenario/erosion_theorem/odds_design.csv"),
        dict(claim="In the first half of 2026 ASML's China sales fell 27 to 35 percent from a year earlier while three of four peers grew and Tokyo Electron fell about 5 percent.",
             classification="retrospective_issuer_sales_partly_transcribed", evidence="outputs/empirical/equipment_peer_panel/contrasts.csv"),
        dict(claim="China's share of revenue fell from the first half of 2025 to the first half of 2026 at all five equipment firms read.",
             classification="retrospective_issuer_sales_partly_transcribed", evidence="outputs/empirical/equipment_peer_panel/revenue_shares.csv"),
        dict(claim="ASML kept a smaller part of its China sales than each peer read in every 2026 comparison. The common factor and any licensing effect are not identified.",
             classification="retrospective_relative_retention", evidence="outputs/empirical/identification_map/supplier_factor_bounds.csv"),
        dict(claim="Sixty-two tonnes recorded as Japanese would have to be Chinese-made to cancel the late-2025 fall in China's share of U.S. sintered magnet imports. The fall is secure only if more than 132 tonnes match direct shipments that were not Chinese-made.",
             classification="retrospective_partial_identification", evidence="outputs/empirical/japan_attribution/thresholds.csv"),
        dict(claim="China's reported magnet exports to the U.S. exceeded U.S.-recorded Chinese origin by USD 47 million in 2024 and 16 million in 2025.",
             classification="retrospective_observed_trade_records", evidence="outputs/empirical/china_exports/mirror.csv"),
        dict(claim="Of eleven Asian and North American trading partners, only Japan and Vietnam received more Chinese magnets by mass in 2025 than in 2024.",
             classification="retrospective_observed_trade_records", evidence="outputs/empirical/china_exports/destination_changes.csv"),
        dict(claim="Between 26 and 33 percent of Australian projects due by 2025 were reported completed by October 2025.",
             classification="retrospective_administrative_schedule_bound", evidence="outputs/empirical/australian_calibration/schedule_outcomes.csv"),
        dict(claim="China's recorded imports of chip-making machines rose 3 percent in 2025 while U.S. origin fell 35 percent and Malaysian origin rose 113 percent.",
             classification="retrospective_observed_trade_records", evidence="outputs/empirical/equipment_trade/changes.csv"),
        dict(claim="If 61 percent of the added Malaysian-origin machines were U.S.-controlled, U.S.-controlled supply to China by value did not fall in 2025.",
             classification="exploratory_partial_identification", evidence="outputs/empirical/equipment_trade/analysis.json"),
        dict(claim="Whatever the dependence between projects, a plan that needs two projects of average record both reported completed by October 31, 2025 holds with probability at most one third.",
             classification="retrospective_administrative_schedule_bound", evidence="outputs/empirical/schedule_risk/joint_plans.csv"),
        dict(claim="About two thirds of the rise under one other origin label, 64 percent for U.S. magnet imports and 67 percent for China's machine imports, would undo the fall in the restrictor's share.",
             classification="exploratory_partial_identification", evidence="outputs/empirical/two_channels/attribution.csv"),
        dict(claim="Since 2021, relabelling of the Malaysian gain alone cannot undo the fall in the U.S. share of China's recorded machine imports, which would need 130 percent of that gain.",
             classification="exploratory_partial_identification", evidence="outputs/empirical/attribution_windows/windows.csv"),
        dict(claim="If every other label is in doubt, control over 4 to 52 percent of the goods recorded under other origins, depending on period and unit, would undo each recorded fall in the restrictor's share.",
             classification="exploratory_partial_identification", evidence="outputs/empirical/attribution_windows/windows.csv"),
        dict(claim="Of all 78 runs of consecutive months of 2024 compared with the same months of 2025, China's recorded share of U.S. sintered magnet imports by mass fell in 30, and between 5 and 202 percent of the Japanese label's gain would undo that fall.",
             classification="exploratory_partial_identification", evidence="outputs/empirical/attribution_windows/month_runs.csv"),
        dict(claim="If the sintered part of Japan's direct exports was no higher than any six months before the step allow, 62 percent, at least 68 of the 194 tonnes labelled Japanese in late 2025 did not come directly.",
             classification="conditional_shipping_bound", evidence="outputs/empirical/attribution_windows/direct_shipments.csv"),
        dict(claim="With no export used twice and one or two months at sea, Japan's direct exports fall at least 3 tonnes short of the 231 tonnes labelled Japanese between August 2025 and January 2026.",
             classification="conditional_shipping_bound", evidence="outputs/empirical/attribution_windows/direct_shipments.csv"),
        dict(claim="At hypothetical parameters both recorded flows fit adaptation responses of -.7, 0 and .7 exactly, with demand changes that differ by 2 to 3 percent for magnets and 12 to 21 percent for machines.",
             classification="scenario_compatibility_not_calibration", evidence="outputs/scenario/flow_equivalence/demand_requirement.csv"),
        dict(claim="No measured margin in the study identifies the sign of the adaptation response.",
             classification="identification_audit", evidence="outputs/empirical/identification_map/identification_map.csv"),
        dict(claim="Complex characteristic directions make the frozen linearized terminal-value problem ill-posed without excluding stationary equilibria.",
             classification="theoretical_linearization_scope", evidence="outputs/scenario/response_continuation/characteristics.csv"),
    ])
    for claim in claims:claim["sha256"]=sha256_file(ROOT/claim["evidence"])
    (ROOT/"manuscript/claims.json").write_text(json.dumps(claims,indent=2))
    return result


def main():
    parser=argparse.ArgumentParser(__doc__);parser.add_argument("--manifest-only",action="store_true");args=parser.parse_args()
    os.chdir(ROOT)
    (ROOT/"outputs/tables").mkdir(parents=True,exist_ok=True)
    if not args.manifest_only:
        generate_exhibits();source_registry();print(json.dumps(summary_and_tables(),indent=2))
    write_manifest(ROOT)


if __name__=="__main__":main()
