"""Japan's added recorded magnet flow against published recipes and non-Chinese feed terms."""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.rare_earths.japan_mechanism import added_flow, content, opening_stock, percent_range, split_log_change, step

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
OUT = ROOT / "outputs/empirical/japan_mechanism"
KEYS = ("items", "mass_kg", "customs_value_usd")
JAPAN, CHINA = 392, 156
PERIOD = [f"{m:02d}" for m in range(1, 8)]


def read(path):
    with (DATA / path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = read("monthly_magnet_trade/country_month.csv")
    cell = {(r["month"], int(r["partner_code"])): {k: float(r[k]) for k in KEYS} for r in rows}
    months = sorted({m for m, _ in cell})
    total = lambda p, y: {k: sum(cell[f"{y}-{m}", p][k] for m in PERIOD) for k in KEYS}
    first, middle, last = (total(JAPAN, y) for y in (2024, 2025, 2026))

    write("log_splits", [dict(comparison=label, **split_log_change(a, b)) for label, a, b in
                         (("2024 to 2026", first, last), ("2024 to 2025", first, middle), ("2025 to 2026", middle, last))])
    steps = []
    for name, value in (("mass_kg", lambda c: c["mass_kg"]), ("items", lambda c: c["items"]), ("grams_per_item", lambda c: 1000 * c["mass_kg"] / c["items"]),
                        ("usd_per_kg", lambda c: c["customs_value_usd"] / c["mass_kg"]), ("customs_value_usd", lambda c: c["customs_value_usd"])):
        steps.append(dict(measure=name, **step([(m, value(cell[m, JAPAN])) for m in months], "2025-08")))
    write("monthly_step", steps)

    flows = []
    for share in (0., .25, .5, .75, 1.):
        flows.append(dict(retained_share_of_2024_flow=share, **added_flow(first, last, share)))
    write("added_flow", flows)
    prices = [dict(origin=n, year=y, usd_per_kg=t["customs_value_usd"] / t["mass_kg"], grams_per_item=1000 * t["mass_kg"] / t["items"])
              for n, p in (("Japan", JAPAN), ("China", CHINA)) for y in (2024, 2025, 2026) for t in [total(p, y)]]
    write("reference_unit_values", prices)

    # Feed terms and outputs, all from archived originals
    terms = {r["claim_id"]: r for r in read("lynas_heavy_supply/jare_contract_terms.csv")}
    firm, floor, hre_firm, hre_offer = (float(terms[f"LYNAS-JARE:{k}"]["quantity"]) for k in ("ndpr_firm", "ndpr_floor", "hre_firm_share", "hre_availability_share"))
    heavy = {r["period_end"]: float(r["native_quantity"]) for r in read("lynas_heavy_supply/production_asof_freeze.csv") if r["native_quantity"]}
    light = {r["period_end"]: float(r["value"]) for r in read("rare_earths_additional/lynas_quarterly_production_asof_freeze.csv")
             if r["product_basis"] == "NdPr_oxide_product_family"}
    half = [q for q in heavy if q.startswith("2026")]
    heavy_half, light_half, year = sum(heavy[q] for q in half), sum(light[q] for q in half), sum(heavy.values())
    # First half against January to June mass, so both sides cover the same six months
    june = [m for m in PERIOD if m != "07"]
    six = {y: sum(cell[f"{y}-{m}", JAPAN]["mass_kg"] for m in june) for y in (2024, 2026)}
    added = six[2026] - six[2024]
    grades = []
    for g in read("magnet_demand/reference_grades.csv"):
        ndpr, dy = percent_range(g["native_ndpr_wt_percent"]), percent_range(g["native_dy_wt_percent"])
        for basis, mass in (("added_January_to_June", added), ("all_January_to_June_2026", six[2026])):
            c = content(mass, ndpr, dy)
            grades.append(dict(
                grade=g["grade_suffix"], basis=basis, product_kg=mass,
                ndpr_oxide_t_low=c["ndpr_oxide_t"][0], ndpr_oxide_t_high=c["ndpr_oxide_t"][1],
                share_of_lynas_ndpr_half_year_high=c["ndpr_oxide_t"][1] / light_half, share_of_firm_ndpr_half_year_high=c["ndpr_metal_t"][1] / (firm / 2),
                dy_oxide_t_low=c["dy_oxide_t"][0], dy_oxide_t_high=c["dy_oxide_t"][1],
                lynas_dy_tb_half_year_t=heavy_half, half_of_lynas_dy_tb_t=heavy_half * hre_firm / 100, three_quarters_of_lynas_dy_tb_t=heavy_half * hre_offer / 100,
                pooled_need_exceeds_three_quarters="yes" if c["dy_oxide_t"][0] > heavy_half * hre_offer / 100 else "no" if c["dy_oxide_t"][1] <= heavy_half * hre_offer / 100 else "depends_on_recipe",
                ndpr_cost_at_floor_usd_per_kg_magnet_low=ndpr[0] * floor, ndpr_cost_at_floor_usd_per_kg_magnet_high=ndpr[1] * floor,
                floor_cost_share_of_price_if_flow_all_new=ndpr[0] * floor / flows[0]["usd_per_kg"], floor_cost_share_of_price_if_old_flow_kept=ndpr[1] * floor / flows[-1]["usd_per_kg"]))
    write("grade_requirements", grades)

    # Quarter by quarter. Pooling the half year hides that output came mostly in the second quarter of 2026.
    quarters = (("2025Q3", "2025-09-30", ("07", "08", "09")), ("2025Q4", "2025-12-31", ("10", "11", "12")), ("2026Q1", "2026-03-31", ("01", "02", "03")), ("2026Q2", "2026-06-30", ("04", "05", "06")))
    extra = {q: sum(cell[f"{q[:4]}-{m}", JAPAN]["mass_kg"] - cell[f"2024-{m}", JAPAN]["mass_kg"] for m in ms) for q, _, ms in quarters}
    output = {q: heavy[end] for q, end, _ in quarters}
    balance, stocks = [], []
    for g in read("magnet_demand/reference_grades.csv"):
        dy = percent_range(g["native_dy_wt_percent"])
        need = {q: content(extra[q], (0., 0.), dy)["dy_oxide_t"] for q in extra}
        for q in extra:
            balance.append(dict(grade=g["grade_suffix"], quarter=q, added_mass_kg=extra[q], dy_oxide_needed_t_low=need[q][0], dy_oxide_needed_t_high=need[q][1], lynas_dy_tb_output_t=output[q],
                                three_quarters_if_proportional_t=output[q] * hre_offer / 100, need_exceeds_three_quarters=need[q][0] > output[q] * hre_offer / 100, need_exceeds_all_output=need[q][0] > output[q]))
        for start, span in (("2025Q3", list(extra)), ("2026Q1", ["2026Q1", "2026Q2"])):
            for part in (hre_offer / 100, 1.):
                for lead in (0, 1):
                    for recovery in (1., .8):
                        low, high = (opening_stock([need[q][k] for q in span], [part * output[q] for q in span], lead, recovery) for k in (0, 1))
                        stocks.append(dict(grade=g["grade_suffix"], first_quarter=start, part_of_dy_tb_output_available=part, quarters_from_oxide_to_import=lead, assumed_recovery=recovery,
                                           opening_stock_needed_t_low=low, opening_stock_needed_t_high=high))
    write("quarterly_balance", balance)
    write("opening_stock", stocks)
    cap = heavy_half * hre_offer / 100 / (372.998 / 325.0) / (added / 1000)
    summary = dict(
        passed=True,
        source_months=[months[0], months[-1]], japan_2024_kg=first["mass_kg"], japan_2026_kg=last["mass_kg"],
        added_flow_usd_per_kg=[flows[-1]["usd_per_kg"], flows[0]["usd_per_kg"]], lynas_dy_tb_first_half_2026_t=heavy_half, lynas_dy_tb_four_quarters_t=year,
        lynas_ndpr_first_half_2026_t=light_half, pooled_average_dy_content_that_three_quarters_supports=cap,
        uh_need_first_quarter_2026_t=next(r["dy_oxide_needed_t_low"] for r in balance if (r["grade"], r["quarter"]) == ("UH", "2026Q1")), all_output_first_quarter_2026_t=output["2026Q1"],
        element_split_of_offer_known=False, opening_stocks_observed=False, deliveries_observed=False, recovery_observed=False,
        input_origin_identified=False, grade_identified=False, qualified_use_identified=False, japanese_export_records_acquired=False,
        entire_offered_share_available_to_us_bound_magnets=False)
    (OUT / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n")

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#e6e6e6", "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.5), gridspec_kw={"width_ratios": [1.25, 1]})
    mass = [cell[m, JAPAN]["mass_kg"] / 1000 for m in months]
    a.bar(range(len(months)), mass, color=["#257de0" if m >= "2025-08" else "#9cc4f0" for m in months], width=.72)
    a.set_xticks(range(0, len(months), 6), [months[i] for i in range(0, len(months), 6)])
    a.set_ylabel("Tonnes recorded per month")
    a.set_title("Japan-origin sintered magnets, U.S. imports", loc="left", fontsize=10)
    a.annotate("August 2024: 37 t\nat USD 17/kg", (7, mass[7]), (1.2, 52), arrowprops=dict(arrowstyle="-", color="#666666", lw=.8), color="#666666", fontsize=8)
    pick = [r for r in balance if r["quarter"] == "2026Q1"]
    for i, g in enumerate(pick):
        b.plot([g["dy_oxide_needed_t_low"], max(g["dy_oxide_needed_t_high"], g["dy_oxide_needed_t_low"] + .15)], [i, i], color="#f47230", lw=7, solid_capstyle="butt")
    for x, label, ha in ((.75 * output["2026Q1"], "three\nquarters", "right"), (output["2026Q1"], "all\noutput", "left")):
        b.axvline(x, color="#191919", lw=1)
        b.text(x + (.2 if ha == "left" else -.2), -.95, label, ha=ha, va="top", fontsize=8)
    b.set_yticks(range(len(pick)), [g["grade"] for g in pick])
    b.set_ylim(6.6, -1.2)
    b.set_xlabel("Dysprosium oxide needed, tonnes")
    b.set_title("Added flow, first quarter of 2026, by grade", loc="left", fontsize=10)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y" if ax is a else "x", color="#e6e6e6", lw=.7)
        ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "japan_mechanism.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig("/tmp/japan_mechanism.png", dpi=130)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
