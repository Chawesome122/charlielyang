from pathlib import Path
import runpy

import pytest


ROOT = Path(__file__).resolve().parents[1]
BUILDER = runpy.run_path(str(ROOT / "scripts/build_permit_surveillance.py"))


@pytest.fixture(scope="module")
def evidence():
    book = BUILDER["read_json"](ROOT, BUILDER["CODEBOOK"])
    sources = BUILDER["read_json"](ROOT, BUILDER["SOURCE_REGISTRY"])
    sources = {item["source_id"]: item for item in sources}
    freeze = BUILDER["date"].fromisoformat(book["freeze"])
    BUILDER["verify_doe_attachment_clocks"](ROOT, sources)
    claims, checks = BUILDER["source_claims"](ROOT, book["claims"], sources, freeze)
    return book, sources, freeze, claims, checks


def test_administrative_bounds_and_missing_physical_exposure(evidence):
    book, _, _, claims, checks = evidence
    rows = BUILDER["build_spells"](book["episodes"], claims)
    spells = {row["episode_id"]: row for row in rows}
    assert len(claims) == 18 and checks == 53
    assert (spells["bear_eis_2014"]["days_entry_to_gate_lower"], spells["bear_eis_2014"]["days_entry_to_gate_upper"]) == (658, 669)
    assert spells["upton_nrc_review"]["days_entry_to_gate_lower"] == 73
    assert spells["und_ea_2247"]["days_entry_to_gate_lower"] == 515
    assert spells["wvu_nepa_2618"]["entry_date"] is None
    assert spells["bear_eis_2026"]["exit_date_upper"] is None
    assert all(not row["physical_first_exit_eligible"] and row["physical_risk_exposure"] is None for row in rows)


def test_vintage_does_not_backdate_regulator_documents(evidence):
    book, _, freeze, claims, _ = evidence
    spells = BUILDER["build_spells"](book["episodes"], claims)
    replay = {(r["episode_id"], r["origin"]): r for r in BUILDER["replay"](spells, claims, freeze)}
    assert replay["bear_eis_2014", "2016-01-15"]["visible_exit_date_upper"] is None
    assert replay["bear_eis_2014", "2016-01-29"]["visible_exit_date_upper"] == "2016-01-26"
    assert replay["upton_nrc_review", "2023-07-27"]["visible_exit_date_upper"] is None
    assert replay["upton_nrc_review", "2023-08-03"]["visible_exit_date_upper"] == "2023-07-27"
    assert replay["und_ea_2247", "2026-03-05"]["visible_exit_date_upper"] == "2026-01-12"
    assert all(row["physical_survival_status"] is None for row in replay.values())


def test_candidate_frame_retains_unscreened_titles(evidence):
    _, sources, freeze, _, _ = evidence
    rows = BUILDER["screen_frame"](ROOT, sources, freeze)
    assert len(rows) == 112
    assert {row["document_number"] for row in rows if row["screening_result"].startswith("named_")} == {
        "2014-06916", "2026-15255", "2023-15935", "98-2311"
    }
    assert all(not row["historical_cohort_denominator"] for row in rows)


def test_rejects_cross_episode_splicing(evidence):
    book, _, _, claims, _ = evidence
    episode = dict(book["episodes"][0], exit_claim_id="PS-09")
    with pytest.raises(ValueError, match="belongs to another episode"):
        BUILDER["build_spells"]([episode], claims)
