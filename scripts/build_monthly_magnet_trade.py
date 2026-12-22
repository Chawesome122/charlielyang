"""Admit the supplied retrospective USITC monthly workbook and reconcile its measures."""

from calendar import monthrange
from collections import defaultdict
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from build_dataweb_magnet_trade import (
    AXES, DESCRIPTION, FIELDS, FREEZE, HTS, MEASURES, PERIODS, integer, original, read_csv, write_csv,
)
from weaponized.io.ooxml import Workbook

ROOT = Path(__file__).resolve().parents[1]
MODULE = "monthly_magnet_trade"
MONTHS = tuple(f"{y}-{m:02}" for y in range(2024, 2027) for m in range(1, 13)
               if (y, m) <= (2026, 7))
CHINA = 156
HONG_KONG = 344


def month_end(month):
    year, m = map(int, month.split("-"))
    return date(year, m, monthrange(year, m)[1]).isoformat()


def period_key(month):
    year, m = map(int, month.split("-"))
    return f"{year}Q{(m - 1) // 3 + 1}"


def read_monthly(path, source, partner_codes):
    """Read exact native values. Blanks, suppressed values and duplicate keys fail admission."""
    workbook = Workbook(path)
    if tuple(sheet.name for sheet in workbook.sheets) != ("Query Parameters", "Query Results") or workbook.external_parts:
        raise ValueError("Unexpected monthly workbook structure or external links")
    if workbook.properties.get("created") != source["workbook_created_utc"] or source["workbook_created_utc"][:10] <= FREEZE:
        raise ValueError("Monthly workbook custody clock mismatch")
    with ZipFile(path) as archive:
        date1904 = ET.fromstring(archive.read("xl/workbook.xml")).find("{*}workbookPr").get("date1904")
        application = ET.fromstring(archive.read("docProps/app.xml")).findtext("{*}Application")
        if (date1904 != "false" or source["workbook_date1904"] or application != source["workbook_application"]
                or workbook.properties["creator"] != source["workbook_creator"]
                or any(s.state != "visible" for s in workbook.sheets)):
            raise ValueError("Unexpected workbook calendar, creator, application or visibility")
        for sheet, expected in zip(workbook.sheets, ("A1:B34", "A1:I2180")):
            xml = ET.fromstring(archive.read(sheet.path))
            if xml.find("{*}dimension").get("ref") != expected or xml.find(".//{*}f") is not None:
                raise ValueError(f"Unexpected dimensions or formulas on {sheet.name}")
    qrows = list(workbook.rows("Query Parameters"))
    axes = dict(qrows)
    if len(qrows) != 34 or any(axes[i].get("B", "") != val for i, val in (AXES | {11: "Monthly"}).items()):
        raise ValueError("Query is not the requested monthly general-import scope")
    downloaded = datetime(1899, 12, 30) + timedelta(days=float(axes[1]["B"]))
    if downloaded.isoformat() != source["printed_download_timestamp_local"]:
        raise ValueError("Printed monthly download date differs from custody record")
    provenance = dict(source_id=source["source_id"], source_sha256=source["sha256"])
    params = [dict(sheet="Query Parameters", row=i, label=c["A"], native_value=c.get("B", ""), **provenance)
              for i, c in qrows]
    header = dict(zip("ABCDEFG", ("Data Type", "Country", "Year", "Month", "HTS Number", "Description", "Quantity Description")))
    active, value_total = None, None
    cube, native, headers = {}, [], []
    for i, cell in workbook.rows("Query Results"):
        if cell["A"] == "Data Type":
            active = cell["H"]
            field, _ = MEASURES[active]
            expected = header | {"H": active} | ({"I": "Suppressed"} if field != "customs_value_usd" else {})
            if cell != expected:
                raise ValueError(f"Monthly table header differs at Query Results row {i}")
            headers.append(active)
            continue
        if cell["A"].strip() == "Total:":
            if (value_total is not None or set(cell) != {"A", "H"} or active != source["printed_grand_total_measure"]
                    or f"Query Results!H{i}" != source["printed_grand_total_cell"]):
                raise ValueError("Unexpected monthly printed total")
            value_total = integer(cell["H"])
            continue
        if cell["A"] != active or value_total is not None:
            raise ValueError(f"Monthly measure does not match current section at row {i}")
        measure, country = cell["A"], cell["B"]
        field, units = MEASURES[measure]
        month = f"{integer(cell['C']):04}-{integer(cell['D']):02}"
        if month not in MONTHS or (cell["E"], cell["F"], cell["G"]) != (HTS, DESCRIPTION, units):
            raise ValueError(f"Unexpected native month, tariff, description, or quantity units at row {i}")
        suppression = integer(cell["I"]) if field != "customs_value_usd" else None
        if suppression or (suppression is None and "I" in cell):
            raise ValueError(f"Suppressed or unexpectedly flagged monthly value at row {i}")
        value = integer(cell["H"])
        record = cube.setdefault((month, country), {})
        if field in record:
            raise ValueError(f"Duplicate monthly country-measure at row {i}")
        record[field] = (value, f"H{i}")
        native.append(dict(sheet="Query Results", row=i, month=month, country=country, partner_code=partner_codes[country],
                           tariff_code=HTS, measure=measure, native_unit_label=units, amount_cell=f"H{i}",
                           native_value=cell["H"], suppression_cell=f"I{i}" if suppression is not None else "",
                           suppression_indicator=suppression, **provenance))
    if headers != list(MEASURES) or value_total is None:
        raise ValueError("Monthly workbook lacks the full registered measures and value total")
    panel = []
    for (month, country), record in sorted(cube.items()):
        if set(record) != set(FIELDS):
            raise ValueError(f"Missing recorded measure for {country} in {month}")
        items, kg, value = (record[key][0] for key in FIELDS)
        panel.append(dict(month=month, country=country, partner_code=partner_codes[country],
                          items=items, mass_kg=kg, customs_value_usd=value,
                          usd_per_kg=value / kg if kg else None, eligible_at_freeze=False, **provenance,
                          item_cell=record["items"][1], mass_cell=record["mass_kg"][1], value_cell=record["customs_value_usd"][1]))
    if (len(panel), len(native), len({row['country'] for row in panel}), len({row['month'] for row in panel})) != (724, 2172, 47, 31):
        raise ValueError("Admitted monthly coverage differs from the supplied original")
    if len({(r["month"], r["partner_code"]) for r in panel}) != len(panel):
        raise ValueError("Mapped country codes duplicate a monthly observation")
    if sum(row["customs_value_usd"] for row in panel) != value_total:
        raise ValueError("Monthly workbook grand total does not reconcile")
    return params, native, panel, value_total


