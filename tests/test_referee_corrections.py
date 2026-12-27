"""Corrections after the independent AI review of commit 78773f8: printed numbers, outward rounding and withdrawn wording."""

import csv
import hashlib
import json
import re
from decimal import Decimal, getcontext
from fractions import Fraction as F
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAPER = "".join((ROOT / f"manuscript/{name}.tex").read_text() for name in ("revised_paper", "revised_supplement"))
RECORD = (ROOT / "manuscript/main.tex").read_text()


def rows(path):
    return list(csv.DictReader((ROOT / path).open()))


def number(text):
    return Decimal(text.replace("−", "-").replace("+", "").replace("*", "").strip())


# --- outward rounding ---------------------------------------------------------------------------------------------

def test_certificate_table_is_rounded_against_the_claim():
    """Bounds from above are rounded up and the action margin down, for every printed row."""
    page = (ROOT / "docs/feedback_certificates_review.md").read_text()
    found = {r["name"]: r for r in rows("outputs/scenario/feedback_certificates/certificates.csv") if r["file"] == "points.json"}
    square = [r for r in rows("outputs/scenario/feedback_certificates/certificates.csv") if r["file"] == "response_square.json.gz"]
    assert len(square) == 139
    names = {"−.7, −.7": "common -0.70", "−.7, .7": "unequal -0.70,+0.70", "0, 0": "common +0.00", ".7, −.7": "unequal +0.70,-0.70", ".7, .7": "common +0.70",
             "Substitution scenario, .7": "scenario substitution"}
    checked = 0
    for line in page.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        group = [found[names[cells[0].replace("*", "")]]] if cells[0].replace("*", "") in names else square if cells[0].startswith("Response square, 139") else None
        if group is None or len(cells) != 6:
            continue
        exact = [max(Decimal(r["one_step"]) for r in group), max(Decimal(r["two_step"]) for r in group), max(Decimal(r["contraction"]) for r in group),
                 min(Decimal(r["action_margin"]) for r in group), max(Decimal(r[k]) for r in group for k in ("action_error_us", "action_error_china"))]
        for i, (cell, true) in enumerate(zip(cells[1:], exact)):
            shown = number(cell)
            assert shown <= true if i == 3 else shown >= true, (cells[0], i)
            assert abs(shown - true) <= abs(true) * Decimal(".1") + Decimal(".001")
        checked += 1
    assert checked == 7


def test_decomposition_rows_contain_the_exact_catch_up():
    """The first published table printed an interval that missed ln(8/15)."""
    getcontext().prec = 40
    exact = {"us": (Decimal(8) / Decimal(15)).ln(), "china": (Decimal(7) / Decimal(17) / Decimal(".75")).ln()}
    table = rows("outputs/scenario/erosion_theorem/decomposition.csv")
    assert len(table) == 50
    for r in table:
        assert Decimal(r["catch_up_low"]) <= exact[r["side"]] <= Decimal(r["catch_up_high"])
        for part in ("catch_up", "adaptation", "withdrawal", "total"):
            assert Decimal(r[f"{part}_low"]) <= Decimal(r[f"{part}_high"])


def test_which_part_is_largest_is_stated_as_found():
    size = lambda r, k: min(abs(Decimal(r[f"{k}_low"])), abs(Decimal(r[f"{k}_high"])))
    top = lambda r, k: max(abs(Decimal(r[f"{k}_low"])), abs(Decimal(r[f"{k}_high"])))
    table = rows("outputs/scenario/erosion_theorem/decomposition.csv")
    assert all(top(r, "adaptation") < min(size(r, "catch_up"), size(r, "withdrawal")) for r in table)
    assert sum(size(r, "withdrawal") > top(r, "catch_up") for r in table) == 25 == sum(size(r, "catch_up") > top(r, "withdrawal") for r in table)


