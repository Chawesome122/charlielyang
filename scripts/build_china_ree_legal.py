"""Build source-bound No.18 codes, October branches and the No.70 suspension."""

import csv
import hashlib
import json
from pathlib import Path

import pandas as pd

from weaponized.rare_earths.china_ree_legal import (
    catalog_rows,
    no18_buckets,
    notice_clock,
    notice_paragraphs,
    paragraph_claims,
    phase_rows,
    replay_phases,
    verified_html,
)

ROOT = Path(__file__).resolve().parents[1]


def build(root=ROOT):
    book = json.loads((root / "codebooks/china_ree_legal.json").read_text())
    with (root / "metadata/china_ree_legal_sources.csv").open(newline="") as stream:
        entries = list(csv.DictReader(stream))
    sources = {row["source_id"]: row for row in entries}
    if len(sources) != len(entries) or len(sources) != len(book["notices"]) + 2:
        raise ValueError("Broken MOFCOM original snapshot registry")
    index_source = sources[book["index_source_id"]]
    index = verified_html(root, index_source)
    claims, clocks = [], []
    by_number = {}
    for spec in book["notices"]:
        source = sources[spec["source_id"]]
        page = verified_html(root, source)
        clock = notice_clock(page, index, spec, source, index_source, book["freeze"])
        paragraphs = notice_paragraphs(page)
        common = dict(source, notice_number=spec["notice_number"], native_title=spec["native_title"],
                      info_public_date=clock["info_public_date"])
        claims.extend(paragraph_claims(paragraphs, spec["clauses"], common))
        clocks.append(dict(common, **{k: v for k, v in clock.items() if k != "info_public_date"}))
        by_number[spec["notice_number"]] = common, page, paragraphs, clock

    common_18, _, paragraphs_18, _ = by_number[18]
    buckets, magnets = no18_buckets(paragraphs_18, book["no18_elements"], common_18)
    common_91, page_91, _, clock_91 = by_number[91]
    catalog_source = sources[book["catalog_source_id"]]
    attempts = (root / "metadata/china_ree_legal_acquisitions.jsonl").read_text().splitlines()
    redirects = [row for row in map(json.loads, attempts)
                 if row.get("http_status") == 200 and row.get("sha256") == catalog_source["source_sha256"]
                 and row.get("final_url") == catalog_source["source_url"]]
    if len(redirects) != 1:
        raise ValueError("Catalog archive lacks a unique logged attachment redirect")
    catalog_source = catalog_source | {"linked_request_url": redirects[0]["requested_url"]}
    catalog = catalog_rows(root, catalog_source, page_91, common_91,
                           clock_91, book["catalog_link_title"], book["catalog_pdf_pages"])
    phases = phase_rows(book["notices"], claims)
    replay = replay_phases(phases, book["phase_origins"], book["freeze"])
    at_freeze = [row for row in replay if row["origin"] == book["freeze"]]
    expected_statuses = {
        "operative_under_selected_instruments": 2,
        "suspended_before_scheduled_effect": 5,
        "suspended_after_effect": 2,
    }
    if {k: sum(row["status"] == k for row in at_freeze) for k in expected_statuses} != expected_statuses:
        raise ValueError("Unexpected selected-law status breakdown at freeze")

    output = root / "data/processed/china_ree_legal"
    output.mkdir(parents=True, exist_ok=True)
    all_claims = claims + buckets + magnets + catalog
    datasets = {
        "clauses": all_claims, "no18_code_buckets": buckets, "source_clocks": clocks,
        "phases": phases, "phase_replay": replay, "catalog_tb_dy_rows": catalog,
    }
    files = {}
    for name, rows in datasets.items():
        path = output / f"{name}.csv"
        frame = pd.DataFrame(rows)
        if "pdf_page" in frame:
            frame["pdf_page"] = frame["pdf_page"].astype("Int64")
        frame.to_csv(path, index=False)
        files[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).hexdigest()

    result = dict(
        passed=True, freeze=book["freeze"], classification="primary_legal_descriptive_selected_issued_instruments",
        source_snapshots=len(sources), source_clocks=len(clocks), primary_quote_checks=len(all_claims),
        no18_code_buckets=len(buckets), no18_magnet_subclauses=len(magnets), catalog_tb_dy_rows=len(catalog),
        issued_phase_count=len(phases), phase_replay_checks=len(replay), replay_origins=len(book["phase_origins"]),
        freeze_phase_counts=expected_statuses,
        license_outcome_observed=False, actual_access_identified=False, complete_current_law_verified=False,
        spoi_coverage_or_scores_changed=False, files=files,
    )
    report = root / "outputs/diagnostics/china_ree_legal_validation.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
