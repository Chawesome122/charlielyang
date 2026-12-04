"""Archive-screen the U.S. sintered NdFeB tariff line in UN Comtrade."""

from calendar import monthrange
import csv
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path

from weaponized.io.original_text import verify_original_quote

ROOT = Path(__file__).resolve().parents[1]
MODULE = "magnet_tariff_trade"
FREEZE = date(2026, 10, 11)
START, END = 202401, 202609
COMMODITY = "8505110070"
CHINA = 156
LIMIT = 500


def months():
    return [year * 100 + month for year in range(2024, 2027) for month in range(1, 13)
            if START <= year * 100 + month <= END]


def period_end(period):
    year, month = divmod(period, 100)
    return date(year, month, monthrange(year, month)[1])


def read_original(root, source):
    payload = (root / source["archive_path"]).read_bytes()
    if hashlib.sha256(payload).hexdigest() != source["sha256"]:
        raise ValueError(f"Trade source checksum changed at {source['source_id']}")
    return json.loads(payload, parse_float=Decimal)


def classification_claim(root):
    registry = json.loads((root / "metadata/magnet_demand_sources.json").read_text())
    source = next(row for row in registry if row["source_id"] == "DOC-NDFEB-232-FR")
    quote = "8505.11.0070 Sintered NdFeB magnets"
    if not verify_original_quote(root / source["archive_path"], source["sha256"], quote, 19):
        raise ValueError("Missing national tariff code and product description in the archived Commerce report")
    return dict(claim_id="DOC-HTS-8505110070", source_id=source["source_id"], source_sha256=source["sha256"],
                info_public_date=source["info_public_date"], locator="PDF page 19, Table 5", pdf_page=19,
                quote=quote, national_tariff_code=COMMODITY, product_form="sintered NdFeB magnets")


def envelope(payload):
    data = payload["data"]
    if payload.get("error") or not isinstance(data, list) or payload["count"] != len(data):
        raise ValueError("Invalid UN trade response or inconsistent record count")
    return data


def release_clocks(sources):
    clocks = {}
    for source, payload in sources:
        for row in envelope(payload):
            period = row["period"]
            first, last = row["firstReleased"], row["lastReleased"]
            if (period in clocks or period not in months()
                    or (row["typeCode"], row["freqCode"], row["reporterCode"],
                        row["classificationCode"], row["lengthCmdCode"]) != ("C", "M", 842, "H6", 10)
                    or not row["isOriginalClassification"]
                    or not period_end(period) <= date.fromisoformat(first[:10]) <= date.fromisoformat(last[:10])
                    <= date.fromisoformat(source["retrieved_utc"][:10])):
                raise ValueError(f"Invalid tariff-line availability row at {period}")
            clocks[period] = dict(first_release=first, last_release=last,
                                  release_checksum=row["datasetChecksum"], full_dataset_records=row["totalRecords"],
                                  clock_source_id=source["source_id"], clock_sha256=source["sha256"])
    return clocks


def tariff_rows(period, source, payload, clock, partners):
    data = envelope(payload)
    rows = []
    for ordinal, row in enumerate(data, start=1):
        scope = tuple(row[key] for key in (
            "typeCode", "freqCode", "reporterCode", "period", "refPeriodId", "cmdCode",
            "classificationCode", "flowCode", "partner2Code", "customsCode", "mosCode", "motCode"
        ))
        if scope != ("C", "M", 842, period, period * 100 + 1, COMMODITY, "H6", "M", -1, "-1", "-1", -1):
            raise ValueError(f"Unexpected tariff line scope at {period} row {ordinal}")
        partner = row["partnerCode"]
        reference = partners.get(partner)
        if (not reference or reference["isGroup"] or partner <= 0
                or date.fromisoformat(reference["entryEffectiveDate"][:10]) > period_end(period)):
            raise ValueError(f"Unexpected aggregate or undefined partner at {period} row {ordinal}")
        quantities = {key: row[key] for key in ("qty", "altQty", "netWgt", "grossWgt", "primaryValue", "cifvalue", "fobvalue")}
        if any(value is not None and (not Decimal(value).is_finite() or value < 0) for value in quantities.values()):
            raise ValueError(f"Invalid reported measure at {period} row {ordinal}")
        rows.append(dict(
            period=period, month_end=period_end(period), tariff_code=COMMODITY, partner_code=partner,
            partner_label=reference["PartnerDesc"],
            source_row_number=ordinal, qty_unit_code=row["qtyUnitCode"], alt_qty_unit_code=row["altQtyUnitCode"],
            **quantities, source_id=source["source_id"], source_sha256=source["sha256"],
            archive_retrieved_utc=source["retrieved_utc"], dataset_last_release=clock.get("last_release"),
            dataset_first_release=clock.get("first_release"),
            current_dataset_visible_by_freeze=bool(clock and clock["last_release"][:10] <= FREEZE.isoformat()),
            original_bytes_at_vintage_certified=False,
        ))
    return rows


