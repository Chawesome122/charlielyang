"""Registries shared by current primary-source extraction and release checks."""

import csv
import json

CLAIM_TABLES = {
    "semiconductor_longitudinal": ("annual_context",),
    "australian_endpoint_followup": ("claims",),
    "lynas_heavy_supply": ("jare_contract_terms", "production_versions"),
    "emt_material": ("claims",),
    "kmp_receivers": ("claims",),
    "project_population": ("selection_rows",),
    "china_ree_legal": ("clauses",),
    "mountain_pass_flows": ("concentrator_flows", "assays", "original_quarter_kpis", "prose_table_comparison"),
    "magnet_demand": ("application_demand", "reference_grades", "direct_import_quote", "global_element_demand"),
    "magnet_tariff_trade": ("classification_claims",),
    "permit_surveillance": ("claims",),
    "semiconductor_access": ("claims",),
    "semiconductor_revenue_bounds": ("claims",),
    "semiconductor_target_bounds": ("claims",),
    "opacity_disclosure": ("claims",),
    "white_mesa_bridge": ("claims",),
    "independence_route": ("claims",),
    "mp_separation_ramp": ("claims",),
    "vital_project_history": ("claims",),
}

DATA_TABLES = {
    "australian_endpoint_followup": ("claims", "adjudications", "resolved_panel", "endpoint_bounds", "contract_constraints"),
    "monthly_magnet_trade": (
        "query_parameters", "native_rows", "country_month", "monthly_rollups", "quarterly_rollups",
        "annual_reconciliation", "un_monthly_reconciliation", "un_origin_reconciliation", "yoy_comparisons",
        "origin_exposure", "origin_shares", "origin_exclusion_sensitivity", "national_reconciliation",
        "historical_country_month", "event_timing", "policy_windows", "design_screen", "vintage_admission",
    ),
    "semiconductor_longitudinal": ("annual_context", "chart_readings", "quarterly_bounds", "pairwise_changes", "vintage_replay"),
    "australian_cohort": (
        "sheet_inventory", "native_project_rows", "critical_mineral_view", "completed_stage_rows", "scope",
        "duplicates", "coverage_links", "rare_earth_links", "completed_window_links", "candidate_links",
        "progression_bounds", "stage_transitions", "start_target_revisions", "vintage_admission",
    ),
    "dataweb_magnet_trade": (
        "query_parameters", "native_cells", "country_period", "period_rollups", "annual_change",
        "comtrade_reconciliation", "comtrade_country_reconciliation", "vintage_admission", "comtrade_annual_screen",
        "comtrade_annual_country_reconciliation",
    ),
    "semiconductor_target_bounds": ("claims", "decode_observations", "results", "vintage_replay"),
    "lynas_heavy_supply": ("production_versions", "production_asof_freeze", "production_vintages", "jare_contract_terms"),
    "emt_material": ("source_clocks", "claims", "mass_versions", "origin_replay", "measurement_checks", "route_episodes"),
    "kmp_receivers": ("source_clocks", "claims", "episode_audit", "origin_replay"),
    "project_population": ("selection_rows", "selection_groups", "selection_vintages"),
    "china_ree_legal": ("clauses", "no18_code_buckets", "source_clocks", "phases", "phase_replay", "catalog_tb_dy_rows"),
    "mountain_pass_flows": ("concentrator_flows", "assays", "original_quarter_kpis", "prose_table_comparison",
                            "recovery_and_partition", "rollup_checks", "quarter_kpi_reconciliation"),
    "magnet_demand": ("application_demand", "application_reproduction", "application_additivity", "reference_grades",
                      "direct_import_quote", "global_element_demand", "public_origin_replay", "conditional_ev_dy"),
    "magnet_tariff_trade": ("classification_claims", "national_tariff_lines", "month_admission", "quarter_rollups",
                           "quarter_yoy", "origin_replay"),
    "permit_surveillance": ("claims", "administrative_spells", "origin_replay", "discovery_frame"),
    "semiconductor_access": ("claims", "source_clocks", "measurement_checks", "vintage_replay"),
    "semiconductor_revenue_bounds": ("claims", "geography_comparison", "attribution_bounds", "origin_replay"),
    "ndpr_output_replay": ("point_scores", "distribution_scores", "interval_scores", "calendar_coverage",
                           "origin_eligibility", "point_predictions", "distributions", "intervals"),
    "opacity_warning": ("selected_phase_paths", "vintage_replay", "omitted_event_sensitivity",
                        "policy_weight_sensitivity", "conditional_score_envelopes"),
    "opacity_disclosure": ("claims", "agency_annual_reporting", "source_clocks", "selected_policy_lead_times", "selected_amendments"),
    "white_mesa_bridge": ("claims", "source_clocks", "stock_sales_bridges", "origin_replay",
                          "stock_disclosure_screen", "emt_october_crosscheck"),
    "independence_route": ("claims", "revenue_vintages", "contract_balance", "dollar_rollup_checks",
                           "qualification_scope", "origin_replay"),
    "mp_separation_ramp": ("claims", "archived_quarters", "comparative_checks", "annual_checks", "rolling_origin_audit",
                           "predictions", "scores", "leave_one_target_out"),
    "vital_project_history": ("claims", "case_duration_bounds", "origin_replay", "project_snapshots"),
}


