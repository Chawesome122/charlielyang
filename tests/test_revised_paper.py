"""The numbers of the paper and its supplement against the saved outputs, and the links of the documents that go with them."""

import csv
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAPER, SUPPLEMENT = ((ROOT / f"manuscript/{name}.tex").read_text() for name in ("revised_paper", "revised_supplement"))
TEX = (PAPER + SUPPLEMENT).replace("U.S.\\ ", "U.S. ")
DOCS = ["theorem_map", "two_channels_review", "evidence_closure_table", "evidence_to_claims", "independent_review_packet", "literature_comparison", "publication_path_assessment", "schedule_risk_review",
        "equipment_trade_review", "weak_response_theorem", "response_design_theorem", "binding_action_theorem", "equilibrium_branch_review", "japan_exports_review", "japan_attribution_review", "japan_mechanism_review", "equipment_peer_panel_review",
        "identification_map_review", "leverage_erosion_theorem", "adaptation_signal_review", "lynas_heavy_supply_review", "feedback_certificates_review", "uncoupled_theorem", "magnet_assumption_ladder",
        "codex_verification_checklist", "economics_reader_overview", "submission_statements_template"]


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
    assert round(float(late["reallocation_that_cancels_t"])) == 62 and "It is gone if 62 were Chinese-made" in TEX and "rose by 97 tonnes to 194" in TEX


def test_formula_and_table():
    """The first-order effect in exact arithmetic at the printed baseline, with player 2 the target's side for player 1."""
    F = Fraction
    g, d = (F(12, 100), F(10, 100)), (F(8, 100), F(7, 100))
    kap, rho, a, harm, k, h, q = F(1, 2), F(1, 5), F(4, 5), F(1, 2), F(1), F(1, 20), F(3, 20)
    delta = k * k - q * q
    r = [g[i] / (g[i] + d[i]) for i in (0, 1)]
    m = [1 - x for x in r]
    u = [(k * a * m[i] + q * a * m[1 - i]) / delta for i in (0, 1)]
    parts = []

    def reply(i):                                      # equation (reply) of the appendix, symmetric values except growth and depreciation
        j = 1 - i
        G = [q * u[x] - harm * m[1 - x] - kap * h * u[1 - x] / (rho + kap) for x in (0, 1)]
        eta, sigma = h / (rho + 2 * kap), rho + 2 * kap
        phi = kap**2 * eta * k / (delta * sigma)
        A = g[i] * m[i] / (sigma * (1 - phi**2)) * kap * eta * q * a / (delta * (rho + kap + g[i] + d[i]))
        return k * kap**2 / (delta**2 * u[i]) * (-k * G[i] * phi * A / (rho + kap) + q * G[j] * A / (rho + kap))
    for i in (0, 1):
        j = 1 - i
        x, G = k * a * m[i] / (delta * u[i]), q * u[i] - harm * m[j] - kap * h * u[j] / (rho + kap)
        parts.append((-r[i] * u[i], -x * r[i] * u[i], -kap * g[i] * m[i] * k * a * (u[i] + q * G / delta) / ((rho + kap) * (rho + g[i] + d[i]) * delta * u[i]) + reply(i)))
    for name, row in zip(("Direct (the change in dependence)", "Reaction", "Restraint in advance"), zip(*parts)):
        assert f"{name} & " + " & ".join(f"$-{-float(v):.3f}$".replace("0.", ".") for v in row) in TEX
    assert "\\mathbf{-.489}" in TEX and round(float(sum(parts[0])), 3) == -.489 and round(float(sum(parts[1])), 3) == -.486
    saved = json.loads((ROOT / "outputs/scenario/weak_response/analysis.json").read_text())["baseline_total"]
    assert [float(sum(p)) for p in parts] == pytest.approx(saved, abs=1e-14)


