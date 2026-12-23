"""The revised paper's numbers against the saved outputs, and the links of the documents that go with it."""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEX = (ROOT / "manuscript/revised_paper.tex").read_text()
DOCS = ["evidence_closure_table", "evidence_to_claims", "independent_review_packet", "literature_comparison", "publication_path_assessment", "schedule_risk_review",
        "equipment_trade_review", "weak_response_theorem", "response_design_theorem", "binding_action_theorem", "equilibrium_branch_review"]


def rows(path):
    return list(csv.DictReader((ROOT / path).open()))


@pytest.mark.parametrize("name", DOCS)
def test_links_resolve(name):
    page = ROOT / f"docs/{name}.md"
    for target in re.findall(r"\]\(([^)]+)\)", page.read_text()):
        if target.startswith("http"):
            continue
        path, _, anchor = target.partition("#")
        file = (page.parent / path).resolve() if path else page
        assert file.exists(), target
        if anchor and file.suffix == ".md":
            slugs = {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"^#+ (.+)$", file.read_text(), re.M)}
            assert anchor in slugs, target


def test_trade_numbers():
    a = json.loads((ROOT / "outputs/empirical/equipment_trade/analysis.json").read_text())["exploratory"]
    assert f"{100 * a['share_of_gain_that_cancels_us_origin_fall']:.0f}\\%" == "61\\%" and "If 61\\% of that rise" in TEX
    change = {r["origin"]: r for r in rows("outputs/empirical/equipment_trade/changes.csv") if (r["from_year"], r["to_year"]) == ("2024", "2025")}
    us = change["United States"]
    assert f"U.S. origin fell {-float(us['china_records_percent']):.0f}\\% ({-float(us['exporter_records_percent']):.0f}\\% in U.S. records)" in TEX
    late = next(r for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["lag_months"] == "0" and "2025" in r["window"] and "Aug" in r["window"] or "late" in r["window"])
    assert round(float(late["reallocation_that_cancels_t"])) == 62 and "If 62 of the 194 tonnes" in TEX


def test_formula_and_table():
    """Theorem 4 in exact arithmetic at the printed baseline, with player 2 the target's side for player 1."""
    F = Fraction
    g, d = (F(12, 100), F(10, 100)), (F(8, 100), F(7, 100))
    kap, rho, a, harm, k, h, q = F(1, 2), F(1, 5), F(4, 5), F(1, 2), F(1), F(1, 20), F(3, 20)
    delta = k * k - q * q
    r = [g[i] / (g[i] + d[i]) for i in (0, 1)]
    m = [1 - x for x in r]
    u = [(k * a * m[i] + q * a * m[1 - i]) / delta for i in (0, 1)]
    parts = []
    for i in (0, 1):
        j = 1 - i
        x, G = k * a * m[i] / (delta * u[i]), q * u[i] - harm * m[j] - kap * h * u[j] / (rho + kap)
        parts.append((-r[i] * u[i], -x * r[i] * u[i], -kap * g[i] * m[i] * k * a * (u[i] + q * G / delta) / ((rho + kap) * (rho + g[i] + d[i]) * delta * u[i])))
    for name, row in zip(("Direct", "Reaction", "Restraint in advance"), zip(*parts)):
        assert f"{name} & " + " & ".join(f"$-{-float(v):.3f}$".replace("0.", ".") for v in row) in TEX
    assert "\\mathbf{-.489}" in TEX and round(float(sum(parts[0])), 3) == -.489 and round(float(sum(parts[1])), 3) == -.486
    saved = json.loads((ROOT / "outputs/scenario/weak_response/analysis.json").read_text())["baseline_total"]
    assert [float(sum(p)) for p in parts] == pytest.approx(saved)


def test_claims_stay_inside_the_evidence():
    for phrase in ("We estimate no response", "All game parameters are hypothetical", "have had no outside review", "Equilibrium uniqueness is open"):
        assert phrase in TEX
    assert not re.search(r"\b(first to|we are the first|for the first time)\b", TEX, re.I)
