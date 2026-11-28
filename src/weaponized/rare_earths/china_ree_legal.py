"""Verify and replay selected Chinese rare-earth export-control instruments."""

from datetime import date
import hashlib
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from weaponized.io.original_text import normalize_evidence, verified_original_text


def verified_html(root, source):
    payload = (root / source["source_path"]).read_bytes()
    if source["source_format"] != "html" or hashlib.sha256(payload).hexdigest() != source["source_sha256"]:
        raise ValueError("MOFCOM HTML original snapshot checksum or format mismatch")
    return BeautifulSoup(payload.decode("utf-8"), "html.parser")


def chinese_date(text):
    match = re.fullmatch(r"(\d{4})年(\d{1,2})月(\d{1,2})日", text)
    if match is None:
        raise ValueError(f"Unrecognized Chinese calendar date: {text}")
    return date(*(int(value) for value in match.groups())).isoformat()


def notice_paragraphs(page):
    """Use the native article body and count every paragraph, including blanks."""
    bodies = [el for el in page.select(".art-con") if el.find("p") is not None]
    if len(bodies) != 1:
        raise ValueError("Expected one MOFCOM article body")
    return [normalize_evidence(el.get_text(" ", strip=True)) for el in bodies[0].find_all("p")]


def notice_clock(page, index, spec, source, index_source, freeze):
    """Require agreement between the article display, dated index and signature."""
    if page.title is None or normalize_evidence(page.title.get_text()) != spec["native_title"]:
        raise ValueError("MOFCOM notice title mismatch")
    matches = [
        a for a in index.select("a.ediAssetsTextCon[href]")
        if urljoin(index_source["source_url"], a["href"]) == source["source_url"]
    ]
    if len(matches) != 1:
        raise ValueError("MOFCOM notice lacks exact index link")
    link = matches[0]
    if normalize_evidence(link.get_text()) != spec["native_title"]:
        raise ValueError("MOFCOM notice index title mismatch")
    index_quote = normalize_evidence(link.parent.get_text(" ", strip=True))
    index_date = index_quote.removeprefix(spec["native_title"]).strip()
    date.fromisoformat(index_date)
    display = [normalize_evidence(p.get_text(" ", strip=True)) for p in page.select(".at-left p")]
    timestamps = re.findall(r"\b\d{4}-\d{2}-\d{2} \d{2}:\d{2}\b", " ".join(display))
    if len(timestamps) != 1 or timestamps[0][:10] != index_date:
        raise ValueError("MOFCOM visible and index public clocks disagree")
    body = notice_paragraphs(page)
    signed = [p for p in body if re.fullmatch(r"\d{4}年\d{1,2}月\d{1,2}日", p)]
    if len(signed) != 1 or chinese_date(signed[0]) != index_date:
        raise ValueError("MOFCOM signature date differs from public date")
    if date.fromisoformat(index_date) > date.fromisoformat(freeze):
        raise ValueError("MOFCOM notice public date exceeds research cutoff")
    cms = page.select_one("meta[name=PubDate][content]")
    return dict(
        info_public_date=index_date, issue_date=chinese_date(signed[0]),
        visible_public_timestamp=timestamps[0], cms_timestamp=cms["content"] if cms else None,
        index_source_id=index_source["source_id"], index_source_sha256=index_source["source_sha256"],
        index_locator="a.ediAssetsTextCon and parent date", index_quote=index_quote,
        visible_clock_quote=" ".join(display), signed_date_quote=signed[0],
        global_first_publication_certified=False, original_at_vintage_bytes_certified=False,
    )


def paragraph_claims(paragraphs, specs, common):
    claims = []
    seen = set()
    for spec in specs:
        ordinal = spec["ordinal"]
        if ordinal < 1 or ordinal > len(paragraphs) or ordinal in seen:
            raise ValueError("Invalid or duplicate original paragraph ordinal")
        quote = paragraphs[ordinal - 1]
        if not quote or quote != spec["quote"]:
            raise ValueError(f"Original MOFCOM paragraph {ordinal} differs from reviewed text")
        seen.add(ordinal)
        claims.append(dict(
            common, claim_id=f"CHINA-REE:{common['notice_number']}:{spec['role']}",
            evidence_role=spec["role"], locator=f".art-con paragraph {ordinal}", quote=quote, pdf_page=None,
        ))
    return claims


