"""Mixed shipping times: exact feasibility, the referee's witness, and the direction of every bound."""

import csv
import json
import random
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

import pytest

from weaponized.rare_earths import japan_attribution as ja
from weaponized.rare_earths import lag_allocation as la
from weaponized.rare_earths.japan_mechanism import opening_stock

ROOT = Path(__file__).resolve().parents[1]
# Printed in the referee's report on commit 78773f8: arrival month, (two months earlier, one month earlier), kg
REFEREE = {"202508": (27842, 18153), "202509": (24030, 10527), "202510": (28775, 8576), "202511": (16400, 23206), "202512": (24327, 11996)}


def rows(path):
    return list(csv.DictReader((ROOT / path).open(encoding="utf-8")))


MONTHLY = {r["month"]: r for r in rows("outputs/empirical/japan_exports/monthly.csv")}
DIRECT = {m: Q(r["japan_exports_to_us_kg"]) for m, r in MONTHLY.items()}
LINE = {m: Q(r["us_sintered_line_kg"]) for m, r in MONTHLY.items()}


def test_referee_allocation_is_feasible_and_ours_reproduces_it():
    flows = {("direct", la.label(la.index(d) - back), d, "sintered"): Q(v) for d, pair in REFEREE.items() for back, v in zip((2, 1), pair)}
    supply = {("direct", m): v for m, v in DIRECT.items()}
    demand = {(d, "sintered"): LINE[d] for d in REFEREE}
    la.check(flows, supply, demand, 1, 2)
    assert sum(flows.values()) == 193832
    mine, short = la.earliest_first(DIRECT, {d: LINE[d] for d in REFEREE}, 1, 2)
    assert not any(short.values()) and {("direct", s, d, "sintered"): v for (s, d), v in mine.items()} == flows
    # one kilogram more from an exhausted month is refused
    bad = dict(flows)
    bad["direct", "202506", "202508", "sintered"] += 1
    with pytest.raises(ValueError, match="twice"):
        la.check(bad, supply, demand, 1, 2)
    with pytest.raises(ValueError, match="window"):
        la.check(flows, supply, demand, 1, 1)


def test_no_single_lag_covers_the_line():
    for lag in (0, 1, 2):
        _, short = la.earliest_first(DIRECT, {d: LINE[d] for d in REFEREE}, lag, lag)
        pooled = sum(LINE[d] for d in REFEREE) - sum(DIRECT[la.label(la.index(d) - lag)] for d in REFEREE)
        assert sum(short.values()) >= pooled > 0
    saved = json.loads((ROOT / "outputs/empirical/lag_allocation/analysis.json").read_text())
    assert not saved["one_common_lag_covers_the_line"] and saved["mixed_lags_of_one_and_two_months_cover_the_line"]
    assert not (saved["actual_route_identified"] or saved["misdeclaration_shown"])


def test_earliest_first_is_optimal_by_brute_force():
    rng = random.Random(3)
    months = ["202501", "202502", "202503", "202504"]
    for _ in range(60):
        have, want = {m: rng.randint(0, 3) for m in months[:3]}, {m: rng.randint(0, 3) for m in months[1:]}
        lo, hi = rng.choice([(0, 1), (1, 2), (0, 2)])
        arcs = [(s, d) for s in have for d in want if lo <= la.index(d) - la.index(s) <= hi]
        best = 0
        for x in product(*(range(min(have[s], want[d]) + 1) for s, d in arcs)):
            if all(sum(v for v, a in zip(x, arcs) if a[0] == s) <= have[s] for s in have) and all(sum(v for v, a in zip(x, arcs) if a[1] == d) <= want[d] for d in want):
                best = max(best, sum(x))
        assert sum(la.earliest_first(have, want, lo, hi)[0].values()) == best


def test_saved_whole_heading_allocation_obeys_both_rules():
    flows = {(r["route"], r["exported"], r["arrived"], r["line"]): Q(r["kg"]) for r in rows("outputs/empirical/lag_allocation/allocations.csv") if r["example"].startswith("whole")}
    year = [f"2025{m:02d}" for m in range(1, 13)]
    onward = {m: Q(r["japan_exports_to_canada_kg"]) + Q(r["japan_exports_to_mexico_kg"]) for m, r in MONTHLY.items()}
    supply = {("direct", m): v for m, v in DIRECT.items()} | {("onward", m): v for m, v in onward.items()}
    demand = {(d, "sintered"): LINE[d] for d in year} | {(d, "other"): Q(MONTHLY[d]["us_heading_from_japan_kg"]) - LINE[d] for d in year}
    la.check(flows, supply, demand, 1, 2)
    assert not any(a[0] == "onward" and a[3] == "sintered" for a in flows)
    assert float(sum(v for a, v in flows.items() if a[0] == "onward")) == pytest.approx(92889.86)       # the referee's figure


