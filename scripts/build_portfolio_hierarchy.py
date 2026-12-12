"""Rebuild the conditional four-element portfolio and replacement ledger."""

import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from weaponized.io.archive import sha256_file
from weaponized.rare_earths.portfolio_hierarchy import (
    PROCESS_STEPS, ProcessCase, pool_bound, recipe_requirements, recovered_budgets,
    replacement_path, verify_route_lp,
)

ROOT = Path(__file__).resolve().parents[1]
FREEZE = "2026-10-11"
ORIGINAL = ROOT / "outputs/conditional/rare_earths/portfolio_material_bounds"
OUT = ROOT / "outputs/conditional/rare_earths/portfolio_hierarchy"
OWNERS = ("MP Materials", "Lynas")
ROUTE = 540.
QUALIFIED = 440.
COMPLEMENT = 3500.
DEMAND = 1000.
DOE_FIGURE_SHA = "705427aff2769be51a7cbad732bf0b8996bcfc88f8d07138dbbd9bd86655d621"


def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: f"{value:.10g}" if isinstance(value, float) else value
                             for key, value in row.items()})


def source_inputs():
    budgets, trace = {}, []
    for row in read(ORIGINAL / "source_inputs.csv"):
        path = ROOT / row["archive_path"]
        if row["info_public_date"] > FREEZE or sha256_file(path) != row["source_sha256"]:
            raise ValueError(f"Original source has wrong digest or clock: {row['claim_id']}")
        quarter = budgets.setdefault(row["quarter"], {})
        kind = "heavy" if row["product_basis"] == "combined_sale_ready_Dy_and_Tb" else row["owner"]
        if kind in quarter:
            raise ValueError("Overlapping source mass for an owner and product")
        quarter[kind] = float(row["candidate_mass_budget_tonnes"])
        trace.append(row)
    if len(budgets) != 4 or any(set(row) != {*OWNERS, "heavy"} for row in budgets.values()):
        raise ValueError("Incomplete four-quarter native mass evidence")
    return budgets, trace


def process_sources(recipes):
    source = recipes[0]
    pdf = ROOT / source["archive_path"]
    if sha256_file(pdf) != source["source_sha256"] or source["info_public_date"] > FREEZE:
        raise ValueError("DOE reference digest or clock changed")
    text = subprocess.check_output(["pdftotext", "-f", "28", "-l", "30", "-layout", pdf, "-"], text=True)
    if not all(token in " ".join(text.split()) for token in (
        "typical first-time process yield by mass", "4.2%", "25.8%", "grain boundary diffusion",
    )):
        raise ValueError("DOE source text locator no longer verifies")
    # Bind the visual transcription to the exact originally inspected diagram.
    # The image itself remains available only inside the source archive.
    with TemporaryDirectory() as scratch:
        prefix = Path(scratch) / "figure"
        subprocess.run(["pdfimages", "-f", "29", "-l", "29", "-j", pdf, prefix], check=True)
        if sha256_file(prefix.with_name("figure-000.jpg")) != DOE_FIGURE_SHA:
            raise ValueError("DOE process diagram changed")
    return [dict(stage=name, native_first_pass_yield_lower=low, native_first_pass_yield_upper=high,
                 source_id=source["source_id"], source_url=source["source_url"],
                 archive_path=source["archive_path"], source_sha256=source["source_sha256"],
                 info_public_date=source["info_public_date"], pdf_page=29, figure="Figure 8",
                 image_sha256=DOE_FIGURE_SHA, measured_for_named_route=False)
            for name, low, high in PROCESS_STEPS]


