"""Every numeric table of the paper, and the numbers of the supplement's assumption ladder, rebuilt from saved files.

A review on December 26, 2026 changed 17 printed numbers at once and no test failed. Each row below is therefore built
from the data and must appear in the text as it stands.
"""

import csv
import json
import math
from fractions import Fraction as Q
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PAPER, SUPPLEMENT = ((ROOT / f"manuscript/{n}.tex").read_text() for n in ("revised_paper", "revised_supplement"))


def rows(path):
    return list(csv.DictReader((ROOT / path).open()))


def table(text, label):
    start = text.rindex("\\begin{table}", 0, text.index("\\label{" + label + "}"))
    return text[start:text.index("\\end{table}", start)]


def short(v, digits=2):
    """.12, 1, .5 as printed in the tables."""
    out = f"{float(v):.{digits}f}".rstrip("0").rstrip(".")
    return out.removeprefix("0") if out not in {"0", ""} else "0"


def signed(v, digits=3):
    out = f"{v:+.{digits}f}"
    return "$" + (out if abs(v) >= 1 else out.replace("0.", ".", 1)) + "$"


def test_table_2_two_chokepoints():
    page = table(PAPER, "tab:cases")
    total = {r["year"]: float(r["total_usd_million"]) / 1e3 for r in rows("outputs/empirical/equipment_trade/concentration.csv")}
    machines = {(r["year"], r["origin"]): r for r in rows("outputs/empirical/equipment_trade/china_imports_by_origin.csv")}
    magnets = {}
    for r in rows("data/processed/monthly_magnet_trade/country_month.csv"):
        if r["month"][:4] in {"2024", "2025"} and r["month"][5:] >= "08":
            for key in (r["country"], "all"):
                magnets[r["month"][:4], key] = magnets.get((r["month"][:4], key), 0) + float(r["mass_kg"]) / 1e3
    part = {y: 100 * magnets[y, "China"] / magnets[y, "all"] for y in ("2024", "2025")}
    tonnes = lambda v: f"{v:,.0f}".replace(",", "{,}")
    us = [float(machines[y, "United States"]["share_percent"]) for y in ("2024", "2025")]
    rise = {o: float(machines["2025", o]["imports_usd_million"]) - float(machines["2024", o]["imports_usd_million"]) for y, o in machines if y == "2025" and ("2024", o) in machines}
    assert max((o for o in rise if o != "United States"), key=rise.get) == "Malaysia"
    assert max((o for y, o in magnets if y == "2025" and o not in {"all", "China"}), key=lambda o: magnets["2025", o] - magnets.get(("2024", o), 0)) == "Japan"
    malaysia = [float(machines[y, "Malaysia"]["imports_usd_million"]) / 1e3 for y in ("2024", "2025")]
    for line in (f"Total imports & \\usd{{}}{total['2024']:.1f}bn to \\usd{{}}{total['2025']:.1f}bn & {tonnes(magnets['2024', 'all'])} t to {tonnes(magnets['2025', 'all'])} t",
                 f"Controller's share & {us[0]:.1f}\\% to {us[1]:.1f}\\% & {part['2024']:.1f}\\% to {part['2025']:.1f}\\%",
                 f"Other origin that rose most & Malaysia, \\usd{{}}{malaysia[0]:.1f}bn to \\usd{{}}{malaysia[1]:.1f}bn & Japan, {magnets['2024', 'Japan']:.0f} t to {magnets['2025', 'Japan']:.0f} t"):
        assert line in page, line
    assert f"by {magnets['2025', 'China'] - magnets['2024', 'China']:.0f} tonnes" in PAPER