def test_long_run_ranges_are_rounded_outward_everywhere():
    tiles = json.loads((ROOT / "outputs/scenario/rest_state/tiles.json").read_text())
    span = {k: (min(F(t[k][0]) for t in tiles), max(F(t[k][1]) for t in tiles)) for k in ("dL_0_0", "dL_1_1", "dL_0_1", "dL_1_0", "dKept_0_0", "dKept_1_1", "dGap_0", "dGap_1")}
    for r in rows("outputs/scenario/rest_state/signs.csv"):
        assert F(r["lowest"]) <= span[r["quantity"]][0] and span[r["quantity"]][1] <= F(r["highest"])
    page = (ROOT / "docs/equilibrium_branch_review.md").read_text()
    printed = {"China's response on long-run U.S. leverage": ["dL_0_0"], "U.S. response on long-run Chinese leverage": ["dL_1_1"], "China's response on the share the U.S. keeps": ["dKept_0_0"],
               "U.S. response on the share China keeps": ["dKept_1_1"], "China's response on the U.S. lead in shares": ["dGap_0"], "U.S. response on the U.S. lead in shares": ["dGap_1"],
               "Either response on the *same* side's own leverage": ["dL_0_1", "dL_1_0"]}
    for words, keys in printed.items():
        low, high = map(number, re.search(re.escape(words) + r" \| (\S+) to (\S+) \|", page).groups())
        for k in keys:
            assert F(low) <= span[k][0] and span[k][1] <= F(high), words
    low, high, low2, high2 = map(number, re.search(r"Everywhere on the square\} & \$(\S+)\$ to \$(\S+)\$ & \$(\S+)\$ to \$(\S+)\$", PAPER).groups())
    assert F(low) <= span["dL_0_0"][0] and span["dL_0_0"][1] <= F(high) and F(low2) <= span["dL_1_1"][0] and span["dL_1_1"][1] <= F(high2)
    assert "by .27 to .76 log points per unit" in RECORD and F(-76, 100) <= span["dL_0_0"][0] and span["dL_0_0"][1] <= F(-27, 100)


# --- magnets ------------------------------------------------------------------------------------------------------

def test_attribution_numbers_and_their_direction():
    late = [r for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["window"].startswith("August")]
    assert {f"{float(r['direct_match_not_chinese_that_secures_the_fall_t']):.0f}" for r in late} == {"132"}
    assert "more than 132 tonnes are matched to direct shipments that were not Chinese-made" in PAPER and "exceeds 132.1 tonnes" in RECORD
    most = [float(r["direct_supply_most_t"]) for r in late]
    assert (round(min(most)), round(max(most))) == (157, 182) and "as large as 157 to 182 tonnes" in RECORD
    earlier = [float(r["direct_supply_most_at_earlier_share_t"]) for r in late]
    assert (round(min(earlier)), round(max(earlier))) == (76, 86) and "only 76 to 86 tonnes" in RECORD
    assert max(earlier) < 132 < min(most)          # could secure in principle, never at the earlier product mix


def test_lag_numbers_in_both_manuscripts():
    a = json.loads((ROOT / "outputs/empirical/lag_allocation/analysis.json").read_text())
    assert a["part_of_the_exports_used_that_must_be_sintered"] >= .95 and "at least 95\\% of them were sintered neodymium magnets" in PAPER
    earlier = [float(r["earlier_sintered_share_most"]) for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["window"].startswith("August")]
    assert round(100 * max(earlier)) == 48 and "at most 48\\%" in RECORD          # no shipping time: replaced in the paper by the bound on one rule
    ceiling = {(r["lag_min_months"], r["first_export_month"]): float(r["largest_sintered_part_of_direct_exports"]) for r in rows("outputs/empirical/attribution_windows/sintered_ceiling.csv")}
    assert round(100 * ceiling["1", "202412"]) == 62 and "than any six months before the step allow (62\\%)" in PAPER and "at most 48" not in PAPER
    assert not a["one_common_lag_covers_the_line"] and a["mixed_lags_of_one_and_two_months_cover_the_line"] and not a["actual_route_identified"]


