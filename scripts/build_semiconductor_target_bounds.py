"""Rebuild fixed semiconductor target and issuer disclosure measurements offline."""

import csv
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
import re

from weaponized.io.original_text import normalize_evidence, verified_original_text
from weaponized.semiconductors.target_bounds import DecodePoint, reported_workload_record, unable_to_ship_share


ROOT = Path(__file__).resolve().parents[1]
MODULE = "semiconductor_target_bounds"
FREEZE = date(2026, 10, 11)
PROMPT_TOKENS = 4_096
OUTPUT_TOKENS = 256


def extract_table(source, original):
    version = source["source_id"].rsplit("-", maxsplit=1)[-1].lower()
    page = original.split("\f")[40]
    if not re.search(rf"arXiv:2506\.12708{version}.*{date.fromisoformat(source['info_public_date']):%d %b %Y}",
                     original.split("\f")[0]):
        raise ValueError(f"ArXiv version title-page clock changed: {version}")
    caption = (f"Table {source['decode_table_number']}. The decode throughput of CloudMatrix-Infer "
               "under different TPOT SLOs and prompt/output lengths.")
    if caption not in page or "Throughput per NPU" not in page or "(tokens/s)" not in page:
        raise ValueError(f"Table 4 scope or throughput denominator unavailable: {version}")
    section = page.split(caption, 1)[1].split("We also evaluate", 1)[0]
    regex = r"^\s*(\d+)\s+([\d,]+)\s+([\d,]+)\s+(\d+)\s+(\d+\.\d+)\s+([\d,]+)\s*$"
    rows = []
    for line in section.splitlines():
        match = re.fullmatch(regex, line)
        if match is None:
            continue
        target, prompt, output, batch, achieved, speed = match.groups()
        values = [int(token.replace(",", "")) for token in (target, prompt, output, batch, speed)]
        point = DecodePoint(*values[:4], Decimal(achieved), values[4])
        if not 0 < point.achieved_ms < point.target_ms or min(values) <= 0:
            raise ValueError("A reported configuration does not satisfy its registered target")
        rows.append((point, normalize_evidence(line)))
    if len(rows) != 5 or len({point for point, _ in rows}) != len(rows):
        raise ValueError(f"Expected five distinct Table 4 observations: {version}")
    return rows


def claim(source, measure, locator, quote, pdf_page=None):
    return dict(
        claim_id=f"{source['source_id']}:{measure}", source_id=source["source_id"],
        source_sha256=source["sha256"], archive_path=source["archive_path"], source_url=source["source_url"],
        info_public_date=source["info_public_date"], eligible_from_date=source["eligible_from_date"],
        clock_source_url=source["clock_source_url"], locator=locator, pdf_page=pdf_page, quote=quote,
        original_at_vintage_bytes_certified=False,
    )


def extract_memory(cloud_v2, cloud_v3):
    page = normalize_evidence(cloud_v2.split("\f")[10])
    pattern = (
        r"The Ascend 910C package integrates eight memory stacks \(16 GB each\), providing a total of "
        r"(\d+ GB) of on-package memory \(64 GB per die\)\. The package delivers up to "
        r"(\d+\.\d+ TB/s) of aggregate memory bandwidth"
    )
    found = re.search(pattern, page)
    if found is None or any(token in normalize_evidence(cloud_v3) for token in found.groups()):
        raise ValueError("Expected a v2-only Ascend 910C printed package specification")
    return ((Decimal(found[1].split()[0]), found[1] + " of on-package memory"),
            (Decimal(found[2].split()[0]), found[2] + " of aggregate memory bandwidth"))


def extract_nvidia(cfo_text, edgar_text, source, clock):
    text = normalize_evidence(cfo_text)
    edgar = normalize_evidence(edgar_text)
    filing_date = source["info_public_date"]
    clock_fragments = (
        f"Filing Date {filing_date} Accepted {clock['filing_accepted_local_edgar']}",
        "EX-99.2 q1fy26cfocommentary.htm EX-99.2",
    )
    if any(fragment not in edgar for fragment in clock_fragments):
        raise ValueError("EDGAR filing clock or exhibit locator failed")
    patterns = (
        r"Sales of our H20 products were \$(\d+\.\d+) billion for the first quarter of fiscal 2026",
        r"We were unable to ship an additional \$(\d+\.\d+) billion of H20 revenue in the first quarter",
    )
    values = []
    for pattern in patterns:
        match = re.search(pattern, text)
        if match is None or len(re.findall(pattern, text)) != 1:
            raise ValueError("An expected exact issuer amount occurs fewer or more than once")
        values.append((Decimal(match[1]), match[0]))
    if "Three Months Ended April 27, January 26, April 28, 2025 2025 2024" not in text:
        raise ValueError("FY2026 Q1 quarter-end clock changed")
    return values


