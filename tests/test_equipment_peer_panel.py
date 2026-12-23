"""Peer revenue: derived quarters, rounding, labels and the registered rule."""

import csv
import json
from datetime import date
from fractions import Fraction as F
from pathlib import Path

import pytest

from weaponized.semiconductors.peer_panel import calendar_label, fiscal_months, periods, rule_text

ROOT = Path(__file__).resolve().parents[1]


def supplied(issuer):
    with (ROOT / "data/processed/equipment_peers/supervisor_transcription.csv").open() as f:
        return [r for r in csv.DictReader(f) if r["issuer"] == issuer]


@pytest.mark.parametrize("end,label", [((2025, 4, 27), "2025Q1"), ((2025, 7, 27), "2025Q2"), ((2026, 4, 26), "2026Q1"), ((2026, 7, 26), "2026Q2"), ((2025, 6, 29), "2025Q2")])
def test_fiscal_quarters_take_the_majority_calendar_quarter(end, label):
    assert calendar_label(date(*end)) == label


def test_derived_quarters_match_the_supplied_ones_and_carry_both_rounding_errors():
    q, h = periods(supplied("Lam Research"))
    assert q["2025Q2"][0] == (1836560, 1836562) and q["2026Q2"][0] == (1721764, 1721766)
    assert h["2025H2"][0] == (4141119, 4141121)
    q, _ = periods(supplied("KLA"))
    assert [sum(q[p][0]) / 2 for p in ("2025Q2", "2026Q2")] == [958854, 956728]


def test_missing_peers_decide_only_what_they_cannot_change():
    down, up, flat = (F(-2), F(-1)), (F(1), F(2)), (F(-1), F(1))
    assert rule_text([down, down, down]) == "multi_firm_decline"
    assert rule_text([up, up, up]) == "asml_specific_decline"
    assert rule_text([up, up, down]) == "undetermined_missing_peers"
    assert rule_text([up, up, up, down]) == "asml_specific_decline"
    assert rule_text([up, up, flat, down]) == "mixed"


def test_fiscal_months():
    assert fiscal_months(date(2026, 4, 26)) == ["2026-02", "2026-03", "2026-04"]
    assert fiscal_months(date(2026, 1, 25)) == ["2025-11", "2025-12", "2026-01"]


def test_supplied_values_are_not_presented_as_archived_originals():
    meta = json.loads((ROOT / "metadata/equipment_peer_sources.json").read_text())
    assert all(s["sha256"] is None for s in meta["sources"]) and "without_original_bytes" in meta["provenance_label"]
    a = json.loads((ROOT / "outputs/empirical/equipment_peer_panel/analysis.json").read_text())
    assert a["registered_outcome"] == "asml_specific_decline" and not a["original_bytes_verified_for_all_us_peers"]
    assert {i for i, p in a["provenance"].items() if p["originals_in_git"]} == {"ASML"}
    assert "transcribed_without_original_bytes" in a["provenance"]["Applied Materials"]["first_extraction"]
    assert {r["contrast"]: r["rule_wording"] for r in a["outcomes"]}["2026Q2 against 2025Q2"] == "multi_firm_decline"


FILING = b"""<html xmlns:ix="http://www.xbrl.org/2013/inlineXBRL" xmlns:xbrli="http://www.xbrl.org/2003/instance" xmlns:xbrldi="http://xbrl.org/2006/xbrldi">
<xbrli:context id="t"><xbrli:period><xbrli:startDate>2025-07-01</xbrli:startDate><xbrli:endDate>2026-03-31</xbrli:endDate></xbrli:period></xbrli:context>
<xbrli:context id="c"><xbrli:segment><xbrldi:explicitMember dimension="srt:StatementGeographicalAxis">country:CN</xbrldi:explicitMember></xbrli:segment>
<xbrli:period><xbrli:startDate>2025-07-01</xbrli:startDate><xbrli:endDate>2026-03-31</xbrli:endDate></xbrli:period></xbrli:context>
<ix:nonFraction name="us-gaap:Revenues" contextRef="t" scale="3">1,000</ix:nonFraction><ix:nonFraction name="us-gaap:Revenues" contextRef="c" scale="3">CHINA</ix:nonFraction></html>"""


def test_kla_reader_checks_totals_and_refuses_conflicts():
    from weaponized.semiconductors.kla_revenue import check_total, regional_revenue
    whole = regional_revenue(FILING.replace(b"CHINA", b"1,000"))
    assert whole == {("2026-03-31", 9, "total"): 1000, ("2026-03-31", 9, "country:CN"): 1000}
    check_total(whole)
    with pytest.raises(ValueError):
        check_total(regional_revenue(FILING.replace(b"CHINA", b"999")))
    with pytest.raises(ValueError):
        regional_revenue(FILING.replace(b"CHINA", b"1.5"))
    twice = FILING.replace(b"CHINA", b"1,000").replace(b"</html>", b'<ix:nonFraction name="us-gaap:Revenues" contextRef="t" scale="3">2</ix:nonFraction></html>')
    with pytest.raises(ValueError):
        regional_revenue(twice)


def test_supplied_kla_figures_equal_the_filings():
    with (ROOT / "data/processed/kla/regional_revenue.csv").open() as f:
        filed = {(r["period_end"], r["months"]): r["usd_thousand"] for r in csv.DictReader(f) if r["region"] == "country:CN"}
    assert all(filed[r["period_end"], r["months"]] == r["china_revenue"] for r in supplied("KLA"))
