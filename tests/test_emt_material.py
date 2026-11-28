from datetime import date
from decimal import Decimal
import json
from pathlib import Path

import pytest

from weaponized.rare_earths.emt_material import load_material, receipt_as_of

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def evidence():
    sources = {row["source_id"]: row for row in json.loads(
        (ROOT / "metadata/emt_material_sources.json").read_text()
    )}
    specs = json.loads((ROOT / "codebooks/emt_material_claims.json").read_text())
    claims, clocks = load_material(ROOT, specs, sources)
    return sources, specs, claims, clocks


def test_receipt_mass_conflict_has_public_clock(evidence):
    _, _, claims, _ = evidence
    before_receipt = receipt_as_of(claims, date(2026, 7, 21))
    original = receipt_as_of(claims, date(2026, 8, 16))
    later = receipt_as_of(claims, date(2026, 8, 17))
    assert before_receipt["reported_receipt_visible"] is False
    assert original["metric_reported_values"] == "5"
    assert original["explicit_metric_conflict"] is False
    assert later["metric_reported_values"] == "4|5"
    assert later["explicit_metric_conflict"] is True
    assert later["unspecified_tons_statements"] == 2
    assert original["selected_empirical_mass"] is later["selected_empirical_mass"] is None


def test_postfreeze_origin_is_rejected(evidence):
    _, _, claims, _ = evidence
    with pytest.raises(ValueError, match="Information cutoff"):
        receipt_as_of(claims, date(2026, 10, 12))


def test_reported_first_receipt_and_purchase_plan_are_distinct(evidence):
    _, _, claims, _ = evidence
    by_id = {row["claim_id"]: row for row in claims}
    payment = by_id["EMT:trial_payment_note"]
    mass = by_id["EMT:trial_mass_note"]
    plan = by_id["EMT:indicative_monthly_purchases"]
    assert payment["native_quantity"] / mass["native_quantity"] == Decimal("138880")
    assert plan["evidence_role"] == "indicative_purchase_plan"
    assert plan["native_unit"] == "metric_tons_per_month"
    assert "EMT:indicative_monthly_purchases" not in receipt_as_of(
        claims, date(2026, 8, 17)
    )["visible_mass_claims"]


def test_exact_edgar_clock_and_document_link_are_checked(evidence):
    sources, specs, _, clocks = evidence
    assert clocks["EMT-Q2-10Q"]["info_public_date"] == "2026-08-17"
    assert "06:03:12" in clocks["EMT-Q2-10Q"]["public_clock_locator"]
    wrong = {**sources["EMT-Q2-10Q"], "source_url": sources["EMT-RECEIPT-8K"]["source_url"]}
    with pytest.raises(ValueError, match="does not identify exactly one filing"):
        load_material(ROOT, specs, sources | {"EMT-Q2-10Q": wrong})
