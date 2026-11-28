"""Exact membership of bounded DOE project selection announcements."""

from datetime import date, datetime
import hashlib
import re

from bs4 import BeautifulSoup

from weaponized.rare_earths.followup import FREEZE

NEGOTIATION_NOTICE = "Selection for award negotiations is not a commitment by DOE to issue an award or provide funding."
RARE_EARTH_TEXT = re.compile(r"\brare earth\b|\bREEs?\b", re.IGNORECASE)
HEADQUARTERS_LABEL = re.compile(r"(?P<name>.+) \(Headquarters: (?P<location>.+)\)")


def source_text(node):
    return " ".join(node.get_text(" ", strip=True).split())


def read_announcement(root, source):
    payload = (root / source["archive_path"]).read_bytes()
    if hashlib.sha256(payload).hexdigest() != source["sha256"]:
        raise ValueError(f"DOE archive digest mismatch: {source['source']}")
    soup = BeautifulSoup(payload, "html.parser")
    articles = soup.select('article[typeof="schema:Article"]')
    if len(articles) != 1:
        raise ValueError(f"Expected one official article: {source['source']}")
    article = articles[0]
    dateline = article.select_one(".display-date")
    if dateline is None:
        raise ValueError(f"Missing public dateline: {source['source']}")
    display_date = datetime.strptime(source_text(dateline), "%B %d, %Y").date()
    metadata_creation = datetime.fromisoformat(soup.select_one('meta[property="article:published_time"]')["content"])
    metadata_revision = datetime.fromisoformat(soup.select_one('meta[property="article:modified_time"]')["content"])
    public_by = max(display_date, metadata_revision.date())
    if (
        display_date != date.fromisoformat(source["display_announcement_date"])
        or public_by != date.fromisoformat(source["info_public_date"])
        or metadata_creation.date() > display_date
        or metadata_revision.date() < display_date
        or public_by > FREEZE
    ):
        raise ValueError(f"Public or revision clock is inconsistent: {source['source']}")
    if not any(source_text(p).startswith(NEGOTIATION_NOTICE) for p in article.find_all("p")):
        raise ValueError(f"Missing award-negotiation disclaimer: {source['source']}")
    return article, {
        "source_id": source["source"],
        "source_url": source["resolved_url"],
        "source_sha256": source["sha256"],
        "display_announcement_date": display_date.isoformat(),
        "info_public_date": public_by.isoformat(),
        "html_creation_timestamp": metadata_creation.isoformat(),
        "html_modification_timestamp": metadata_revision.isoformat(),
        "retrieved_utc": source["retrieved_utc"],
        "original_at_vintage_bytes_verified": False,
    }


def selection_group(article, clock, spec):
    """Read every direct list row after an exact scoped heading."""
    call = spec["call"]
    call_name = spec["call_name_as_reported"]
    if call_name not in source_text(article):
        raise ValueError(f"Missing named call: {call_name}")
    headings = [p for p in article.find_all("p") if source_text(p) == spec["list_heading"]]
    if len(headings) != 1:
        raise ValueError(f"Expected one heading for {spec['group']}")
    listing = headings[0].find_next_sibling()
    if listing is None or listing.name != "ul":
        raise ValueError(f"Expected a directly associated list for {spec['group']}")
    entries = listing.find_all("li", recursive=False)
    if len(entries) != spec["named_selection_count"]:
        raise ValueError(f"Unexpected selection count for {spec['group']}")

    rows = []
    for position, entry in enumerate(entries, start=1):
        text = source_text(entry)
        label = HEADQUARTERS_LABEL.fullmatch(text)
        organization = label["name"] if label else text.split(":", 1)[0]
        rows.append({
            "claim_id": f"DOE-{spec['group_id']}-{position:02d}",
            "call": call,
            "call_name_as_reported": call_name,
            "selection_group": spec["group"],
            "announcement_framing": spec["announcement_framing"],
            "named_organization": organization,
            "headquarters_as_reported": label["location"] if label else None,
            "project_site_from_headquarters_verified": False,
            "project_rare_earth_scope": (
                "explicitly described in project row" if RARE_EARTH_TEXT.search(text)
                else "undetermined from project row"
            ),
            "selection_status": "selected for award negotiations",
            "award_commitment_or_disbursement_verified": False,
            "state_entry_event_verified": False,
            "first_exit_risk_set_eligible": False,
            "event_date": None,
            "locator": f"Rendered article paragraph {spec['list_heading']} immediately followed by list entry {position}",
            "quote": text,
        } | clock)
    if len({row["named_organization"].casefold() for row in rows}) != len(rows):
        raise ValueError(f"Duplicate organizations in {spec['group']}")
    return rows