ADDITIONAL_ANALYSIS_PATHS = {
    "outputs/empirical/magnet_diversification": (
        "analysis.json", "january_july_levels.csv", "window_contrasts.csv", "window_summary.csv", "rolling_twelve_months.csv",
        "rolling_pair_summary.csv", "origin_decomposition.csv", "unit_ratio_screen.csv", "germany_flagged_cells.csv",
        "un_line_weight_check.csv", "eligibility_breakeven.csv", "disputed_mass_bounds.csv", "leading_origin_unit_values.csv",
        "origin_change.pdf",
    ),
    "outputs/empirical/china_system_sales": (
        "analysis.json", "quarterly_intervals.csv", "pairwise_changes.csv", "pairwise_summary.csv", "rolling_four_quarters.csv",
        "peak_quarters.csv", "annual_containment.csv", "relative_retention.csv", "relative_retention_summary.csv",
        "breakeven_errors.csv", "china_sales_and_retention.pdf",
    ),
    "outputs/empirical/australian_stage_challenge": (
        "analysis.json", "target_stage_cells.csv", "model_scores.csv", "paired_gains.csv", "gain_attribution.csv",
        "stratified_stage_tests.csv", "composition_split.csv", "missing_outcome_gain_bounds.csv", "missing_outcome_tilts.csv",
        "within_target_permutation.csv", "coefficients.csv", "stage_and_target.pdf",
    ),
    "outputs/scenario/response_continuation": (
        "analysis.json", "characteristics.csv", "polynomial_solvability.csv", "existence_certificates.csv",
        "equilibrium_start.csv", "regret_continuation.csv",
    ),
    "outputs/scenario/feedback_certificates": (
        "analysis.json", "certificates.csv", "equilibrium_points.csv", "numerical_paths.csv", "response_slopes.csv",
        "search_log_points.csv", "search_log_square.csv", "search_log_regions.csv", "retention_ties.csv", "retention_ranking.pdf",
        "cell_bounds.json", "connection.json", "branch.json", "tie_brackets.csv", "omitted_curvature.csv", "superseded.json",
    ),
    "outputs/scenario/binding_actions": (
        "analysis.json", "binding_certificates.csv", "search_log.csv", "search_log_wide.csv", "path_from_low_capability.csv", "numerical_deviations.csv", "field_crosscheck.csv", "binding_path.pdf",
    ),
    "outputs/scenario/erosion_theorem": (
        "analysis.json", "decomposition.csv", "tie_formula.csv", "observation_design.csv", "odds_design.csv", "decomposition.pdf",
    ),
    "outputs/scenario/weak_response": ("analysis.json", "decomposition.csv", "backfire.csv", "turning.csv", "larger_responses.csv", "larger_responses.json", "one_controller.csv", "many_equilibria.csv", "printed_games.csv", "many_equilibria.json", "last_date.csv", "last_slope.csv", "last_kink.csv", "last_date.json"),
    "outputs/scenario/retaliation_reading": ("analysis.json", "readings.csv", "promotion.csv", "worked_example.csv"),
    "outputs/scenario/uncoupled": ("analysis.json", "rest_states.csv", "contraction.csv", "numerical_checks.csv", "comparisons.csv", "unsettled.csv", "second_equilibrium.csv", "functional_forms.csv"),
    "outputs/scenario/review_corrections": ("analysis.json", "restraint_failure.csv", "restraint_states.csv", "restraint_edge.csv", "affine.csv", "small_jumps.csv", "backward_step.csv", "enclosure_samples.csv", "enclosure_samples.json"),
    "outputs/scenario/independent_checks": ("analysis.json", "second_verifier.csv"),
    "outputs/scenario/rest_state": ("analysis.json", "signs.csv", "tiles.json"),
    "outputs/scenario/parameter_directions": ("analysis.json", "cases.csv"),
    "outputs/scenario/response_design": ("analysis.json", "designs.csv", "drift_sets.csv", "endogenous_bias.csv", "interval_intensity.csv", "designs.pdf"),
    "outputs/empirical/equipment_trade": ("analysis.json", "china_imports_by_origin.csv", "concentration.csv", "mirror.csv", "changes.csv", "label_check.csv", "equipment_trade.pdf"),
    "outputs/empirical/attribution_windows": ("analysis.json", "windows.csv", "month_runs.csv", "sintered_ceiling.csv", "direct_shipments.csv", "value_gap.csv"),
    "outputs/empirical/two_channels": ("analysis.json", "attribution.csv", "recorded_flows.csv", "attribution.pdf"),
    "outputs/scenario/flow_equivalence": ("analysis.json", "demand_requirement.csv"),
    "outputs/empirical/schedule_risk": ("analysis.json", "completion_bounds.csv", "joint_plans.csv"),
    "outputs/empirical/equipment_peer_panel": (
        "analysis.json", "china_revenue.csv", "contrasts.csv", "kla_regions.csv", "rule_sensitivity.csv", "supplier_ranking.csv", "revenue_shares.csv", "extension_contrasts.csv", "equipment_peer_panel.pdf",
    ),
    "outputs/empirical/china_exports": ("analysis.json", "mirror.csv", "destination_changes.csv", "taiwan_vietnam.csv"),
    "outputs/empirical/japan_attribution": ("analysis.json", "thresholds.csv", "sensitivity.csv", "japan_attribution.pdf"),
    "outputs/empirical/australian_calibration": ("analysis.json", "calibration.csv", "schedule_outcomes.csv"),
    "outputs/empirical/identification_map": ("analysis.json", "identification_map.csv", "supplier_factor_bounds.csv"),
    "outputs/scenario/adaptation_signal": (
        "analysis.json", "equilibrium_signal.csv", "measured_retention.csv", "observational_twins.csv", "adaptation_signal.pdf",
    ),
    "outputs/empirical/japan_mechanism": (
        "analysis.json", "log_splits.csv", "monthly_step.csv", "added_flow.csv", "reference_unit_values.csv",
        "grade_requirements.csv", "quarterly_balance.csv", "opening_stock.csv", "japan_mechanism.pdf",
    ),
    "outputs/empirical/lag_allocation": ("analysis.json", "coverage.csv", "allocations.csv", "mass_and_value.csv"),
    "outputs/empirical/japan_exports": (
        "analysis.json", "monthly.csv", "window_levels.csv", "unmatched.csv", "japan_import_origins.csv", "attribution_bounds.csv", "third_country_screen.csv", "third_country_exports_to_us.csv", "japan_exports.pdf",
    ),
    "outputs/empirical/equipment_peers": (
        "analysis.json", "quarterly.csv", "contrasts.csv", "supplier_ranking.csv", "equipment_peers.pdf",
    ),
    "outputs/empirical/australian_locked_forecast": (
        "analysis.json", "state_scores.csv", "state_gains.csv", "predictions.csv", "expected_counts.csv", "expected_by_cell.csv",
        "next_edition_power.csv", "next_roster.pdf",
    ),
    "outputs/empirical/australian_progression": (
        "analysis.json", "baseline_panel.csv", "stratified_endpoint_bounds.csv", "stratified_endpoint_contrasts.csv",
        "schedule_selection.csv", "schedule_revisions.csv", "model_coefficients.csv", "model_validation.csv",
        "ridge_penalty_sensitivity.csv", "missing_outcome_sensitivity.csv", "nested_progression.csv",
        "reviewed_link_sensitivity.csv",
    ),
    "outputs/conditional/rare_earths/service_envelopes": (
        "retrospective_inputs.csv", "retrospective_scenarios.csv", "retrospective_paths.csv",
        "retrospective_mass_impact.csv", "forward_scenarios.csv", "forward_paths.csv", "forward_windows.csv",
        "goschen_thresholds.csv", "joint_mass_impact.csv",
    ),
    "outputs/scenario/joint_feedback_correction": (
        "analysis.json", "certificate.csv", "profile_comparison.csv", "deviation_search.csv", "first_order_coefficients.csv",
        "regret_brackets.csv",
    ),
    "outputs/scenario/relative_leverage": (
        "analysis.json", "settled_comparisons.csv", "advance_notice_sensitivity.csv", "feedback_interaction.csv",
        "matched_margin_retention.csv", "retention.pdf",
    ),
    "outputs/conditional/rare_earths/import_mass_allocation": (
        "analysis.json", "origin_support.csv", "conditional_mass_bounds.csv", "recorded_origin_removal.csv",
    ),
    "outputs/conditional/rare_earths/portfolio_hierarchy": (
        "hierarchy.csv", "layer_evidence.csv", "process_reference.csv", "replacement_paths.csv",
        "replacement_summary.csv", "stage_source_inputs.csv",
    ),
    "outputs/scenario/stage_feedback_stability": ("analysis.json", "certificates.csv"),
    "outputs/scenario/feedback_best_response": (
        "analysis.json", "nested_search.csv", "optimizer_multistarts.csv", "direct_control_offsets.csv",
        "first_order_correction.csv",
    ),
    "outputs/scenario/strategic_regimes": (
        "analysis.json", "regime_boundaries.csv", "geometry_checks.csv", "timing_cases.csv", "timing_paths.csv",
    ),
    "outputs/conditional/rare_earths/portfolio_material_bounds": (
        "source_inputs.csv", "recipe_cases.csv", "mass_frontiers.csv",
        "grade_mix_switches.csv", "inverse_service_thresholds.csv", "adaptation_frontier.csv",
    ),
    "outputs/scenario/leverage_reversals": (
        "analysis.json", "zero_beta_feedback.csv", "zero_beta_trajectories.csv",
        "zero_beta_time_path_deviations.csv", "feedback_regret_bounds.csv", "unilateral_adaptation.csv", "restriction_pulse.csv",
        "permanent_reversal_frontier.csv",
    ),
}

