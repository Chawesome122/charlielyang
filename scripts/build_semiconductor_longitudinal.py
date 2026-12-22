"""Verify original ASML EDGAR charts and compute longitudinal accounting bounds offline."""

from collections import Counter
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from PIL import Image

from weaponized.io.original_text import normalize_evidence, verified_original_text
from weaponized.semiconductors.longitudinal import measure, contrast


ROOT = Path(__file__).resolve().parents[1]
MODULE = "semiconductor_longitudinal"
FREEZE = date(2026, 10, 11)
AMOUNT = re.compile(r"Q([1-4])(?:’| 20)(\d{2}) (total system sales|Net system sales) €([\d,.]+) (million|billion)")
MEASURES = ("china_pct", "arfi_pct", "euv_pct", "world_arfi_units", "world_euv_units")


def quarter(i):
    return f"{2022 + i // 4}Q{i % 4 + 1}"


def verified(root, ref):
    path = root / ref["archive_path"]
    payload = path.read_bytes()
    if len(payload) != ref["bytes"] or hashlib.sha256(payload).hexdigest() != ref["sha256"]:
        raise ValueError(f"Original SEC bytes changed for {ref['source_id']}")
    if ref["role"] == "chart":
        with Image.open(io.BytesIO(payload)) as image:
            if image.format != "JPEG":
                raise ValueError("Unexpected source image format")
            image.verify()
        return
    return BeautifulSoup(payload.decode("utf-8"), "html.parser")


def validate_slide(root, sources, i):
    q = quarter(i)
    group = [sources[f"ASML-{q}-{kind}"] for kind in ("index", "exhibit", "chart")]
    index, exhibit, chart = group
    for key in ("accession", "period_end", "info_public_date", "clock_source_url", "filing_accepted_local_edgar"):
        if len({r[key] for r in group}) != 1:
            raise ValueError(f"Cross-file clock or identifier mismatch in {q}")
    period, public = map(date.fromisoformat, (index["period_end"], index["info_public_date"]))
    if not (period < public <= FREEZE) or any(
        r["issuer_quarter"] != q or r["original_at_vintage_bytes_certified"]
        or datetime.fromisoformat(r["retrieved_utc"]).date() < public for r in group
    ):
        raise ValueError(f"Clock error in {q}")
    ix, ex, _ = [verified(root, r) for r in group]
    acc = index["accession"]
    prefix = f'https://www.sec.gov/Archives/edgar/data/937966/{acc.replace("-", "")}/'
    ix_url = prefix + acc + "-index.html"
    text = normalize_evidence(ix.get_text(" ", strip=True))
    if (ix_url != index["source_url"] or ix_url != index["clock_source_url"] or
        any(token not in text for token in ("Form 6-K", f"Accession No. {acc}", f"Period of Report {period}",
                                           f"Filing Date {public} Accepted {index['filing_accepted_local_edgar']}"))):
        raise ValueError(f"EDGAR clock or accession not found in {q}")
    links = {urljoin(ix_url, a["href"].removeprefix("/ix?doc=")): a.find_parent("tr").get_text(" ", strip=True)
             for a in ix.select("table.tableFile tr a[href]")}
    if ("EX-99.2" not in links.get(exhibit["source_url"], "") or chart["exhibit_url"] != exhibit["source_url"]
            or chart["source_url"] not in links):
        raise ValueError(f"Exhibit or chart link failure in {q}")
    imgs = [im for im in ex.find_all("img") if urljoin(prefix, im["src"]) == chart["source_url"]]
    if len(imgs) != 1:
        raise ValueError(f"Chart absent or duplicated in {q}")
    slide = normalize_evidence(imgs[0].parent.get_text(" ", strip=True))
    printed = public.strftime("%B %d, %Y").replace(" 0", " ")
    if ("net system sales breakdown (quarterly)" not in slide.lower()
            or f"Page {chart['slide_number']}{printed}" not in slide
            or chart["region_label"] != "Region (ship to location)"):
        raise ValueError(f"Slide locator, dates or regional definition changed in {q}")
    readings = []
    for j, (kind, amounts) in enumerate(zip(("current", "comparative"), AMOUNT.findall(slide), strict=True)):
        number, year, label, amount, unit = amounts
        observed = f"20{year}Q{number}"
        values = chart[kind]
        if (observed != quarter(i - j) or set(values) != set(MEASURES)
                or any(type(v) is not int or v < 0 for v in values.values())):
            raise ValueError(f"Unexpected observation in {q}")
        scale = 1000 if unit == "billion" else 1
        value = D(amount.replace(",", ""))
        rowscope = "upper" if j == 0 else "lower"
        readings.append(dict(
            quarter=observed, period_end=period if j == 0 else "", info_public_date=public,
            total_eur_m=value * scale, half_step_eur_m=D("0.5").scaleb(value.as_tuple().exponent) * scale,
            amount_label=label, **{k: values[k] for k in MEASURES}, display=kind,
            source_id=chart["source_id"], source_sha256=chart["sha256"], source_url=chart["source_url"],
            locator=f"Exhibit 99.2 slide {chart['slide_number']} {rowscope} row, Region (ship to location), Technology, Sales in lithography units",
            amount_text=f"€{amount} {unit}"))
    return readings