def totals(group):
    return {key: sum(r[key] for r in group) for key in FIELDS}


def divide(a, b):
    return a / b if b else None


def rollups(panel, group_key, period_field):
    buckets = defaultdict(list)
    for row in panel:
        buckets[group_key(row["month"])].append(row)
    detail, rows = {}, []
    for period, group in sorted(buckets.items()):
        months = sorted({r["month"] for r in group})
        countries = defaultdict(list)
        for r in group:
            countries[r["partner_code"]].append(r)
        origins = {code: dict(country=data[0]["country"], **totals(data)) for code, data in countries.items()}
        detail[period] = origins
        values = totals(group)
        kg = values["mass_kg"]
        china = totals(countries[CHINA])
        other = values["mass_kg"] - china["mass_kg"]
        hk = origins.get(HONG_KONG, {}).get("mass_kg", 0)
        next_code, next_origin = max(((k, v) for k, v in origins.items() if k != CHINA),
                                     key=lambda pair: (pair[1]["mass_kg"], -pair[0]))
        hhi = sum(origin["mass_kg"] ** 2 for origin in origins.values()) / kg ** 2
        hhi_other = sum(origin["mass_kg"] ** 2 for code, origin in origins.items() if code != CHINA) / other ** 2
        rows.append(dict(**{period_field: period}, month_start=months[0] + "-01", month_end=month_end(months[-1]),
                         months_observed=len(months), quarter_complete=period_field == "quarter" and len(months) == 3,
                         **values, china_mass_kg=china["mass_kg"], china_mass_share=china["mass_kg"] / kg,
                         nonchina_mass_kg=other, china_items=china["items"], china_customs_value_usd=china["customs_value_usd"],
                         hong_kong_mass_kg=hk, largest_nonchina_partner=next_origin["country"], largest_nonchina_partner_code=next_code,
                         largest_nonchina_mass_kg=next_origin["mass_kg"], mass_hhi=hhi, effective_origins=1 / hhi,
                         within_nonchina_hhi=hhi_other, within_nonchina_effective_origins=1 / hhi_other,
                         positive_mass_origins=sum(r["mass_kg"] > 0 for r in origins.values()),
                         usd_per_kg=values["customs_value_usd"] / kg, grams_per_item=1000 * divide(kg, values["items"]),
                         eligible_at_freeze=False))
    return rows, detail