CONTINUATION_DIAGNOSTICS = {
    **{module: f"outputs/diagnostics/{module}_validation.json" for module in
       ("australian_cohort", "dataweb_magnet_trade", "semiconductor_target_bounds", "portfolio_hierarchy",
        "monthly_magnet_trade", "semiconductor_longitudinal", "australian_endpoint_followup", "rare_earth_service_envelopes")},
    "australian_progression": "outputs/empirical/australian_progression/analysis.json",
    **{module: f"outputs/empirical/{module}/analysis.json" for module in
       ("magnet_diversification", "china_system_sales", "australian_stage_challenge", "japan_mechanism", "lag_allocation", "australian_locked_forecast",
        "japan_exports", "equipment_peers", "equipment_peer_panel", "japan_attribution", "china_exports", "australian_calibration", "schedule_risk", "equipment_trade", "identification_map", "two_channels", "attribution_windows")},
    "import_mass_allocation": "outputs/conditional/rare_earths/import_mass_allocation/analysis.json",
    **{module: f"outputs/scenario/{module}/analysis.json" for module in
       ("feedback_best_response", "stage_feedback_stability", "strategic_regimes", "joint_feedback_correction", "relative_leverage", "response_continuation",
        "feedback_certificates", "adaptation_signal", "binding_actions", "erosion_theorem", "weak_response", "retaliation_reading", "uncoupled", "rest_state", "parameter_directions", "response_design", "flow_equivalence", "independent_checks", "review_corrections")},
}

