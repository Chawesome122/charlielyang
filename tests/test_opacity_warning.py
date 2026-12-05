"""Exact checks for selected legal warning paths and sharp sensitivity endpoints."""

import csv
from datetime import date
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

from weaponized.opacity.warning import (
    WarningPhase, majority_weight_breakpoint, missing_binary_bounds,
    score_interval_one_known, weighted_mean_bounds,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/opacity_warning"


def rows(name, key):
    with (OUT / f"{name}.csv").open(newline="") as stream:
        return {row[key]: row for row in csv.DictReader(stream)}


def test_asof_never_uses_future_suspension_to_remove_a_printed_schedule():
    first, effective, pause = map(date.fromisoformat, ("2025-10-09", "2025-11-08", "2025-11-07"))
    phase = WarningPhase("case", "56", first, effective, pause)
    assert phase.as_of(date(2025, 10, 8)) == "undisclosed"
    assert phase.as_of(first) == "announced_future_effect"
    assert phase.as_of(date(2025, 11, 6)) == "announced_future_effect"
    assert phase.observed_path(date(2025, 11, 6))["waiting_days_before_suspension"] is None
    path = phase.observed_path(pause)
    assert path["state_at_cutoff"] == "suspended_before_printed_effect"
    assert path["waiting_days_before_suspension"] == 29
    assert path["planned_days_remaining_at_suspension"] == 1
    assert path["operative_warning_days"] is None


def test_weighted_mean_endpoints_equal_exact_corner_search():
    candidates = ([1, 1, 1, 0, 0], [1, 1, Fraction(1, 2), 0], [0, Fraction(3, 8), 1, 2])
    for values in candidates:
        for ratio in (Fraction(1), Fraction(3, 2), Fraction(2), Fraction(4)):
            means = [sum(w * y for w, y in zip(weights, values, strict=True)) / sum(weights)
                     for weights in product((Fraction(1), ratio), repeat=len(values))]
            assert weighted_mean_bounds(values, ratio) == (min(means), max(means))


def test_relative_weight_break_even_matches_october_phase_and_notice_comparisons():
    phases = [1, 1, 1, 0, 0]
    notices = [1, 1, Fraction(1, 2), 0]
    assert majority_weight_breakpoint(phases) == Fraction(3, 2)
    assert majority_weight_breakpoint(notices) == Fraction(2)
    assert weighted_mean_bounds(phases, 2) == (Fraction(3, 7), Fraction(3, 4))
    assert weighted_mean_bounds(notices, 2) == (Fraction(1, 2), Fraction(3, 4))


def test_omission_bounds_match_all_possible_additions_at_each_cap():
    for cap in range(8):
        cases = [Fraction(3 + short, 3 + omitted)
                 for omitted in range(cap + 1) for short in range(omitted + 1)]
        assert missing_binary_bounds(3, 3, cap) == (min(cases), max(cases))
    assert missing_binary_bounds(3, 3, 2) == (Fraction(3, 5), 1)
    assert missing_binary_bounds(3, 3, 3) == (Fraction(1, 2), 1)


def test_conditional_total_score_bounds_leave_the_headline_missing():
    assert score_interval_one_known(4, Fraction(35, 300)) == (Fraction(35, 3), 100)
    assert score_interval_one_known(4, Fraction(1, 9)) == (Fraction(100, 9), 100)
    assert score_interval_one_known(4, Fraction(1, 10)) == (10, 100)
    with (OUT / "conditional_score_envelopes.csv").open(newline="") as stream:
        envelopes = list(csv.DictReader(stream))
    assert {x["public_issue_date"] for x in envelopes} == {"2025-04-04", "2025-10-09"}
    assert all(x["headline_score_admitted"] == "False" for x in envelopes)


def test_actual_corpus_preserves_suspended_phase_paths_and_public_dates():
    paths = rows("selected_phase_paths", "phase_id")
    waits = [int(row["waiting_days_before_suspension"]) for row in paths.values()
             if row["waiting_days_before_suspension"]]
    assert waits == [29, 29, 29]
    assert sum(waits) == 87
    assert paths["MOFCOM-2025-61:I-1-and-I-2"]["planned_days_remaining_at_suspension"] == "24"
    assert paths["MOFCOM-2025-61:I-3"]["days_from_printed_effect_to_suspension"] == "29"
    replay = rows("vintage_replay", "as_of_public_date")
    assert replay["2025-11-06"]["future_effect_pending"] == "3"
    assert replay["2025-11-06"]["suspended_before_printed_effect"] == "0"
    assert replay["2025-11-07"]["future_effect_pending"] == "0"
    assert replay["2025-11-07"]["suspended_before_printed_effect"] == "3"


def test_invalid_count_date_or_weight_is_rejected():
    with pytest.raises(ValueError):
        weighted_mean_bounds([0, 1], Fraction(1, 2))
    with pytest.raises(ValueError):
        missing_binary_bounds(4, 3, 1)
    with pytest.raises(ValueError):
        WarningPhase("case", "1", date(2025, 1, 30), date(2025, 1, 29), None)