def reconcile_prior(panel, prior):
    comparisons, observed = [], defaultdict(list)
    for r in panel:
        observed[r["country"], r["month"][:4]].append(r)
    expected = {(r["country"], r["period"][:4] if r["period"].isdigit() else "2026") for r in prior}
    if set(observed) - expected or len(expected) != len(prior):
        raise ValueError("Monthly source has a country/year absent from the comparison registry")
    for r in prior:
        year = r["period"] if r["period"].isdigit() else "2026"
        group = observed[r["country"], year]
        values = totals(group)
        diff = {f"{key}_difference": values[key] - integer(r[key]) for key in FIELDS}
        comparisons.append(dict(country=r["country"], partner_code=r["partner_code"], old_period=r["period"],
                                represented_months=len(group), **{f"monthly_{k}": v for k, v in values.items()},
                                **{f"old_{k}": integer(r[k]) for k in FIELDS}, **diff, exact_match=not any(diff.values()),
                                old_source_sha256=r["source_sha256"]))
    return comparisons


def reconcile_national(monthly, prior):
    """Check totals of broken-out countries against the previous export rollup."""
    rows = []
    if {r["period"] for r in prior} != set(PERIODS) or len(prior) != len(PERIODS):
        raise ValueError("Prior national comparison period mismatch")
    for r in prior:
        start, end = PERIODS[r["period"]]
        group = [m for m in monthly if start <= m["month_start"] <= end]
        values = totals(group)
        changes = {f"{k}_difference": values[k] - integer(r[k]) for k in FIELDS}
        china = sum(m["china_mass_kg"] for m in group)
        changes["china_mass_kg_difference"] = china - integer(r["recorded_china_mass_kg"])
        rows.append(dict(period=r["period"], start=start, end=end, months=len(group), **values,
                         china_mass_kg=china, **changes, exact_match=not any(changes.values()),
                         independent_national_monthly_series=False))
    return rows


