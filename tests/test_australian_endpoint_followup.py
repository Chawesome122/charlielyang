from collections import Counter
import json
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
BUILD = runpy.run_path(str(ROOT / "scripts/build_australian_endpoint_followup.py"))
SOURCES = {r["source_id"]: r for r in json.loads((ROOT / "metadata/australian_endpoint_followup_sources.json").read_text())}


def test_issuer_evidence_and_no_backdating():
    claims = BUILD["claims"](SOURCES)
    assert len(claims) == 34
    assert all(r["pdf_page"] for r in claims if r["locator"].startswith("PDF"))
    assert all(r["info_public_date"] <= "2026-10-11" and not r["original_at_vintage_bytes_certified"] for r in claims)
    later = dict(SOURCES)
    later["AUE-HAST-AR26"] = dict(SOURCES["AUE-HAST-AR26"], info_public_date="2025-09-30")
    with pytest.raises(ValueError, match="clock mismatch"):
        BUILD["claims"](later)


def test_phase_assignment_and_project_denominator():
    read = BUILD["read"]
    evidence = {row[0] for row in BUILD["SPECS"]}
    rows = read("native_project_rows")
    pairs = BUILD["adjudicate"](read("candidate_links"), rows, evidence)
    assert {(r["baseline_source_row"], r["followup_source_row"]) for r in pairs if r["strict_link"]} == {
        ("410", "356"), ("474", "431")}
    for scope, missing in (("strict", 1), ("lineage", 0)):
        panel = BUILD["panel"](read("coverage_links"), pairs, scope)
        rare = [r for r in panel if r["baseline_lexical_rare_earth"] == "True"]
        assert len(panel) == 386 and len(rare) == len({r["baseline_row"] for r in rare}) == 20
        assert not any(r["forecast_origin_eligible"] for r in panel)
        assert Counter(r["relation"] for r in rare) == Counter(unchanged=18-missing, advanced=1, receded=1,
                                                             baseline_only=missing)
        bounds = BUILD["endpoint_bounds"](rare, scope)
        assert [(r["lower"], r["upper"]) for r in bounds if r["initial_stage"] == "all_active"] == [
            (.05, (1+missing)/20), (0, missing/20)]
    next(r for r in rows if r["edition"] == "2025" and r["source_row"] == "431")["annual_new_capacity_printed"] = "15"
    with pytest.raises(ValueError, match="fingerprint"):
        BUILD["adjudicate"](read("candidate_links"), rows, evidence)


def test_route_preserves_total_rate_and_missing_delivery():
    evidence = {row[0] for row in BUILD["SPECS"]}
    row = BUILD["contract_constraints"](evidence)
    assert round(row["vhm_original_quantity_t"] / 1000) == row["iluka_rounded_concentrate_kt"]
    assert row["term_approx_years"] * row["average_concentrate_tpa_approx"] != row["vhm_original_quantity_t"]
    assert row["max_annual_quantity_t"] == row["realized_deliveries_t"] == row["qualified_supply_t"] == ""
    assert not row["forecast_origin_eligible"]
    with pytest.raises(ValueError, match="excerpts required"):
        BUILD["contract_constraints"](evidence - {"E-conditions"})
