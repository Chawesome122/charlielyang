"""Validate the USITC export and reconcile it with the frozen UN tariff-line panel."""

import csv
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MODULE = "dataweb_magnet_trade"
FREEZE = "2026-10-11"
HTS = "8505110070"
PERIODS = {
    "2024": ("2024-01-01", "2024-12-31"),
    "2025": ("2025-01-01", "2025-12-31"),
    "January_to_july_year_2026": ("2026-01-01", "2026-07-31"),
}
MEASURES = {
    "General First Unit of Quantity": ("items", "number"),
    "General Second Unit of Quantity": ("mass_kg", "kilograms"),
    "General Customs Value": ("customs_value_usd", "Value for: number"),
}
FIELDS = [field for field, _ in MEASURES.values()]
DESCRIPTION = ("SINTERED NEODYMIUM-IRON-BORON PERMANENT MAGNETS AND ARTICLES "
               "INTENDED TO BECOME PERMANENT MAGNETS AFTER MAGNETIZATION")
PARTNER_NAMES = {
    "Czechia (Czech Republic)": "Czechia", "Dominican Republic": "Dominican Rep.", "France": "Metropolitan France",
    "Hong Kong": "China, Hong Kong SAR", "Norway": "Norway, excluding Svalbard and Jan Mayen",
    "South Korea": "Rep. of Korea", "Taiwan": "Taiwan, Province of China", "Turkey": "Türkiye", "Vietnam": "Viet Nam",
}
AXES = {
    3: "General Imports", 4: "HTS Items",
    6: "General First Unit of Quantity, General Second Unit of Quantity, General Customs Value",
    7: "1", 8: "Specific Date Range", 9: "01/2024", 10: "07/2026", 11: "Annual",
    13: "Use All Countries", 14: "", 15: "Break Out Countries", 17: "Select Individual Commodities",
    18: HTS, 19: "10", 20: "Break Out Commodities", 21: "YES", 23: "Use All Programs", 24: "Aggregate CSC",
    26: "Use All Provision Codes", 27: "Aggregate RPCODE", 29: "Use All Districts", 30: "",
    31: "Aggregate District", 33: "COUNTRY, HTS10 & DESCRIPTION", 34: "Countries",
}


def integer(token):
    value = Decimal(token.replace(",", ""))
    if not value.is_finite() or value < 0 or value != value.to_integral():
        raise ValueError(f"Unexpected nonnegative integral source cell: {token}")
    return int(value)


def original(root, source):
    path = root / source["archive_path"]
    content = path.read_bytes()
    if len(content) != source["bytes"] or sha256(content).hexdigest() != source["sha256"]:
        raise ValueError(f"Archive digest differs: {source['source_id']}")
    return path


def rows(sheet, strings):
    for row in sheet.findall(".//{*}sheetData/{*}row"):
        cells = {}
        for cell in row.findall("{*}c"):
            if cell.find("{*}f") is not None:
                raise ValueError("Formula encountered in DataWeb export")
            coord = cell.attrib["r"]
            column = coord.rstrip("0123456789")
            token = cell.findtext("{*}v", default="")
            kind = cell.attrib.get("t")
            if kind == "inlineStr":
                token = "".join(t.text or "" for t in cell.findall(".//{*}t"))
            elif kind == "s":
                token = strings[int(token)]
            if column in cells:
                raise ValueError(f"Duplicate worksheet cell: {coord}")
            cells[column] = token
        yield int(row.attrib["r"]), cells