def annual_context(root, sources):
    """Verify retrospective issuer context with the filing's own public clock."""
    index, report = (sources["ASML-FY25-" + kind] for kind in ("index", "report"))
    acc = "0001628280-26-011378"
    prefix = f'https://www.sec.gov/Archives/edgar/data/937966/{acc.replace("-", "")}/'
    clock = prefix + acc + "-index.html"
    for ref, url in ((index, clock), (report, prefix + "asml-20251231.htm")):
        if (ref["source_url"] != url or ref["accession"] != acc or ref["clock_source_url"] != clock
                or ref["period_end"] != "2025-12-31" or ref["info_public_date"] != "2026-02-25"
                or ref["filing_accepted_local_edgar"] != "2026-02-25 06:06:02"
                or ref["original_at_vintage_bytes_certified"]
                or not date.fromisoformat(ref["info_public_date"]) <= FREEZE
                or datetime.fromisoformat(ref["retrieved_utc"]).date() < date.fromisoformat(ref["info_public_date"])):
            raise ValueError("Annual report source or availability clock mismatch")
    ix = verified(root, index)
    header = normalize_evidence(ix.get_text(" ", strip=True))
    if (any(x not in header for x in ("Form 20-F", "Accession No. " + acc, "Period of Report 2025-12-31",
                                      "Filing Date 2026-02-25 Accepted 2026-02-25 06:06:02"))
            or report["source_url"] not in {urljoin(clock, a["href"].removeprefix("/ix?doc="))
                                           for a in ix.select("table.tableFile tr a[href]")}):
        raise ValueError("Annual EDGAR filing index does not admit the report")
    text = normalize_evidence(verified_original_text(root / report["archive_path"], report["sha256"]))
    rows = []
    for key, page, event, clause in (
        ("magnet_preparation", 23, "early 2024",
         "We began preparing for these restrictions in early 2024, with a focus on magnets used in our systems."),
        ("customer_materiality", 23, "as reported in FY2025 filing",
         "To date, no material impact on customers has been observed."),
        ("upgrade_reclassification", 52, "FY2025",
         "We also carried out a significant number of TWINSCAN NXE:3800E field upgrades, which resulted in a "
         "substantial portion of EUV system revenue being shifted to installed base revenue."),
    ):
        start, end = (text.index(f"ASML Annual Report 2025 {n} At a glance") for n in (page, page + 1))
        excerpt = text[start:end]
        if clause not in excerpt or (page == 23 and "China’s Rare Earth Controls" not in excerpt):
            raise ValueError(f"Missing annual report evidence at printed page {page}")
        rows.append(dict(claim_id="ASML-FY25-" + key, source_id=report["source_id"], source_sha256=report["sha256"],
                         source_url=report["source_url"], locator=f"20-F HTML, printed page {page}",
                         event_or_report_period=event, info_public_date=report["info_public_date"],
                         public_clock_source_id=index["source_id"], public_clock_sha256=index["sha256"],
                         evidence_role="issuer_reported_context", quote=clause,
                         original_at_vintage_bytes_certified=False, measured_qualified_flows=False))
    return rows


