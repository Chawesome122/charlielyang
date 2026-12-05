"""Evaluate conditional separation-to-grade mass cuts on aligned source quarters."""

import csv
from datetime import date
from fractions import Fraction
import json
import math
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.io.original_text import verified_original_text, verify_original_quote
from weaponized.rare_earths.lynas_heavy_supply import parse_dy_tb_table
from weaponized.rare_earths.magnet_demand import read_reference_grades
from weaponized.rare_earths.portfolio_bounds import (
    GradeRecipe, MaterialBudget, break_even_dy_fraction, mass_ceiling, solver_ceiling,
    surviving_budget, switch_share,
)
from weaponized.rare_earths.reported_output import parse_lynas_quarterly_front_page

ROOT = Path(__file__).resolve().parents[1]
FREEZE = "2026-10-11"
SAMPLE = (("2025Q3", "2025-09-30"), ("2025Q4", "2025-12-31"),
          ("2026Q1", "2026-03-31"), ("2026Q2", "2026-06-30"))
MIX_SHARES = tuple(Fraction(x) for x in ("0", ".01", ".05", ".10", ".25", ".50", "1"))
SERVICE_TARGETS = tuple(Fraction(x) for x in (".50", ".75", ".90", "1"))
CASES = (("both_owners", None), ("remove_MP", "MP Materials"), ("remove_Lynas", "Lynas"))