def test_table_3_is_the_registered_configuration():
    p, page = yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"], table(PAPER, "tab:base")
    for left, a, b, right, c, d in (("Target's growth $g_i$", "g_c", "g_u", "Gain $a_i$", "a_u", "a_c"), ("Target's depreciation $\\delta_i$", "delta_c", "delta_u", "Harm $d_i$", "d_u", "d_c"),
                                    ("Pipeline speed $\\kappa_i$", "kappa_c", "kappa_u", "Cost $k_i$", "k_u", "k_c"), ("Discount rate $\\rho_i$", "rho_u", "rho_c", "Retaliation $q_i$", "q_u", "q_c"),
                                    ("Pipeline damage $h_i$", "h_u", "h_c", "Own capability $b_i$", "b_u", "b_c")):
        value = lambda k: f"{float(p[k]):.2f}".removeprefix("0") if left.startswith("Target's growth") and k.startswith("g_") else short(p[k])
        assert f"{left} & {value(a)} & {value(b)} & {right} & {value(c)} & {value(d)}\\\\" in page, left


def test_table_4_certified_ranges():
    page = table(PAPER, "tab:turn")
    found = {c["name"]: c["found"] for c in json.loads((ROOT / "outputs/scenario/independent_checks/analysis.json").read_text())["checks"]}
    for ray in found["reversal along a range"]["rays"]:
        least = min(r["log_leverage_rise_at_top_at_least"][0] for r in ray["routes"])
        line = next(x for x in page.splitlines() if x.startswith(ray["name"].capitalize() + " &"))
        assert f"& {short(Q(ray['largest_response']))} & at least {math.floor(least * 1000) / 1000:.3f}".replace(" 0.", " .") in line, line
    third = next(c for c in found["reversal"]["cases"] if "harm 30" in c["name"])
    line = next(x for x in page.splitlines() if x.startswith("Example 3 &"))
    assert f"& {short(Q(third['top_response']), 5)} & at least {math.floor(third['slope_at_least'] * float(Q(third['top_response'])) * 1e5) / 1e5:.5f}".replace(" 0.", " .") in line, line


def test_table_5_parts_of_the_effect():
    page = table(PAPER, "tab:parts")
    base = {r["actor"]: {k: float(v) for k, v in r.items() if k in {"direct", "reaction", "restraint_in_advance", "total"}} for r in rows("outputs/scenario/weak_response/decomposition.csv") if r["case"] == "baseline"}
    for name, key in (("Direct (the change in dependence)", "direct"), ("Reaction", "reaction"), ("Restraint in advance", "restraint_in_advance")):
        assert f"{name} & {signed(base['us'][key])} & {signed(base['china'][key])}\\\\" in page
    bold = lambda v: "$\\mathbf{" + signed(v).strip("$") + "}$"
    assert f"\\textbf{{Total at zero response}} & {bold(base['us']['total'])} & {bold(base['china']['total'])}\\\\" in page
    signs = {r["quantity"]: r for r in rows("outputs/scenario/rest_state/signs.csv")}
    ends = [f"${math.floor(float(signs[k]['lowest']) * 100) / 100:.2f}$ to ${math.ceil(float(signs[k]['highest']) * 100) / 100:.2f}$".replace("-0.", "-.") for k in ("dL_0_0", "dL_1_1")]
    assert f"\\textbf{{Everywhere on the square}} & {ends[0]} & {ends[1]}\\\\" in page


@pytest.mark.parametrize("months,before,unit,label", [
    ("August to December", "2024", "mass_kg", "Aug.--Dec., 2024 to 2025 & mass"), ("August to December", "2024", "customs_value_usd", " & value"), ("January to July", "2024", "mass_kg", "Jan.--July, 2024 to 2026$^{\\,a}$ & mass"),
    ("January to July", "2024", "customs_value_usd", " & value"), ("January to July", "2025", "mass_kg", "Jan.--July, 2025 to 2026 & mass"), ("January to July", "2025", "customs_value_usd", " & value"),
    ("January to December", "2024", "mass_kg", "Calendar years, 2024 to 2025$^{\\,b}$ & mass"), ("January to December", "2024", "customs_value_usd", " & value"), ("January to December", "2024", "usd_million", "2024 to 2025 & value"), ("January to December", "2021", "usd_million", "2021 to 2025 & value")])
