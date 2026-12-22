"""Check the printed marginals and the (unprinted) two-by-three table separately."""

import csv
from decimal import Decimal as D
import json
from pathlib import Path
import runpy

import numpy as np
import pytest
from scipy.optimize import linprog

from weaponized.semiconductors.longitudinal import intersection


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/semiconductor_longitudinal"


def rows(name):
    with (OUT / f"{name}.csv").open(newline="") as table:
        return list(csv.DictReader(table))


def test_bounds_against_freely_allocated_currency_cells():
    # Six sales cells (China/rest) x (ArFi, EUV, other). Impose total and
    # the three separate margins only, then solve both directions.
    selectors = np.array([[1, 1, 1, 0, 0, 0], [1, 0, 0, 1, 0, 0], [0, 1, 0, 0, 1, 0]])
    for row in rows("quarterly_bounds"):
        t, d = float(row["total_eur_m"]), float(row["half_step_eur_m"])
        shares = np.array([int(row[k]) for k in ("china_pct", "arfi_pct", "euv_pct")])[:, None]
        for prefix, eps, target in (("", .5, [1, 1]), ("stress_", 2, [1, 1]),
                                    ("arfi_", .5, [1, 0]), ("euv_", .5, [0, 1])):
            A = np.vstack((np.ones(6), -np.ones(6), selectors - (shares + eps)/100,
                           (shares - eps)/100 - selectors))
            b = np.array([t+d, d-t, 0, 0, 0, 0, 0, 0])
            for sign, side in ((1, "lower"), (-1, "upper")):
                result = linprog(sign * np.array(target + [0]*4), A_ub=A, b_ub=b)
                assert result.success
                assert result.fun * sign == pytest.approx(float(row[f"{prefix}{side}_eur_m"]), abs=1e-7)


def test_timing_and_scope_of_the_signed_comparison():
    changes = {(r["earlier"], r["later"]): r for r in rows("pairwise_changes")}
    assert len(changes) == 153
    r = changes["2024Q2", "2026Q2"]
    assert r["info_public_date"] == "2026-07-15" and r["common_net_label"] == "True"
    assert D(r["change_upper_eur_m"]) == D("-392.4925")
    assert D(r["stress_change_upper_eur_m"]) == D("-78.52")
    assert r["arfi_direction"] == r["euv_direction"] == "unresolved"
    assert changes["2025Q2", "2026Q2"]["direction"] == "unresolved"
    assert changes["2022Q1", "2026Q1"]["common_net_label"] == "False"
    replay = rows("vintage_replay")
    assert len(replay) == 72
    assert all((r["public_by_filing"] == "True") == (r["origin"] >= r["filing"]) and
               r["original_at_vintage_bytes_certified"] == "False" for r in replay)


def test_reject_bad_displays_and_mutated_original(tmp_path):
    with pytest.raises(ValueError):
        intersection(100, 1, 40, (80, 50))
    script = runpy.run_path(str(ROOT / "scripts/build_semiconductor_longitudinal.py"))
    raw = json.loads((ROOT / "metadata/semiconductor_longitudinal_sources.json").read_text())
    ref = next(s for s in raw if s["role"] == "chart")
    path = tmp_path / ref["archive_path"]
    path.parent.mkdir(parents=True)
    original = (ROOT / ref["archive_path"]).read_bytes()
    path.write_bytes(original[:-1] + b"x")
    with pytest.raises(ValueError, match="SEC bytes"):
        script["verified"](tmp_path, ref)
    readings = rows("chart_readings")
    first, repeat = readings[0], readings[3]
    for r in (first, repeat):
        for key in ("total_eur_m", "half_step_eur_m"):
            r[key] = D(r[key])
    assert script["reconciles"](first, repeat)
    assert not script["reconciles"](first, dict(repeat, china_pct="18"))


def test_issuer_qualifies_sales_recognition_and_service_scope():
    from weaponized.io.original_text import verify_original_quote

    raw = json.loads((ROOT / "metadata/semiconductor_longitudinal_sources.json").read_text())
    for source_id, clause in (
        ("ASML-2022Q3-exhibit", "This leads to a deferral of revenue recognition for those shipments "
         "until formal customer acceptance, but does provide our customers with earlier access to wafer output capacity"),
        ("ASML-2025Q4-exhibit", "Installed Base Management equals our net service and field option sales."),
    ):
        ref = next(s for s in raw if s["source_id"] == source_id)
        assert verify_original_quote(ROOT / ref["archive_path"], ref["sha256"], clause)


def test_annual_magnet_context_does_not_backdate_the_claim():
    claims = rows("annual_context")
    assert [r["locator"].split()[-1] for r in claims] == ["23", "23", "52"]
    assert claims[0]["event_or_report_period"] == "early 2024"
    assert all(r["info_public_date"] == "2026-02-25" and r["measured_qualified_flows"] == "False" for r in claims)
    sources = {r["source_id"]: r for r in json.loads((ROOT / "metadata/semiconductor_longitudinal_sources.json").read_text())}
    sources["ASML-FY25-report"]["info_public_date"] = "2024-01-01"
    script = runpy.run_path(str(ROOT / "scripts/build_semiconductor_longitudinal.py"))
    with pytest.raises(ValueError, match="availability clock"):
        script["annual_context"](ROOT, sources)