def test_claims_stay_inside_the_evidence():
    for phrase in ("We estimate no response", "Hypothetical baseline", "no human has checked the proofs", "Not unique among all strategies", "No parameter is taken from the data and no equilibrium is tested against them", "Treat the results as unreviewed"):
        assert phrase in PAPER, phrase
    assert "no human has checked the proofs" in SUPPLEMENT and "That is self-review" in SUPPLEMENT
    assert not re.search(r"\b(first to|we are the first|for the first time)\b", TEX, re.I)


def test_cases_are_read_and_not_used_as_a_test():
    for phrase in ("The cases illustrate them and do not confirm them", "No parameter is taken from the data", "The cases do not test the theory", "so it is exploratory", "Scenario calculation, not an estimate"):
        assert phrase in PAPER, phrase


def test_two_channels_match_the_printed_numbers():
    table = {r["channel"]: r for r in rows("outputs/empirical/two_channels/attribution.csv")}
    percent = {c: f"{100 * float(r['part_of_rise_that_cancels']):.0f}" for c, r in table.items()}
    assert f"91.3 to 89.2 & {percent['magnets']}\\%" in PAPER and f"9.5 to 6.0 & {percent['machines']}\\%" in PAPER and "about two thirds of the gain under one other label" in PAPER
    for c, r in table.items():
        assert float(r["part_of_rise_that_cancels"]) < 1 and r["direction_identified"] == "False"
        assert f"Fell by {-float(r['recorded_share_change_points']):.1f} points or rose by up to {float(r['share_change_if_whole_rise_attributed_points']):.1f}" in PAPER
    total = lambda k: f"{float(table['magnets'][k]):,.0f}".replace(",", "{,}")
    assert f"{total('total_before')} t to {total('total_after')} t" in PAPER

def test_demand_table_matches_the_saved_scenario():
    found = {(r["channel"], r["start"], r["restriction"], r["response"]): float(r["demand_change_that_fits_percent"]) for r in rows("outputs/scenario/flow_equivalence/demand_requirement.csv")}
    show = lambda v, digits: f"${v:+.{digits}f}$".replace("0.", ".") if abs(v) < 1 else f"${v:+.{digits}f}$"
    for start in ("0.25", "rest"):
        cells = [" / ".join(show(found[c, start, "0.66", b], d) for b in ("-0.7", "0.0", "0.7")) for c, d in (("magnets", 1), ("machines", 0))]
        assert " & ".join(cells) in TEX, cells
    gap = lambda c, v: [100 * ((1 + found[c, s, v, "0.7"] / 100) / (1 + found[c, s, v, "-0.7"] / 100) - 1) for s in ("0.25", "rest")]
    assert round(min(gap("magnets", "0.66"))) == 2 and round(max(gap("magnets", "1.0"))) == 3
    assert round(min(gap("machines", "0.66"))) == 12 and round(max(gap("machines", "1.0"))) == 21
    flow = {r["channel"]: r for r in rows("outputs/empirical/two_channels/recorded_flows.csv")}
    for column, printed in (("original_change_percent", "$-13$ & $-44$"), ("all_origins_change_percent", "$-7$ & $+64$")):
        assert " & ".join(f"${float(flow[c][column]):+.0f}$" for c in ("magnets", "machines")) == printed and printed in PAPER.replace("^{\\,a}", "")


def test_supplier_table():
    found = {(r["contrast"], r["issuer"]): r for r in rows("outputs/empirical/equipment_peer_panel/contrasts.csv")}
    for name in ("2026H1 against 2025H1", "2026H1 against 2025H2", "2026Q2 against 2024Q2"):
        line = next(x for x in TEX.splitlines() if x.startswith(name))
        cells = [re.sub(r"[$\\]", "", c).strip() for c in line.replace("\\bottomrule", "").replace("\\midrule", "").split("&")[1:]]
        for issuer, cell in zip(("ASML", "Applied Materials", "Lam Research", "KLA", "Tokyo Electron"), cells):
            r = found[name, issuer]
            if r["disclosed"] == "False":
                assert cell == "missing"
                continue
            low, high = (round(100 * float(r[k])) for k in ("change_lower", "change_upper"))
            assert cell == (f"{low} to {high}" if low != high else str(low)), (name, issuer, cell)