def save_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def decimal_percent(ratio):
    return (100 * ratio).quantize(Decimal("0.000001"))


def result(result_id, target_id, measurement_kind, unit, estimate, info_date, claim_ids,
           interpretation, lower=None, upper=None, tpot_threshold_ms=None):
    return dict(
        result_id=result_id, target_id=target_id, measurement_kind=measurement_kind,
        unit=unit, estimate=estimate, lower=lower, upper=upper, tpot_threshold_ms=tpot_threshold_ms,
        eligible_from_date=info_date, source_claim_ids="|".join(claim_ids), interpretation=interpretation,
        national_substitution_identified=False, policy_effect_identified=False,
    )


def replay_results(results, origins):
    for day in origins:
        day_string = day.isoformat()
        for row in results:
            yield dict(
                origin=day_string, result_id=row["result_id"], eligible_from_date=row["eligible_from_date"],
                visible=day_string >= row["eligible_from_date"],
                validation_scope="public_version_registration_without_exact_vintage_certification",
            )


def build(root):
    sources = json.loads((root / f"metadata/{MODULE}_sources.json").read_text(encoding="utf-8"))
    registry = {source["source_id"]: source for source in sources}
    if len(registry) != 4:
        raise ValueError("Expected two paper versions and two linked SEC originals")
    originals = {}
    for sid, source in registry.items():
        info = date.fromisoformat(source["info_public_date"])
        eligible = date.fromisoformat(source["eligible_from_date"])
        if not info <= eligible <= FREEZE:
            raise ValueError(f"Inadmissible historical source clock: {sid}")
        originals[sid] = verified_original_text(root / source["archive_path"], source["sha256"])

    v2, v3 = "HW-CLOUDMATRIX-V2", "HW-CLOUDMATRIX-V3"
    paper_rows = {sid: extract_table(registry[sid], originals[sid]) for sid in (v2, v3)}
    if [p for p, _ in paper_rows[v2]] != [p for p, _ in paper_rows[v3]]:
        raise ValueError("Printed benchmark rows differ across paper versions")

    claims, observations, link_ids = [], [], {}
    for sid, rows in paper_rows.items():
        for point, quote in rows:
            key = f"decode_{point.prompt_tokens}_{point.output_tokens}_{point.target_ms}ms"
            table = registry[sid]["decode_table_number"]
            link = claim(registry[sid], key, f"PDF page 41; Table {table}; CloudMatrix-Infer decode throughput", quote, 41)
            link_ids[sid, point.target_ms, point.prompt_tokens, point.output_tokens] = link["claim_id"]
            claims.append(link)
            observations.append(dict(
                claim_id=link["claim_id"], source_id=sid, info_public_date=link["info_public_date"],
                eligible_from_date=link["eligible_from_date"], benchmark_date_observed=False,
                model="DeepSeek-R1", platform="CloudMatrix-Infer", target_ms=point.target_ms,
                prompt_tokens=point.prompt_tokens, output_tokens=point.output_tokens, batch_size=point.batch_size,
                achieved_ms=point.achieved_ms, tokens_per_second_per_npu=point.tokens_per_second_per_npu,
                independent_workload_replication=False, domestic_route_and_equipment_origin_verified=False,
            ))

    target_id = "cloudmatrix384_deepseek_r1_decode_4096_256"
    points = [point for point, _ in paper_rows[v3]]
    caps = (15, 30, 50)
    records = {cap: reported_workload_record(points, PROMPT_TOKENS, OUTPUT_TOKENS, cap) for cap in caps}
    observed = [record.tokens_per_second_per_npu for record in records.values()]
    if any(record.target_ms != cap for cap, record in records.items()) or observed != sorted(set(observed)):
        raise ValueError("Expected separate registered frontier points at each latency cap")
    results = []
    latest = registry[v3]["eligible_from_date"]
    for cap, value in zip(caps, observed, strict=True):
        results.append(result(
            f"decode_below_{cap}ms", target_id, "maximum_among_reported_configurations",
            "output_tokens_per_second_per_NPU", value, latest,
            [link_ids[v3, cap, PROMPT_TOKENS, OUTPUT_TOKENS]],
            "reported feasible operating point, attainable throughput ceiling unknown",
            lower=value, tpot_threshold_ms=cap,
        ))
    for cap, value in zip(caps[:2], observed[:2], strict=True):
        results.append(result(
            f"decode_{cap}ms_share_of_50ms", target_id, "within_workload_frontier_ratio",
            "percent", decimal_percent(Decimal(value) / observed[-1]), latest,
            [link_ids[v3, cap, PROMPT_TOKENS, OUTPUT_TOKENS], link_ids[v3, 50, PROMPT_TOKENS, OUTPUT_TOKENS]],
            "share of reported sub-50ms throughput at the stricter reported threshold",
            tpot_threshold_ms=cap,
        ))

    for field, unit, (value, quote) in zip(
        ("package_memory", "package_memory_bandwidth"), ("GB_per_package", "TB_per_second_per_package"),
        extract_memory(originals[v2], originals[v3]), strict=True,
    ):
        link = claim(registry[v2], field, "PDF page 11; Section 2.2; Memory; Ascend 910C package", quote, 11)
        claims.append(link)
        results.append(result(
            field, "ascend_910c_package_huawei_preprint_v2", "author_reported_v2_nameplate", unit,
            value, link["eligible_from_date"], [link["claim_id"]],
            "package nameplate parameter stated in v2 only, with its package denominator",
        ))

    cfo, edgar = "NVDA-H20-CFO-Q1FY26", "SEC-NVDA-2025-05-28-8K-INDEX"
    sales, unable = extract_nvidia(originals[cfo], originals[edgar], registry[cfo], registry[edgar])
    h20_target = "nvidia_h20_fy2026q1_cfo_pool"
    h20_keys = []
    for measure, (value, quote), interpretation in (
        ("h20_sales", sales, "sales recorded for the period"),
        ("h20_unable_to_ship", unable, "additional H20 revenue the issuer said it was unable to ship in the quarter"),
    ):
        link = claim(registry[cfo], measure, "Exhibit 99.2; first-quarter fiscal 2026 CFO commentary; H20", quote)
        claims.append(link)
        h20_keys.append(link["claim_id"])
        results.append(result(measure, h20_target, "issuer_reported_displayed_dollars", "USD_billion", value,
                              link["eligible_from_date"], [link["claim_id"]], interpretation))
    midpoint, lower, upper = map(decimal_percent, unable_to_ship_share(sales[0], unable[0], Decimal(".05")))
    results.append(result(
        "h20_unable_to_ship_share", h20_target, "conditional_disclosure_arithmetic", "percent", midpoint,
        registry[cfo]["eligible_from_date"], h20_keys,
        "displayed share of the specified issuer-dollar pool, with nearest-USD 0.1bn sensitivity",
        lower=lower, upper=upper,
    ))

    out = root / f"data/processed/{MODULE}"
    out.mkdir(parents=True, exist_ok=True)
    origins = (date(2025, 5, 27), date(2025, 5, 28), date(2025, 6, 29), date(2025, 6, 30), FREEZE)
    replay = list(replay_results(results, origins))
    counts = [sum(row["visible"] for row in replay if row["origin"] == day.isoformat()) for day in origins]
    if counts != [0, 3, 3, 10, 10]:
        raise ValueError("Fixed target results entered an information set at the wrong date")
    for path, rows in (("claims", claims), ("decode_observations", observations), ("results", results),
                       ("vintage_replay", replay)):
        save_csv(out / f"{path}.csv", rows)
    diagnostics = dict(
        passed=True, information_freeze=FREEZE.isoformat(), verified_archives=len(originals), source_claims=len(claims),
        matched_decode_rows_across_versions=len(paper_rows[v3]), v2_nameplate_values_not_repeated_in_v3=2,
        results=len(results), vintage_replay_rows=len(replay),
        independently_repeated_workload=False, population_qualified_chip_supply_identified=False,
        h20_units_and_location_identified=False, national_substitution_identified=False, causal_effect_identified=False,
    )
    path = root / f"outputs/diagnostics/{MODULE}_validation.json"
    path.write_text(json.dumps(diagnostics, indent=2) + "\n", encoding="utf-8")
    return diagnostics


if __name__ == "__main__":
    print(json.dumps(build(ROOT), indent=2))
