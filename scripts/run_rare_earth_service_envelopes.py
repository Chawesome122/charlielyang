"""Compare retrospective mass caps and conditional prospective replacement paths."""

import csv
from dataclasses import replace
import itertools
import json
from pathlib import Path

import numpy as np

from weaponized.io.archive import sha256_file
from weaponized.rare_earths.portfolio_hierarchy import (
    ELEMENTS, OXIDE_METAL_FRACTION, ProcessCase, pool_bound, recipe_requirements, recovered_budgets,
)
from weaponized.rare_earths.service_envelopes import (
    CapacityPath, qualification_receipts, relaxed_mix_bound, solve_service, two_period_service,
)

ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO = ROOT / "outputs/conditional/rare_earths/portfolio_material_bounds"
OLD_MASS = ROOT / "outputs/conditional/rare_earths/import_mass_allocation/conditional_mass_bounds.csv"
CONTRACT = ROOT / "data/processed/australian_endpoint_followup/contract_constraints.csv"
TRADE = ROOT / "data/processed/monthly_magnet_trade/country_month.csv"
TRADE_REGISTRY = ROOT / "metadata/monthly_magnet_trade_sources.json"
OUT = ROOT / "outputs/conditional/rare_earths/service_envelopes"
DIAGNOSTIC = ROOT / "outputs/diagnostics/rare_earth_service_envelopes_validation.json"
FREEZE = "2026-10-11"
YEARS = ("2025Q3", "2025Q4", "2026Q1", "2026Q2")
ZERO_STOCK = np.zeros(4)
FINITE_STOCK = np.array([200., 70., 3., 3.])


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: f"{value + 0.:.13g}" if isinstance(value, (float, np.floating)) else value
                             for key, value in row.items()})


def verified_portfolio():
    native, clocks = {}, {}
    for row in read(PORTFOLIO / "source_inputs.csv"):
        if row["info_public_date"] > FREEZE or sha256_file(ROOT / row["archive_path"]) != row["source_sha256"]:
            raise ValueError("A portfolio receipt was post-freeze or unverified")
        t = row["quarter"]
        key = "heavy" if row["product_basis"] == "combined_sale_ready_Dy_and_Tb" else row["owner"]
        current = native.setdefault(t, {})
        if key in current:
            raise ValueError("Duplicate portfolio contribution")
        current[key] = float(row["candidate_mass_budget_tonnes"])
        clocks[t] = max(clocks.get(t, ""), row["info_public_date"])
    if set(native) != set(YEARS):
        raise ValueError("Unexpected named-portfolio window")
    recipe, = (row for row in read(PORTFOLIO / "recipe_cases.csv") if row["recipe_case"] == "SH_reference")
    if recipe["info_public_date"] > FREEZE or sha256_file(ROOT / recipe["archive_path"]) != recipe["source_sha256"]:
        raise ValueError("The reference recipe was post-freeze or unverified")
    return native, clocks, tuple(float(recipe[k]) for k in
                                 ("low_ndpr_mass_fraction", "high_ndpr_mass_fraction", "high_dy_mass_fraction"))


def verified_direct_arrivals():
    source, = (row for row in json.loads(TRADE_REGISTRY.read_text(encoding="utf-8"))
               if row["archive_path"].endswith(".xlsx"))
    if sha256_file(ROOT / source["archive_path"]) != source["sha256"]:
        raise ValueError("The original direct-arrivals workbook changed")
    origins = {quarter: {} for quarter in YEARS}
    reviewed = {row["country"]: row["partner_code"]
                for row in read(ROOT / "data/processed/dataweb_magnet_trade/country_period.csv")}
    for row in read(TRADE):
        year, month = row["month"].split("-")
        quarter = f"{year}Q{(int(month) - 1) // 3 + 1}"
        if quarter not in origins:
            continue
        if row["eligible_at_freeze"].lower() != "false" or row["source_sha256"] != source["sha256"]:
            raise ValueError("The direct arrivals must stay in the retrospective evidence lane")
        origin = row["partner_code"]
        if not origin.isdigit() or reviewed.get(row["country"]) != origin or int(row["mass_kg"]) < 0:
            raise ValueError("Unknown customs origin cannot contribute to an exclusion screen")
        key = row["month"], origin
        if key in origins[quarter]:
            raise ValueError("Duplicate trade month and origin")
        origins[quarter][key] = int(row["mass_kg"])
    if any(len({m for m, _ in values}) != 3 for values in origins.values()):
        raise ValueError("Each aligned calendar quarter requires all three trade months")
    baskets = {"excluding_recorded_china": {"156"}, "excluding_recorded_china_and_japan": {"156", "392"}}
    return {name: np.array([sum(kg for (_, origin), kg in origins[t].items() if origin not in banned) / 1000.
                           for t in YEARS]) for name, banned in baskets.items()}, source["sha256"]


