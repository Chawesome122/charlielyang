from decimal import Decimal
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUILDER = runpy.run_path(str(ROOT / "scripts/build_semiconductor_revenue_bounds.py"))
RESULTS = ROOT / "data/processed/semiconductor_revenue_bounds"


def test_headquarters_reconstruction_uses_source_availability_and_matches_direct():
    rows = {row["origin"]: row for row in BUILDER["read_csv"](RESULTS / "origin_replay.csv")}
    assert rows["2025-11-19"]["fy2026_h1_headquarters_derived_usd_million"] == "13644"
    assert rows["2025-11-19"]["fy2026_q2_headquarters_derived_usd_million"] == ""
    assert rows["2026-05-19"]["fy2026_q2_headquarters_derived_usd_million"] == ""
    assert rows["2026-05-20"]["fy2026_q2_headquarters_derived_usd_million"] == "3985"
    assert rows["2026-05-20"]["fy2026_q2_headquarters_direct_usd_million"] == ""
    assert rows["2026-08-26"]["fy2026_q2_headquarters_direct_usd_million"] == "3985"


def test_same_quarters_decline_by_different_magnitudes_on_two_explicit_bases():
    rows = {row["geography_basis"]: row for row in BUILDER["read_csv"](RESULTS / "geography_comparison.csv")}
    assert rows["billing"]["q2_minus_q1"] == "-2753"
    assert rows["headquarters"]["q2_minus_q1"] == "-5674"
    assert rows["billing"]["shipping_location_identified"] == rows["headquarters"]["shipping_location_identified"] == "False"


def test_shipment_revenue_accounting_bound_retains_strictness_and_rounding():
    bound = BUILDER["licensed_contribution"]
    scale = tuple(map(Decimal, ("3985", "7880", "89023", ".01")))
    direct = bound(*scale)
    assert direct["licensed_revenue_upper_usd_million"] == Decimal("890.23")
    assert direct["residual_increase_lower_usd_million"] == Decimal("3004.77")
    assert direct["residual_lower_open"]
    assert direct["residual_increase_upper_usd_million"] == Decimal("3895")
    assert bound(*scale, Decimal(".5"))["residual_increase_lower_usd_million"] == Decimal("3003.765")
    with pytest.raises(ValueError, match="Positive geography increase"):
        bound(Decimal(3), Decimal(2), Decimal(5), Decimal(".01"))