def read_workbook(path, source, partners):
    with ZipFile(path) as archive:
        book = ET.fromstring(archive.read("xl/workbook.xml"))
        sheets = [sheet.attrib["name"] for sheet in book.findall(".//{*}sheet")]
        if sheets != ["Query Parameters", "Query Results"]:
            raise ValueError(f"Unexpected workbook sheets: {sheets}")
        core = ET.fromstring(archive.read("docProps/core.xml"))
        created = core.findtext("{*}created")
        if created != source["workbook_created_utc"] or created[:10] <= FREEZE:
            raise ValueError("Workbook custody and retrospective eligibility must be checked")
        shared = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        strings = ["".join(t.text or "" for t in n.findall(".//{*}t")) for n in shared]
        q_sheet, data_sheet = (ET.fromstring(archive.read(f"xl/worksheets/sheet{k}.xml")) for k in (1, 2))
    q_rows, d_rows = (list(rows(s, strings)) for s in (q_sheet, data_sheet))
    if [s.find("{*}dimension").attrib["ref"] for s in (q_sheet, data_sheet)] != ["A1:B34", "A1:K149"]:
        raise ValueError("Unexpected worksheet dimensions")
    axes = dict(q_rows)
    if any(axes[i].get("B", "") != val for i, val in AXES.items()):
        raise ValueError("Query dimensions differ from the registered annual USITC scope")
    downloaded = (datetime(1899, 12, 30) + timedelta(days=float(axes[1]["B"]))).replace(microsecond=0).isoformat()
    if downloaded != source["printed_download_timestamp_local"]:
        raise ValueError("Excel download timestamp differs from registration")
    key = dict(source_id=source["source_id"], source_sha256=source["sha256"])
    params = [dict(sheet="Query Parameters", row=i, label=c["A"], native_value=c.get("B", ""), **key)
              for i, c in q_rows]
    cube, native, totals = {}, [], {}
    headers = dict(zip("ABCDE", ["Data Type", "Country", "HTS Number", "Description", "Quantity Description"]))
    headers.update(zip("FGH", PERIODS))
    flags = dict(zip("IJK", (f"{k}_Suppressed" for k in PERIODS)))
    for i, c in d_rows:
        if c.get("A") == "Data Type":
            required = headers | flags if i in (1, 51) else headers
            if c != required:
                raise ValueError(f"Invalid table header at row {i}")
            continue
        if c.get("A", "").strip() == "Total:":
            if totals:
                raise ValueError("Multiple reported totals")
            totals = {period: integer(c[col]) for period, col in zip(PERIODS, "FGH")}
            continue
        if not any(c.values()):
            continue
        measure, country = c.get("A"), c.get("B")
        field, unit = MEASURES[measure]
        code = partners[PARTNER_NAMES.get(country, country)]
        if c.get("C") != HTS or c.get("D") != DESCRIPTION or c.get("E") != unit:
            raise ValueError(f"Unexpected tariff line or unit at row {i}")
        for period, col, flag_col in zip(PERIODS, "FGH", "IJK"):
            value = integer(c[col])
            flag = integer(c[flag_col]) if field != "customs_value_usd" else None
            if flag or (field == "customs_value_usd" and c.get(flag_col, "")):
                raise ValueError(f"Suppressed value or unexpected valuation flag at row {i}")
            values = cube.setdefault((period, country), {})
            if field in values:
                raise ValueError(f"Duplicate country-period-measure key at row {i}")
            values[field] = value
            native.append(dict(sheet="Query Results", cell=f"{col}{i}", period=period, country=country,
                               partner_code=code, measure=measure, native_unit_label=unit, native_value=c[col],
                               suppression_cell=f"{flag_col}{i}" if flag is not None else "", suppression=flag, **key))
    panel = []
    for period, (start, end) in PERIODS.items():
        for p, country in sorted(cube):
            if p != period:
                continue
            vals = cube[p, country]
            if vals.keys() != set(FIELDS):
                raise ValueError(f"Incomplete USITC set for {country} in {p}")
            panel.append(dict(period=period, period_start=start, period_end=end, country=country,
                              partner_code=partners[PARTNER_NAMES.get(country, country)], **vals,
                              usd_per_kg=vals["customs_value_usd"] / vals["mass_kg"] if vals["mass_kg"] else None,
                              **key, eligible_at_freeze=False))
        if sum(r["customs_value_usd"] for r in panel if r["period"] == period) != totals[period]:
            raise ValueError(f"Reported customs total does not reconcile for {period}")
    if len(panel) != 141 or len(native) != 423 or len({row['partner_code'] for row in panel}) != 47:
        raise ValueError("Unexpected country or amount dimension in supplied export")
    return params, native, panel


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, data):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def trade_aggregates(panel):
    series = []
    for period, (start, end) in PERIODS.items():
        group = [r for r in panel if r["period"] == period]
        china = next(r for r in group if r["partner_code"] == 156)
        total = {key: sum(r[key] for r in group) for key in FIELDS}
        kg, value = total["mass_kg"], total["customs_value_usd"]
        other = max((r for r in group if r["partner_code"] != 156), key=lambda r: r["mass_kg"])
        series.append(dict(period=period, period_start=start, period_end=end, **total,
                           recorded_china_mass_kg=china["mass_kg"], recorded_china_mass_share=china["mass_kg"] / kg,
                           recorded_china_item_share=china["items"] / total["items"],
                           recorded_china_customs_value_share=china["customs_value_usd"] / value,
                           mass_hhi=sum((r["mass_kg"] / kg) ** 2 for r in group),
                           nominal_usd_per_kg=value / kg, china_nominal_usd_per_kg=china["customs_value_usd"] / china["mass_kg"],
                           other_nominal_usd_per_kg=(value - china["customs_value_usd"]) / (kg - china["mass_kg"]),
                           positive_weight_origins=sum(r["mass_kg"] > 0 for r in group),
                           largest_mass_country=china["country"], largest_mass_kg=china["mass_kg"],
                           largest_other_origin=other["country"], largest_other_origin_kg=other["mass_kg"],
                           historic_mass_admitted=False))
    before, after, _ = series
    keys = (*FIELDS, "recorded_china_mass_share", "mass_hhi", "nominal_usd_per_kg")
    annual = [dict(metric=key, earlier_period=before["period"], later_period=after["period"],
                   earlier_value=before[key], later_value=after[key], change=after[key] - before[key],
                   proportional_change=after[key] / before[key] - 1, causal_interpretation=False) for key in keys]
    return series, annual