def test_joint_certificate_accepts_and_refuses():
    exports = {("direct", "202501"): (Q(10), Q(500)), ("onward", "202501"): (Q(5), Q(250))}
    least = dict(direct=1, onward=1)
    ok = la.joint_system(exports, {("202502", "sintered"): (Q(8), Q(400))}, least, 2, (10, 100))
    assert la.joint_status(ok)[0] == "feasible"
    dear = la.joint_system(exports, {("202502", "sintered"): (Q(8), Q(790))}, least, 2, (10, 100))        # more value than was sent
    status, gap = la.joint_status(dear)
    assert status == "infeasible, certified" and gap < 0
    saved = rows("outputs/empirical/lag_allocation/mass_and_value.csv")
    assert len(saved) == 12 and all(r["status"] == ("feasible" if r["shipping"].startswith("direct zero") and r["unit_value_low_usd_per_kg"] == "10" else "infeasible, certified") for r in saved)


def test_direct_supply_bounds_the_rest_from_below_only():
    line, shipped, cancel = 193.832, 157.484, 61.702905
    assert ja.not_direct_least(line, shipped) == pytest.approx(36.348)
    turn = ja.direct_match_that_secures(line, cancel)
    assert turn == pytest.approx(132.129095)
    # the referee's example: every matched kilogram Japanese-made, full sintered share, and still enough left
    part = ja.chinese_part(line, cancel, 130.)
    assert part["chinese_made_most"] == pytest.approx(63.832) and not part["share_fall_is_certain"]
    assert not ja.chinese_part(line, cancel, turn - .01)["share_fall_is_certain"] and ja.chinese_part(line, cancel, turn + .01)["share_fall_is_certain"]
    assert ja.chinese_part(line, cancel, 0.)["chinese_made_most"] == line
    for r in rows("outputs/empirical/japan_attribution/sensitivity.csv"):
        most = float(r["line_t"]) - float(r["matched_t"])
        assert float(r["chinese_made_least_t"]) == 0 and float(r["chinese_made_most_t"]) == pytest.approx(most, abs=1e-3)
        assert (r["share_fall_is_certain"] == "True") == (float(r["matched_t"]) > turn + 1e-3)


def test_opening_stock_needs_timing():
    assert opening_stock([8., 1.], [6., 14.], 0) == 2                                    # pooled supply 20 covers 9, the first period does not
    assert opening_stock([1., 8.], [6., 14.], 0) == 0
    assert opening_stock([8., 1.], [6., 14.], 1) == 8 and opening_stock([4.], [4.], 0, .5) == 4
    with pytest.raises(ValueError):
        opening_stock([1.], [1.], 0, 0.)


def test_first_quarter_at_grade_uh_exceeds_all_reported_output():
    cells = [r for r in rows("data/processed/monthly_magnet_trade/country_month.csv") if r["partner_code"] == "392"]
    mass = lambda y: sum(int(float(r["mass_kg"])) for r in cells if r["month"] in (f"{y}-01", f"{y}-02", f"{y}-03"))
    added = mass(2026) - mass(2024)
    assert added == 108817
    need = Q(added, 1000) * Q(65, 1000) * Q(372998, 325000)
    r = next(r for r in rows("outputs/empirical/japan_mechanism/quarterly_balance.csv") if (r["grade"], r["quarter"]) == ("UH", "2026Q1"))
    assert float(r["dy_oxide_needed_t_low"]) == pytest.approx(float(need)) and need > 8 and r["need_exceeds_all_output"] == "True"
    stock = {(s["first_quarter"], s["part_of_dy_tb_output_available"], s["quarters_from_oxide_to_import"], s["assumed_recovery"]): float(s["opening_stock_needed_t_low"])
             for s in rows("outputs/empirical/japan_mechanism/opening_stock.csv") if s["grade"] == "UH"}
    assert stock["2026Q1", "0.75", "0", "1"] == pytest.approx(float(need) - 6) and stock["2025Q3", "0.75", "0", "1"] == 0
    text = (ROOT / "docs/lynas_heavy_supply_review.md").read_text()
    assert "all Lynas HRE oxide output" in text
