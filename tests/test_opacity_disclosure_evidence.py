"""Regression checks for original excerpts, scopes and event clocks."""
import csv
from datetime import date
import json
from pathlib import Path

import pytest

from weaponized.io.original_text import verify_original_quote
from weaponized.opacity.disclosure_evidence import parse_annual_report, read_snapshot, selected_policy_lead_times


ROOT = Path(__file__).resolve().parents[1]
FREEZE = date(2026, 10, 11)


def load_csv(path):
    with (ROOT / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def load_sources():
    sources = json.loads((ROOT / "metadata/opacity_disclosure_sources.json").read_text())
    return {row["source_id"]: row for row in sources}


def test_archived_agency_tables_and_exact_periods():
    sources = load_sources()
    expected = {2024: (8960, 27), 2025: (10287, 30)}
    for year, (count, lag) in expected.items():
        source = sources[f"OP-MOFCOM-ANNUAL-{year}"]
        soup, _ = read_snapshot(ROOT, source, FREEZE)
        row = parse_annual_report(soup, year, source["info_public_date"])
        assert row["agency_wide_administrative_licensing_decisions"] == count
        assert row["days_after_period_end"] == lag
        assert row["quote"] == f"行政许可 {count}"
        assert not row["sector_license_denominator_identified"]
        for cell in soup.select(".gsj_htmlcon_bot td"):
            if cell.get_text(strip=True) == "第二十条第（五）项":
                cell.string = "第二十条第（八）项"
        with pytest.raises(ValueError, match="licensing row"):
            parse_annual_report(soup, year, source["info_public_date"])


def test_exact_original_claims_and_conservative_guide_clock():
    sources = load_sources()
    for row in load_csv("data/processed/opacity_disclosure/claims.csv"):
        source = sources[row["source_id"]]
        assert row["info_public_date"] == source["info_public_date"]
        assert verify_original_quote(ROOT / source["archive_path"], row["source_sha256"], row["quote"])
    guide = sources["OP-DUAL-USE-GUIDE"]
    assert guide["visible_public_timestamp"] == "2025-03-28 17:00"
    assert guide["info_public_date"] == "2026-07-28"
    with pytest.raises(ValueError, match="public clock"):
        read_snapshot(ROOT, guide | {"info_public_date": "2025-03-28"}, FREEZE)


def test_announced_lead_is_not_an_operative_exposure():
    parent = "data/processed/china_ree_legal"
    phases = load_csv(f"{parent}/phases.csv")
    clauses = {row["claim_id"]: row for row in load_csv(f"{parent}/clauses.csv")}
    leads = {row["phase_id"]: row for row in selected_policy_lead_times(phases, clauses, FREEZE)}
    delayed = leads["MOFCOM-2025-61:I-1-and-I-2"]
    assert delayed["announced_lead_days"] == 53
    assert delayed["selected_announcement_o4_rubric"] == 2
    assert delayed["operative_lead_days"] is None
    assert delayed["suspended_before_activation"]
    assert not delayed["daily_o4_admitted"]
    immediate = leads["MOFCOM-2025-61:I-3"]
    assert immediate["announced_lead_days"] == immediate["operative_lead_days"] == 0
    assert immediate["selected_announcement_o4_rubric"] == 4
    assert not immediate["daily_o4_admitted"]
    assert leads["MOFCOM-2025-55:full"]["selected_announcement_o4_rubric"] is None
    with pytest.raises(ValueError, match="Duplicate"):
        selected_policy_lead_times(phases + [phases[0]], clauses, FREEZE)