def monthly_reconciliation(root, panel):
    prior = root / "data/processed/magnet_tariff_trade"
    months = {str(202600 + m) for m in range(1, 8)}
    admission = {r["period"]: r for r in read_csv(prior / "month_admission.csv") if r["period"] in months}
    if set(admission) != months or any(r["safe_partner_rollup"] != "True" for r in admission.values()):
        raise ValueError("Expected seven unique, available monthly partner rollups")
    overlap = [r for r in read_csv(prior / "national_tariff_lines.csv") if r["period"] in months]
    if (len({(r["period"], r["partner_code"]) for r in overlap}) != len(overlap)
            or any(r["current_dataset_visible_by_freeze"] != "True" or r["qty_unit_code"] != "5" or r["tariff_code"] != HTS for r in overlap)):
        raise ValueError("Monthly UN support fails source scope or key checks")
    if any(Decimal(r["netWgt"] or "0") > 0 for r in overlap):
        raise ValueError("New positive UN weights require independent re-evaluation")
    complete = PERIODS[next(reversed(PERIODS))][1]
    countries = []
    current = [r for r in panel if r["period_end"] == complete]
    if any(integer(r["partner_code"]) not in {c["partner_code"] for c in current} for r in overlap):
        raise ValueError("A monthly UN origin is absent from the DataWeb export")
    for row in current:
        matched = [r for r in overlap if int(r["partner_code"]) == row["partner_code"]]
        qty, fob, cif = (sum(integer(r[key]) for r in matched) for key in ("qty", "fobvalue", "cifvalue"))
        countries.append(dict(period=row["period"], country=row["country"], partner_code=row["partner_code"],
                              dataweb_items=row["items"], dataweb_mass_kg=row["mass_kg"],
                              dataweb_customs_value_usd=row["customs_value_usd"], un_items=qty,
                              un_customs_candidate_fob_usd=fob, un_primary_cif_usd=cif,
                              matched_items_and_fob=bool(matched and qty == row["items"] and fob == row["customs_value_usd"]),
                              un_partner_rows=len(matched), source_id=row["source_id"], source_sha256=row["source_sha256"]))
    present = [r for r in countries if r["un_partner_rows"]]
    if any(r["dataweb_items"] or r["dataweb_mass_kg"] or r["dataweb_customs_value_usd"]
           for r in countries if not r["un_partner_rows"]):
        raise ValueError("A positive DataWeb origin has no monthly UN rows")
    if any(not r["matched_items_and_fob"] for r in present):
        raise ValueError("An active country fails the exact bilateral match")
    totals = {key: sum(r[key] for r in countries) for key in ("dataweb_items", "dataweb_mass_kg",
              "dataweb_customs_value_usd", "un_items", "un_customs_candidate_fob_usd", "un_primary_cif_usd")}
    latest = max(r["info_public_date"] for r in admission.values())
    aggregate = [dict(period_start="2026-01-01", period_end=complete, **totals, monthly_coverage=7,
                      un_records=len(overlap), comparable_un_bilateral_rows=len(present),
                      exact_bilateral_matches=sum(r["matched_items_and_fob"] for r in present),
                      un_positive_weight_records=0, un_latest_public_date=latest,
                      un_cif_minus_dataweb_customs_usd=totals["un_primary_cif_usd"] - totals["dataweb_customs_value_usd"],
                      historical_mass_admitted=False)]
    return countries, aggregate