def arrivals(native, quarters, case, outage):
    amounts = []
    for quarter in quarters:
        p = native[quarter]
        amounts.append(recovered_budgets(0. if outage == "MP Materials" else p["MP Materials"],
                                         0. if outage == "Lynas" else p["Lynas"],
                                         0. if outage == "Lynas" else p["heavy"], case).sum(axis=0))
    return np.array(amounts)


def pathway(path, outcome):
    for t, demand in enumerate(path.demand):
        yield dict(period_index=t, demand_t=demand, plant_cap_t=path.plant_cap[t],
                   gross_direct_arrival_t=path.direct_arrivals[t], produced_t=outcome.produced[t],
                   net_direct_used_t=outcome.direct_used[t], delivered_t=outcome.delivered[t],
                   service=outcome.delivered[t] / demand, closing_finished_t=outcome.finished_stock[t],
                   **{f"recovered_{name}_t": path.recovered_receipts[t, e] for e, name in enumerate(ELEMENTS)},
                   **{f"unused_{name}_t": outcome.unused_element[t, e] for e, name in enumerate(ELEMENTS)},
                   **{f"closing_{name}_t": outcome.element_stock[t, e] for e, name in enumerate(ELEMENTS)})


def retrospective_analyses(native, recipes, trade):
    req, comp = recipe_requirements(*recipes, .25, ProcessCase())
    cap = min(540., 440., 3500. / comp)
    scenarios, paths, checks = [], [], []
    for outage, basket, lag, store, demand in itertools.product(
        ("none", "MP Materials", "Lynas"), trade, (0, 1), (False, True), (800., 1000., 1200.),
    ):
        direct = np.r_[np.zeros(lag), trade[basket]][:len(YEARS)]
        path = CapacityPath(arrivals(native, YEARS, ProcessCase(), outage), req, np.full(4, cap), direct,
                            np.full(4, demand), FINITE_STOCK if store else ZERO_STOCK, 100. if store else 0.)
        inverse = solve_service(path, required_service=.9)
        raw = np.array([min(cap, pool_bound(x, req)[0]) for x in path.recovered_receipts])
        for fraction in (0., .25, 1.):
            solved = solve_service(path, eligible_share=fraction)
            if not store:
                expected = min(1., min((raw + fraction * direct) / demand))
                checks.append(abs(expected - solved.level))
            if inverse is not None and (fraction >= inverse.level + 1e-8) != (solved.level >= .9 - 1e-8):
                if abs(fraction - inverse.level) > 1e-8:
                    raise ArithmeticError("Forward and inverse conditional service LPs disagree")
            counter = len(scenarios) + 1
            scenarios.append(dict(scenario_id=counter, failed_named_owner=outage, recorded_origin_basket=basket,
                                  invented_direct_release_lag_quarters=lag, finite_storage=store,
                                  assumed_quarterly_demand_t=demand,
                                  assumed_net_independent_grade_matched_share=fraction,
                                  horizon_common_service_ceiling=solved.level,
                                  arrival_multiplier_for_common_90pct=inverse.level if inverse else "",
                                  common_90pct_possible_at_full_basket=bool(inverse and inverse.level <= 1. + 1e-8),
                                  import_historical_origin_eligible=False, empirical_service_bound_admitted=False))
            paths.extend(dict(scenario_id=counter, quarter=YEARS[entry["period_index"]], **entry)
                         for entry in pathway(path, solved))
    if max(checks) > 1e-8:
        raise ArithmeticError("No-storage paths did not match the independently computed common floor")
    return scenarios, paths, checks