def test_feed_numbers_follow_the_first_quarter_and_not_the_pool():
    balance = {(r["grade"], r["quarter"]): r for r in rows("outputs/empirical/japan_mechanism/quarterly_balance.csv")}
    uh = balance["UH", "2026Q1"]
    assert f"{float(uh['dy_oxide_needed_t_high']):.1f}" == "8.1" and float(uh["lynas_dy_tb_output_t"]) == 8 and float(uh["three_quarters_if_proportional_t"]) == 6
    assert uh["need_exceeds_all_output"] == "True"
    assert "would need 8.1 tonnes of dysprosium oxide, against 8 tonnes" in PAPER and "would be 6 tonnes" in PAPER
    stock = {(r["grade"], r["first_quarter"], float(r["part_of_dy_tb_output_available"]), int(r["quarters_from_oxide_to_import"]), float(r["assumed_recovery"])): float(r["opening_stock_needed_t_high"])
             for r in rows("outputs/empirical/japan_mechanism/opening_stock.csv")}
    assert [f"{stock['UH', '2026Q1', .75, lag, rec]:.1f}" for lag, rec in ((0, 1), (1, 1), (1, .8))] == ["2.1", "12.2", "16.8"]
    assert "2.1 tonnes if oxide becomes an import within the quarter, 12.2 with one quarter in between, and 16.8" in RECORD


# --- equipment ----------------------------------------------------------------------------------------------------

def test_revenue_shares_come_from_the_printed_amounts():
    amounts = {"Applied Materials": ((4322, 14402), (4593, 17025)), "Lam Research": ((3303860, 9891568), (3718691, 12563726)), "KLA": ((1751738, 6237770), (1786311, 7072634))}
    found = {(r["issuer"], r["period"]): r for r in rows("outputs/empirical/equipment_peer_panel/revenue_shares.csv")}
    for issuer, pairs in amounts.items():
        for period, (china, total) in zip(("2025H1", "2026H1"), pairs):
            r = found[issuer, period]
            assert float(r["china_share_lower"]) - 1e-6 <= china / total <= float(r["china_share_upper"]) + 1e-6
    firms = {i for i, _ in found}
    assert len(firms) == 5 and all(float(found[i, "2026H1"]["china_share_upper"]) < float(found[i, "2025H1"]["china_share_lower"]) for i in firms)
    for period in ("2025H1", "2026H1"):
        cells = []
        for issuer in ("ASML", "Applied Materials", "Lam Research", "KLA", "Tokyo Electron"):
            low, high = (f"{100 * float(found[issuer, period][k]):.1f}" for k in ("china_share_lower", "china_share_upper"))
            cells.append((low, high))
        line = next(x for x in PAPER.splitlines() if x.startswith(f"China's share, {period}"))
        printed = [c.replace("\\\\", "").replace("\\bottomrule", "").strip() for c in line.split("&")[1:]]
        for text, (low, high) in zip(printed, cells):
            assert text == low or text == high or text == f"{low}--{high}", (period, text, low, high)


def test_the_registered_classifier_was_not_refitted():
    a = json.loads((ROOT / "outputs/empirical/equipment_peer_panel/analysis.json").read_text())
    assert a["registered_outcome"] == "asml_specific_decline" and a["all_five_revenue_shares_fell"]
    assert {r["rule_wording"] for r in a["outcomes"] if r["contrast"] == "2026H1 against 2025H1"} == {"asml_specific_decline"}
    assert all(r["full_unit_rounding"] == r["rule_wording"] for r in a["outcomes"])
    assert not any(a[k] for k in ("causal_effect_identified", "original_bytes_verified_for_all_us_peers"))


def test_relative_retention_leaves_the_common_factor_free():
    """Two opposite splits into a common factor and own factors give the same data exactly."""
    kept = {"ASML": F(7, 10), "Applied Materials": F(4593, 4322), "Lam Research": F(3718691, 3303860), "KLA": F(1786311, 1751738), "Tokyo Electron": F(4136, 4367)}
    for common in (F(1), kept["ASML"], F(1, 3), F(5, 4)):
        own = {i: r / common for i, r in kept.items()}
        assert all(common * own[i] == kept[i] for i in kept)
        assert all(own["ASML"] / own[i] == kept["ASML"] / kept[i] for i in kept)
    a = json.loads((ROOT / "outputs/empirical/identification_map/analysis.json").read_text())
    assert a["common_factor_identified"] is False and a["licensing_effect_identified"] is False and a["pairs"] == 22
    bounds = rows("outputs/empirical/identification_map/supplier_factor_bounds.csv")
    now = [r for r in bounds if r["contrast"].startswith("2026")]
    assert len(now) == 17 and all(float(r["relative_retention_high"]) < 1 for r in now)
    wide = [r for r in now if float(r["relative_retention_high_full_unit"]) >= 1]
    assert [(r["contrast"], r["peer"]) for r in wide] == [("2026Q1 against 2025Q1", "Tokyo Electron")]


