"""Rebuild bounded agency-docket evidence and keep physical risk periods unset."""

import csv
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

from weaponized.io.original_text import verify_original_quote

ROOT = Path(__file__).resolve().parents[1]
CODEBOOK = "codebooks/permit_surveillance.json"
SOURCE_REGISTRY = "metadata/permit_surveillance_sources.json"
OUT = "data/processed/permit_surveillance"
DIAGNOSTIC = "outputs/diagnostics/permit_surveillance_validation.json"
FRAME_SOURCES = ("federalregister_query", "federalregister_query_p2")
TITLE_SCREEN = re.compile(r"\bbear lodge\b|\bmolycorp mountain pass mine\b|\brare earth element demonstration plant\b", re.I)


def read_json(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def checked_payload(root, source):
    path = root / source["archive_path"]
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != source["sha256"]:
        raise ValueError(f"Permit surveillance source hash mismatch for {source['source_id']}")
    return payload


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_doe_attachment_clocks(root, sources):
    pairs = (("und_draft_ltr", "und_draft_page"), ("und_fonsi", "und_fonsi_page"))
    for attachment_id, page_id in pairs:
        attachment, page = sources[attachment_id], sources[page_id]
        official = BeautifulSoup(checked_payload(root, page), "html.parser")
        path = urlsplit(attachment["source_url"]).path
        if official.find("a", href=path) is None:
            raise ValueError(f"DOE page does not link the archived attachment {attachment_id}")
        modification = official.find("meta", property="article:modified_time")
        if not modification or modification["content"][:10] != page["info_public_date"]:
            raise ValueError(f"DOE attachment landing page date mismatch for {page_id}")
    if sources["und_fonsi"]["info_public_date"] != sources["und_fonsi_page"]["info_public_date"]:
        raise ValueError("Use the verified conservative DOE FONSI attachment clock")
    selection = sources["netl_2618"]
    page = BeautifulSoup(checked_payload(root, selection), "html.parser")
    if page.find("meta", property="article:modified_time")["content"][:10] != selection["info_public_date"]:
        raise ValueError("DOE roster clock mismatch")


def source_claims(root, specifications, sources, freeze):
    claims = []
    quote_checks = 0
    for spec in specifications:
        source = sources[spec["source_id"]]
        publication = date.fromisoformat(source["info_public_date"])
        lower = spec["event_date_lower"]
        upper = date.fromisoformat(spec["event_date_upper"])
        if (lower and date.fromisoformat(lower) > upper) or not upper <= publication <= freeze:
            raise ValueError(f"Invalid event window/public clock for {spec['claim_id']}")
        for quote in (spec["quote"], *spec["corroboration"]):
            if not verify_original_quote(root / source["archive_path"], source["sha256"], quote, spec["pdf_page"]):
                raise ValueError(f"Source quote missing at {spec['claim_id']}: {quote!r}")
            quote_checks += 1
        claims.append({k: v for k, v in spec.items() if k != "corroboration"} | {
            "source_sha256": source["sha256"],
            "source_url": source["source_url"],
            "info_public_date": source["info_public_date"],
            "retrieved_utc": source["retrieved_utc"],
            "evidence_class": "bounded_administrative_project_evidence",
            "physical_state_entry_verified": False,
        })
    if len(claims) != len({row["claim_id"] for row in claims}):
        raise ValueError("Duplicate permit surveillance claim")
    return claims, quote_checks


def build_spells(episodes, claims):
    claims_by_id = {row["claim_id"]: row for row in claims}
    if len(episodes) != len({episode["episode_id"] for episode in episodes}):
        raise ValueError("Duplicate administrative episode")
    rows = []
    for episode in episodes:
        entry_id = episode["entry_claim_id"]
        exit_id = episode["exit_claim_id"]
        entry = claims_by_id[entry_id] if entry_id else None
        last = claims_by_id[episode["last_dated_review_claim_id"]]
        exit_event = claims_by_id[exit_id] if exit_id else None
        for claim in (entry, last, exit_event):
            if claim and claim["episode_id"] != episode["episode_id"]:
                raise ValueError("Admin observation belongs to another episode")
        if bool(exit_event) != bool(episode["exit_cause"]) or (exit_event and not entry):
            raise ValueError("Invalid administrative spell evidence")
        if entry and (entry["event_date_lower"] != entry["event_date_upper"] or entry["event_date_upper"] > last["event_date_upper"]):
            raise ValueError("Administrative entry requires a dated start before subsequent observations")
        elapsed_lower = elapsed_upper = None
        if exit_event:
            if not exit_event["event_date_lower"] or exit_event["event_date_lower"] < last["event_date_upper"]:
                raise ValueError("Exit bound precedes the last dated review observation")
            start = date.fromisoformat(entry["event_date_upper"])
            elapsed_lower = (date.fromisoformat(exit_event["event_date_lower"]) - start).days
            elapsed_upper = (date.fromisoformat(exit_event["event_date_upper"]) - start).days
        rows.append(episode | {
            "entry_date": entry["event_date_upper"] if entry else None,
            "entry_info_public_date": entry["info_public_date"] if entry else None,
            "last_dated_review_observation": last["event_date_upper"],
            "last_dated_review_info_public_date": last["info_public_date"],
            "exit_date_lower": exit_event["event_date_lower"] if exit_event else None,
            "exit_date_upper": exit_event["event_date_upper"] if exit_event else None,
            "exit_info_public_date": exit_event["info_public_date"] if exit_event else None,
            "days_entry_to_gate_lower": elapsed_lower,
            "days_entry_to_gate_upper": elapsed_upper,
            "physical_first_exit_eligible": False,
            "physical_risk_exposure": None,
        })
    return rows


def replay(spells, claims, freeze):
    origins = sorted({str(freeze), *(r["info_public_date"] for r in claims)})
    rows = []
    for origin in origins:
        visible_episodes = {r["episode_id"] for r in claims if r["info_public_date"] <= origin}
        for spell in spells:
            if spell["episode_id"] not in visible_episodes:
                continue
            entry = spell["entry_info_public_date"]
            last = spell["last_dated_review_info_public_date"]
            exit_clock = spell["exit_info_public_date"]
            entry_visible = bool(entry and entry <= origin)
            last_visible = bool(last and last <= origin)
            exit_visible = bool(exit_clock and exit_clock <= origin)
            rows.append({
                "origin": origin,
                "episode_id": spell["episode_id"],
                "visible_entry_date": spell["entry_date"] if entry_visible else None,
                "visible_last_registered_review_date": spell["last_dated_review_observation"] if last_visible else None,
                "visible_exit_date_lower": spell["exit_date_lower"] if exit_visible else None,
                "visible_exit_date_upper": spell["exit_date_upper"] if exit_visible else None,
                "visible_exit_cause": spell["exit_cause"] if exit_visible else None,
                "physical_survival_status": None,
                "physical_risk_exposure": None,
            })
    return rows


def screen_frame(root, sources, freeze):
    pages = [json.loads(checked_payload(root, sources[source_id])) for source_id in FRAME_SOURCES]
    if pages[0]["total_pages"] != len(pages) or pages[-1].get("next_page_url"):
        raise ValueError("Federal Register discovery frame incomplete")
    next_url = urlsplit(pages[0]["next_page_url"])
    final_url = urlsplit(sources[FRAME_SOURCES[-1]]["source_url"])
    if next_url.netloc != final_url.netloc or next_url.query != final_url.query:
        raise ValueError("Federal Register page 2 does not match archived pagination")
    registered = {
        urlsplit(source["source_url"]).path.split("/")[-1].removesuffix(".pdf")
        for source in sources.values() if urlsplit(source["source_url"]).netloc == "www.govinfo.gov"
    }
    rows = []
    for doc, source_id in zip(pages, FRAME_SOURCES, strict=True):
        if doc["count"] != pages[0]["count"]:
            raise ValueError("Federal Register discovery frame changed across pages")
        for result in doc["results"]:
            issued = date.fromisoformat(result["publication_date"])
            if issued > freeze:
                raise ValueError("Federal Register frame leaks after-cutoff documents")
            selected = bool(TITLE_SCREEN.search(result["title"]))
            number = result["document_number"]
            if selected and number not in registered:
                raise ValueError(f"Named docket requires original acquisition: {number}")
            rows.append({
                "document_number": number,
                "title": result["title"],
                "document_publication_date": result["publication_date"],
                "document_html_url": result["html_url"],
                "retrospective_result_source_id": source_id,
                "retrospective_result_source_sha256": sources[source_id]["sha256"],
                "screening_result": "named_title_selected_original_archived" if selected else "outside_named_title_screen_content_eligibility_undetermined",
                "historical_cohort_denominator": False,
            })
    if len(rows) != pages[0]["count"] or len(rows) != len({row["document_number"] for row in rows}):
        raise ValueError("Federal Register frame row count or identities are inconsistent")
    return rows


def build(root=ROOT):
    book = read_json(root, CODEBOOK)
    freeze = date.fromisoformat(book["freeze"])
    registry = read_json(root, SOURCE_REGISTRY)
    sources = {s["source_id"]: s for s in registry}
    if len(sources) != len(registry):
        raise ValueError("Duplicate permit surveillance source")
    for source in sources.values():
        checked_payload(root, source)
    verify_doe_attachment_clocks(root, sources)
    claims, quote_checks = source_claims(root, book["claims"], sources, freeze)
    spells = build_spells(book["episodes"], claims)
    vintages = replay(spells, claims, freeze)
    frame = screen_frame(root, sources, freeze)
    output = root / OUT
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("claims", claims), ("administrative_spells", spells), ("origin_replay", vintages), ("discovery_frame", frame)):
        write_csv(output / f"{name}.csv", rows)
    diagnostics = {
        "passed": True,
        "freeze": str(freeze),
        "source_artifacts": len(sources),
        "source_claims": len(claims),
        "source_quote_checks": quote_checks,
        "information_origins": len({row["origin"] for row in vintages}),
        "origin_replay_rows": len(vintages),
        "administrative_episodes": len(spells),
        "administrative_entries_dated": sum(row["entry_date"] is not None for row in spells),
        "administrative_exits_bounded": sum(row["exit_date_upper"] is not None for row in spells),
        "administrative_withdrawals_bounded": sum(row["exit_cause"] == "draft_withdrawal" for row in spells),
        "discovery_document_results": len(frame),
        "named_title_candidates_screened_in": sum(row["screening_result"] == "named_title_selected_original_archived" for row in frame),
        "doe_2618_named_phase_i_selectees": sum(row["kind"] == "phase_i_selection_announced" for row in claims),
        "industry_population_identified": False,
        "eligible_physical_first_exit_spells": 0,
        "physical_project_hazard_estimated": False,
        "silence_as_censoring_used": False,
    }
    (root / DIAGNOSTIC).write_text(json.dumps(diagnostics, indent=2) + "\n", encoding="utf-8")
    return diagnostics


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