def test_table_7_each_row(months, before, unit, label):
    r = next(x for x in rows("outputs/empirical/attribution_windows/windows.csv") if (x["months"], x["before"], x["unit"]) == (months, before, unit) and x["labels"] in {"Japan", "Malaysia"} and x["without_two_german_records"] != "True")
    share = f"{float(r['share_before_percent']):.1f} to {float(r['share_after_percent']):.1f}"
    tail = f"{100 * float(r['part_of_the_labels_rise']):.0f}\\% & {100 * float(r['part_of_all_other_labels']):.0f}\\%" if r["recorded_share_fell"] == "True" else "\\multicolumn{2}{c}{no fall}"
    assert f"{label} & {share} & {tail}\\\\" in table(PAPER, "tab:windows")


def test_table_7_footnote_tonnage():
    odd = [r for r in rows("data/processed/monthly_magnet_trade/country_month.csv") if r["country"] == "Germany" and r["month"].startswith("2024") and float(r["mass_kg"]) > 5e4]
    assert len(odd) == 2 and f"{sum(float(r['mass_kg']) for r in odd) / 1e3:.0f} tonnes together" in table(PAPER, "tab:windows")


def test_table_8_demand():
    page, need = table(PAPER, "tab:demand"), {(r["channel"], r["start"], r["restriction"], float(r["response"])): float(r["demand_change_that_fits_percent"]) for r in rows("outputs/scenario/flow_equivalence/demand_requirement.csv")}
    flow = {r["channel"]: {k: float(v) for k, v in r.items() if k != "channel"} for r in rows("outputs/empirical/two_channels/recorded_flows.csv")}
    triple = lambda c, s, d: " / ".join(f"${need[c, s, '0.66', b]:+.{d}f}$".replace("0.", ".") if abs(need[c, s, "0.66", b]) < 1 else f"${need[c, s, '0.66', b]:+.{d}f}$" for b in (-.7, 0., .7))
    assert f"{triple('magnets', '0.25', 1)} & {triple('machines', '0.25', 0)}\\\\" in page and f"{triple('magnets', 'rest', 1)} & {triple('machines', 'rest', 0)}\\\\" in page
    gap = json.loads((ROOT / "outputs/scenario/flow_equivalence/analysis.json").read_text())["demand_gap_between_responses_percent"]
    span = lambda v: f"{min(v):.0f}" if round(min(v)) == round(max(v)) else f"{min(v):.0f} to {max(v):.0f}"
    assert f"responses $-.7$ and $+.7$ & {span(gap['magnets, restriction 0.66'])} & {span(gap['machines, restriction 0.66'])}\\\\" in page
    assert f"at full restriction & {span(gap['magnets, restriction 1.0'])} & {span(gap['machines, restriction 1.0'])}\\\\" in page
    m, k = flow["magnets"], flow["machines"]
    assert f"controller's origin & ${m['original_change_percent']:+.0f}$ & ${k['original_change_percent']:+.0f}$\\\\" in page
    assert f"Recorded change, all origins & ${m['all_origins_change_percent']:+.0f}^{{\\,a}}$ & ${k['all_origins_change_percent']:+.0f}$\\\\" in page
    assert f"all origins & ${abs(m['largest_one_year_change_all_origins_percent']):.0f}^{{\\,a}}$ & {k['largest_one_year_change_all_origins_percent']:.0f}\\\\" in page
    assert f"${m['all_origins_change_without_two_german_records_percent']:.0f}$ and {m['largest_one_year_change_without_two_german_records_percent']:.0f} without the two German records" in page