def test_provenance_keeps_reading_and_verification_apart():
    a = json.loads((ROOT / "outputs/empirical/equipment_peer_panel/analysis.json").read_text())
    text = json.dumps(a["provenance"])
    assert "this run" not in text and "verified" not in text                     # nothing here may depend on what one checkout happens to hold
    check = json.loads((ROOT / "outputs/diagnostics/equipment_source_check.json").read_text())
    assert "this run only" in check["meaning"]
    shares = rows("outputs/empirical/equipment_peer_panel/revenue_shares.csv")
    assert {r["issuer"] for r in shares if r["total_source"] == "referee_transcription"} == {"Applied Materials", "Lam Research"}


# --- wording, locks ------------------------------------------------------------------------------------------------

WITHDRAWN = ("foreign access did not shrink", "could have covered grades up to UH", "too little to cancel the decline", "A shock common to all suppliers cannot explain", "A common shock to Chinese demand cannot account",
             "4 to 15 roots", "exactly one of them stable", "only the certified branch had a stable rest state", "The angle between", "possible to UH", "own factor is below one", "Japan's own records show no such rise")


@pytest.mark.parametrize("path", ["manuscript/revised_paper.tex", "manuscript/revised_supplement.tex", "manuscript/main.tex", "manuscript/claims.json", "docs/evidence_to_claims.md", "docs/identification_map_review.md", "docs/equipment_peer_panel_review.md",
                                  "docs/equipment_trade_review.md", "docs/japan_attribution_review.md", "docs/japan_mechanism_review.md", "docs/adaptation_signal_review.md", "docs/evidence_closure_table.md", "docs/literature_comparison.md", "RESEARCH_STATUS.md"])
def test_withdrawn_statements_are_gone(path):
    text = (ROOT / path).read_text()
    for phrase in WITHDRAWN:
        assert phrase not in text, phrase


def test_locked_predictions_match_a_digest_written_here():
    """Pinned independently of the script that produced the file."""
    data = (ROOT / "outputs/empirical/australian_locked_forecast/predictions.csv").read_bytes()
    assert hashlib.sha256(data).hexdigest() == "2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a"
    assert hashlib.sha256((ROOT / "configs/game.yaml").read_bytes()).hexdigest() == "8c36ca06ed22e8ca42516c2b677cadea4b0a82e21065b77c103538cc2e0c0d3b"


def test_paper_states_the_horizons_and_what_programs_do_not_check():
    a = json.loads((ROOT / "outputs/scenario/binding_actions/analysis.json").read_text())
    assert f"({a['smallest_horizon_years']} to {a['largest_horizon_years']} model years)" in PAPER
    assert "no program tests them" in PAPER and "It does not test the written argument" in RECORD and not a["referee_saw_this_construction"]


def test_resume_refuses_changed_outputs():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import replicate
    source = Path(replicate.__file__).read_text()
    assert 'saved.get("evidence_state") == evidence_state()' in source
    assert replicate.evidence_state() == replicate.evidence_state()




def test_literature_record_separates_read_from_unread():
    record = json.loads((ROOT / "metadata/theory_literature_sources.json").read_text())
    assert len(record["read"]) == 12 and len(record["not_read"]) == 23 and not any(r["read"] for r in record["not_read"])
    for r in record["read"]:
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"]) and r["retrieved_utc"].startswith(("2026-12-23", "2026-12-24", "2026-12-27")) and r["archive_path"] is None and not r["original_at_vintage_bytes_certified"]
    page = (ROOT / "docs/literature_comparison.md").read_text()
    assert "No statement here is a priority claim" in page and "appears to be new" not in page.lower()
    assert "We know of no earlier statement of these results, and a specialist should check that." in PAPER and "later versions not read" in (ROOT / "manuscript/primary_sources.bib").read_text()


