"""Bound retrospective U.S. mass paths using matched customs support."""
import csv
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from weaponized.rare_earths.import_allocation import OriginMass, china_share_endpoints, mass_endpoints

ROOT = Path(__file__).resolve().parents[1]
DATAWEB = ROOT / "data/processed/dataweb_magnet_trade"
UN = ROOT / "data/processed/magnet_tariff_trade"
OUT = ROOT / "outputs/conditional/rare_earths/import_mass_allocation"
MONTHS = tuple(f"2026{n:02d}" for n in range(1, 8))


def read(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def integer(value):
    num = Decimal(value)
    if num < 0 or num != num.to_integral_value():
        raise ValueError(f"Expected unsigned integer source quantity: {value}")
    return int(num)


def un_data():
    clocks = {r["period"]: r for r in read(UN / "month_admission.csv")}
    if any(clocks[m]["safe_partner_rollup"] != "True" for m in MONTHS):
        raise ValueError("Every overlapping month needs a safe partner rollup")
    observed = {}
    for row in read(UN / "national_tariff_lines.csv"):
        if row["period"] not in MONTHS:
            continue
        key = row["partner_code"], row["period"]
        if key in observed or row["tariff_code"] != "8505110070" or row["current_dataset_visible_by_freeze"] != "True":
            raise ValueError("Duplicate, ineligible or mismatched UN observation")
        observed[key] = integer(row["qty"]), integer(row["fobvalue"])
    return observed, clocks


def check_lp(origins, window, endpoints):
    locations = [(i, m) for i, origin in enumerate(origins) for m in sorted(origin.allowed_months)]
    eq = np.zeros((len(origins), len(locations)))
    for j, (i, _) in enumerate(locations):
        eq[i, j] = 1
    cost = np.array([float(m in window) for _, m in locations])
    for sign, endpoint in zip((1, -1), endpoints):
        fit = linprog(sign * cost, A_eq=eq, b_eq=[o.kilograms for o in origins], method="highs")
        if not fit.success or abs(sign * fit.fun - endpoint) > 1e-6:
            raise ArithmeticError("Closed form and mass-allocation LP disagree")


def main():
    observed, clocks = un_data()
    origins, supports = [], []
    for row in read(DATAWEB / "comtrade_country_reconciliation.csv"):
        if not row["dataweb_mass_kg"] or not integer(row["dataweb_mass_kg"]):
            continue
        kg = integer(row["dataweb_mass_kg"])
        partner = row["partner_code"]
        month_cells = {m: observed.get((partner, m), (0, 0)) for m in MONTHS}
        pieces, fob = (sum(cell[i] for cell in month_cells.values()) for i in range(2))
        matched = pieces > 0 and pieces == integer(row["dataweb_items"]) and fob == integer(row["dataweb_customs_value_usd"])
        months = frozenset(m for m, cell in month_cells.items() if any(cell)) if matched else frozenset(MONTHS)
        origins.append(OriginMass(kg, months, partner == "156"))
        supports.append(dict(country=row["country"], partner_code=partner, dataweb_mass_kg=kg,
                             matched_items_and_fob=matched, allowed_months=";".join(sorted(months)),
                             mass_source_sha256=row["source_sha256"], freeze_eligible=False))
    total = sum(o.kilograms for o in origins)
    if sum(o.recorded_china for o in origins) != 1:
        raise ValueError("Require a single explicit recorded China-origin total")
    source_total = sum(integer(r["mass_kg"]) for r in read(DATAWEB / "country_period.csv")
                       if r["period_end"] == "2026-07-31")
    if total != source_total:
        raise ValueError("The matched lane must preserve all source mass")

    china = [o for o in origins if o.recorded_china]
    other = [o for o in origins if not o.recorded_china]
    windows = [(m, {m}) for m in MONTHS] + [
        ("2026Q1", set(MONTHS[:3])), ("2026Q2", set(MONTHS[3:6])), ("2026JanJul", set(MONTHS)),
    ]
    bounds = []
    for name, months in windows:
        c, n = mass_endpoints(china, months), mass_endpoints(other, months)
        interval = c[0] + n[0], c[1] + n[1]
        lo, hi = china_share_endpoints(c, n)
        check_lp(origins, months, interval)
        bounds.append(dict(window=name, min_total_kg=interval[0], max_total_kg=interval[1],
                           min_china_kg=c[0], max_china_kg=c[1], min_other_kg=n[0], max_other_kg=n[1],
                           min_china_mass_share="" if lo is None else float(lo),
                           max_china_mass_share="" if hi is None else float(hi),
                           latest_un_public_date=max(clocks[m]["info_public_date"] for m in months),
                           freeze_eligible=False, measured_monthly_mass=False))
    non_china = sum(o.kilograms for o in other)
    largest = max((r["dataweb_mass_kg"], r["country"]) for r in supports if r["partner_code"] != "156")
    labels = [("China", non_china), (f"China and {largest[1]}", non_china - largest[0])]
    OUT.mkdir(parents=True, exist_ok=True)
    write("origin_support", supports)
    write("conditional_mass_bounds", bounds)
    write("recorded_origin_removal", [
        dict(window="2026JanJul", excluded_recorded_origins=label, original_basket_kg=total,
             min_china_free_kg=0, max_potentially_eligible_kg=ceiling, max_share_of_basket=ceiling / total)
        for label, ceiling in labels
    ])
    summary = dict(passed=True, positive_origins=len(origins), exact_origin_matches=sum(r["matched_items_and_fob"] for r in supports),
                   ytd_kg=total, analytical_endpoints_validated=2 * len(bounds), direct_import_excluding_china_ceiling_kg=non_china,
                   additional_origin_removed=largest[1], direct_import_two_origin_ceiling_kg=labels[1][1],
                   postfreeze_copy=True, instant_vintage_eligible=False, measured_monthly_kg_series=False,
                   supplier_owner_outage_identified=False, empirical_service_cells_filled=0)
    (OUT / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