def marginal_mass_comparison(native, recipes, trade):
    req, _ = recipe_requirements(*recipes, .25, ProcessCase())
    old = {row["window"]: row for row in read(OLD_MASS)}
    rows = []
    for quarter in YEARS[-2:]:
        t = YEARS.index(quarter)
        lower = int(old[quarter]["min_other_kg"]) / 1000.
        upper = int(old[quarter]["max_other_kg"]) / 1000.
        exact = trade["excluding_recorded_china"][t]
        if not lower <= exact <= upper:
            raise ArithmeticError("Measured direct mass violates the old marginal allocation interval")
        for outage in ("none", "MP Materials", "Lynas"):
            raw = arrivals(native, (quarter,), ProcessCase(), outage)[0]
            plant = min(440., pool_bound(raw, req)[0])
            for share in (.25, 1.):
                rows.append(dict(quarter=quarter, failed_named_owner=outage, assumed_net_eligible_share=share,
                                 plant_cap_after_elements_t=plant,
                                 old_marginal_other_mass_lower_t=lower, old_marginal_other_mass_upper_t=upper,
                                 measured_retrospective_other_mass_t=exact, empirical_service_credit_added_t=0.,
                                 optimistic_old_conditional_service_ceiling=min(1., (plant + share * upper) / 1000.),
                                 tightened_conditional_service_ceiling=min(1., (plant + share * exact) / 1000.),
                                 grade_matched_demand=1000., national_service_identified=False))
    return rows


def joint_mass_comparison(margins, trade):
    supports = read(OLD_MASS.with_name("origin_support.csv"))
    other = [row for row in supports if row["partner_code"] != "156"]
    periods = [set(f"2026{m:02d}" for m in months) for months in (range(1, 4), range(4, 7))]
    allowed = [[bool(q.intersection(row["allowed_months"].split(";"))) for q in periods] for row in other]
    masses = np.array([int(row["dataweb_mass_kg"]) / 1000. for row in other])
    measured = trade["excluding_recorded_china"][-2:]
    available = masses[np.any(allowed, axis=1)].sum()
    if measured.sum() > available:
        raise ArithmeticError("Observed Q1 and Q2 together violate the old mass support")
    result = []
    for outage, fraction in itertools.product(("none", "MP Materials", "Lynas"), (.25, 1.)):
        rows = [r for r in margins if r["failed_named_owner"] == outage and r["assumed_net_eligible_share"] == fraction]
        production = [r["plant_cap_after_elements_t"] for r in rows]
        cuts = two_period_service(production, [1000., 1000.], masses, allowed, fraction)
        actual = min(r["tightened_conditional_service_ceiling"] for r in rows)
        if min(cuts) + 1e-8 < actual:
            raise ArithmeticError("Observed path improved over its old timing relaxation")
        result.append(dict(quarters="2026Q1+2026Q2", failed_named_owner=outage,
                           assumed_net_eligible_share=fraction, assumed_quarterly_demand_t=1000.,
                           old_two_quarter_joint_other_limit_t=available,
                           old_q1_only_service_cut=cuts[1], old_q2_only_service_cut=cuts[2],
                           old_joint_service_cut=cuts[3], old_best_common_service=min(cuts),
                           new_best_common_service=actual, reduction_in_ceiling=min(cuts)-actual,
                           national_service_identified=False))
    return result