def reconciles(prior, repeat):
    delta = abs(prior["total_eur_m"] - repeat["total_eur_m"])
    return (prior["quarter"] == repeat["quarter"]
            and prior["info_public_date"] < repeat["info_public_date"]
            and all(prior[k] == repeat[k] for k in MEASURES)
            and delta <= prior["half_step_eur_m"] + repeat["half_step_eur_m"])


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build(root):
    registry = json.loads((root / f"metadata/{MODULE}_sources.json").read_text())
    sources = {r["source_id"]: r for r in registry}
    if len(registry) != 56 or len(sources) != 56:
        raise ValueError("Need each filing index, exhibit and original chart exactly once")
    annual = annual_context(root, sources)
    readings, rows, replay = [], [], []
    for i in range(18):
        current, repeat = validate_slide(root, sources, i)
        if i and not reconciles(rows[-1], repeat):
            raise ValueError(f"Comparative mismatch at {repeat['quarter']}")
        readings.extend((current, repeat))
        rows.append(measure(current))
        filing = current["info_public_date"]
        for origin in (current["period_end"], filing - timedelta(days=1), filing, FREEZE):
            replay.append(dict(quarter=current["quarter"], origin=origin, filing=filing,
                               public_by_filing=origin >= filing, original_at_vintage_bytes_certified=False))
    contrasts = [contrast(a, b, j - i) for i, a in enumerate(rows) for j, b in enumerate(rows) if j > i]
    same_label = [r for r in contrasts if r["common_net_label"]]
    same_season = [r for r in same_label if r["same_fiscal_quarter"]]
    results = dict(
        passed=True, source_files=len(sources), annual_context_claims=len(annual), quarters=len(rows), comparative_rechecks=len(rows) - 1,
        manual_chart_rows=len(readings), pairwise_changes=len(contrasts), public_clock_tests=len(replay),
        first=rows[0]["quarter"], last=rows[-1]["quarter"], cutoff=FREEZE.isoformat(),
        positive_combined_lower_bounds=sum(r["lower_eur_m"] > 0 for r in rows),
        positive_arfi_lower_bounds=sum(r["arfi_lower_eur_m"] > 0 for r in rows),
        positive_euv_lower_bounds=sum(r["euv_lower_eur_m"] > 0 for r in rows),
        net_label_directions=Counter(r["direction"] for r in same_label),
        matching_season_net_label_directions=Counter(r["direction"] for r in same_season),
        matching_season_net_label_stress=Counter(r["stress_direction"] for r in same_season),
        original_at_vintage_bytes_certified=False, usable_access_identified=False,
        policy_effect_identified=False, causal_effect_identified=False, national_substitution_identified=False,
        china_unit_counts_identified=False, statistical_confidence_intervals=False)
    data = root / "data/processed" / MODULE
    data.mkdir(exist_ok=True, parents=True)
    write(data / "annual_context.csv", annual)
    for name, table in zip(("chart_readings", "quarterly_bounds", "pairwise_changes", "vintage_replay"),
                            (readings, rows, contrasts, replay), strict=True):
        write(data / f"{name}.csv", table)
    path = root / f"outputs/diagnostics/{MODULE}_validation.json"
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(results, sort_keys=True, indent=2) + "\n")
    return results


if __name__ == "__main__":
    print(json.dumps(build(ROOT), sort_keys=True))