def reconciliation_un(root, monthly, month_origins):
    prior = root / "data/processed/magnet_tariff_trade"
    admission = {r["period"]: r for r in read_csv(prior / "month_admission.csv")}
    lines = defaultdict(list)
    for r in read_csv(prior / "national_tariff_lines.csv"):
        lines[r["period"]].append(r)
    months, origins = [], []
    for r in monthly:
        month = r["month"]
        code = month.replace("-", "")
        admit = admission[code]
        data = lines[code]
        safe = admit["safe_partner_rollup"] == "True"
        un_items = un_fob = un_cif = un_kg = exact_bilateral = bilateral_count = None
        positive_weight = sum(Decimal(item["netWgt"] or 0) > 0 for item in data)
        if safe:
            keys = [integer(item["partner_code"]) for item in data]
            if len(keys) != len(set(keys)) or any(item["qty_unit_code"] != "5" or item["tariff_code"] != HTS for item in data):
                raise ValueError(f"Admitted UN month {month} failed scope or uniqueness")
            partners = dict(zip(keys, data))
            un_items, un_fob, un_cif = (sum(integer(item[key]) for item in data) for key in ("qty", "fobvalue", "cifvalue"))
            if (un_items != integer(admit["reported_tariff_items"])
                    or un_cif != integer(admit["reported_tariff_primary_value_usd"])
                    or integer(partners[CHINA]["qty"]) != integer(admit["recorded_china_items"])):
                raise ValueError(f"Prior UN item/value rollup mismatch in {month}")
            if positive_weight == len(data):
                un_kg = sum(Decimal(item["netWgt"]) for item in data)
            bilateral_count = exact_bilateral = 0
            for partner in sorted(set(partners) | set(month_origins[month])):
                un = partners.get(partner, {})
                current = month_origins[month].get(partner, {})
                item_difference = current.get("items", 0) - integer(un.get("qty") or "0")
                fob_difference = current.get("customs_value_usd", 0) - integer(un.get("fobvalue") or "0")
                bilateral = bool(un and current)
                bilateral_count += bilateral
                exact_bilateral += bilateral and not item_difference and not fob_difference
                origins.append(dict(month=month, partner_code=partner, present_both=bilateral,
                                    dataweb_items=current.get("items"), dataweb_kg=current.get("mass_kg"),
                                    dataweb_customs_usd=current.get("customs_value_usd"),
                                    un_items=un.get("qty"), un_net_weight_kg=un.get("netWgt"), un_fob_usd=un.get("fobvalue"),
                                    item_difference=item_difference, customs_minus_un_fob_usd=fob_difference,
                                    positive_weight_in_un=bool(un and Decimal(un["netWgt"] or 0) > 0)))
        months.append(dict(month=month, comparable_un_partner_rollup=safe, un_raw_rows=len(data),
                           un_preview_cap=admit["response_at_preview_cap"], un_data_sha256=admit["data_sha256"],
                           un_clock_sha256=admit["clock_sha256"],
                           un_unresolved_extra_partner_keys=admit["unresolved_extra_rows_at_partner_key"],
                           un_positive_weight_rows=positive_weight, un_net_weight_complete_by_positive_rows=un_kg,
                           dataweb_items=r["items"], dataweb_kg=r["mass_kg"], dataweb_customs_value_usd=r["customs_value_usd"],
                           un_items=un_items, un_fob=un_fob, un_cif=un_cif, item_difference=r["items"] - un_items if safe else None,
                           customs_minus_un_fob_usd=r["customs_value_usd"] - un_fob if safe else None,
                           un_cif_minus_dataweb_customs_usd=un_cif - r["customs_value_usd"] if safe else None,
                           both_source_origin_rows=bilateral_count, exact_bilateral_items_and_fob=exact_bilateral,
                           un_dataset_first_release=admit["dataset_first_release"], un_dataset_latest_release=admit["dataset_last_release"],
                           un_release_not_a_dataweb_weight_clock=True))
    return months, origins


def paired_yoy(monthly, quarters):
    comparisons = []
    for period_field, series in (("month", monthly), ("quarter", quarters)):
        indexed = {r[period_field]: r for r in series}
        for r in series:
            key = r[period_field]
            earlier = indexed.get(f"{int(key[:4]) - 1}{key[4:]}")
            if earlier is None or r["months_observed"] != earlier["months_observed"]:
                continue
            q0, q1 = earlier["mass_kg"], r["mass_kg"]
            v0, v1 = earlier["customs_value_usd"], r["customs_value_usd"]
            p0, p1 = Fraction(v0, q0), Fraction(v1, q1)
            by_mass = (q1 - q0) * (p1 + p0) / 2
            by_unit_value = (p1 - p0) * (q1 + q0) / 2
            if by_mass + by_unit_value != v1 - v0:
                raise ArithmeticError("Exact symmetric nominal value decomposition failed")
            comparisons.append(dict(period_kind=period_field, current_period=key, earlier_period=earlier[period_field],
                                    earlier_mass_kg=q0, current_mass_kg=q1, mass_change_kg=q1 - q0, mass_change_fraction=q1 / q0 - 1,
                                    item_change_fraction=r["items"] / earlier["items"] - 1,
                                    earlier_customs_usd=v0, current_customs_usd=v1, value_change_usd=v1 - v0,
                                    earlier_usd_per_kg=float(p0), current_usd_per_kg=float(p1),
                                    nominal_value_change_from_mass_usd=float(by_mass),
                                    nominal_value_change_from_unit_value_usd=float(by_unit_value),
                                    china_mass_change_kg=r["china_mass_kg"] - earlier["china_mass_kg"],
                                    nonchina_mass_change_kg=r["nonchina_mass_kg"] - earlier["nonchina_mass_kg"],
                                    china_mass_share_change_pp=100 * (r["china_mass_share"] - earlier["china_mass_share"]),
                                    mass_hhi_change=r["mass_hhi"] - earlier["mass_hhi"]))
    return comparisons