def goschen_thresholds(recipes):
    """Inverse requirements only. The agreement creates no available route."""
    row, = read(CONTRACT)
    sources = {s["source_id"]: s for s in json.loads(
        (ROOT / "metadata/australian_endpoint_followup_sources.json").read_text(encoding="utf-8"))}
    for sid, date in (("AUE-VHM-ELEMENTS26", "2026-03-26"), ("AUE-ILUKA-VHM26", row["info_public_date"]),
                      ("AUE-VHM-ILU26", row["info_public_date"])):
        s = sources[sid]
        if date != s["info_public_date"] or date > FREEZE or sha256_file(ROOT / s["archive_path"]) != s["sha256"]:
            raise ValueError("Goschen plan or contract clock or source hash mismatch")
    light_share = float(row["projected_reo_assemblage_ndpr_pct"]) / 100.
    dy_share = float(row["projected_reo_assemblage_dy_pct"]) / 100.
    if not 0 < light_share + dy_share <= 1. or min(light_share, dy_share) <= 0:
        raise ValueError("Nonconserving or missing projected REO fractions")
    bases = {"stated_approximate_annual_reo": float(row["average_contained_reo_tpa_approx"]),
             "rounded_total_over_approximate_term": (
                 float(row["iluka_rounded_contained_reo_kt"]) * 1000. / float(row["term_approx_years"]))}
    out = []
    for (name, tonnes), machining, demand in itertools.product(bases.items(), (.9, .6), (800., 1000., 1200.)):
        case = ProcessCase(machining=machining)
        req, _ = recipe_requirements(*recipes, .25, case)
        # Credit no associated refinery output. Ask how much of the projected
        # Dy oxide pool would have to reach this route as separated Dy2O3.
        dy_oxide = tonnes * dy_share
        delivery_yield = OXIDE_METAL_FRACTION[2] * case.recovery * case.serial_yield
        needed = req * .9 * 4 * demand
        light = float(sum(needed[:2]))
        required = needed[2] / delivery_yield / dy_oxide
        # Even relaxing fixed grade demand and all light-element processing,
        # both cuts must hold for the same hypothetical production mix.
        low_l, high_l, high_dy = recipes
        relaxed_light, relaxed_dy = tonnes * light_share, dy_oxide * delivery_yield
        best, high = relaxed_mix_bound(relaxed_light, relaxed_dy, *recipes)
        target = .9 * 4 * demand
        lower_mix = (low_l - relaxed_light / target) / (low_l - high_l)
        upper_mix = relaxed_dy / (target * high_dy)
        if (max(0., lower_mix) <= min(1., upper_mix)) != (best >= target):
            raise ArithmeticError("Required mix conditions and joint annual cut disagree")
        out.append(dict(issuer_plan_basis=name, contract_public_by=row["info_public_date"],
                        hypothetical_quarterly_demand_t=demand, nominal_machining_yield=machining,
                        assumed_reo_tpa=tonnes, projected_mix_dy_oxide_tpa=dy_oxide,
                        projected_mix_combined_ndpr_tpa=tonnes * light_share,
                        required_recovered_dy_tpa=needed[2], required_separated_dy2o3_tpa=needed[2]/delivery_yield,
                        required_dy_separation_and_allocation_fraction=required,
                        dy_insufficient_even_if_all_projected_oxide_reaches_conversion=bool(required > 1.),
                        required_recovered_ndpr_tpa=light,
                        minimum_external_ndpr_tpa_before_losses=max(0., light-tonnes * light_share),
                        minimum_external_ndpr_tpa_using_march_plan=max(0., light-float(row["projected_ndpr_tpa"])),
                        minimum_sh_share_from_light_cut_unclipped=lower_mix,
                        maximum_sh_share_from_dy_cut_unclipped=upper_mix,
                        relaxed_maximum_sh_tpa_at_optimum=high, relaxed_maximum_output_tpa=best,
                        relaxed_maximum_coverage=best/(4*demand),
                        relaxed_minimum_reo_tpa_for_90pct=tonnes*target/best,
                        upstream_plan_admitted_as_supply=False))
    return out