def csv_rows(root, path):
    with (root / path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def json_rows(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def one_row(rows, **fields):
    eligible = [row for row in rows if all(row[k] == value for k, value in fields.items())]
    if len(eligible) != 1:
        raise ValueError(f"Expected one source row for {fields}")
    return eligible[0]


def bound_source(row, source, period_end, clock_field):
    public = source[clock_field]
    if (row["source_sha256"] != source["sha256"] or row["info_public_date"] != public
            or not period_end < public <= FREEZE):
        raise ValueError("Source hash or source-public date cannot support the registered period")
    date.fromisoformat(public)


def sources_for_period(root, quarter, end, mp_rows, lynas_light_rows, lynas_heavy_rows, mp_sources, lynas_sources):
    mp = one_row(mp_rows, period=quarter, period_kind="quarter", period_end=end, comparative="False")
    light = one_row(lynas_light_rows, period_end=end, report_period_end=end, comparative="False",
                    product_basis="NdPr_oxide_product_family")
    heavy = one_row(lynas_heavy_rows, period_end=end, report_period_end=end, comparative="False",
                    product_basis="combined_sale_ready_Dy_and_Tb")
    mp_original = one_row(mp_sources, source_id=mp["source_id"])
    lynas_original = one_row(lynas_sources, source_id=light["source_id"])
    if light["source_id"] != heavy["source_id"] or mp_original["period"] != quarter:
        raise ValueError("The Lynas lines must share the same current-quarter original")
    bound_source(mp, mp_original, end, "info_public_date")
    for row in (light, heavy):
        bound_source(row, lynas_original, end, "publication_date")
    if (mp["scope"] != "finished_packaged_NdPr_oxide_at_Mountain_Pass"
            or mp["native_unit"] != "issuer_metric_tonnes" or mp["cell_status"] != "reported_number"):
        raise ValueError("MP line switched unit, product definition, or cell status")
    mp_match = re.match(r"NdPr Production Volume \(MTs\) ([\d,]+)\b", mp["quote"])
    if (not mp_match or mp_match[1].replace(",", "") != mp["value"]
            or not verify_original_quote(root / mp_original["archive_path"], mp_original["sha256"], mp["quote"])):
        raise ValueError("MP current-quarter amount absent in the original source row")
    if light["native_unit"] != "reported oxide/product-family tonnes" or heavy["native_unit"] != "reported product tonnes":
        raise ValueError("Lynas input line switched unit")
    pages = verified_original_text(root / lynas_original["archive_path"], lynas_original["sha256"]).split("\f")
    light_original = one_row(parse_lynas_quarterly_front_page(pages[0]), period_end=end, comparative=False,
                             product_basis=light["product_basis"])
    heavy_original = one_row(parse_dy_tb_table(pages[int(heavy["pdf_page"]) - 1], end), period_end=end,
                             comparative=False, product_basis=heavy["product_basis"])
    if (Fraction(light["value"]) != light_original["value"] or heavy["cell_status"] != "reported_value"
            or Fraction(heavy["native_quantity"]) != heavy_original["native_quantity"]):
        raise ValueError("Lynas matched output amounts disagree with original pages")
    source_rows = []
    specs = (
        ("MP Materials", mp, mp_original, mp["value"], mp["claim_id"], mp["scope"], ""),
        ("Lynas", light, lynas_original, light["value"], light["observation_id"], light["product_basis"], "1"),
        ("Lynas", heavy, lynas_original, heavy["native_quantity"], heavy["claim_id"], heavy["product_basis"], heavy["pdf_page"]),
    )
    for owner, row, original, native_mass, claim, basis, page in specs:
        source_rows.append(dict(
            quarter=quarter, period_end=end, owner=owner, claim_id=claim, source_id=row["source_id"],
            source_sha256=original["sha256"], archive_path=original["archive_path"],
            source_url=original.get("source_url") or original["final_url"], info_public_date=row["info_public_date"],
            source_retrieved_utc=original.get("retrieved_utc") or original["retrieval_timestamp"],
            locator=row["locator"], pdf_page=page, native_mass_token=native_mass,
            native_unit=row["native_unit"], product_basis=basis, candidate_mass_budget_tonnes=native_mass,
            mass_independently_verified=False, repeatable_throughput_verified=False,
        ))
    owners = {"MP Materials": MaterialBudget(Fraction(mp["value"]), Fraction(0)),
              "Lynas": MaterialBudget(Fraction(light["value"]), Fraction(heavy["native_quantity"]))}
    return owners, source_rows


def recipe_cases(root):
    source = one_row(json_rows(root, "metadata/magnet_demand_sources.json"), source_id="DOE-NDFEB-2022")
    if source["info_public_date"] > FREEZE:
        raise ValueError("The grade reference must predate the research freeze")
    page = verified_original_text(root / source["archive_path"], source["sha256"]).split("\f")[28]
    rows = {row["grade_suffix"]: row for row in read_reference_grades(page)}
    for grade in ("No suffix", "SH", "UH", "EH"):
        claimed = one_row(csv_rows(root, "data/processed/magnet_demand/reference_grades.csv"), grade_suffix=grade)
        if (claimed["source_sha256"] != source["sha256"] or claimed["info_public_date"] != source["info_public_date"]
                or any(claimed[key] != rows[grade][key] for key in ("native_dy_wt_percent", "native_ndpr_wt_percent"))):
            raise ValueError(f"Reference recipe differs from archived DOE cells for {grade}")
    if rows["No suffix"]["native_dy_wt_percent"] != "<0.5%":
        raise ValueError("The optimistic Dy-free reference must be within the printed comparator range")

    def percentages(grade, field):
        entry = rows[grade][f"native_{field}_wt_percent"]
        return [Fraction(token.removesuffix("%")) / 100 for token in entry.split(" - ")]

    low = percentages("No suffix", "ndpr")[0]
    recipes = []
    recipe_rows = []
    for label, grade, index in (("SH_reference", "SH", 0), ("UH_reference", "UH", 0),
                                ("EH_low_requirements", "EH", 0), ("EH_high_requirements", "EH", 1)):
        recipe = GradeRecipe(low, percentages(grade, "ndpr")[index], percentages(grade, "dy")[index])
        recipes.append((label, recipe))
        recipe_rows.append(dict(
            recipe_case=label, high_grade_reference=grade, low_grade_reference="No suffix",
            low_ndpr_mass_fraction=float(recipe.low_ndpr), high_ndpr_mass_fraction=float(recipe.high_ndpr),
            high_dy_mass_fraction=float(recipe.high_dy), low_dy_mass_fraction=0,
            source_id=source["source_id"], source_sha256=source["sha256"], source_url=source["source_url"],
            info_public_date=source["info_public_date"], archive_path=source["archive_path"], pdf_page=29,
            interpretation="selected legacy reference coefficients with an optimistic zero-Dy low-grade comparator",
            operating_grade_recipe_verified=False,
        ))
    return recipes, recipe_rows, source["info_public_date"]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def plot_frontier(path, owners, recipe):
    shares = [Fraction(i, 1000) for i in range(251)]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for outage, label, color, style in ((None, "Both owners", "#175676", "-"),
                                        ("MP Materials", "MP removed", "#96552d", "--")):
        budget = surviving_budget(owners, outage)
        values = [float(mass_ceiling(budget, recipe.mixed_requirement(share))[0]) for share in shares]
        ax.plot([float(100 * share) for share in shares], values, label=label, color=color, linestyle=style)
    light_only = surviving_budget(owners, "Lynas")
    zero_dy, _ = mass_ceiling(light_only, recipe.mixed_requirement(Fraction(0)))
    ax.plot([0, 25], [0, 0], color="#505050", linestyle=":", label="Lynas removed, positive SH share")
    ax.scatter([0], [float(zero_dy)], color="#505050", marker="o", s=22, clip_on=False,
               label="Lynas removed, no SH")
    ax.set(xlim=(0, 25), ylim=(-450, 10000), xlabel="SH share of delivered magnet mass (%)",
           ylabel="Maximum magnet mass (tonnes)")
    ax.set_yticks(range(0, 10001, 2000))
    ax.grid(axis="y", alpha=.22)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", metadata={"CreationDate": None})
    plt.close(fig)


def build(root=ROOT):
    mp_rows = csv_rows(root, "data/processed/mp_separation_ramp/archived_quarters.csv")
    lynas_light_rows = csv_rows(root, "data/processed/rare_earths_additional/lynas_quarterly_production_versions.csv")
    lynas_heavy_rows = csv_rows(root, "data/processed/lynas_heavy_supply/production_versions.csv")
    mp_sources = json_rows(root, "metadata/mp_separation_ramp_sources.json")
    lynas_sources = csv_rows(root, "metadata/additional_rare_earth_sources.csv")
    recipes, recipe_rows, recipe_public = recipe_cases(root)
    source_inputs, frontiers, switches, targets, adaptation = [], [], [], [], []
    max_solver_error = max_dual_gap = max_balance_residual = 0.
    exhibit_owners = None
    for quarter, end in SAMPLE:
        owners, inputs = sources_for_period(root, quarter, end, mp_rows, lynas_light_rows,
                                            lynas_heavy_rows, mp_sources, lynas_sources)
        if quarter == "2026Q2":
            exhibit_owners = owners
        source_inputs.extend(inputs)
        public = max(recipe_public, *(row["info_public_date"] for row in inputs))
        for label, recipe in recipes:
            for case, outage in CASES:
                budget = surviving_budget(owners, outage)
                switch = switch_share(budget, recipe)
                switches.append(dict(
                    quarter=quarter, period_end=end, info_public_date=public, recipe_case=label,
                    outage_case=case, projected_ndpr_budget=float(budget.ndpr), projected_dy_budget=float(budget.dy),
                    high_grade_mass_share_switch=float(switch) if switch is not None else "",
                    scope="conditional_closed_two_owner_separated_product_portfolio",
                ))
            for share in MIX_SHARES:
                required = recipe.mixed_requirement(share)
                ceilings = {}
                for case, outage in CASES:
                    budget = surviving_budget(owners, outage)
                    ceiling, cut = mass_ceiling(budget, required)
                    verified, gap, residual = solver_ceiling(owners, recipe, share, outage)
                    error = abs(verified - float(ceiling))
                    if not all(math.isfinite(value) and value <= 1e-7 for value in (error, gap, residual)):
                        raise ValueError(f"LP confirmation failed at {quarter}, {label}, {share}, {case}")
                    max_solver_error = max(max_solver_error, error)
                    max_dual_gap = max(max_dual_gap, gap)
                    max_balance_residual = max(max_balance_residual, residual)
                    ceilings[case] = ceiling
                    frontiers.append(dict(
                        quarter=quarter, period_end=end, info_public_date=public, recipe_case=label,
                        high_grade_mass_share=float(share), outage_case=case, binding_cut=cut,
                        ndpr_requirement_per_bundle_tonne=float(required.ndpr), dy_requirement_per_bundle_tonne=float(required.dy),
                        max_bundle_tonnes=float(ceiling), exact_bundle_tonnes=str(ceiling),
                        scope="conditional_closed_two_owner_separated_product_portfolio",
                    ))
                    if share:
                        beta = break_even_dy_fraction(budget, recipe, share)
                        adaptation.append(dict(
                            quarter=quarter, period_end=end, info_public_date=public, recipe_case=label,
                            outage_case=case, high_grade_mass_share=float(share),
                            reference_high_grade_Dy_fraction=float(recipe.high_dy),
                            highest_Dy_fraction_with_light_ceiling_attainable=float(beta),
                            minimum_reduction_in_reference_Dy_fraction=float(max(Fraction(0), recipe.high_dy - beta)),
                            recipe_substitution_technically_verified=False,
                        ))
                worst = min(ceilings[case] for case, outage in CASES if outage is not None)
                for target in SERVICE_TARGETS:
                    targets.append(dict(
                        quarter=quarter, period_end=end, info_public_date=public, recipe_case=label,
                        high_grade_mass_share=float(share), required_common_grade_fraction=float(target),
                        max_exogenous_demand_both_owners_tonnes=float(ceilings["both_owners"] / target),
                        max_exogenous_demand_after_worst_portfolio_outage_tonnes=float(worst / target),
                        minimum_Dy_tonnes_per_1000_tonnes_bundle_demand_after_Lynas_loss=float(1000 * target * required.dy),
                        binding_outage=";".join(case for case, outage in CASES if outage is not None and ceilings[case] == worst),
                        empirical_grade_demand_admitted=False,
                    ))
    output = root / "outputs/conditional/rare_earths/portfolio_material_bounds"
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("source_inputs", source_inputs), ("recipe_cases", recipe_rows),
                       ("mass_frontiers", frontiers), ("grade_mix_switches", switches),
                       ("inverse_service_thresholds", targets), ("adaptation_frontier", adaptation)):
        write_csv(output / f"{name}.csv", rows)
    plot_frontier(output / "2026q2_sh_frontier.pdf", exhibit_owners, dict(recipes)["SH_reference"])
    result = dict(
        passed=True, freeze=FREEZE, aligned_quarters=len(SAMPLE), original_numeric_cells_checked=len(source_inputs),
        grade_recipe_cases=len(recipe_rows), lp_verifications=len(frontiers),
        threshold_comparisons=len(targets), adaptation_cut_comparisons=len(adaptation),
        max_lp_ceiling_error_tonnes=max_solver_error,
        maximum_lp_dual_gap=max_dual_gap, maximum_lp_mass_balance_error_tonnes=max_balance_residual,
        empirical_bloc_service_identified=False, empirical_N_minus_one_service_identified=False,
        empirical_forecast_cells_admitted=0, mass_ceiling_scope="conditional_named_two_owner_portfolio_only",
        empirical_bloc_endpoint_information=[0, 1], empirical_bloc_n_minus_one_endpoint_information=[0, 1],
    )
    (root / "outputs/diagnostics/portfolio_material_bounds_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    build()