def origin_exposure(monthly, quarters, origins_per_month, origins_per_quarter):
    measures = []
    for field, rows, origins_by_period in (("month", monthly, origins_per_month), ("quarter", quarters, origins_per_quarter)):
        for row in rows:
            origins = origins_by_period[row[field]]
            for label, excluded_codes in (("china", {CHINA}), ("china_and_hong_kong", {CHINA, HONG_KONG})):
                remaining = [(code, r) for code, r in origins.items() if code not in excluded_codes]
                eligible = sum(r["mass_kg"] for _, r in remaining)
                largest_code, largest = max(remaining, key=lambda pair: (pair[1]["mass_kg"], -pair[0]))
                after = eligible - largest["mass_kg"]
                for fraction in (Fraction(1, 2), Fraction(3, 4), Fraction(1)):
                    measures.append(dict(period_kind=field, period=row[field], excluded_group=label,
                                         assumed_qualified_independent_fraction=float(fraction), fixed_recorded_basket_kg=row["mass_kg"],
                                         residual_recorded_mass_kg=eligible, removed_additional_origin=largest["country"],
                                         removed_additional_origin_code=largest_code, removed_additional_origin_kg=largest["mass_kg"],
                                         after_additional_origin_mass_kg=after,
                                         maximum_eligible_share_of_basket=float(fraction * eligible / row["mass_kg"]),
                                         maximum_eligible_share_after_additional_origin=float(fraction * after / row["mass_kg"]),
                                         empirical_qualified_independence_identified=False))
    return measures


def origin_shares(monthly, quarters, monthly_origins, quarterly_origins):
    """Keep recorded-origin shares and exact same-window mass changes explicit."""
    rows = []
    for field, series, origins in (("month", monthly, monthly_origins), ("quarter", quarters, quarterly_origins)):
        by_period = {row[field]: row for row in series}
        for row in series:
            period = row[field]
            prior_period = f"{int(period[:4]) - 1}{period[4:]}"
            prior_row = by_period.get(prior_period)
            compare = prior_row and row["months_observed"] == prior_row["months_observed"]
            current = origins[period]
            prior = origins[prior_period] if compare else {}
            for code in sorted(set(current) | set(prior)):
                present, earlier = current.get(code, {}), prior.get(code, {})
                kg = present.get("mass_kg", 0)
                share = kg / row["mass_kg"]
                earlier_kg = earlier.get("mass_kg", 0) if compare else None
                earlier_share = earlier_kg / prior_row["mass_kg"] if compare else None
                rows.append(dict(period_kind=field, period=period, partner_code=code,
                                 country=present.get("country") or earlier["country"],
                                 observed_reporting_row=bool(present), mass_kg=kg, share_total_mass=share,
                                 share_nonchina_mass=kg / row["nonchina_mass_kg"] if code != CHINA else None,
                                 prior_comparable_period=prior_period if compare else None,
                                 mass_kg_prior_comparable_period=earlier_kg,
                                 mass_kg_change=kg-earlier_kg if compare else None,
                                 share_total_mass_change_pp=100*(share-earlier_share) if compare else None))
    return rows


