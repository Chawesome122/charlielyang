import csv
from datetime import date
import json
from pathlib import Path

import pytest

from weaponized.rare_earths.kmp_receivers import (
    audit_episode_scope,
    load_operator_releases,
    visible_plant_evidence,
)


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def releases():
    sources = {
        row["source_id"]: row
        for row in json.loads((ROOT / "metadata/kmp_receivers_sources.json").read_text())
    }
    specs = json.loads((ROOT / "codebooks/kmp_receivers_claims.json").read_text())
    return sources, specs, load_operator_releases(ROOT, sources, specs)[0]


def test_first_commercial_deliveries_enter_only_on_release_and_carry_no_mass(releases):
    _, _, claims = releases
    target = "KMR:narva_commercial"
    yesterday = {row["claim_id"] for row in visible_plant_evidence(claims, date(2026, 9, 13))}
    today = {row["claim_id"]: row for row in visible_plant_evidence(claims, date(2026, 9, 14))}
    assert target not in yesterday
    assert today[target]["buyer_or_partner"] == "Unnamed Tier 1 EV traction-motor customer"
    assert today[target]["observed_delivered_mass"] is None
    assert "KMR:narva_bosch_reservation" not in today
    assert "KMR:caremag_expected_oxides" not in today
    with pytest.raises(ValueError, match="exceeds the freeze"):
        visible_plant_evidence(claims, date(2026, 10, 12))


def test_sumter_retroactive_event_keeps_its_first_public_clock_in_this_panel(releases):
    _, _, claims = releases
    target = "KMR:sumter_commercial"
    assert target not in {
        row["claim_id"] for row in visible_plant_evidence(claims, date(2026, 7, 15))
    }
    row = next(row for row in visible_plant_evidence(claims, date(2026, 7, 16))
               if row["claim_id"] == target)
    assert row["event_date_upper"] == "2025-12-31"
    assert row["info_public_date"] == "2026-07-16"


def test_result_date_requires_its_source_heading_not_a_dividend_date(releases):
    sources, _, _ = releases
    bad = dict(sources["KMR-NEO-Q4"], info_public_date="2026-03-12")
    with pytest.raises(ValueError, match="no registered publication anchor"):
        load_operator_releases(ROOT, {bad["source_id"]: bad}, [])


def test_verified_corporate_scope_does_not_correspond_to_plant_or_lot(releases):
    _, _, claims = releases
    with (ROOT / "data/processed/kmp_shipments/route_episodes.csv").open() as stream:
        out = {row["episode_id"]: row for row in audit_episode_scope(csv.DictReader(stream), claims)}
    vac = out["vac_2025_june_alloy"]
    assert vac["identity_scope"] == "corporate_group_only"
    assert vac["has_separate_supplier_reported_receipt"] is True
    assert vac["operator_matched_input_receipt"] is False
    assert out["neo_2025_q3_hre_shipment"]["identity_scope"] == "supplier_names_operator_site"
    assert all(not row["lot_to_magnet_link"] for row in out.values())


def test_count_milestone_and_nameplate_remain_distinct(releases):
    _, _, claims = releases
    by_id = {row["claim_id"]: row for row in claims}
    assert by_id["KMR:narva_ordinal_magnet"]["native_unit"] == "ordinal_magnet_count"
    assert by_id["KMR:narva_ordinal_magnet"]["native_quantity_token"] == "one‑millionth"
    assert by_id["KMR:narva_phase_1a"]["native_quantity_token"] == "2,000"
    assert by_id["KMR:sumter_capacity"]["native_unit"] == "metric tons per year"
    assert by_id["KMR:narva_phase_1a"]["observed_delivered_mass"] is None
