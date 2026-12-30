"""Validate actual archived observations and keep evidence gaps distinct from errors."""
import json
from pathlib import Path
import pandas as pd
import re
import subprocess
from weaponized.io.archive import sha256_file
from weaponized.io.original_text import verified_original_text
from weaponized.io.publication import linked_publication_clock
from weaponized.io.schemas import Claim
from weaponized.reporting.research_evidence import CONTINUATION_DIAGNOSTICS, CONTINUATION_SOURCE_REGISTRIES

ROOT=Path(__file__).resolve().parents[1]


def main():
    failures=[];checks=0
    observations=pd.read_csv(ROOT/"data/processed/rare_earths/observations.csv").replace({float('nan'):None})
    sources=json.loads((ROOT/"data/processed/rare_earths/source_index.json").read_text())
    for row in observations.to_dict("records"):
        try:
            Claim(**{key:row.get(key) for key in Claim.model_fields})
            assert sha256_file(ROOT/sources[row["source_id"]]["archive_path"])==row["source_sha256"]
            checks+=1
        except Exception as error:
            failures.append(f"{row.get('record_version_id')}: {type(error).__name__}: {error}")
    for file,pathcol in [("metadata/semiconductor_sources.csv","path"),("metadata/additional_rare_earth_sources.csv","archive_path"),("metadata/literature_sources.csv","path"),("metadata/literature_sources_additional.csv","path")]:
        data=pd.read_csv(ROOT/file)
        for row in data.to_dict("records"):
            if not isinstance(row.get(pathcol),str) or not isinstance(row.get("sha256"),str):continue
            checks+=1
            if not (ROOT/row[pathcol]).exists():failures.append(f"Registered original absent, not verified:{row[pathcol]}");continue
            if sha256_file(ROOT/row[pathcol])!=row["sha256"]:failures.append(f"Artifact hash mismatch:{row[pathcol]}")
    for file in ["data/processed/rare_earths_additional/lynas_annual_production.csv","data/processed/semiconductors/reported_financial_inputs.csv","data/processed/semiconductors/legal_events.csv"]:
        data=pd.read_csv(ROOT/file)
        checks+=1
        if not (data.info_public_date.notna() & data.info_public_date.le("2026-10-11")).all():failures.append(f"Source cutoff/missing clock:{file}")
    discovery=ROOT/"metadata/legal_discovery_acquisitions.jsonl"
    if discovery.exists():
        unique={}
        for line in discovery.read_text().splitlines():
            row=json.loads(line)
            if row['status']=='downloaded':unique[(row['archive_path'],row['sha256'])]=row
        for (path,digest),row in unique.items():
            checks+=1
            if sha256_file(ROOT/path)!=digest:failures.append(f"Discovery artifact hash mismatch:{path}")
            if row.get('publication_date') and row['publication_date']>'2026-10-11':failures.append(f"Future discovery document:{row['source_id']}")
    revision=ROOT/"data/processed/rare_earths_additional/lynas_observed_revisions.csv"
    if revision.exists():
        rows=pd.read_csv(revision)
        checks+=1
        if not (rows.info_public_date.le('2026-10-11')).all():failures.append('Future Lynas revision admitted')
    additional = pd.read_csv(ROOT/"metadata/additional_rare_earth_sources.csv").set_index("source_id")
    for filename in ["lynas_project_history.csv", "lynas_quarterly_production_versions.csv", "lynas_documented_material_links.csv"]:
        data = pd.read_csv(ROOT/"data/processed/rare_earths_additional"/filename).fillna("")
        for row in data.to_dict("records"):
            checks += 1
            source = additional.loc[row["source_id"]]
            if row["source_sha256"] != source.sha256 or sha256_file(ROOT/source.archive_path) != source.sha256:
                failures.append(f"Lynas claim/source hash mismatch:{filename}")
            if not row["info_public_date"] or row["info_public_date"] > "2026-10-11":
                failures.append(f"Lynas historical clock missing/future:{filename}")
            if filename == "lynas_project_history.csv":
                page = verified_original_text(ROOT/source.archive_path, source.sha256).split("\f")[int(row["pdf_page"])-1]
                if row["quote"] not in " ".join(page.split()):
                    failures.append(f"Lynas milestone quote mismatch:{row['claim_id']}")
    reconcile = pd.read_csv(ROOT/"data/processed/rare_earths_additional/lynas_quarterly_annual_reconciliation.csv")
    checks += len(reconcile)
    if not reconcile.difference.eq(0).all():failures.append("Lynas quarterly/annual production mismatch")
    for filename in ["project_milestones.csv", "technical_claims.csv"]:
        data = pd.read_csv(ROOT/"data/processed/industrial_evidence"/filename).fillna("")
        for row in data.to_dict("records"):
            checks += 1
            source = sources.get(row["source_id"])
            if source is None:
                source = additional.loc[row["source_id"]].to_dict()
            if row["source_sha256"] != source["sha256"] or sha256_file(ROOT/source["archive_path"]) != source["sha256"]:
                failures.append(f"Industrial evidence source mismatch:{row.get('record_id', row.get('observation_id'))}")
            if not row["info_public_date"] or row["info_public_date"] > "2026-10-11":
                failures.append("Industrial evidence source-public clock missing/future")
            if filename == "technical_claims.csv":
                try:
                    Claim(**{key:(None if row.get(key) == "" else row.get(key)) for key in Claim.model_fields})
                except Exception as error:
                    failures.append(f"Industrial claim schema:{row['observation_id']}:{error}")
    screenings = pd.read_csv(ROOT/"data/processed/semiconductors/legal_discovery_screening.csv")
    checks += len(screenings)
    if not screenings.info_public_date.le("2026-10-11").all():failures.append("Future legal scope screen")
    cash_source=sources["RE-MP-FACTS"]
    cash_payload=json.loads((ROOT/cash_source["archive_path"]).read_text())
    tag="PaymentsToAcquirePropertyPlantAndEquipment"
    cash=pd.read_csv(ROOT/"data/processed/industrial_evidence/mp_cash_ppe_versions.csv").replace({float('nan'):None})
    for row in cash.to_dict("records"):
        checks+=1
        fact=cash_payload["facts"]["us-gaap"][tag]["units"]["USD"][int(row["source_array_index"])]
        try:
            Claim(**{key:row.get(key) for key in Claim.model_fields})
            assert row["source_sha256"]==cash_source["sha256"]
            assert row["period_start"]==fact["start"] and row["period_end"]==fact["end"]
            assert row["value"]==fact["val"] and row["info_public_date"]==fact["filed"]
            assert row["info_public_date"]<="2026-10-11"
        except Exception as error:
            failures.append(f"Cash PPE fact provenance:{row['record_version_id']}:{error}")
    histories=pd.read_csv(ROOT/"data/processed/project_histories/milestone_versions.csv").fillna("")
    for row in histories.to_dict("records"):
        checks+=1
        source=sources[row["source_id"]]
        text=" ".join(verified_original_text(ROOT/source["archive_path"], source["sha256"]).split())
        if row["source_sha256"]!=source["sha256"] or sha256_file(ROOT/source["archive_path"])!=source["sha256"]:
            failures.append(f"Project history source mismatch:{row['record_id']}")
        if row["quote"] not in text or row["info_public_date"]!=source["publication_date"] or row["info_public_date"]>"2026-10-11":
            failures.append(f"Project history quote/public clock mismatch:{row['record_id']}")
    inventory=pd.read_csv(ROOT/"data/processed/project_histories/quarterly_disclosure_inventory.csv")
    checks+=1
    if not inventory.origin_date.le("2026-10-11").all() or inventory.physical_projects_at_risk.notna().any() or inventory.known_survival_exposure_quarters.notna().any():
        failures.append("Disclosure inventory mislabeled as physical survival exposure or future origin")
    roster=pd.read_csv(ROOT/"data/processed/rare_earths/activity_discovery_registry.csv")
    checks+=1
    if "archive_first_documented_public_date" not in roster:
        failures.append("Discovery roster lacks earliest archive-public clock")
    else:
        upton=roster[roster.activity_id.eq("RER_Upton_separation")]
        if len(upton)!=1 or upton.iloc[0].archive_first_documented_public_date!="2024-03-20":
            failures.append("Upton discovery chronology ignores an earlier verified filing")
    clocks=pd.read_csv(ROOT/"data/processed/finance_material/publication_clock_audit.csv").fillna("")
    for row in clocks.to_dict("records"):
        checks+=1
        source,clock=sources[row["source_id"]],sources[row["public_clock_source_id"]]
        if sha256_file(ROOT/source["archive_path"])!=row["source_sha256"] or sha256_file(ROOT/clock["archive_path"])!=row["public_clock_source_sha256"]:
            failures.append("Publication-clock/report source mismatch")
        try:
            result=linked_publication_clock((ROOT/clock["archive_path"]).read_text(),clock["url"],source["url"],row["method"])
        except ValueError:
            if row["status"]!="UNRESOLVED" or row["info_public_date"] or source.get("publication_date"):
                failures.append("Unresolved public clock silently assigned a date")
        else:
            if row["status"]!="RESOLVED" or row["info_public_date"]!=result["info_public_date"] or source["publication_date"]!=result["info_public_date"]:
                failures.append("Publication clock failed exact-link revalidation")
    finance=pd.read_csv(ROOT/"data/processed/finance_material/observations.csv").fillna("")
    pdfs={}
    for row in finance.to_dict("records"):
        checks+=1
        source=sources[row["source_id"]]
        if row["source_id"] not in pdfs:
            text=subprocess.check_output(["pdftotext","-layout",str(ROOT/source["archive_path"]),"-"],text=True)
            pdfs[row["source_id"]]=[" ".join(p.split()) for p in text.split("\f")]
        page=pdfs[row["source_id"]][int(row["pdf_page"])-1]
        if row["quote"] not in page or row["source_sha256"]!=source["sha256"] or row["info_public_date"]!=source["publication_date"] or row["public_clock_source_sha256"]!=source["public_clock_source_sha256"]:
            failures.append(f"Finance/material provenance mismatch:{row['claim_id']}")
        if row["value_type"]=="number":
            numbers=[float(n.replace(",","")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?",row["quote"])]
            numeric=float(row["value"])
            if abs(numeric) not in numbers and not (row["variable"]=="contract_initial_term" and numeric==4 and "four years" in row["quote"]):
                failures.append(f"Finance/material numerical support absent:{row['claim_id']}")
        try:
            Claim(**{key:(None if row.get(key)=="" else row.get(key)) for key in Claim.model_fields})
        except Exception as error:
            failures.append(f"Finance/material claim schema:{row['claim_id']}:{error}")
    for diagnostic, count_fields in [
        ("original_quote_validation.json", ["checks"]),
        ("semiconductor_revenue_bounds_validation.json", ["source_cells", "same_basis_accounting_checks", "attribution_bound_cases"]),
        ("ndpr_output_replay_validation.json", ["point_predictions", "scored_probability_rows"]),
        ("opacity_warning_validation.json", ["vintage_origins", "weighting_sensitivity_rows", "omitted_event_sensitivity_rows"]),
        ("portfolio_material_bounds_validation.json", ["original_numeric_cells_checked", "lp_verifications", "threshold_comparisons"]),
        ("operating_origin_extension_validation.json", ["source_claims","equity_closure_checks","procurement_comparative_groups","publication_origins","route_admission_cases"]),
        ("veu_extension_validation.json", ["primary_quote_checks","rule_clock_checks","link_checks","origin_phase_checks"]),
        ("source_request_readiness.json", ["immutable_submission_pointer_checks"]),
        ("supplied_evidence_validation.json", ["source_identity_clock_checks","claims","smic_native_cells","legal_pdf_checks"]),
        ("lynas_heavy_supply_validation.json", ["native_cells", "production_vintage_rows"]),
        ("emt_material_validation.json", ["mass_versions", "information_origins", "capacity_scope_checks", "source_local_cost_checks"]),
        ("kmp_receivers_validation.json", ["source_clocks", "named_kmp_episodes_screened", "origin_replay_rows"]),
        ("project_population_validation.json", ["selection_groups", "information_origins"]),
        ("china_ree_legal_validation.json", ["source_clocks", "phase_replay_checks"]),
        ("mountain_pass_flows_validation.json", ["partition_identities", "native_quantity_comparisons", "quarter_kpi_comparisons"]),
        ("magnet_demand_validation.json", ["exact_tables_reproductions", "public_origin_rows"]),
        ("magnet_tariff_trade_validation.json", ["raw_rows_checked", "release_clocks_checked", "replay_origins", "quarter_yoy_comparisons"]),
        ("permit_surveillance_validation.json", ["source_quote_checks", "origin_replay_rows"]),
        ("semiconductor_access_validation.json", ["descriptive_measurement_checks", "replay_rows"]),
        ("opacity_disclosure_validation.json", ["agency_annual_reports", "selected_phases", "selected_suspension_interventions"]),
        ("white_mesa_bridge_validation.json", ["origin_replays", "stock_sales_bridges"]),
        ("independence_route_validation.json", ["tested_rollups", "tested_contract_snapshots", "tested_contract_changes", "origin_replay_rows"]),
        ("mp_separation_ramp_validation.json", ["prefreeze_comparative_checks", "exact_full_year_quarter_checks", "predictions"]),
        ("vital_project_history_validation.json", ["original_page_checks", "dated_case_windows", "information_origins"]),
        ("kmp_shipments_validation.json", ["source_quarterly_reports", "native_comparisons", "origin_replay_rows", "named_route_observations"]),
        ("rare_earth_followup_validation.json", ["source_clocks", "capacity_native_cells", "capacity_identity_checks", "donald_vintage_checks", "stock_origin_checks", "qualification_and_export_origin_checks", "december_design_comparisons"]),
        ("donald_validation.json", ["source_claims","numerical_checks","finite_feed_LP_checks","vintage_checks","route_readiness_records","cross_report_comparisons"]),
        ("mp_measurement_validation.json", ["native_cell_versions", "definition_claims", "numeric_quarter_annual_identities", "currency_inventory_identities"]),
        ("smic_operations_validation.json", ["source_claims", "verified_source_clocks", "definition_claims", "revenue_share_identities", "capacity_presentation_checks", "existing_R_and_D_crosschecks"]),
        ("entity_schedules_validation.json", ["printed_entry_versions", "original_table_rows", "table_notes", "amendatory_instructions", "source_clock_checks", "vintage_checks", "entry_action_crosswalk_records"]),
        ("white_mesa_validation.json", ["source_claims", "stock_origin_checks", "capacity_component_checks", "product_form_origin_checks", "legacy_basis_corrections"]),
        ("engineering_inputs_validation.json", ["source_claims", "normalized_finite_feed_LP_checks"]),
        ("legal_provisions_validation.json", ["exact_quoted_elements", "exact_dates_elements", "source_artifacts"]),
        ("publication_extension_validation.json", ["source_origin_pairs", "origin_mask_checks", "rejected_auxiliary_date_candidates"]),
    ]:
        report=json.loads((ROOT/"outputs/diagnostics"/diagnostic).read_text())
        checks += sum(report[key] for key in count_fields)
        if not report["passed"]:failures.append(f"Extension validation failed:{diagnostic}")
    mp_predictions=pd.read_csv(ROOT/"outputs/empirical/rare_earths/mp_quarterly_baseline_predictions.csv")
    checks+=len(mp_predictions)
    if not (mp_predictions.max_training_public_date.le(mp_predictions.origin) & mp_predictions.max_training_period_end.le(mp_predictions.origin) & mp_predictions.target.gt(mp_predictions.origin) & mp_predictions.outcome_public_date.le("2026-10-11")).all():
        failures.append("MP producer hindcast information leakage")
    separation = ROOT / "data/processed/mp_separation_ramp"
    cells = pd.read_csv(separation / "claims.csv").set_index("claim_id")
    for row in pd.read_csv(separation / "predictions.csv").itertuples():
        checks += 1
        training = cells.loc[row.training_claim_ids.split("|")]
        target = cells.loc[row.target_claim_id]
        quarter_end = str(pd.Period(row.target, freq="Q-DEC").end_time.date())
        if not (len(training)==row.n_train
                and training.period_kind.eq("quarter").all() and training.value.notna().all()
                and (training.period_end.le(row.origin) & training.info_public_date.le(row.origin)).all()
                and target.period==row.target and target.period_end==quarter_end
                and row.origin<quarter_end<=target.info_public_date<="2026-10-11"
                and target.value==row.actual):
            failures.append(f"MP separation hindcast source-clock or target mismatch: {row.target} / {row.method}")
    smic=json.loads((ROOT/"outputs/empirical/semiconductors/smic_operations_analysis.json").read_text())
    supplied=json.loads((ROOT/'outputs/empirical/supplied_evidence/analysis.json').read_text())
    followup = json.loads((ROOT / "outputs/diagnostics/rare_earth_followup_validation.json").read_text())
    if any(followup[key] for key in (
        "upton_substantial_completion_date_identified", "verified_2024_white_mesa_product_mass_basis",
        "actual_donald_fid_date_identified", "qualified_route_capacity_identified",
        "current_opening_stock_admitted", "actual_recovery_estimated", "empirical_service_identified",
        "first_exit_spell_identified", "original_at_vintage_bytes_certified",
        "permit_instrument_archived", "stable_qualified_throughput_identified",
    )):
        failures.append("Rare-earth follow-up exceeds the evidence")
    kmp = json.loads((ROOT / "outputs/diagnostics/kmp_shipments_validation.json").read_text())
    if any(kmp[key] for key in (
        "empirical_service_identified", "linked_input_lots_identified", "opening_stock_admitted",
        "operating_recovery_identified", "stable_route_capacity_identified", "representative_first_exit_identified",
    )):
        failures.append("KMP shipments or finite orders exceed the evidence")
    for module, unidentified in {
        "lynas_heavy_supply": ("independent_grade_split_identified", "empirical_service_identified", "actual_customer_dispatch_identified", "contract_allocation_identified"),
        "emt_material": ("empirical_service_identified", "linked_input_lots_identified", "opening_stock_admitted", "qualified_magnet_delivery_identified"),
        "kmp_receivers": ("operator_matched_input_receipts", "lot_to_magnet_matches", "empirical_service_identified", "observed_magnet_delivery_mass_identified"),
        "project_population": ("industry_population_identified", "eligible_first_exit_spells", "award_commitments_verified"),
        "china_ree_legal": ("license_outcome_observed", "actual_access_identified", "complete_current_law_verified", "spoi_coverage_or_scores_changed"),
        "mountain_pass_flows": ("stock_or_separated_output_charge_observed", "operating_element_feed_assays_observed", "empirical_service_identified"),
        "magnet_demand": ("grade_bloc_quarterly_demand_rows_eligible", "empirical_service_identified"),
        "magnet_tariff_trade": ("grade_bloc_quarterly_demand_rows_eligible", "product_grade_allocated",
                                "causal_effect_identified", "empirical_service_identified", "historical_snapshot_checksums_certified"),
        "permit_surveillance": ("eligible_physical_first_exit_spells", "physical_project_hazard_estimated", "silence_as_censoring_used"),
        "semiconductor_access": ("buyer_deployment_identified", "usable_foreign_access_score_identified", "causal_comparison_identified"),
        "semiconductor_revenue_bounds": ("foreign_access_score_identified", "domestic_capability_identified", "causal_effect_estimated", "estimated_forecast_cells"),
        "ndpr_output_replay": ("first_exit_spells_admitted", "distribution_free_coverage_claimed", "empirical_service_forecasts"),
        "opacity_warning": ("independently_coded", "policy_event_universe_complete", "headline_spoi_identified", "project_effect_estimated"),
        "portfolio_material_bounds": ("empirical_bloc_service_identified", "empirical_N_minus_one_service_identified", "empirical_forecast_cells_admitted"),
        "opacity_disclosure": ("empirical_indicator_cells_admitted", "independent_blinded_coding_completed", "headline_spoi_identified"),
        "white_mesa_bridge": ("q4_reported_quantity_arithmetic_is_physical_flow", "measured_opening_stock_at_freeze_admitted", "empirical_service_identified"),
        "independence_route": ("named_finished_receiver_lot_matched", "observed_commercial_finished_magnet_tonnes", "grade_demand_matched", "empirical_service_identified"),
        "mp_separation_ramp": ("stable_qualified_capacity_identified", "production_probability_estimated", "statistical_superiority_established", "empirical_service_identified", "commissioning_hazard_identified"),
        "vital_project_history": ("physical_first_exit_spells_admitted", "competing_risk_fit_admitted", "matched_route_receipts_with_measured_mass", "qualified_capacity_admitted", "firmwide_bankruptcy_inferred", "future_reuse_of_site_identified"),
    }.items():
        result = json.loads((ROOT / f"outputs/diagnostics/{module}_validation.json").read_text())
        if any(result[key] for key in unidentified):
            failures.append(f"Evidence promoted beyond its verified scope: {module}")
    strategic = json.loads((ROOT / "outputs/scenario/leverage_reversals/analysis.json").read_text())
    if (not strategic["passed"] or not strategic["exact_zero_beta_feedback_verified_analytically"]
            or any(strategic[name] for name in ("unrestricted_feedback_uniqueness_claimed",
                                                "exact_nonzero_beta_equilibrium_certified", "empirically_calibrated"))):
        failures.append("Exact zero-response equilibrium or other strategic results exceeded their scope")
    checks += sum(strategic[name] for name in (
        "zero_beta_exact_feedback_scenarios", "unilateral_adaptation_comparisons",
        "fixed_opponent_pulse_checks", "limiting_leverage_checks",
        "signed_uniform_feedback_regret_certificates", "feedback_regret_deviation_paths_checked",
    ))
    disallowed_claims = {
        "australian_endpoint_followup": ("physical_hazard_intervals_admitted", "forecast_origins_admitted", "realized_flow_verified"),
        "monthly_magnet_trade": ("historical_usitc_monthly_mass_admitted_rows", "causal_timing_effect_identified",
                                 "eligible_grade_demand_rows", "qualified_supply_routes_identified", "empirical_service_cells_filled"),
        "australian_progression": ("risk_intervals_admitted", "forecast_origin_rows_admitted", "causal_effect_estimated",
                                  "physical_commissioning_hazard_estimated", "original_empirical_forecast_cells_estimated"),
        "rare_earth_service_envelopes": ("actual_monthly_weight_replay_allowed", "actual_qualified_independent_imports_identified",
                                         "measured_grade_demand_identified", "empirical_service_cells_filled"),
        "joint_feedback_correction": ("global_over_the_unit_cube", "exact_nonzero_feedback_mpe", "empirical_calibration"),
        "relative_leverage": ("empirical_calibration", "cross_country_welfare_order_claimed", "observed_structural_mapping"),
        "magnet_diversification": ("causal_effect_identified", "qualified_independence_identified",
                                   "historical_forecast_origin_eligible", "reporting_error_established"),
        "china_system_sales": ("controlled_tools_identified", "installed_access_identified", "domestic_capability_identified",
                               "adaptation_identified", "causal_effect_identified"),
        "australian_stage_challenge": ("causal_stage_effect", "physical_hazard_identified", "out_of_time_validation",
                                       "workbook_2023_available"),
        "response_continuation": ("uniqueness_claimed", "equilibrium_outside_box_claimed", "nonexistence_claimed",
                                  "every_response_between_grid_points_certified", "empirical_calibration"),
        "feedback_certificates": ("global_uniqueness_claimed", "empirical_calibration", "external_specialist_review",
                                  "binding_actions_covered"),
        "adaptation_signal": ("response_estimated_from_data", "common_unit_claimed"),
        "japan_mechanism": ("input_origin_identified", "grade_identified", "qualified_use_identified",
                            "japanese_export_records_acquired", "entire_offered_share_available_to_us_bound_magnets"),
        "japan_exports": ("cause_of_gap_identified", "dispatch_route_identified", "china_content_identified", "misdeclaration_shown",
                          "main_window_fixed_before_data", "original_at_vintage_bytes_certified"),
        "equipment_peers": ("controlled_tools_identified", "installed_access_identified", "domestic_capability_identified",
                            "causal_effect_identified", "other_peers_acquired"),
        "australian_locked_forecast": ("next_roster_opened", "counts_as_registered_national_forecast",
                                       "physical_commissioning_verified", "model_choice_blind_to_training_outcomes"),
        "binding_actions": ("global_uniqueness_established", "referee_saw_this_construction", "lower_limit_binding_certified", "parameters_empirical", "specialist_review"),
        "equipment_peer_panel": ("original_bytes_verified_for_all_us_peers", "pooled_index", "controlled_tools_identified", "installed_access_identified",
                                 "domestic_capability_identified", "causal_effect_identified"),
        "lag_allocation": ("actual_route_identified", "displacement_modelled", "misdeclaration_shown"),
        "erosion_theorem": ("parameters_empirical", "response_identified_from_data"),
        "weak_response": ("parameters_empirical",),
        "retaliation_reading": ("parameters_empirical", "other_forms_of_retaliation_covered", "selection_covers_strategies_that_jump", "specialist_review"),
        "uncoupled": ("parameters_empirical", "specialist_review", "computer_assisted_existence", "equilibrium_unique_among_all_strategies"),
        "review_corrections": ("parameters_empirical", "computer_assisted_proof", "specialist_review", "general_selection_among_equilibria_resolved"),
        "independent_checks": ("external_specialist_review", "reviewed_outside_the_project", "parameters_empirical"),
        "rest_state": ("global_equilibrium_uniqueness", "parameters_empirical"),
        "parameter_directions": ("certified", "parameters_empirical"),
        "response_design": ("empirical_response_estimated",),
        "equipment_trade": ("capability_identified", "control_behind_origin_identified"),
        "attribution_windows": ("registered_before_data", "control_observed", "policy_effect_identified", "mislabelling_shown"),
        "two_channels": ("registered_before_data", "control_observed", "policy_effect_identified"),
        "flow_equivalence": ("parameters_calibrated", "response_identified"),
        "schedule_risk": ("fixed_before_data", "physical_commissioning_verified", "transfers_to_rare_earths_shown", "next_roster_opened"),
        "china_exports": ("dispatch_route_identified", "misdeclaration_shown", "misdeclaration_excluded", "china_content_identified",
                          "hub_list_fixed_before_data", "original_at_vintage_bytes_certified"),
        "japan_attribution": ("manufacture_identified", "upstream_origin_identified", "dispatch_country_identified", "misdeclaration_identified"),
        "australian_calibration": ("out_of_time", "next_roster_opened", "physical_commissioning_verified", "model_choice_blind_to_outcomes"),
        "identification_map": ("structural_parameters_estimated", "national_forecast_cells_identified", "sign_of_response_identified",
                               "common_factor_identified", "licensing_effect_identified"),
        "semiconductor_longitudinal": ("policy_effect_identified", "usable_access_identified",
                                       "national_substitution_identified", "original_at_vintage_bytes_certified"),
        "australian_cohort": ("eligible_forecast_origin_rows", "verified_physical_first_exit_spells",
                              "verified_project_failures_from_disappearance", "verified_physical_censorings"),
        "dataweb_magnet_trade": ("certified_pre_freeze_workbook_periods", "monthly_kg_rows", "quarterly_kg_rows",
                                "event_window_kg_rows", "grade_demand_admitted_rows", "causal_effect_identified"),
        "import_mass_allocation": ("instant_vintage_eligible", "measured_monthly_kg_series",
                                   "supplier_owner_outage_identified", "empirical_service_cells_filled"),
        "portfolio_hierarchy": ("empirically_identified_demand_rows", "empirical_forecast_cells_filled",
                                "empirical_replacement_date_estimated"),
        "semiconductor_target_bounds": ("independently_repeated_workload", "population_qualified_chip_supply_identified",
                                        "national_substitution_identified", "causal_effect_identified"),
        "feedback_best_response": ("verified_infinite_horizon_numerical_lower_bound", "nonzero_exact_MPE_claim",
                                   "empirical_calibration"),
        "stage_feedback_stability": ("exact_nonzero_feedback_MPE_certified", "empirical_calibration"),
        "strategic_regimes": ("bifurcation_claimed", "strategic_equilibrium_claimed",
                              "empirical_policy_or_probabilities_claimed"),
    }
    for name, path in CONTINUATION_DIAGNOSTICS.items():
        result = json.loads((ROOT / path).read_text())
        forbidden = disallowed_claims.get(name, ())
        if not result["passed"] or any(result[key] for key in forbidden):
            failures.append(f"Continuation validation or evidence scope failed: {name}")
        checks += 1 + len(forbidden)
    for name in CONTINUATION_SOURCE_REGISTRIES:
        sources = json.loads((ROOT / f"metadata/{name}_sources.json").read_text())
        for source in sources:
            if sha256_file(ROOT / source["archive_path"]) != source["sha256"]:
                failures.append(f"Continuation source checksum mismatch: {source['source_id']}")
            clock = source.get("eligible_from_date") or source.get("info_public_date")
            if clock and clock > "2026-10-11":
                failures.append(f"Post-freeze source admitted: {source['source_id']}")
            checks += 2
    donald=json.loads((ROOT/'outputs/diagnostics/donald_validation.json').read_text())
    if any(donald[k] for k in ['actual_FID_date_identified','first_exit_risk_spell_identified','empirical_inventory_identified','operating_recovery_estimated','empirical_service_identified','forecast_probabilities_produced','source_bytes_at_freeze_certified','independent_engineering_review']):
        failures.append('Donald conditional design/target evidence promoted to unidentified empirical claim')
    checks+=supplied['numerical_checks']+supplied['vintage_checks']
    if not supplied['passed'] or any(supplied[k] for k in ['empirical_service_identified','causal_effect_estimated','forecast_probabilities_produced','source_bytes_at_freeze_certified']):
        failures.append('Supplied evidence validation or scientific-claim boundary failed')
    guidance=json.loads((ROOT/'outputs/empirical/supplied_evidence/guidance_analysis.json').read_text())
    checks+=guidance['related_outcomes']
    if not guidance['passed'] or guidance['statistical_skill_established'] or guidance['interval_probability_coverage_claimed'] or guidance['empirical_magnet_service_forecast']:
        failures.append('Issuer guidance timing or scientific-label guard failed')
    checks+=smic["accounting_decompositions"]
    if not smic["passed"] or smic["causal_effect_identified"] or smic["advanced_node_or_domestic_tool_capability_identified"] or smic["foreign_access_identified"]:
        failures.append("SMIC descriptive accounting mislabeled as causal/target-capability evidence or failed identity")
    entity=json.loads((ROOT/"outputs/empirical/semiconductors/entity_schedules_analysis.json").read_text())
    if not entity["passed"] or entity["foreign_access_or_causal_effect_identified"] or entity["current_law_consolidated"] or entity["source_flags_measure_policy_opacity"]:
        failures.append("Entity schedules mislabeled as access/causal, consolidated-law or policy-opacity evidence")
    commitment=json.loads((ROOT/"outputs/scenario/constant_controls/analysis.json").read_text())
    checks+=sum(commitment[k] for k in ["certificate_checks","start_checks","deviation_profile_points","exact_zero_beta_checks","full_payoff_crosschecks","quadrature_refinement_checks"])
    if not commitment["passed"] or commitment["full_feedback_mpe_certified"] or commitment["unrestricted_open_loop_equilibrium_certified"] or commitment["empirical_calibration"] or commitment["numerical_ODE_interval_certified"]:
        failures.append("Constant commitment benchmark failed or has an invalid stronger label")
    negative=json.loads((ROOT/"outputs/scenario/negative_beta_extension/analysis.json").read_text())
    checks+=negative["registered_attempts"]
    if not negative["passed"] or negative["continuous_mpe_certified"] or negative["nonexistence_proved"] or negative["parameters_empirically_identified"]:
        failures.append("Additional negative-beta archives/status failed or have an invalid stronger label")
    origin=json.loads((ROOT/"outputs/diagnostics/operating_origin_extension_validation.json").read_text())
    if origin["empirical_China_free_service_identified"] or origin["causal_policy_effect_identified"] or origin["full_route_data_admitted"]:
        failures.append("Commercial origin disclosures promoted to complete service or causal evidence")
    veu=json.loads((ROOT/"outputs/diagnostics/veu_extension_validation.json").read_text())
    if veu["current_law_consolidation_verified"] or veu["foreign_access_identified"] or veu["actual_license_outcome_observed"]:
        failures.append("VEU permission/removal text promoted to current law or measured access")
    dynamic=json.loads((ROOT/"outputs/scenario/dynamic_deviation_audit/analysis.json").read_text())
    checks+=sum(dynamic[k] for k in ["source_array_checks","unilateral_policy_audits","fixed_opponent_checks","finite_state_bound_checks"])
    if not dynamic["passed"] or dynamic["continuous_mpe_certified"] or dynamic["floating_point_interval_certified"] or dynamic["empirical_calibration"] or dynamic["full_game_nash_promoted_by_this_audit"]:
        failures.append("Dynamic-deviation numerical audit failed or promoted beyond its finite-state scope")
    safeguarded=json.loads((ROOT/"outputs/scenario/safeguarded_analysis/analysis.json").read_text())
    checks+=safeguarded["archive_integrity_checks"]+safeguarded["reference_source_checks"]
    if not safeguarded["passed"] or safeguarded["continuous_mpe_certified"] or safeguarded["nonexistence_proved"] or safeguarded["thresholds_relaxed"] or safeguarded["original_core_modified"]:
        failures.append("Safeguarded iteration archives or scope labels failed validation")
    for name in ["operating_origin_independent_review.json","veu_independent_review.json","safeguarded_independent_review.json"]:
        review=json.loads((ROOT/"outputs/diagnostics"/name).read_text())
        checks+=review["checks"]
        if not review["passed"]:failures.append("Internal independent computational review failed:"+name)
    result=dict(passed=not failures,checked_claims_and_artifacts=checks,failures=failures,freeze="2026-10-11",
                scientific_gaps_are_not_validation_passes=["empirical physical network","population project hazards","causal semiconductor response","historical headline SPOI","continuous MPE"])
    (ROOT/"outputs/diagnostics/data_validation.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
    return int(bool(failures))


if __name__=="__main__":raise SystemExit(main())