def ratio(numerator, denominator):
    if numerator is None or not denominator:
        return None
    return (Decimal(numerator) / Decimal(denominator)).quantize(Decimal("0.00000001"))


def full_sum(rows, key):
    values = [row[key] for row in rows]
    return sum(values) if values and all(value is not None for value in values) else None


def monthly_record(period, source, clock, rows):
    partner_keys = [row["partner_code"] for row in rows]
    collision_rows = len(rows) - len(set(partner_keys))
    capped = len(rows) >= LIMIT
    public = clock.get("last_release", "")[:10]
    vintage_ok = bool(public and public <= FREEZE.isoformat())
    comparable = bool(rows and not capped and vintage_ok and not collision_rows)
    native_items = comparable and all(row["qty_unit_code"] == 5 for row in rows)
    weight_complete = comparable and all(row["netWgt"] is not None and row["netWgt"] > 0 for row in rows)
    china_rows = [row for row in rows if row["partner_code"] == CHINA]
    visible_kg_rows = [row for row in rows if row["netWgt"] is not None and row["netWgt"] > 0]
    item_units = full_sum(rows, "qty") if native_items else None
    china_items = full_sum(china_rows, "qty") if native_items else None
    primary_value = full_sum(rows, "primaryValue") if comparable else None
    china_value = full_sum(china_rows, "primaryValue") if comparable else None
    kg = full_sum(rows, "netWgt") if weight_complete else None
    return dict(
        period=period, month_end=period_end(period), data_source_id=source.get("source_id", ""),
        data_sha256=source.get("sha256", ""), clock_source_id=clock.get("clock_source_id", ""),
        clock_sha256=clock.get("clock_sha256", ""), dataset_first_release=clock.get("first_release", ""),
        dataset_last_release=clock.get("last_release", ""), info_public_date=public if vintage_ok else "",
        release_checksum=clock.get("release_checksum"), reported_rows=len(rows), distinct_partners=len(set(partner_keys)),
        unresolved_extra_rows_at_partner_key=collision_rows, response_at_preview_cap=capped,
        rows_with_positive_net_weight=len(visible_kg_rows), rows_with_item_primary_unit=sum(r["qty_unit_code"] == 5 for r in rows),
        data_response_archived=bool(source), eligible_archive_vintage=vintage_ok, safe_partner_rollup=comparable,
        reported_tariff_items=item_units, recorded_china_items=china_items,
        recorded_china_item_share=ratio(china_items, item_units),
        reported_tariff_primary_value_usd=primary_value, recorded_china_primary_value_usd=china_value,
        recorded_china_value_share=ratio(china_value, primary_value),
        reported_tariff_weight_kg=kg,
        recorded_china_weight_kg=full_sum(china_rows, "netWgt") if weight_complete else None,
        grade_identified=False, grade_demand_admitted=False,
    )


def quarterly_records(monthly):
    rows = []
    for index in range(0, len(monthly), 3):
        group = monthly[index:index + 3]
        if len(group) != 3:
            raise ValueError("Incomplete quarter in tariff trade registration")
        last = group[-1]
        period = last["period"]
        item_units = full_sum(group, "reported_tariff_items")
        china_items = full_sum(group, "recorded_china_items")
        value = full_sum(group, "reported_tariff_primary_value_usd")
        china_value = full_sum(group, "recorded_china_primary_value_usd")
        kg = full_sum(group, "reported_tariff_weight_kg")
        complete = all(row["safe_partner_rollup"] for row in group)
        public = max(row["info_public_date"] for row in group) if complete else ""
        rows.append(dict(
            quarter=f"{period // 100}Q{(period % 100) // 3}", quarter_end=last["month_end"],
            complete_partner_rollup=complete, release_safe_months=sum(r["safe_partner_rollup"] for r in group),
            info_public_date=public, complete_rollup_already_public_at_quarter_end=bool(public and public <= str(last["month_end"])),
            reported_tariff_items=item_units, recorded_china_items=china_items,
            recorded_china_item_share=ratio(china_items, item_units),
            reported_tariff_primary_value_usd=value, recorded_china_primary_value_usd=china_value,
            recorded_china_value_share=ratio(china_value, value),
            reported_tariff_weight_kg=kg, grade_demand_admitted=False,
        ))
    return rows


def quarter_yoy(quarterly):
    comparable = {row["quarter"]: row for row in quarterly if row["complete_partner_rollup"]}
    comparisons = []
    for key, curr in comparable.items():
        previous_key = f"{int(key[:4]) - 1}{key[4:]}"
        prev = comparable.get(previous_key)
        if prev is None:
            continue
        result = dict(quarter=key, prior_quarter=previous_key,
                      info_public_date=max(curr["info_public_date"], prev["info_public_date"]))
        for metric, field in (("items", "reported_tariff_items"), ("value", "reported_tariff_primary_value_usd")):
            change = ratio(curr[field], prev[field])
            result[f"reported_{metric}_change_fraction"] = change - 1 if change is not None else None
        for stem in ("item", "value"):
            field = f"recorded_china_{stem}_share"
            values = curr[field], prev[field]
            result[f"recorded_china_{stem}_share_change_pp"] = 100 * (values[0] - values[1]) if None not in values else None
        comparisons.append(result | dict(causal_effect_identified=False))
    return comparisons


