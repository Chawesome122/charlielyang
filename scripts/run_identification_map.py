"""What the measured margins can and cannot say about self-eroding leverage.

Reads saved results only. No model parameter is estimated.
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/identification_map"


def rows(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.4f}" if isinstance(v, float) else v for k, v in r.items()} for r in table)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    kept = {}
    for r in rows("outputs/empirical/equipment_peer_panel/contrasts.csv"):
        if r["change_lower"]:
            kept.setdefault((r["contrast"], r["status"]), {})[r["issuer"]] = tuple(1 + float(r[k]) for k in ("change_lower", "change_upper", "change_lower_full_unit", "change_upper_full_unit"))

    # If sales kept = common factor x own factor, ratios between suppliers remove the common factor. They never fix its size:
    # setting the common factor to ASML's own retention and ASML's factor to one fits every row equally well.
    relative = []
    for (contrast, status), k in kept.items():
        if "ASML" not in k:
            continue
        a = k["ASML"]
        for peer, p in k.items():
            if peer != "ASML":
                relative.append(dict(contrast=contrast, status=status, peer=peer, asml_kept_low=a[0], asml_kept_high=a[1], peer_kept_low=p[0], peer_kept_high=p[1],
                                     relative_retention_low=a[0] / p[1], relative_retention_high=a[1] / p[0], relative_retention_high_full_unit=a[3] / p[2],
                                     equal_proportional_change_rejected=a[1] < p[0] or a[0] > p[1], still_rejected_at_full_unit=a[3] < p[2] or a[2] > p[3],
                                     peer_factor_if_all_of_asml_is_common_low=p[0] / a[1], peer_factor_if_all_of_asml_is_common_high=p[1] / a[0]))
    write("supplier_factor_bounds", relative)

    jp = {r["window"]: r for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["lag_months"] == "0"}
    au = {r["printed_target_in_2024"]: r for r in rows("outputs/empirical/australian_calibration/schedule_outcomes.csv")}["all due by 2025"]
    mach = {r["origin"]: r for r in rows("outputs/empirical/equipment_trade/changes.csv") if (r["from_year"], r["to_year"]) == ("2024", "2025")}
    ds = [r for r in rows("outputs/scenario/erosion_theorem/odds_design.csv")]
    late, early = jp["August to December, 2024 to 2025"], jp["January to July, 2024 to 2026"]
    primary = [r for r in relative if r["contrast"] == "2026H1 against 2025H1"]
    lo, hi = min(r["relative_retention_low"] for r in primary), max(r["relative_retention_high"] for r in primary)
    need = next(r["largest_reading_error_for_sign"] for r in ds if (r["response"], r["intensity_low"], r["trend_in_growth_odds"]) == ("0.7", "0", "0"))
    table = [
        dict(quantity="China's recorded share of U.S. sintered magnet mass", value=f"{float(late['china_share_before']):.3f} to {float(late['china_share_after']):.3f}, August-December 2024 to 2025", status="measured by customs origin",
             model_object="none directly: a flow u, r and demand all move", can_say="direct recorded trade shifted by about two points", cannot_say=f"that Chinese manufacture fell: {float(late['reallocation_that_cancels_t']):.0f} t of misattributed Japanese flow cancels it",
             closes_the_gap="country of export and manufacturer for the Japanese-origin entries"),
        dict(quantity="Chinese magnet mass entering the United States", value=f"{float(early['reallocation_that_cancels_t']):.0f} t reattribution restores the share, and all {float(early['us_line_after_t']):.0f} t recorded as Japanese would not restore the mass, January-July 2024 to 2026", status="measured by customs origin, robust to any reattribution of the Japanese label alone",
             model_object="none directly", can_say="direct tonnage fell", cannot_say="whether restriction, demand, stocks or substitution lowered it", closes_the_gap="licence decisions, U.S. demand and stocks by grade"),
        dict(quantity="ASML's China sales kept, relative to each peer", value=f"{lo:.2f} to {hi:.2f} of the peers' retention, 2026H1 to 2025H1", status="relative retention, measured from issuer sales",
             model_object="none: the size of a common factor is not identified", can_say="the suppliers did not all change in the same proportion", cannot_say="how much of ASML's fall is common or its own, or that licensing caused any of it: a common fall with offsetting gains at the peers fits equally well",
             closes_the_gap="sales by tool type, order date and licence status, with a measured demand factor"),
        dict(quantity="Schedules that held", value=f"{au['completed']} of {au['projects']} projects due by 2025, between {float(au['share_low']):.2f} and {float(au['share_high']):.2f}", status="administrative",
             model_object="timing of replacement supply, an input to g", can_say="printed start years overstate reported completion", cannot_say="any growth or adaptation rate: output, quality and qualification are not reported", closes_the_gap="dated first production and qualified output by project"),
        dict(quantity="Foreign chip-making machines imported by China", value=f"total {float(mach['All origins']['china_records_percent']):+.0f}%, U.S. origin {float(mach['United States']['china_records_percent']):+.0f}%, Malaysian origin {float(mach['Malaysia']['china_records_percent']):+.0f}%, 2024 to 2025", status="measured by customs origin",
             model_object="recorded trade, not capability and not u", can_say="recorded import value of the whole heading did not fall through 2025", cannot_say="that access to restricted tools held up: the heading mixes generations and used machines. Nor who controls the added supply", closes_the_gap="manufacturer and controlled status for each entry"),
        dict(quantity="Capability levels r", value="not measured", status="unidentified", model_object="r_1, r_2", can_say="nothing", cannot_say="a level, a rest point or a catch-up term", closes_the_gap="qualified output over eligible demand by grade or node, on a fixed definition"),
        dict(quantity="Restriction intensity u", value="dated rules, no scale", status="unidentified", model_object="u_1, u_2", can_say="when rules changed", cannot_say="by how much access fell", closes_the_gap="applications, approvals, denials and shipped quantities"),
        dict(quantity="Adaptation response beta", value="not estimated", status="unidentified", model_object="beta_1, beta_2", can_say="nothing about its sign", cannot_say="that observed erosion is adaptation",
             closes_the_gap=f"capability at two settled intensities, read to within {float(need):.3f} on a 0-1 scale for a response of .7"),
        dict(quantity="Growth, depreciation and pipeline speed", value="not estimated", status="unidentified", model_object="g, delta, kappa", can_say="nothing", cannot_say="how much erosion is catch-up", closes_the_gap="capability paths before any restriction and after one ends"),
        dict(quantity="Payoff weights and discounting", value="assumed", status="scenario choice", model_object="a, d, k, h, b, q, rho", can_say="nothing", cannot_say="welfare or preference statements", closes_the_gap="no public source identifies them")]
    write("identification_map", table)
    out = dict(classification="empirical_partial_identification", passed=all(r["equal_proportional_change_rejected"] for r in relative if "2026" in r["contrast"].split()[0]), structural_parameters_estimated=0,
               national_forecast_cells_identified=0, sign_of_response_identified=False, relative_retention_primary=[lo, hi], common_factor_identified=False, licensing_effect_identified=False, contrasts=len({r["contrast"] for r in relative}),
               equal_proportional_change_rejected_in=sum(r["equal_proportional_change_rejected"] for r in relative), at_full_unit_rounding=sum(r["still_rejected_at_full_unit"] for r in relative), pairs=len(relative))
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))
    for r in relative:
        print([f"{x:.3f}" if isinstance(x, float) else x for x in r.values()])


if __name__ == "__main__":
    main()
