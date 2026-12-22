import csv
from pathlib import Path

import numpy as np
import pytest

from weaponized.forecast.australian_progression import (
    fit_logit, grouped_folds, identified_bounds, nested_probabilities, odds_shift_sensitivity,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "outputs/empirical/australian_progression"


def test_unrestricted_and_conditional_odds_bounds():
    lo, hi = identified_bounds(20, 1, 3)
    assert (lo, hi) == (.05, .20)
    values = [odds_shift_sensitivity(1, 20, [.1, .3, .2], factor) for factor in (.25, 1., 4.)]
    assert lo < values[0] < values[1] < values[2] < hi
    with pytest.raises(ValueError, match="roster"):
        identified_bounds(20, 18, 3)


def test_ridge_has_unpenalized_intercept_and_shrinks_separated_slope():
    x = np.c_[np.ones(16), np.repeat([0., 1.], 8)]
    y = np.repeat([0., 1.], 8)
    weak, strong = fit_logit(x, y, 1.).coefficients, fit_logit(x, y, 16.).coefficients
    assert 0 < strong[1] < weak[1]
    assert strong[0] == pytest.approx(-strong[1]/2)


def test_grouping_balances_both_classes_without_splitting_sponsors():
    groups = [str(i) for i in range(50) for _ in range(2)]
    y = np.array([int(i < 5) for i in range(50) for _ in range(2)])
    folds = grouped_folds(groups, y)
    assert all(folds[i] == folds[i+1] for i in range(0, len(y), 2))
    np.testing.assert_array_equal(np.bincount(folds), [20]*5)
    np.testing.assert_array_equal(np.bincount(folds, weights=y), [2]*5)


def test_fixed_roster_bounds_and_nested_target_counts_remain_separate():
    with (RESULTS / "baseline_panel.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 386
    assert sum(r["linked"] == "True" for r in rows) == 347
    assert sum(r["outcome_higher"] == "True" for r in rows) == 34
    assert sum(r["outcome_receded"] == "True" for r in rows) == 7
    assert sum(r["outcome_completed"] == "True" for r in rows) == 19
    assert sum(r["two_exact_targets"] == "True" for r in rows) == 110
    assert sum(r["outcome_target_later"] == "True" for r in rows) == 30
    assert all(r["historical_forecast_origin_eligible"] == "False" and
               r["physical_risk_interval_admitted"] == "False" for r in rows)


def test_structural_zeros_survive_selection_tilts():
    inputs = dict(completed=[.2, .3, .4], partial_given_incomplete=[.6, .4, .9],
                  lower_given_no_advance=[.1, .3, .4], announced=[True, False, False],
                  committed=[False, False, True])
    for odds_factor in (.25, 1, 4):
        predicted = nested_probabilities(**inputs, odds_factor=odds_factor)
        assert predicted[2, 1] == predicted[0, 3] == 0.
        assert np.all(predicted >= 0)
        np.testing.assert_allclose(predicted.sum(axis=1), np.ones(3))
    with pytest.raises(ValueError, match="selection"):
        nested_probabilities(**inputs, odds_factor=np.inf)


def result_rows(name):
    with (RESULTS / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def test_joint_probabilities_and_selection_leave_unresolved_status_unknown():
    for r in result_rows("baseline_panel"):
        if r["linked"] == "False":
            assert all(r[key] == "" for key in ("outcome_higher", "outcome_receded", "outcome_completed",
                                                 "followup_stage_higher", "target_change"))
    for r in result_rows("nested_progression"):
        end_states = [float(r[f"adjusted_{s}_share"]) for s in ("completed", "partial_advance", "unchanged", "lower")]
        assert sum(end_states) == pytest.approx(1)
        assert sum(end_states[:2]) == pytest.approx(float(r["adjusted_higher_share"]))
        assert r["partial_advance_n"] == "15"
        assert int(r["linked_n"]) == (347 if r["link_rule"] == "exact" else 349)
    reviewed = result_rows("reviewed_link_sensitivity")
    assert {(r["n"], r["events"]) for r in reviewed} == {("349", "19"), ("349", "34"), ("112", "31")}


def test_aggregate_schedule_selection_and_horizon_restriction():
    row = next(r for r in result_rows("schedule_selection") if r["stratum"] == "all")
    assert int(row["ongoing_baseline_exact_year_n"]) == 147
    assert float(row["latent_exact_target_later_lower"]) == pytest.approx(30/147)
    assert float(row["lower_if_plus_is_year_floor"]) == pytest.approx(31/147)
    assert float(row["latent_exact_target_later_upper"]) == pytest.approx(67/147)
    far = [r for r in result_rows("model_validation") if r["outcome"].endswith("beyond_both_snapshot_years")]
    assert {(r["n"], r["events"]) for r in far} == {("84", "19")}


def test_exported_slopes_satisfy_unpenalized_intercept_and_ridge_score_equations():
    for outcome, field in (("completed_among_links", "outcome_completed"),
                           ("higher_stage_among_links", "outcome_higher"),
                           ("postponement_among_exact_pairs", "outcome_target_later")):
        rows = [r for r in result_rows("baseline_panel") if r[field]]
        profile = [r for r in result_rows("model_coefficients") if r["spec"] == "extended" and r["outcome"] == outcome]
        x = np.array([[float(r[t["term"]]) for t in profile] for r in rows])
        b = np.array([float(t["coefficient_log_odds"]) for t in profile])
        y = np.array([float(r[field] == "True") for r in rows])
        gradient = x.T @ (1/(1+np.exp(-x @ b)) - y)
        gradient[1:] += 4*b[1:]
        assert abs(gradient).max() < 1e-5  # CSV reports coefficients to nine significant digits.
        score = next(r for r in result_rows("model_validation") if r["spec"] == "extended" and r["outcome"] == outcome)
        assert score["wins_against_pooled"] == score["random_sponsor_splits"] == "50"