def annual_reconciliation(sources, series, panel):
    clocks = sources["un_annual_release_metadata"][0]
    availability = json.loads(clocks[1].read_text())
    if availability.get("error") or availability["count"] != 2:
        raise ValueError("Incomplete annual UN availability evidence")
    clock = {r["period"]: r for r in availability["data"]}
    annual, bilateral = [], []
    for source, path in sources["un_annual_tariff_preview"]:
        year = source["year"]
        c = clock[year]
        if (c["freqCode"], c["reporterCode"], c["lengthCmdCode"], c["classificationCode"]) != ("A", 842, 10, "H6"):
            raise ValueError(f"Unexpected annual public clock scope in {year}")
        envelope = json.loads(path.read_text(), parse_float=Decimal)
        records = envelope["data"]
        if envelope.get("error") or not records or envelope["count"] != len(records):
            raise ValueError(f"Bad annual UN response in {year}")
        if any(tuple(r[k] for k in ("typeCode", "freqCode", "period", "reporterCode", "classificationCode",
                                    "cmdCode", "flowCode", "partner2Code", "customsCode", "mosCode", "motCode"))
               != ("C", "A", year, 842, "H6", HTS, "M", -1, "-1", "-1", -1)
               or r["partnerCode"] <= 0 or r["qtyUnitCode"] != 5 for r in records):
            raise ValueError(f"Unexpected annual tariff-line scope in {year}")
        keys = {r["partnerCode"] for r in records}
        distinct = len(keys) == len(records)
        released = c["lastReleased"][:10] <= FREEZE
        admitted = distinct and released and len(records) < 500
        counts, value = (sum(integer(str(r[k])) for r in records) if admitted else None for k in ("qty", "fobvalue"))
        compare = next(r for r in series if r["period"] == str(year))
        if admitted:
            partner_dataweb = {r["partner_code"]: r for r in panel if r["period"] == str(year)}
            if not keys <= partner_dataweb.keys():
                raise ValueError("Annual UN partner rows need new country review")
            for r in sorted(records, key=lambda row: row["partnerCode"]):
                dataweb = partner_dataweb[r["partnerCode"]]
                qty, fob = (integer(str(r[k])) for k in ("qty", "fobvalue"))
                weight = integer(str(r["netWgt"])) if r["netWgt"] else None
                bilateral.append(dict(year=year, country=dataweb["country"], partner_code=r["partnerCode"],
                                      un_items=qty, dataweb_items=dataweb["items"], item_difference=qty - dataweb["items"],
                                      un_fob=fob, dataweb_customs_value=dataweb["customs_value_usd"],
                                      fob_minus_customs=fob - dataweb["customs_value_usd"],
                                      un_reported_positive_net_weight_kg=weight, dataweb_kg=dataweb["mass_kg"],
                                      weight_difference_given_positive_un=weight - dataweb["mass_kg"] if weight is not None else None,
                                      un_annual_sha256=source["sha256"], dataweb_sha256=dataweb["source_sha256"]))
            if any(r["items"] or r["mass_kg"] or r["customs_value_usd"]
                   for code, r in partner_dataweb.items() if code not in keys):
                raise ValueError("Positive DataWeb origins need explicit annual unmatched flags")
        annual.append(dict(year=year, source_id=source["source_id"], sha256=source["sha256"],
                           clock_source_id=clocks[0]["source_id"], clock_source_sha256=clocks[0]["sha256"],
                           first_release=c["firstReleased"], latest_release=c["lastReleased"], un_rows=len(records),
                           un_distinct_partner_keys=len(keys), un_repeated_projected_partner_keys=len(records) - len(keys),
                           un_positive_weight_rows=sum((r["netWgt"] or 0) > 0 for r in records),
                           un_item_and_fob_rollup_admitted=admitted, un_items=counts, un_fob_usd=value,
                           un_minus_dataweb_items=counts - compare["items"] if admitted else None,
                           un_minus_dataweb_fob_usd=value - compare["customs_value_usd"] if admitted else None,
                           complete_un_mass_admitted=False, same_historical_revision_verified=False))
    return annual, bilateral