def test_assumption_ladder_of_the_supplement():
    page = table(SUPPLEMENT, "tab:Sladder")
    windows = rows("outputs/empirical/attribution_windows/windows.csv")
    late = next(r for r in windows if (r["months"], r["unit"]) == ("August to December", "mass_kg"))
    assert f"lost {float(late['share_before_percent']) - float(late['share_after_percent']):.1f} points" in page
    month = rows("data/processed/monthly_magnet_trade/country_month.csv")
    mass = lambda year, country: sum(float(r["mass_kg"]) for r in month if r["month"][:4] == year and r["month"][5:] <= "07" and r["country"] == country) / 1e3
    assert f"fell {mass('2024', 'China') - mass('2026', 'China'):.0f} tonnes, more than all {mass('2026', 'Japan'):.0f} tonnes labelled Japanese in 2026" in page
    direct = {(r["arrivals"], round(float(r["sintered_part_at_most"]), 2)): r for r in rows("outputs/empirical/attribution_windows/direct_shipments.csv")}
    long, late_direct = direct["August 2025 to January 2026", 1.0], direct["August to December 2025", .62]
    assert f"at least {float(long['not_direct_at_least_kg']) / 1e3:.0f} tonnes of {float(long['labelled_japanese_kg']) / 1e3:.0f} did not come directly" in page
    assert f"At least {float(late_direct['not_direct_at_least_kg']) / 1e3:.0f} of the {float(late_direct['labelled_japanese_kg']) / 1e3:.0f} tonnes did not come directly" in page and "(62\\%)" in page
    lag = json.loads((ROOT / "outputs/empirical/lag_allocation/analysis.json").read_text())
    assert f"at least {100 * lag['part_of_the_exports_used_that_must_be_sintered']:.0f}\\% of them" in page
    assert f"{lag['joint_cases_certified_infeasible']} of the {lag['joint_mass_and_value_cases']} cases tested are impossible" in page
    gap = json.loads((ROOT / "outputs/empirical/attribution_windows/analysis.json").read_text())["least_value_gap_percent"]
    assert f"a gap of {gap[0]:.0f} to {gap[1]:.0f}\\%" in page
    japan = json.loads((ROOT / "outputs/empirical/japan_mechanism/analysis.json").read_text())
    assert f"({japan['uh_need_first_quarter_2026_t']:.1f} tonnes of oxide)" in page and f"({japan['all_output_first_quarter_2026_t']:.0f} tonnes)" in page
    limits = [r for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["window"] == "August to December, 2024 to 2025"]
    assert f"more than {float(limits[0]['direct_match_not_chinese_that_secures_the_fall_t']):.0f} tonnes are matched" in page and f"gone if {float(limits[0]['reallocation_that_cancels_t']):.0f} were Chinese-made" in page


def test_ceiling_after_conversion_to_metal():
    """1,810 tonnes count oxide as metal. Metal is 2 M/(2 M + 3 O) of dysprosium oxide by mass."""
    best = [float(r["max_bundle_tonnes"]) for r in rows("outputs/conditional/rare_earths/portfolio_material_bounds/mass_frontiers.csv")
            if (r["quarter"], r["recipe_case"], r["outage_case"], r["high_grade_mass_share"]) == ("2026Q2", "SH_reference", "both_owners", "0.25")]
    metal = 2 * 162.500 / (2 * 162.500 + 3 * 15.999)
    assert len(best) == 1 and round(best[0], -1) == 1810 and round(best[0] * metal, -1) == 1580
    assert "1{,}810 tonnes" in SUPPLEMENT and "it is 1{,}580" in SUPPLEMENT


def test_nvidia_revenue_sentence():
    """Customers based in China and Hong Kong, by headquarters, from the filing of August 26, 2026."""
    value = {r["claim_id"]: float(r["reported_revenue_usd_million"]) for r in rows("data/processed/semiconductor_revenue_bounds/claims.csv") if "headquarters" in r["claim_id"]}
    quarter, half = ((value[f"NVDA-2026-Q2:headquarters:FY2027{p}"], value[f"NVDA-2026-Q2:headquarters:FY2026{p}"]) for p in ("Q2", "H1"))
    assert f"{(quarter[0] - quarter[1]) / 1e3:.1f} billion above a year earlier in one quarter and {100 * (1 - half[0] / half[1]):.0f}\\% below over the half-year" in SUPPLEMENT