def portfolio_rows(quarters, recipes, dates):
    baseline = ProcessCase()
    alternatives = {
        "machining_at_lower_reference": replace(baseline, machining=.60),
        "smaller_dy_share": replace(baseline, dy_share=.25),
        "larger_dy_share": replace(baseline, dy_share=.75),
        "half_dy_saved": replace(baseline, heavy_saving=.5),
        "tb_half_mass_substitution": replace(baseline, high_tb_substitution=.5),
        "different_light_oxide_blends": replace(baseline, mp_nd_share=.90, lynas_nd_share=.55),
        "low_grade_dy_at_reported_supremum": replace(baseline, low_grade_dy=.005),
    }
    rows, errors, identity_checks = [], [], []
    for quarter, amounts in quarters.items():
        for recipe in recipes:
            cases = {"reference": baseline}
            if quarter == "2026Q2" and recipe["recipe_case"] == "SH_reference":
                cases.update(alternatives)
            for case_name, case in cases.items():
                light = tuple(float(recipe[key]) for key in ("low_ndpr_mass_fraction", "high_ndpr_mass_fraction"))
                high_dy = float(recipe["high_dy_mass_fraction"])
                for mix in (.01, .25, .50):
                    requirement, remainder = recipe_requirements(*light, high_dy, mix, case)
                    for outage in ("none", *OWNERS):
                        mp, lynas = (0. if owner == outage else amounts[owner] for owner in OWNERS)
                        heavy = 0. if outage == "Lynas" else amounts["heavy"]
                        effective = recovered_budgets(mp, lynas, heavy, case)
                        native = min((mp + lynas) / sum(requirement[:2]),
                                     heavy / sum(requirement[2:]))
                        process, process_cut = pool_bound(effective.sum(axis=0), requirement)
                        process_lp, _, error = verify_route_lp(
                            effective, requirement, remainder, 1e6, 1e6, segregated=False,
                        )
                        errors.append(error)
                        if abs(process_lp - process) > 1e-8:
                            raise ArithmeticError("The independently allocated material cut changed")
                        route, cut, error = verify_route_lp(
                            effective, requirement, remainder, ROUTE, COMPLEMENT, segregated=False,
                        )
                        errors.append(error)
                        segregated, segregated_cut, error = verify_route_lp(
                            effective, requirement, remainder, ROUTE, COMPLEMENT, segregated=True,
                        )
                        errors.append(error)
                        segregated_material = sum(pool_bound(owner, requirement)[0] for owner in effective)
                        qualified = min(route, QUALIFIED)
                        physical_delivery = min(qualified, DEMAND)
                        gaps = np.diff([native, process, route, qualified, physical_delivery])
                        if any(gaps > 1e-8) or segregated > route + 1e-8:
                            raise ArithmeticError("A stricter physical layer expanded its feasible set")
                        if case_name == "reference":
                            legacy_light = (1 - mix) * light[0] + mix * light[1]
                            legacy = min((mp + lynas) / legacy_light, heavy / (mix * high_dy))
                            identity_checks.append(abs(native - legacy))
                        rows.append(dict(
                            quarter=quarter, recipe_case=recipe["recipe_case"], parameter_case=case_name,
                            latest_public_input_date=dates[quarter],
                            high_grade_share=mix, failed_owner=outage, native_outer_bound_t=native,
                            process_bound_t=process, routed_bound_t=route, segregated_route_bound_t=segregated,
                            segregated_material_before_route_cap_t=segregated_material,
                            qualified_bound_t=qualified, hypothetical_demand_t=DEMAND,
                            feasible_delivery_t=physical_delivery, uniform_service_bound=physical_delivery / DEMAND,
                            process_binding=process_cut, route_binding=cut, segregated_binding=segregated_cut,
                            dy_available_after_process_t=float(effective[:, 2].sum()),
                            tb_available_after_process_t=float(effective[:, 3].sum()),
                            required_dy_in_bundle=requirement[2], required_tb_in_bundle=requirement[3],
                            serial_yield=case.serial_yield, route_cap_assumed_t=ROUTE,
                            complement_assumed_t=COMPLEMENT, qualification_cap_assumed_t=QUALIFIED,
                            buyer_qualified_supply_identified=False, empirical_service_bound_admitted=False,
                        ))
    if max(identity_checks) > 1e-8:
        raise ArithmeticError("The untreated native frontier changed")
    return rows, errors, identity_checks