def no18_buckets(paragraphs, elements, common):
    """Gather the seven item families, their headlines and explicit magnet lines."""
    rows = []
    magnets = []
    match_code = re.compile(r"^（[一二三]）(1C\d{3})\.([abc])\s*")
    for ordinal, quote in enumerate(paragraphs, 1):
        match = match_code.match(quote)
        if match:
            family, suffix = match.groups()
            if family not in elements:
                raise ValueError("Unreviewed No.18 element family")
            code = f"{family}.{suffix}"
            rows.append(dict(
                common, claim_id=f"CHINA-REE:18:{code}", evidence_role="native_control_code_bucket",
                family=family, element=elements[family], control_code=code,
                locator=f".art-con paragraph {ordinal}", quote=quote, pdf_page=None,
            ))
        elif quote.startswith("4. ") and "永磁材料" in quote and rows:
            current = rows[-1]
            code = f"{current['control_code']}.4"
            magnets.append(dict(
                common, claim_id=f"CHINA-REE:18:{code}", evidence_role="native_magnet_material_subclause",
                family=current["family"], element=current["element"], control_code=code,
                locator=f".art-con paragraph {ordinal}", quote=quote, pdf_page=None,
            ))
    expected = [f"{family}.{suffix}" for family in elements for suffix in "abc"]
    if [row["control_code"] for row in rows] != expected:
        raise ValueError("No.18 reviewed code set or ordering changed")
    if [row["control_code"] for row in magnets] != ["1C902.a.4", "1C904.a.4", "1C905.a.4"]:
        raise ValueError("No.18 reviewed magnet subclauses changed")
    return rows, magnets


def suspension_targets(quote, publication):
    match = re.fullmatch(
        r"经批准，自即日起至(\d{4}年\d{1,2}月\d{1,2}日)，"
        r"商务部、海关总署公告2025年第(\d+)、(\d+)号、(\d+)号、(\d+)号，"
        r"及商务部公告2025年第(\d+)号、(\d+)号暂停实施。", quote,
    )
    if match is not None:
        end, *targets = match.groups()
    else:
        # In the reviewed text 55 also has a literal 号.
        match = re.fullmatch(
            r"经批准，自即日起至(\d{4}年\d{1,2}月\d{1,2}日)，"
            r"商务部、海关总署公告2025年第(\d+)号、(\d+)号、(\d+)号、(\d+)号，"
            r"及商务部公告2025年第(\d+)号、(\d+)号暂停实施。", quote,
        )
        if match is None:
            raise ValueError("Invalid No.70 operative suspension clause")
        end, *targets = match.groups()
    numbers = [int(number) for number in targets]
    if numbers != [55, 56, 57, 58, 61, 62] or chinese_date(end) < publication:
        raise ValueError("No.70 reviewed targets or suspension timing changed")
    return numbers, publication, chinese_date(end)


def phase_rows(notices, claims):
    exact = {(row["notice_number"], row["evidence_role"]): row for row in claims}
    suspension = exact[70, "enumerated_suspension"]
    targets, start, end = suspension_targets(suspension["quote"], suspension["info_public_date"])
    phases = []

    def add(number, branch, scope, effective, claim):
        suspended = number in targets
        if effective < claim["info_public_date"]:
            raise ValueError("Selected issued onset precedes verified public clock")
        phases.append(dict(
            phase_id=f"MOFCOM-2025-{number}:{branch}", notice_number=number, notice_scope=scope,
            source_id=claim["source_id"], source_sha256=claim["source_sha256"],
            info_public_date=claim["info_public_date"], printed_effective_date=effective,
            effect_claim_id=claim["claim_id"], suspension_start=start if suspended else None,
            suspension_stated_through=end if suspended else None,
            suspension_claim_id=suspension["claim_id"] if suspended else None,
            license_outcome_observed=False, actual_access_identified=False,
            complete_current_law_verified=False,
        ))

    for notice in notices:
        number, scope = notice["notice_number"], notice["english_scope"]
        if number in {18, 62}:
            claim = exact[number, "effective_on_publication"]
            if "本公告自发布之日起" not in claim["quote"]:
                raise ValueError("Immediate-on-publication clause lacks required text")
            add(number, "full", scope, claim["info_public_date"], claim)
        elif number in {55, 56, 57, 58}:
            claim = exact[number, "delayed_effect"]
            match = re.match(r"本公告自(\d{4}年\d{1,2}月\d{1,2}日)起正式实施", claim["quote"])
            if match is None:
                raise ValueError("Delayed-effect clause lacks exact date")
            add(number, "full", scope, chinese_date(match[1]), claim)
        elif number == 61:
            claim = exact[number, "split_effect"]
            match = re.fullmatch(
                r"八、本公告“一（一）”和“一（二）”部分自(\d{4}年\d{1,2}月\d{1,2}日)起实施。"
                r"本公告“一（三）”部分自公布之日起实施。", claim["quote"],
            )
            if match is None:
                raise ValueError("No.61 branch-specific effect clause differs from source")
            add(number, "I-1-and-I-2", "specified foreign-produced items under content or technology conditions",
                chinese_date(match[1]), claim)
            add(number, "I-3", "specified China-origin listed items in the overseas-export rule",
                claim["info_public_date"], claim)
        elif number == 91:
            claim = exact[number, "catalog_effect_and_predecessor_repeal"]
            match = re.match(r"本公告自(\d{4}年\d{1,2}月\d{1,2}日)起正式实施", claim["quote"])
            if match is None or "2024年第67号公告" not in claim["quote"]:
                raise ValueError("Catalog onset or predecessor clause differs from source")
            add(number, "catalog", scope, chinese_date(match[1]), claim)
    return phases