CONTINUATION_SOURCE_REGISTRIES = (
    "australian_cohort", "dataweb_magnet_trade", "semiconductor_target_bounds",
    "monthly_magnet_trade", "semiconductor_longitudinal", "australian_endpoint_followup",
)


def research_sources(root):
    """Expose captured source locators through the release's shared registry."""
    for module in CLAIM_TABLES:
        if module in {"project_population", "china_ree_legal", "semiconductor_revenue_bounds", *CONTINUATION_SOURCE_REGISTRIES}:
            continue
        path = root / f"metadata/{module}_sources.json"
        for row in json.loads(path.read_text()):
            yield row | dict(group=module, publication_date=row["info_public_date"])

    for module in CONTINUATION_SOURCE_REGISTRIES:
        path = root / f"metadata/{module}_sources.json"
        for row in json.loads(path.read_text()):
            yield row | dict(group=module, publication_date=row.get("info_public_date"))

    path = root / "metadata/project_population_acquisitions.jsonl"
    for row in map(json.loads, path.read_text().splitlines()):
        if row["disposition"] == "admitted_current_official_html_snapshot":
            yield row | dict(
                group="project_population", source_id=row["source"], source_url=row["resolved_url"],
                publication_date=row["info_public_date"],
            )

    clocks_path = root / "data/processed/china_ree_legal/source_clocks.csv"
    with clocks_path.open(newline="") as stream:
        clocks = {row["source_id"]: row["info_public_date"] for row in csv.DictReader(stream)}
    path = root / "metadata/china_ree_legal_sources.csv"
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            clock_id = "MOFCOM-2025-91" if row["source_role"] == "linked_licensing_catalog" else row["source_id"]
            yield row | dict(
                group="china_ree_legal", archive_path=row["source_path"], sha256=row["source_sha256"],
                publication_date=clocks.get(clock_id),
            )
