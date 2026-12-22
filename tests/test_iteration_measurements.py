"""Magnet, equipment and Australian challenge calculations."""

import csv
from datetime import date
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import linprog
from scipy.stats import fisher_exact

from weaponized.forecast.australian_benchmarks import (
    composition_split, held_out, loss_gap_bounds, mantel_haenszel, rank_accuracy, sponsor_partitions, stratified_exact,
)
from weaponized.rare_earths.magnet_diversification import (
    CHINA, breakeven_eligibility_ratio, composition, growth_contributions, robust_scores, tie_mass, totals,
    uncertain_mass_share_bounds,
)
from weaponized.semiconductors.china_sales import add, align, breakeven_error, change, china_total, direction, ordering, retention

ROOT = Path(__file__).resolve().parents[1]
rows = lambda path: list(csv.DictReader((ROOT / path).open(encoding="utf-8")))


def test_origin_contributions_and_disputed_mass():
    before, after = {CHINA: 80, "a": 15, "b": 5}, {CHINA: 70, "a": 10, "c": 20}
    parts = growth_contributions(before, after)
    assert sum(r["change"] for r in parts) == 10
    assert sum(r["contribution_to_china_share_change"] for r in parts) == pytest.approx(-.1)
    low, high = uncertain_mass_share_bounds(before, after, 15)
    trial = [.7 - 80 / (85 + m) for m in np.linspace(0, 15, 50)]
    assert (low, high) == pytest.approx((min(trial), max(trial)))
    tie = tie_mass(before, after)
    assert 80 / (80 + tie) == pytest.approx(.7)
    assert breakeven_eligibility_ratio(20, 30) == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        uncertain_mass_share_bounds(before, after, 21)
    assert robust_scores([1, 1.1, .9, 1, 50])[-1] > 10


def test_missing_months_are_errors_and_sensitivities_are_separate():
    cells = {("2024-04", CHINA): {"mass_kg": 3}, ("2024-04", 276): {"mass_kg": 1}}
    assert composition(totals(cells, ["2024-04"]))["china_share"] == .75
    assert composition(totals(cells, ["2024-04"], "germany_excluded"))["china_share"] == 1
    with pytest.raises(ValueError):
        totals(cells, ["2024-04", "2024-05"])
    with pytest.raises(ValueError):
        totals(cells, ["2024-04"], "favourable_origin_only")


def test_released_magnet_levels_match_a_separate_reading():
    total = {}
    for r in rows("data/processed/monthly_magnet_trade/country_month.csv"):
        month = r["month"]
        if month[5:7] <= "07":
            key = month[:4], int(r["partner_code"]) == CHINA
            total[key] = total.get(key, 0) + int(r["mass_kg"])
    assert total["2024", True] == 3476467 and total["2024", False] == 499844
    assert total["2026", True] == 3019826 and total["2026", False] == 664048


def test_sales_interval_operations():
    low, high = china_total(6600, 50, 14)
    assert (float(low), float(high)) == pytest.approx((884.25, 964.25))
    assert add([(1, 2), (3, 5)]) == (4, 7) and direction(change((4, 5), (1, 3))) == "decrease"
    assert retention((0, 2), (1, 1)) == (.5, None)
    assert ordering((F(1, 4), F(1, 2)), (F(3, 4), 1)) == "equipment_lower"
    assert ordering((F(1, 4), F(3, 4)), (F(3, 4), 1)) == "unresolved"
    assert float(breakeven_error(lambda e: e <= F(7, 3))) == pytest.approx(7 / 3)
    assert breakeven_error(lambda e: False) is None


@pytest.mark.parametrize("cap", [1, 2, 4, None])
def test_date_alignment_matches_a_daily_linear_program(cap):
    months = [(date(2026, 3, 1), date(2026, 3, 31), 310), (date(2026, 4, 1), date(2026, 4, 30), 600)]
    start, end = date(2026, 3, 20), date(2026, 4, 25)
    low, high = align(months, start, end, cap)
    expected = np.zeros(2)
    for first, last, mass in months:
        n = (last - first).days + 1
        inside = np.array([start <= date.fromordinal(first.toordinal() + k) <= end for k in range(n)], float)
        bounds = (0, None if cap is None else cap * mass / n)
        for k, sign in enumerate((1, -1)):
            expected[k] += sign * linprog(sign * inside, A_eq=np.ones((1, n)), b_eq=[mass], bounds=bounds).fun
    assert (float(low), float(high)) == pytest.approx(tuple(expected))


def test_stage_tests_against_independent_calculations():
    table = (10, 29, 3, 12)
    expected = fisher_exact([[10, 19], [3, 9]], alternative="greater").pvalue
    assert stratified_exact([table])[0] == pytest.approx(expected)
    assert stratified_exact([table, (0, 5, 0, 7)])[0] == pytest.approx(expected)
    odds, gap = mantel_haenszel([table])
    assert odds == pytest.approx((10 / 19) / (3 / 9)) and gap == pytest.approx(10 / 29 - 3 / 12)
    rate_a, rate_b, share_a, share_b = {"x": .4, "y": .1}, {"x": .2, "y": .1}, {"x": .7, "y": .3}, {"x": .2, "y": .8}
    assert sum(composition_split(rate_a, share_a, rate_b, share_b)) == pytest.approx(.31 - .12)


def test_missing_outcome_bounds_enumerate_every_assignment():
    rng = np.random.default_rng(7)
    y, p, q, pm, qm = np.array([0, 1, 1]), *rng.uniform(size=(2, 3)), *rng.uniform(size=(2, 4))
    seen = [(np.sum((p - y)**2 - (q - y)**2) + sum((a - o)**2 - (b - o)**2 for a, b, o in zip(pm, qm, o_))) / 7
            for o_ in product((0, 1), repeat=4)]
    assert loss_gap_bounds(y, p, q, pm, qm) == pytest.approx((min(seen), max(seen)))
    assert rank_accuracy(np.array([1, 0, 0]), np.array([.5, .5, .1])) == .75


def test_sponsors_stay_intact_and_holdout_means_exclude_the_fold():
    groups = np.array(["a", "a", "b", "c", "c", "d"])
    for folds in sponsor_partitions(groups, 2, 10, 1):
        assert all(len(set(folds[groups == g])) == 1 for g in groups)
    y, folds = np.array([1, 0, 1, 1.]), np.array([0, 0, 1, 1])
    np.testing.assert_allclose(held_out(np.ones((4, 1)), y, folds, 4), [1, 1, .5, .5])


def test_released_results_keep_the_registered_scope():
    for name in ("magnet_diversification", "china_system_sales", "australian_stage_challenge"):
        result = json.loads((ROOT / f"outputs/empirical/{name}/analysis.json").read_text())
        assert result["passed"]
    scores = {(r["outcome"], r["model"]): r for r in rows("outputs/empirical/australian_stage_challenge/model_scores.csv")}
    brier = next(k for k in next(iter(scores.values())) if "brier" in k)
    assert float(scores["outcome_completed", "target_only"][brier]) < float(scores["outcome_completed", "pooled"][brier])