def replay_phases(phases, origins, freeze):
    output = []
    for origin in origins:
        if date.fromisoformat(origin) > date.fromisoformat(freeze):
            raise ValueError("Legal replay exceeds research cutoff")
        for phase in phases:
            if origin < phase["info_public_date"]:
                continue
            start = phase["suspension_start"]
            end = phase["suspension_stated_through"]
            effect = phase["printed_effective_date"]
            if start and start <= origin <= end:
                status = "suspended_before_scheduled_effect" if start < effect else "suspended_after_effect"
            elif origin < effect:
                status = "announced_not_effective"
            elif start and origin > end:
                raise ValueError("Selected-law replay cannot infer post-suspension status")
            else:
                status = "operative_under_selected_instruments"
            row = dict(phase)
            # The later suspension instrument must not enter earlier information sets.
            if start and origin < start:
                row.update(suspension_start=None, suspension_stated_through=None, suspension_claim_id=None)
            output.append(dict(row, origin=origin, status=status))
    return output


def catalog_rows(root, catalog, notice_page, notice_source, clock, link_title, pdf_pages):
    links = {
        urljoin(notice_source["source_url"], link["href"])
        for link in notice_page.select(".art-con a[href]")
        if normalize_evidence(link.get_text()) == link_title
    }
    if catalog["linked_request_url"] not in links or catalog["source_format"] != "pdf":
        raise ValueError("Catalog PDF lacks exact original No.91 attachment link")
    pdf = verified_original_text(root / catalog["source_path"], catalog["source_sha256"]).split("\f")
    rows = []
    for page in pdf_pages:
        if not isinstance(page, int) or not 1 <= page <= len(pdf):
            raise ValueError("Invalid catalog PDF page")
        for line in pdf[page - 1].splitlines():
            match = re.match(r"^\s*(\d+)\s+(1C90[45]\.[abc](?:\.[a-z0-9]+)*)\s*(?=\s|$)", line)
            if match is None:
                continue
            row, code = match.groups()
            rows.append(dict(
                catalog, info_public_date=clock["info_public_date"], notice_number=91,
                claim_id=f"CHINA-REE:91-CATALOG:{code}", evidence_role="catalog_control_code_row_anchor",
                locator=f"PDF page {page}; row {row}", pdf_page=page, quote=normalize_evidence(line),
                catalog_row=int(row), control_code=code, notice_18_parent_code=code[:7],
                parent_source_id=notice_source["source_id"], parent_source_sha256=notice_source["source_sha256"],
                global_first_publication_certified=False, original_at_vintage_bytes_certified=False,
            ))
    suffixes = (".a.1", ".a.2.a", ".a.2.b", ".a.3.a", ".a.3.b", ".a.4", ".b", ".c")
    expected = [family + suffix for family in ("1C904", "1C905") for suffix in suffixes]
    if [row["control_code"] for row in rows] != expected:
        raise ValueError("Reviewed Tb/Dy printed catalog rows differ from source")
    return rows