def exclusion_sensitivity(quarterly_origins, month_origins, windows):
    """Check influence on year-over-year shares by varying one alternative origin's weight.

    For China C, residual origins A and one origin G, the sign of the change in
    C / (C + A + xG) is the sign of C1*A0 - C0*A1 + x*(C1*G0 - C0*G1).
    Vary the same x in both periods. This is a leverage diagnostic, not a mass correction.
    """
    pairs = []
    complete = {q for q in quarterly_origins if sum(period_key(m) == q for m in month_origins) == 3}
    for key, current in quarterly_origins.items():
        prior = f"{int(key[:4])-1}{key[4:]}"
        if key in complete and prior in complete:
            pairs.append((key, prior, current, quarterly_origins[prior]))

    def window_sum(months):
        countries = defaultdict(list)
        for m in months.split(";"):
            for code, row in month_origins[m].items():
                countries[code].append(row)
        return {code: dict(country=rows[0]["country"], **totals(rows)) for code, rows in countries.items()}

    for w in windows:
        if w["measured_months"] == 3:
            pairs.append((w["months"], w["previous_year_months"],
                          window_sum(w["months"]), window_sum(w["previous_year_months"])))
    rows = []
    for period, prior, current, previous in pairs:
        p0, p1 = previous[CHINA]["mass_kg"], current[CHINA]["mass_kg"]
        q0, q1 = totals(previous.values())["mass_kg"], totals(current.values())["mass_kg"]
        for code in sorted((set(current) | set(previous)) - {CHINA}):
            g0 = previous.get(code, {}).get("mass_kg", 0)
            g1 = current.get(code, {}).get("mass_kg", 0)
            a0, a1 = q0-p0-g0, q1-p1-g1
            intercept, slope = p1*a0-p0*a1, p1*g0-p0*g1
            x = Fraction(-intercept, slope) if slope else None
            rows.append(dict(current_period=period, earlier_period=prior, excluded_partner_code=code,
                             excluded_origin=(current.get(code) or previous[code])["country"],
                             excluded_earlier_kg=g0, excluded_current_kg=g1,
                             remaining_nonchina_earlier_kg=a0, remaining_nonchina_current_kg=a1,
                             remaining_nonchina_yoy=a1/a0-1, total_yoy_after_exclusion=(q1-g1)/(q0-g0)-1,
                             all_origin_share_change_pp=100*(p1/q1-p0/q0),
                             china_share_change_pp_after_exclusion=100*(p1/(q1-g1)-p0/(q0-g0)),
                             sign_reverses_after_exclusion=intercept * (intercept+slope) < 0,
                             share_tie_common_retention=float(x) if x is not None and 0 <= x <= 1 else None))
    return rows


def timing(root, monthly, un, trade_order):
    """Calendar-aligned descriptive contrasts. No effect is estimated from the event month."""
    import numpy as np

    phases = read_csv(root / "data/processed/china_ree_legal/phases.csv")
    phase = {r["phase_id"]: r for r in phases}
    april = phase["MOFCOM-2025-18:full"]
    october = phase["MOFCOM-2025-57:full"]
    if (april["printed_effective_date"], october["info_public_date"], october["suspension_start"]) != (
            "2025-04-04", "2025-10-09", "2025-11-07"):
        raise ValueError("Legal event clocks changed. Re-adjudicate timing design before comparing the series.")
    events = [
        ("mofcom_no18_effective", april["printed_effective_date"], april["source_id"],
         "effective_licensing_selected_medium_heavy_items; tariff_line_not_grade_matched"),
        ("mofcom_october_announcement", october["info_public_date"], october["source_id"],
         "announced_expansion_selected_delayed_phases_suspended_before_effect"),
        ("mofcom_october_package_suspension", october["suspension_start"], october["suspension_claim_id"],
         "selected_october_phases_suspended; april_license_requirements_separate"),
    ]
    trade = {r["month"]: r for r in monthly}
    un_clock = {row["month"]: row["un_dataset_latest_release"] for row in un}
    windows, event_rows = [], []
    for name, stamp, source, scope in events:
        position = MONTHS.index(stamp[:7])
        for j in range(max(0, position - 3), min(position + 5, len(MONTHS))):
            month = MONTHS[j]
            row = trade[month]
            past = trade.get(f"{int(month[:4]) - 1}{month[4:]}")
            event_rows.append(dict(event=name, event_date=stamp, legal_reference=source, legal_scope=scope,
                                   month=month, relative_month=j-position, event_month_is_mixed_timing=j == position,
                                   china_mass_kg=row["china_mass_kg"], all_origin_mass_kg=row["mass_kg"],
                                   nonchina_mass_kg=row["nonchina_mass_kg"], china_mass_share=row["china_mass_share"],
                                   same_month_prior_china_mass_kg=past["china_mass_kg"] if past else None,
                                   same_month_prior_all_origin_mass_kg=past["mass_kg"] if past else None,
                                   same_month_china_yoy=divide(row["china_mass_kg"], past["china_mass_kg"]) - 1 if past else None,
                                   same_month_total_yoy=divide(row["mass_kg"], past["mass_kg"]) - 1 if past else None,
                                   un_comparator_latest_release=un_clock[month], causal_effect_identified=False))
        for side in (-1, 1):
            for width in (1, 3):
                indices = range(position-width, position) if side == -1 else range(position+1, position+width+1)
                selected = [MONTHS[j] for j in indices if 0 <= j < len(MONTHS)]
                earlier = [f"{int(month[:4])-1}{month[4:]}" for month in selected]
                if len(selected) != width or not all(month in trade for month in earlier):
                    continue
                sums = {key: sum(trade[month][key] for month in selected) for key in ("china_mass_kg", "nonchina_mass_kg", "mass_kg")}
                prior = {key: sum(trade[month][key] for month in earlier) for key in sums}
                windows.append(dict(event=name, window_side="pre" if side == -1 else "post", measured_months=width,
                                    months=";".join(selected), previous_year_months=";".join(earlier),
                                    china_mass_kg=sums["china_mass_kg"], nonchina_mass_kg=sums["nonchina_mass_kg"], total_mass_kg=sums["mass_kg"],
                                    prior_china_mass_kg=prior["china_mass_kg"], prior_nonchina_mass_kg=prior["nonchina_mass_kg"], prior_total_mass_kg=prior["mass_kg"],
                                    china_mass_yoy=sums["china_mass_kg"]/prior["china_mass_kg"]-1,
                                    nonchina_mass_yoy=sums["nonchina_mass_kg"]/prior["nonchina_mass_kg"]-1,
                                    total_mass_yoy=sums["mass_kg"]/prior["mass_kg"]-1, event_month_excluded=True,
                                    same_month_seasonality_control_only=True, causal_effect_identified=False))
    n = len(MONTHS)
    t = np.arange(n)
    base = MONTHS.index("2025-04")
    season = (np.array([int(m[5:]) for m in MONTHS])[:, None] == np.arange(2, 13)).astype(int)
    design = np.column_stack([np.ones(n), t, season, t >= base, np.maximum(t-base, 0)])
    rank = int(np.linalg.matrix_rank(design))
    tests = [
        dict(design="single_series_segmented_monthly", observations=n, pre_april_2025_months=base, post_april_2025_months=n-base,
             calendar_seasonality="intercept and 11 month effects plus time, level break, slope break",
             design_columns=design.shape[1], design_rank=rank, algebraic_residual_df=n-rank, untreated_comparison_series=False,
             concurrent_trade_event=trade_order["executive_order_number"], concurrent_signing_date=trade_order["signing_date"],
             design_disposition="no causal fit; one earlier seasonal cycle, unknown anticipation and shipping lags, contemporaneous U.S. tariff shift, subsequent licensing changes"),
        dict(design="year_over_year_china_and_other_origins", observations=n-12, pre_april_2025_months=base-12,
             post_april_2025_months=n-base, calendar_seasonality="matched calendar months",
             design_columns=None, design_rank=None, algebraic_residual_df=None, untreated_comparison_series=False,
             concurrent_trade_event=trade_order["executive_order_number"], concurrent_signing_date=trade_order["signing_date"],
             design_disposition="descriptive only; alternative origins can respond to diversion and shared policy, three pre-event paired months, 2026 compares to post-event base"),
    ]
    return event_rows, windows, tests