def forward_analyses(native, recipes):
    ramp = (0., 5., 10., 17., 21., 21., 21., 21.)
    lower = (0., 3., 5., 7., 9., 10., 10., 10.)
    schedules = {
        "reference": (ramp, 0, False), "qualification_q4": (ramp, 4, False),
        "qualification_q2_hold_20t": (ramp, 2, True), "smaller_ramp": (lower, 0, False),
    }
    cases = {"reference": ProcessCase(), "generic_lower_machining": replace(ProcessCase(), machining=.60)}
    routes = {"no_qualification_expansion": np.full(8, 440.),
              "hypothetical_expansion": np.array([540., 540., 800., 1000., 1000., 1000., 1000., 1000.])}
    scenarios, paths, windows = [], [], []
    for name, case_name, route, demand in itertools.product(schedules, cases, routes, (800., 1000., 1200.)):
        schedule, gate, hold = schedules[name]
        case = cases[case_name]
        req, comp = recipe_requirements(*recipes, .25, case)
        raw = arrivals(native, ("2026Q2",) * 8, case, "Lynas")
        qualified_oxide = qualification_receipts(schedule, gate, hold, 20.)
        raw[:, 2] += qualified_oxide * OXIDE_METAL_FRACTION[2] * case.recovery * case.serial_yield
        path = CapacityPath(raw, req, np.minimum(routes[route], 3500. / comp), np.zeros(8), np.full(8, demand),
                            FINITE_STOCK, 100.)
        candidates = [solve_service(path, window=range(t, t + 4)) for t in range(5)]
        first = next((t for t, result in enumerate(candidates) if result.level >= .9 - 1e-8), None)
        max_start = max(range(len(candidates)), key=lambda t: (round(candidates[t].level, 9), -t))
        shown = max_start if first is None else first
        counter = len(scenarios) + 1
        scenarios.append(dict(scenario_id=counter, replacement_receipt_scenario=name, process_case=case_name,
                              qualified_route_scenario=route, assumed_quarterly_demand_t=demand,
                              first_start_of_four_quarters_at_90pct="" if first is None else first,
                              best_four_quarter_common_service_ceiling=candidates[max_start].level,
                              witness_window_start=shown, empirical_forecast_admitted=False,
                              post_freeze_import_source_used=False))
        windows.extend(dict(scenario_id=counter, window_start=t, window_end=t + 3,
                            four_quarter_common_service_ceiling=result.level) for t, result in enumerate(candidates))
        for entry in pathway(path, candidates[shown]):
            t = entry["period_index"]
            marginal = solve_service(path, window=[t]).level
            paths.append(dict(scenario_id=counter, **entry, hypothetical_raw_replacement_oxide_t=schedule[t],
                              accessible_replacement_oxide_t=qualified_oxide[t],
                              marginal_service_ceiling=marginal))
    return scenarios, paths, windows


def main():
    native, clocks, recipe = verified_portfolio()
    trade, source_hash = verified_direct_arrivals()
    ret, ret_paths, checks = retrospective_analyses(native, recipe, trade)
    impact = marginal_mass_comparison(native, recipe, trade)
    joint = joint_mass_comparison(impact, trade)
    thresholds = goschen_thresholds(recipe)
    scenarios, paths, windows = forward_analyses(native, recipe)
    inputs = [dict(quarter=t, **{k: native[t][v] for k, v in (("mp_reported_oxide_t", "MP Materials"),
                    ("lynas_reported_oxide_t", "Lynas"), ("combined_lynas_heavy_t", "heavy"))},
                   named_portfolio_latest_public_by=clocks[t],
                   **{name + "_t": quantities[i] for name, quantities in trade.items()},
                   direct_trade_xlsx_sha256=source_hash, direct_trade_historical_origin_eligible=False)
              for i, t in enumerate(YEARS)]
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("retrospective_inputs", inputs), ("retrospective_scenarios", ret),
                       ("retrospective_paths", ret_paths), ("retrospective_mass_impact", impact),
                       ("joint_mass_impact", joint), ("goschen_thresholds", thresholds),
                       ("forward_scenarios", scenarios), ("forward_paths", paths), ("forward_windows", windows)):
        write(name, rows)
    diagnostic = dict(passed=True, original_information_cutoff=FREEZE, source_quarters=len(inputs),
                      joint_cut_lp_checks=len(joint), goschen_conditional_thresholds=len(thresholds),
                      goschen_grade_mix_lp_checks=len(thresholds),
                      goschen_measured_delivery_admitted=False,
                      retrospective_common_90pct_witnesses=sum(r["horizon_common_service_ceiling"] >= .9 - 1e-8
                                                              for r in ret),
                      retrospective_scenarios=len(ret), conditional_forward_scenarios=len(scenarios),
                      conditional_forward_90pct_witnesses=sum(row["first_start_of_four_quarters_at_90pct"] != ""
                                                           for row in scenarios),
                      forward_four_quarter_windows=len(windows), no_storage_independent_identities=len(checks),
                      no_storage_max_disagreement=f"{max(checks):.2e}", actual_monthly_weight_replay_allowed=False,
                      actual_qualified_independent_imports_identified=False, measured_grade_demand_identified=False,
                      empirical_service_cells_filled=0, national_service_region_after=[0., 1.])
    DIAGNOSTIC.write_text(json.dumps(diagnostic, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(diagnostic, indent=2))


if __name__ == "__main__":
    main()
