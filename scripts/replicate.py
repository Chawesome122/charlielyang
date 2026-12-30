#!/usr/bin/env python3
"""Offline end-to-end replication, failing on any unexpected command error.

Default regenerates empirical extracts, mathematical validation, 10,000 synthetic
paths and manuscript, and independently verifies saved large-grid game arrays.
--full recomputes large-grid policies and registered scenario comparisons too.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from weaponized.reporting.committed_claims import check_working_tree  # noqa: E402


def only_absent_original(command):
    """True when validation failed solely because the nonredistributed NBER original is not on this machine."""
    if command != ["scripts/validate.py"]:
        return False
    failures = json.loads((ROOT/"outputs/diagnostics/data_validation.json").read_text())["failures"]
    return failures == ["Registered original absent, not verified:data/raw/literature/R02_pdf.pdf"]


def new_log_folder():
    """One folder per run. Step numbers change between releases, so a shared folder would overwrite earlier logs."""
    base = ROOT/"outputs/diagnostics/replication_runs"
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    for suffix in ("", *(f"-{n}" for n in range(2, 100))):
        folder = base/f"{stamp}{suffix}"
        try:
            folder.mkdir(parents=True)
            return folder
        except FileExistsError:
            continue
    raise RuntimeError("No free log folder")


def claim_check(when, out=None):
    """The claim register as it stands now. Run before the first step, a stale digest is recorded and cannot be rebuilt away."""
    result = check_working_tree(ROOT)
    if out:
        out.write_text(json.dumps(result, indent=1) + "\n")
    print(f"Claim register {when}:", "valid" if result["passed"] else json.dumps(result["problems"], indent=1), flush=True)
    return result


def inputs_digest():
    """Code and configuration state. A changed file makes earlier steps unusable for resuming."""
    digest = hashlib.sha256()
    for folder in ("src", "scripts", "configs", "codebooks", "certificates", "tests"):
        for path in sorted((ROOT/folder).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                digest.update(str(path.relative_to(ROOT)).encode() + path.read_bytes())
    return digest.hexdigest()


def evidence_state():
    """Every data, metadata and output file by path, size and change time. Resuming needs it exactly as the last finished step left it."""
    digest = hashlib.sha256()
    for folder in ("data", "metadata", "outputs"):
        for path in sorted((ROOT/folder).rglob("*")):
            if path.is_file() and not {"replication_logs", "replication_runs"} & set(path.parts):
                stat = path.stat()
                digest.update(f"{path.relative_to(ROOT)}|{stat.st_size}|{stat.st_mtime_ns}\n".encode())
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--no-pdf", action="store_true")
    parser.add_argument("--resume", action="store_true", help="skip steps that finished in an interrupted run, if code, data and outputs are untouched since")
    args = parser.parse_args()
    os.chdir(ROOT)
    for key in ["OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"]:
        os.environ[key] = "1"
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1792281600")
    os.environ.setdefault("MPLCONFIGDIR", "/tmp/weaponized-matplotlib")
    os.environ.setdefault("XDG_CACHE_HOME", "/tmp/weaponized-cache")
    commands = [
        ["scripts/build_rare_earths.py"],
        ["scripts/resolve_publication_clocks.py"],
        ["scripts/build_finance_material.py"], ["scripts/build_white_mesa.py"], ["scripts/build_mp_measurement.py"],
        ["scripts/build_operating_origin_extension.py"], ["scripts/analyze_operating_origin_extension.py"], ["scripts/review_operating_origin_independent.py"],
        ["scripts/build_publication_extension.py"], ["scripts/build_engineering_inputs.py"],
        ["scripts/fetch_additional_rare_earths.py"],
        ["scripts/build_lynas_history.py"], ["scripts/build_lynas_revisions.py"],
        ["scripts/build_industrial_evidence.py"],
        ["scripts/build_project_histories.py"],
        ["scripts/build_mp_investment.py"],
        ["scripts/build_supplied_evidence.py"],
        ["scripts/analyze_donald.py"],
        ["scripts/build_rare_earth_followup.py"],
        ["scripts/build_kmp_shipments.py"],
        ["scripts/build_lynas_heavy_supply.py"],
        ["scripts/build_emt_material.py"],
        ["scripts/build_kmp_receivers.py"],
        ["scripts/build_project_population_evidence.py"],
        ["scripts/build_china_ree_legal.py"],
        ["scripts/build_vital_project_history.py"],
        ["scripts/build_project_registry.py"],
        ["scripts/audit_project_observations.py"],
        ["scripts/build_evidence_coverage.py"],
        ["scripts/build_citation_audit.py"], ["scripts/run_semiconductors.py"],
        ["scripts/build_smic_operations.py"], ["scripts/analyze_smic_operations.py"],
        ["scripts/analyze_supplied_evidence.py"],
        ["scripts/build_mountain_pass_flows.py"],
        ["scripts/build_magnet_demand.py"],
        ["scripts/build_magnet_tariff_trade.py"],
        ["scripts/build_permit_surveillance.py"],
        ["scripts/build_semiconductor_access.py"],
        ["scripts/build_semiconductor_revenue_bounds.py"],
        ["scripts/build_opacity_disclosure.py"],
        ["scripts/build_opacity_warning.py"],
        ["scripts/build_white_mesa_bridge.py"],
        ["scripts/build_independence_route.py"],
        ["scripts/build_mp_separation_ramp.py"],
        ["scripts/build_portfolio_material_bounds.py"],
        ["scripts/build_ndpr_output_replay.py"],
        ["scripts/evaluate_supplied_guidance.py"],
        ["scripts/discover_legal.py"], ["scripts/review_legal_discovery.py"], ["scripts/build_legal_provisions.py"],
        ["scripts/build_entity_schedules.py"], ["scripts/analyze_entity_schedules.py"],
        ["scripts/build_veu_extension.py"], ["scripts/analyze_veu_extension.py"], ["scripts/review_veu_independent.py"], ["scripts/build_source_requests.py"],
        ["scripts/run_opacity.py"], ["scripts/run_physical.py"],
        ["scripts/run_forecast.py", "--draws", "10000"],
        ["scripts/run_empirical_baselines.py"],
        ["scripts/run_lynas_baselines.py"], ["scripts/analyze_mp_measurement.py"],
        ["scripts/run_constant_controls.py"],
        ["scripts/run_leverage_reversals.py"],
        ["scripts/build_australian_cohort.py"],
        ["scripts/build_dataweb_magnet_trade.py"],
        ["scripts/build_import_mass_allocation.py"],
        ["scripts/build_portfolio_hierarchy.py"],
        ["scripts/build_semiconductor_target_bounds.py"],
        ["scripts/run_stage_feedback_stability.py"],
        ["scripts/run_strategic_regimes.py"],
        ["scripts/run_feedback_best_response.py"],
        ["scripts/build_monthly_magnet_trade.py"],
        ["scripts/build_australian_endpoint_followup.py"],
        ["scripts/analyze_australian_progression.py"],
        ["scripts/run_rare_earth_service_envelopes.py"],
        ["scripts/build_semiconductor_longitudinal.py"],
        ["scripts/run_joint_feedback_correction.py"],
        ["scripts/run_relative_leverage.py"],
        ["scripts/run_magnet_diversification.py"],
        ["scripts/run_china_system_sales.py"],
        ["scripts/run_australian_stage_challenge.py"],
        ["scripts/run_response_continuation.py"],
        ["scripts/run_feedback_certificates.py"],
        ["certificates/verify_connection.py", "certificates/response_square.json.gz", "--bounds", "outputs/scenario/feedback_certificates/cell_bounds.json",
         "--json", "outputs/scenario/feedback_certificates/connection.json", "--workers", "4"],
        ["scripts/run_response_ties.py"],
        ["scripts/run_equilibrium_branch.py"],
        ["scripts/run_binding_actions.py"],
        ["scripts/run_erosion_theorem.py"],
        ["scripts/run_weak_response.py"],
        ["scripts/run_retaliation_reading.py"],
        ["scripts/run_larger_responses.py"],
        ["scripts/run_many_equilibria.py"],
        ["scripts/run_last_date.py"],
        ["scripts/run_uncoupled.py"],
        ["scripts/run_review_corrections.py"],
        ["scripts/sample_enclosures.py"],
        ["scripts/run_rest_state.py"],
        ["scripts/run_parameter_directions.py"],
        ["scripts/run_response_design.py"],
        ["scripts/run_adaptation_signal.py"],
        ["scripts/run_japan_mechanism.py"],
        ["scripts/run_japan_exports.py"],
        ["scripts/run_lag_allocation.py"],
        ["scripts/run_japan_attribution.py"],
        ["scripts/run_china_exports.py"],
        ["scripts/run_equipment_peers.py"],
        ["scripts/run_equipment_peer_panel.py"],
        ["scripts/run_australian_locked_forecast.py"],
        ["scripts/run_australian_calibration.py"],
        ["scripts/run_schedule_risk.py"],
        ["scripts/run_equipment_trade.py"],
        ["scripts/run_identification_map.py"],
        ["scripts/run_two_channels.py"],
        ["scripts/run_attribution_windows.py"],
        ["scripts/check_independent.py"],
    ]
    if args.full:
        commands += [
            ["scripts/run_game.py", "--grids", "5", "7", "--scenarios", "adaptation_positive"],
            ["scripts/run_game.py", "--grids", "17", "21", "--max-iterations", "120", "--scenarios", "adaptation_positive"],
            ["scripts/run_game.py", "--grids", "17", "21", "--starts", "mid", "--scenarios", "adaptation_negative", "adaptation_zero"],
            ["scripts/run_game.py", "--grids", "17", "--starts", "mid", "--scenarios", "adaptation_negative", "--method", "alternating", "--max-iterations", "60", "--out", "outputs/scenario/game/alternate_attempt"],
            ["scripts/run_game.py", "--grids", "7", "--starts", "mid", "--scenarios", "adaptation_negative", "adaptation_zero", "patient", "impatient", "substitution", "complementarity", "industrial_subsidy_growth", "foreign_licensing_relaxation"],
        ]
    if args.full:
        import yaml
        registry = yaml.safe_load((ROOT/"configs/negative_beta_extension.yaml").read_text())
        commands.append(registry["command"])
        commands += [["scripts/run_safeguarded_game.py", "--registry", "configs/safeguarded_game.yaml", "--out", "outputs/scenario/safeguarded_game"],
                     ["scripts/run_safeguarded_game.py", "--registry", "configs/safeguarded_game_rms.yaml", "--out", "outputs/scenario/safeguarded_game_rms"],
                     ["scripts/run_safeguarded_game.py", "--registry", "configs/safeguarded_game_coarse.yaml", "--out", "outputs/scenario/safeguarded_game_coarse"]]
    commands += [["scripts/audit_game.py", "--out", folder] for folder in ["outputs/scenario/safeguarded_game","outputs/scenario/safeguarded_game_rms","outputs/scenario/safeguarded_game_coarse"]]
    commands += [["scripts/analyze_safeguarded_game.py"], ["scripts/review_safeguarded_independent.py"], ["scripts/audit_game.py", "--out", "outputs/scenario/negative_beta_extension"],
                 ["scripts/analyze_negative_extension.py"], ["scripts/audit_original_quotes.py"], ["scripts/plot_evidence_extensions.py"], ["scripts/plot_white_mesa.py"],
                 ["scripts/audit_game.py"], ["scripts/run_dynamic_deviation_audit.py"], ["scripts/validate.py"], ["-m", "pytest", "-q", "--junitxml=outputs/diagnostics/pytest.xml"],
                 ["scripts/report.py"]]
    steps = []
    start = time.monotonic()
    progress, digest = ROOT/".cache/replication_progress.json", inputs_digest()
    progress.parent.mkdir(exist_ok=True)
    finished, logdir, claims_before = [], None, None
    if args.resume and progress.exists():
        saved = json.loads(progress.read_text())
        if saved["inputs_sha256"] == digest and saved["full"] == args.full and saved.get("evidence_state") == evidence_state():
            finished, logdir, claims_before = saved["steps"], ROOT/saved["logs"], saved["claims_before"]
        else:
            print("Code, configuration, data or outputs changed since the last finished step. Starting again.", flush=True)
    logdir = logdir or new_log_folder()
    claims_before = claims_before or claim_check("before any rebuild", logdir/"claims_before_rebuild.json")
    for i, command in enumerate(commands):
        logpath = logdir/f"{i:03d}_{Path(command[0]).stem}.log"
        stamp = time.monotonic()
        if i < len(finished) and finished[i]["command"] == command:
            steps.append(finished[i])
            continue
        print("RUN", " ".join(command), flush=True)
        with logpath.open("w") as log:
            result = subprocess.run([sys.executable, *command], stdout=log, stderr=subprocess.STDOUT)
        steps.append(dict(command=command, exit_code=result.returncode,
                          seconds=time.monotonic()-stamp, log=str(logpath.relative_to(ROOT))))
        if not result.returncode:
            progress.write_text(json.dumps(dict(inputs_sha256=digest, full=args.full, evidence_state=evidence_state(), steps=steps, logs=str(logdir.relative_to(ROOT)), claims_before=claims_before)))
        if result.returncode and only_absent_original(command):
            print("Validation incomplete: the omitted NBER original is absent. Continuing without a pass.", flush=True)
            continue
        if result.returncode:
            print(logpath.read_text()[-6000:], file=sys.stderr)
            break
    passed = all(step["exit_code"] == 0 for step in steps) and len(steps) == len(commands) and claims_before["passed"]
    absent = any(step["exit_code"] and only_absent_original(step["command"]) for step in steps)
    complete = len(steps) == len(commands) and all(step["exit_code"] == 0 or only_absent_original(step["command"]) for step in steps)
    if complete and not args.no_pdf:
        from weaponized.reporting.latex import build_manuscript
        for name, log in (("main", "manuscript"), ("revised_paper", "revised_paper"), ("revised_supplement", "revised_supplement"), ("proof_packet", "proof_packet")):
            if name == "proof_packet":      # copied from the two papers, with the numbers they have just been given
                from build_proof_packet import write
                write(ROOT)
            build = build_manuscript(ROOT, name=name, logdir=logdir)
            logpath = logdir/f"{log}.log"
            steps.append(dict(command=["latexmk", f"{name}.tex", "then_verified_convergent_pdflatex"], exit_code=int(not build["passed"]),
                              log=str(logpath.relative_to(ROOT))))
            passed &= build["passed"]
            complete &= build["passed"]
            if not build["passed"]:
                print(logpath.read_text()[-6000:], file=sys.stderr)
    claims_after = claim_check("after the rebuild", logdir/"claims_after_rebuild.json")
    passed &= claims_after["passed"]
    summary = dict(passed=passed, claim_register_valid_before_rebuild=claims_before["passed"], claim_register_valid_after_rebuild=claims_after["passed"], log_folder=str(logdir.relative_to(ROOT)), complete_except_absent_original=complete, absent_original=absent, scope="full_recomputation" if args.full else "rebuild_plus_independent_saved_game_verification",
                   freeze="2026-10-11", network_required=False, steps=steps,
                   steps_reused_from_interrupted_run=len(finished), inputs_unchanged_during_run=inputs_digest() == digest,
                   total_seconds=time.monotonic()-start,
                   independent_machine=False,
                   note="Expected negative-beta nonconvergence is a scientific result recorded by successful scripts, not a passing equilibrium.")
    (ROOT/"outputs/diagnostics/end_to_end_replication.json").write_text(json.dumps(summary, indent=2))
    # Capture final output state after PDF and execution evidence exist.
    if complete:
        subprocess.run([sys.executable, "scripts/update_status.py"], check=True)
        subprocess.run([sys.executable, "scripts/report.py", "--manifest-only"], check=True)
    print(json.dumps({k:v for k,v in summary.items() if k != "steps"}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