def replacement_rows():
    ramp = (0., 5., 10., 17., 21., 21., 21., 21.)
    configurations = {
        "base_ramp": {},
        "delayed_qualification": dict(qualification_quarter=4),
        "retain_until_qualification": dict(qualification_quarter=2, retain_unqualified=True),
        "finite_stock_only": dict(receipts=(0.,) * len(ramp), opening_stock=15.),
        "lower_ramp": dict(receipts=(0., 3., 5., 7., 9., 10., 10., 10.)),
        "closed_route": dict(route_open=False),
        "machining_at_lower_reference": dict(machining=.60),
        "lower_oxide_recovery": dict(recovery=.70),
        "double_high_grade_share": dict(demand_dy_share=.50 * .042),
    }
    defaults = dict(receipts=ramp, qualification_quarter=0, opening_stock=0., inventory_limit=20.,
                    retain_unqualified=False, route_open=True, recovery=.90, machining=.90,
                    demand=DEMAND, demand_dy_share=.25 * .042)
    rows, summaries, errors = [], [], []
    for name, updates in configurations.items():
        settings = defaults | updates
        path, required = replacement_path(**settings)
        hit = [row["quarter_index"] for row in path if row["reaches_ninety_percent"]]
        four_quarters = [i for i in hit if all(j in hit for j in range(i, i + 4))]
        summaries.append(dict(
            scenario=name, minimum_recovered_elemental_dy_t=.90 * settings["demand"] * settings["demand_dy_share"],
            minimum_pure_dy_oxide_t=required, first_quarter_at_ninety_pct=hit[0] if hit else "",
            first_quarter_with_four_periods_persistence=four_quarters[0] if four_quarters else "",
            maximum_service_fraction=max(row["uniform_service_fraction"] for row in path),
            empirical_probability_admitted=False,
        ))
        for row in path:
            errors.append(abs(row["opening_oxide_t"] + row["receipt_oxide_t"] - row["used_oxide_t"]
                              - row["closing_oxide_t"] - row["uncredited_oxide_t"]))
            rows.append(dict(scenario=name, **row, qualification_quarter=settings["qualification_quarter"],
                             store_prequalification=settings["retain_unqualified"],
                             assumed_demand_t=settings["demand"], qualified_dy_route_measured=False))
    if max(errors) > 1e-9:
        raise ArithmeticError("Finite stock failed inventory balance")
    return rows, summaries, errors


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    quarters, sources = source_inputs()
    recipes = read(ORIGINAL / "recipe_cases.csv")
    references = process_sources(recipes)
    dates = {quarter: max(row["info_public_date"] for row in sources if row["quarter"] == quarter)
             for quarter in quarters}
    if max(row["info_public_date"] for row in recipes) > min(dates.values()):
        raise ValueError("A recipe version became public after a registered input quarter")
    hierarchy, errors, identities = portfolio_rows(quarters, recipes, dates)
    replacement, summaries, stock_errors = replacement_rows()
    layers = [
        ("native_outer", "all recovered elements in each broad product pool are free of losses",
         "issuer native mass originals", "published mass supports the relaxed outer ceiling"),
        ("process", "stoichiometric elements and serial first-pass losses are required",
         "DOE diagram and explicit oxide-share and recovery assumptions", "no facility assay or process flow"),
        ("routed", "finite common route and complementary material; alternatively separated owner pools",
         "hypothetical route and independent stock caps", "no industry flow or contracted transport"),
        ("qualified", "fixed admitted-output cap for the bundle", "hypothetical qualification cap",
         "no receiver-matched lot or repeatable qualified output"),
        ("delivery", "fixed grade bundle and exogenous demand", "hypothetical quarterly target",
         "no measured grade demand or bloc service"),
    ]
    write("stage_source_inputs", sources)
    write("process_reference", references)
    write("layer_evidence", [dict(layer=a, restriction=b, supporting_basis=c, unmeasured=d) for a,b,c,d in layers])
    write("hierarchy", hierarchy)
    write("replacement_paths", replacement)
    write("replacement_summary", summaries)
    result = dict(passed=True, freeze=FREEZE, checked_stage_source_rows=len(sources),
                  process_reference_steps=len(references), aligned_source_quarters=len(quarters),
                  hierarchy_rows=len(hierarchy), linear_programs=len(errors),
                  legacy_native_ceiling_comparisons=len(identities),
                  maximum_lp_error_tonnes=f"{max(errors):.2e}",
                  replacement_path_rows=len(replacement), replacement_scenarios=len(summaries),
                  maximum_stock_balance_error_tonnes=f"{max(stock_errors):.2e}",
                  empirically_identified_demand_rows=0, empirical_forecast_cells_filled=0,
                  empirical_replacement_date_estimated=False)
    diagnostics = ROOT / "outputs/diagnostics/portfolio_hierarchy_validation.json"
    diagnostics.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