def build(root=ROOT):
    metadata = json.loads((root / f"metadata/{MODULE}_sources.json").read_text())
    sources = {}
    for row in metadata:
        sources.setdefault(row["source_role"], []).append((row, original(root, row)))
    registry = json.loads((root / "metadata/magnet_tariff_trade_sources.json").read_text())
    partner_src = next(r for r in registry if r["role"] == "partner_dictionary")
    payload = (root / partner_src["archive_path"]).read_bytes()
    if sha256(payload).hexdigest() != partner_src["sha256"]:
        raise ValueError("UN partner dictionary archive changed")
    # Switzerland has two printed labels. Code 757 includes Liechtenstein; the
    # prior monthly archive confirms code 756 for this exact paired export.
    partners = {row["PartnerDesc"]: row["PartnerCode"] for row in json.loads(payload)["results"]
                if not row["isGroup"] and row["PartnerCode"] > 0 and row["PartnerCode"] != 757}
    source, book = sources["user_supplied_export"][0]
    params, native, panel = read_workbook(book, source, partners)
    rollups, change = trade_aggregates(panel)
    countries, overlap = monthly_reconciliation(root, panel)
    annual, annual_countries = annual_reconciliation(sources, rollups, panel)
    admission = [dict(period=r["period"], event_period_start=r["period_start"], event_period_end=r["period_end"],
                      official_underlying_weight_release=None, historic_edition_verified=False,
                      workbook_created_utc=source["workbook_created_utc"], created_after_freeze=True,
                      dataweb_export_printed_download_local=source["printed_download_timestamp_local"],
                      eligible_at_freeze=False, monthly_kg_identified=False, quarterly_kg_identified=False,
                      reason="annual_or_ytd_current_extract_without_preserved_historical_weight_vintage") for r in rollups]
    tables = dict(query_parameters=params, native_cells=native, country_period=panel, period_rollups=rollups,
                  annual_change=change, comtrade_reconciliation=overlap, comtrade_country_reconciliation=countries,
                  vintage_admission=admission, comtrade_annual_screen=annual,
                  comtrade_annual_country_reconciliation=annual_countries)
    output = root / f"data/processed/{MODULE}"
    output.mkdir(parents=True, exist_ok=True)
    for name, data in tables.items():
        write_csv(output / f"{name}.csv", data)
    diagnostic = dict(passed=True, native_granularity="Annual", source_sha256=source["sha256"],
                      archived_sources=len(metadata), workbook_created_utc=source["workbook_created_utc"],
                      download_timestamp_as_printed_local=source["printed_download_timestamp_local"],
                      periods=len(rollups), countries=len({r["country"] for r in panel}), native_amount_rows=len(native),
                      country_period_rows=len(panel), checked_query_axes=len(AXES), printed_customs_totals_exact=len(rollups),
                      exact_un_complete_window_items_and_fob=1, exact_un_bilateral_matches=overlap[0]["exact_bilateral_matches"],
                      comparable_un_bilateral_rows=overlap[0]["comparable_un_bilateral_rows"], screened_un_annual_previews=len(annual),
                      compared_2025_un_origins=len(annual_countries),
                      mismatched_2025_un_origins=sum(r["item_difference"] != 0 or r["fob_minus_customs"] != 0 for r in annual_countries),
                      certified_pre_freeze_workbook_periods=0, monthly_kg_rows=0, quarterly_kg_rows=0, event_window_kg_rows=0,
                      grade_demand_admitted_rows=0, buyer_qualified_route_admitted_rows=0, causal_effect_identified=False)
    (root / f"outputs/diagnostics/{MODULE}_validation.json").write_text(json.dumps(diagnostic, indent=2) + "\n")
    return diagnostic


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