def build(root=ROOT):
    metadata = json.loads((root / f"metadata/{MODULE}_sources.json").read_text())
    source, concurrent = metadata
    path = original(root, source)
    order = json.loads(original(root, concurrent).read_text())
    if (order["executive_order_number"], order["signing_date"], order["publication_date"]) != ("14257", "2025-04-02", concurrent["info_public_date"]):
        raise ValueError("Unexpected contemporaneous trade policy clock")
    prior = read_csv(root / "data/processed/dataweb_magnet_trade/country_period.csv")
    partners = {r["country"]: integer(r["partner_code"]) for r in prior}
    if any(partners[r["country"]] != integer(r["partner_code"]) for r in prior):
        raise ValueError("Legacy country coding changes across periods")
    params, native, panel, printed = read_monthly(path, source, partners)
    monthly, month_origins = rollups(panel, lambda m: m, "month")
    quarterly, quarter_origins = rollups(panel, period_key, "quarter")
    reconcile = reconcile_prior(panel, prior)
    national = reconcile_national(monthly, read_csv(root / "data/processed/dataweb_magnet_trade/period_rollups.csv"))
    if not all(row["exact_match"] for row in reconcile + national):
        raise ValueError("Monthly and earlier DataWeb exports diverge. Reassess vintages and attribution.")
    un, un_origins = reconciliation_un(root, monthly, month_origins)
    yoy = paired_yoy(monthly, quarterly)
    exposure = origin_exposure(monthly, quarterly, month_origins, quarter_origins)
    shares = origin_shares(monthly, quarterly, month_origins, quarter_origins)
    events, policy_windows, design = timing(root, monthly, un, order)
    influence = exclusion_sensitivity(quarter_origins, month_origins, policy_windows)
    vintage = [dict(month=r["month"], observed_month_end=r["month_end"], workbook_created_utc=source["workbook_created_utc"],
                    underlying_usitc_first_public_date=None, underlying_usitc_exact_revision_verified=False,
                    un_first_release_items_and_value_comparator=old["un_dataset_first_release"],
                    un_latest_release_items_and_value_comparator=old["un_dataset_latest_release"],
                    un_national_items_and_fob_match=old["comparable_un_partner_rollup"] and not old["item_difference"] and not old["customs_minus_un_fob_usd"],
                    historical_usitc_monthly_mass_admitted=False,
                    reason="official underlying monthly weight edition and revision clock unverified; later workbook contents describe earlier observations")
               for r, old in zip(monthly, un, strict=True)]
    tables = dict(query_parameters=params, native_rows=native, country_month=panel, monthly_rollups=monthly, quarterly_rollups=quarterly,
                  annual_reconciliation=reconcile, national_reconciliation=national, un_monthly_reconciliation=un, un_origin_reconciliation=un_origins,
                  yoy_comparisons=yoy, origin_exposure=exposure, origin_shares=shares, event_timing=events, policy_windows=policy_windows,
                  origin_exclusion_sensitivity=influence, design_screen=design, vintage_admission=vintage)
    folder = root / f"data/processed/{MODULE}"
    folder.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        write_csv(folder / f"{name}.csv", rows)
    admitted = {r["month"] for r in vintage if r["historical_usitc_monthly_mass_admitted"]}
    historical = [r for r in panel if r["month"] in admitted and r["eligible_at_freeze"]]
    with (folder / "historical_country_month.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(panel[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(historical)
    exact = [r for r in un if r["comparable_un_partner_rollup"] and not r["item_difference"] and not r["customs_minus_un_fob_usd"]]
    report = dict(passed=True, native_granularity="Monthly", source_sha256=source["sha256"],
                  months=len(monthly), quarters_complete=sum(r["quarter_complete"] for r in quarterly),
                  quarters_partial=sum(not r["quarter_complete"] for r in quarterly), country_month_rows=len(panel),
                  countries=len({r["country"] for r in panel}), native_amount_rows=len(native), nonzero_suppression_flags=0,
                  quantity_suppression_flags=sum(r["suppression_indicator"] is not None for r in native),
                  national_printed_customs_grand_total_usd=printed, annual_or_ytd_exact_country_matches=sum(r["exact_match"] for r in reconcile),
                  annual_or_ytd_country_comparisons=len(reconcile), annual_or_ytd_periods_compared=len(PERIODS),
                  national_period_totals_tied=sum(r["exact_match"] for r in national), printed_monthly_national_totals=0,
                  zero_value_mass_and_count_rows=sum(not any(r[k] for k in FIELDS) for r in panel),
                  safe_un_months=sum(r["comparable_un_partner_rollup"] for r in un), exact_un_national_items_and_fob_months=len(exact),
                  exact_un_national_items_and_fob_month_keys=[r["month"] for r in exact],
                  exact_un_national_weight_months=sum(r["un_net_weight_complete_by_positive_rows"] == r["dataweb_kg"] for r in un),
                  observed_monthly_yoy_pairs=sum(r["period_kind"] == "month" for r in yoy),
                  observed_quarterly_yoy_pairs=sum(r["period_kind"] == "quarter" for r in yoy),
                  china_exclusion_or_n_minus_1_recorded_origin_scenarios=len(exposure),
                  q2_2025_single_other_origin_sign_reversals=[r["excluded_origin"] for r in influence
                                                             if r["current_period"] == "2025Q2" and r["sign_reverses_after_exclusion"]],
                  historical_usitc_monthly_mass_admitted_rows=len(historical), causal_timing_effect_identified=False,
                  eligible_grade_demand_rows=0, qualified_supply_routes_identified=False, empirical_service_cells_filled=0)
    (root / f"outputs/diagnostics/{MODULE}_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
