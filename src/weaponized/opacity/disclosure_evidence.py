"""Source-bound components for a bounded opacity evidence audit."""
from datetime import date
from hashlib import sha256
import re

from bs4 import BeautifulSoup

from .coding import score_lead_time


def read_snapshot(root, source, freeze):
    path = root / source["archive_path"]
    body = path.read_bytes()
    if sha256(body).hexdigest() != source["sha256"]:
        raise ValueError(f"Original snapshot hash mismatch: {path.name}")
    soup = BeautifulSoup(body, "html.parser")
    clock = soup.find("meta", attrs={"name": source["clock_meta"]})
    clock_value = clock["content"] if clock else ""
    if (soup.title is None or source["title_token"] not in soup.title.get_text()
            or clock_value[:10] != source["info_public_date"]
            or date.fromisoformat(source["info_public_date"]) > freeze):
        raise ValueError(f"Source identity or public clock mismatch: {source['source_id']}")
    display_clock = source.get("visible_public_timestamp")
    if display_clock and (display_clock not in soup.stripped_strings or display_clock > clock_value):
        raise ValueError(f"Visible and CMS clock adjudication mismatch: {source['source_id']}")
    return soup, clock_value


def one_text(soup, selector, token, *, prefix=False):
    texts = [" ".join(tag.stripped_strings) for tag in soup.select(selector)]
    matches = [text for text in texts if (text.startswith(token) if prefix else token in text)]
    if len(matches) != 1:
        raise ValueError(f"Missing or ambiguous original source text: {token}")
    return matches[0]


def parse_annual_report(soup, year, public_date):
    selector = ".gsj_htmlcon_bot"
    section = one_text(soup, f"{selector} p", "二、主动公开政府信息情况", prefix=True)
    period = f"本报告中所列数据统计期限从{year}年1月1日起至{year}年12月31日止。"
    period_quote = one_text(soup, f"{selector} p", period)
    matching_rows = []
    for table in soup.select(f"{selector} table"):
        group = ""
        header = ()
        for row in table.select("tr"):
            cells = tuple(" ".join(c.stripped_strings) for c in row.find_all(["td", "th"], recursive=False))
            if len(cells) == 1 and cells[0].startswith("第二十条第"):
                group = cells[0]
                header = ()
            if group == "第二十条第（五）项" and cells == ("信息内容", "本年处理决定数量"):
                header = cells
            if header and len(cells) == 2 and cells[0] == "行政许可" and re.fullmatch(r"\d+", cells[1]):
                matching_rows.append((group, header, cells))
    if len(matching_rows) != 1:
        raise ValueError(f"Missing or ambiguous agency-wide administrative licensing row: {year}")
    period_end = date(year, 12, 31)
    age = (date.fromisoformat(public_date) - period_end).days
    if age <= 0:
        raise ValueError(f"Report clock does not follow its printed period: {year}")
    group, header, cells = matching_rows[0]
    return dict(report_year=year, period_start=f"{year}-01-01", period_end=period_end.isoformat(),
                agency_wide_administrative_licensing_decisions=int(cells[1]), native_unit="reported decisions",
                days_after_period_end=age, native_section=section, native_group=group,
                native_header=" ".join(header), quote=" ".join(cells), period_quote=period_quote,
                sector_license_denominator_identified=False,
                rare_earth_release_due_date_identified=False)


def selected_policy_lead_times(phases, clauses, freeze):
    """Preserve printed schedules even when suspended before activation."""
    result = []
    seen = set()
    for phase in phases:
        phase_id = phase["phase_id"]
        if phase_id in seen:
            raise ValueError(f"Duplicate selected policy phase: {phase_id}")
        seen.add(phase_id)
        clause = clauses[phase["effect_claim_id"]]
        keys = ("source_id", "source_sha256", "info_public_date")
        if any(phase[key] != clause[key] for key in keys):
            raise ValueError(f"Policy effect and source binding mismatch: {phase_id}")
        publication = date.fromisoformat(phase["info_public_date"])
        effective = date.fromisoformat(phase["printed_effective_date"])
        suspension = date.fromisoformat(phase["suspension_start"]) if phase["suspension_start"] else None
        if publication > freeze or (suspension and not publication <= suspension <= freeze):
            raise ValueError(f"Unexpected publication or suspension clock: {phase_id}")
        turn = "selected_rare_earth_licensing_measure"
        if phase["notice_number"] in {"55", "58"}:
            turn = "adjacent_materials_scope"
        if phase["notice_number"] == "91":
            turn = "catalogue_reference_scope"
        cancelled = suspension is not None and suspension <= effective
        lead = (effective - publication).days
        result.append(dict(
            phase_id=phase_id, notice_number=phase["notice_number"], evidence_scope=turn,
            scope=phase["notice_scope"], source_id=clause["source_id"], source_url=clause["source_url"],
            source_sha256=clause["source_sha256"], info_public_date=publication.isoformat(),
            locator=clause["locator"], quote=clause["quote"], effect_claim_id=phase["effect_claim_id"],
            printed_effective_date=effective.isoformat(), announced_lead_days=lead,
            selected_announcement_o4_rubric=score_lead_time(lead) if turn == "selected_rare_earth_licensing_measure" else None,
            suspension_public_date=phase["suspension_start"],
            suspension_claim_id=phase["suspension_claim_id"],
            suspended_before_activation=cancelled,
            operative_lead_days=lead if not cancelled and effective <= freeze else None,
            complete_event_universe_adjudicated=False,
            daily_o4_admitted=False,
        ))
    return result