def origin_replay(monthly, quarterly):
    origins = {str(row["quarter_end"]) for row in quarterly} | {FREEZE.isoformat()}
    rows = []
    for origin in sorted(origins):
        known = [row for row in monthly if row["info_public_date"] and row["info_public_date"] <= origin]
        rollups = [row for row in known if row["safe_partner_rollup"]]
        periods = [row["period"] for row in rollups]
        rows.append(dict(origin=origin, months_with_reported_release=len(known),
                         months_with_safe_partner_rollup=len(rollups),
                         most_recent_known_rollup=max(periods) if periods else None,
                         complete_quarters_visible=sum(bool(row["info_public_date"]) and row["info_public_date"] <= origin
                                                       for row in quarterly),
                         qualifying_grade_demand_rows=0))
    return rows


def build(root=ROOT):
    sources = json.loads((root / f"metadata/{MODULE}_sources.json").read_text())
    archives = [(source, read_original(root, source)) for source in sources]
    refs = [payload for source, payload in archives if source["role"] == "quantity_dictionary"]
    if len(refs) != 1 or refs[0]["more"]:
        raise ValueError("Expected one complete official UN quantity dictionary")
    codes = {entry["qtyCode"]: entry["qtyDescription"] for entry in refs[0]["results"]}
    if codes.get(5) != "Number of items" or codes.get(8) != "Weight in kilograms":
        raise ValueError("UN item and kilogram unit definitions changed")
    partner_refs = [payload for source, payload in archives if source["role"] == "partner_dictionary"]
    if len(partner_refs) != 1:
        raise ValueError("Expected one official UN trade-partner dictionary")
    partner_rows = partner_refs[0]["results"]
    partners = {row["PartnerCode"]: row for row in partner_rows}
    if len(partners) != len(partner_rows) or partners[CHINA]["PartnerCodeIsoAlpha3"] != "CHN":
        raise ValueError("UN partner reference no longer uniquely identifies China")
    clocks = release_clocks([(source, payload) for source, payload in archives if source["role"] == "availability"])
    raw_sources = {source["period"]: (source, payload) for source, payload in archives if source["role"] == "tariff_line"}
    if (len(raw_sources) != sum(source["role"] == "tariff_line" for source in sources)
            or not set(raw_sources).issubset(months())):
        raise ValueError("Out-of-scope or duplicate monthly tariff source")
    native = []
    monthly = []
    for period in months():
        source, payload = raw_sources.get(period, ({}, {"count": 0, "data": []}))
        clock = clocks.get(period, {})
        rows = tariff_rows(period, source, payload, clock, partners)
        native.extend(rows)
        monthly.append(monthly_record(period, source, clock, rows))
    quarterly = quarterly_records(monthly)
    yoy = quarter_yoy(quarterly)
    replay = origin_replay(monthly, quarterly)
    classification = classification_claim(root)
    out = root / f"data/processed/{MODULE}"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("classification_claims", [classification]), ("national_tariff_lines", native), ("month_admission", monthly),
                       ("quarter_rollups", quarterly), ("quarter_yoy", yoy), ("origin_replay", replay)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    eligible = [row for row in monthly if row["eligible_archive_vintage"] and row["reported_rows"]]
    validation = dict(
        passed=True, information_cutoff=str(FREEZE), registered_months=len(monthly), original_payloads=len(sources),
        raw_rows_checked=len(native), archived_monthly_responses=len(raw_sources), release_clocks_checked=len(clocks),
        eligible_months=len(eligible), months_with_extra_rows_by_partner=sum(bool(row["unresolved_extra_rows_at_partner_key"]) for row in eligible),
        eligible_rows_reporting_positive_weight=sum(row["rows_with_positive_net_weight"] for row in eligible),
        count_rollup_months=sum(row["reported_tariff_items"] is not None for row in monthly),
        weight_rollup_months=sum(row["reported_tariff_weight_kg"] is not None for row in monthly),
        complete_count_quarters=sum(row["reported_tariff_items"] is not None for row in quarterly),
        complete_weight_quarters=sum(row["reported_tariff_weight_kg"] is not None for row in quarterly),
        replay_origins=len(replay), quarter_yoy_comparisons=len(yoy),
        historical_snapshot_checksums_certified=False, product_grade_allocated=False,
        grade_bloc_quarterly_demand_rows_eligible=0, causal_effect_identified=False, empirical_service_identified=False,
    )
    (root / f"outputs/diagnostics/{MODULE}_validation.json").write_text(json.dumps(validation, indent=2) + "\n")
    print(json.dumps(validation, indent=2))
    return validation


if __name__ == "__main__":
    build()