def test_zero_response_game_is_linear_quadratic():
    """The sentence in Related work: at zero response the drift is affine and payoffs are quadratic."""
    import sympy as sp
    r, s, u, v, g, d, k, b, a, dd, kk, h, bb, q, rr = sp.symbols("r s u v g d k b a dd kk h bb q rr")
    drift = g * (1 - r) * sp.exp(b * s) - d * r
    assert sp.total_degree(sp.expand(drift.subs(b, 0)), r, s) == 1 and drift.has(sp.exp)
    payoff = a * u * (1 - r) - dd * v * (1 - rr) - kk / 2 * u ** 2 - h / 2 * s ** 2 + bb * rr + q * u * v
    assert sp.Poly(payoff, r, rr, s, u, v).total_degree() == 2
    assert "At zero response our game is linear-quadratic" in PAPER


def test_share_and_amount_are_not_mixed():
    """The machine channel needs 61% of the Malaysian rise in dollars and 67% in share."""
    page = (ROOT / "docs/equipment_trade_review.md").read_text()
    assert "*in share* | [64%](japan_attribution_review.md) | [67%](two_channels_review.md) |" in page and "*in the amount itself*" in page
    assert "did not fall in \\emph{dollars}. For its \\emph{share} not to fall, 67\\% is needed" in PAPER


def test_the_one_full_unit_exception_is_printed_wherever_the_ordering_is():
    import csv
    found = [(r["contrast"], r["peer"], float(r["relative_retention_high_full_unit"])) for r in csv.DictReader((ROOT / "outputs/empirical/identification_map/supplier_factor_bounds.csv").open()) if r["contrast"].startswith("2026")]
    assert [(c, p) for c, p, v in found if v >= 1] == [("2026Q1 against 2025Q1", "Tokyo Electron")] and f"{max(v for *_, v in found):.3f}" == "1.011"
    for text in (PAPER, (ROOT / "docs/equipment_peer_panel_review.md").read_text(), (ROOT / "docs/evidence_to_claims.md").read_text()):
        assert "1.011" in text


def test_magnet_ladder_uses_the_saved_bounds():
    import csv
    row = next(r for r in csv.DictReader((ROOT / "outputs/empirical/japan_attribution/thresholds.csv").open()) if r["window"].startswith("August") and r["lag_months"] == "0")
    after, japan, before = float(row["china_share_after"]), float(row["us_line_after_t"]), float(row["china_share_before"])
    total = float(row["reallocation_that_cancels_t"]) / (before - after)
    assert round(100 * (after + japan / total), 1) == 95.8 and round(100 * (after + japan / total - before), 1) == 4.5
    page = (ROOT / "docs/magnet_assumption_ladder.md").read_text()
    first = next(r for r in rows("outputs/empirical/two_channels/attribution.csv") if r["channel"] == "magnets")
    assert round(100 * (after - before - float(row["us_line_before_t"]) / float(first["total_before"])), 1) == -6.0
    assert "between −6.0 and +4.5 points" in page and "between $-6.0$ and $+4.5$ points" in PAPER
    assert "36.3, 17.7 or 12.0 t" in page
    lots = [float(r["uncovered_kg"]) / 1e3 for r in rows("outputs/empirical/lag_allocation/coverage.csv") if r["same_lag_for_all_lots"] == "True"]
    assert [f"{v:.1f}" for v in lots] == ["46.5", "30.4", "32.8"] and "46.5, 30.4 or 32.8 t" in page and "47, 30 or 33 tonnes did not come directly" in PAPER


def test_withdrawn_search_is_named_as_withdrawn():
    assert "left out the curvature of policies. It is withdrawn, with every statement on stability or the number of rest states drawn from it" in PAPER
