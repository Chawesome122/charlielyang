import csv
from pathlib import Path

import pytest

from weaponized.forecast.ndpr_output import calibration_blocks, point_predictions, rank_interval, select_training


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/ndpr_output_replay"


def test_future_revision_does_not_rewrite_training():
    observations = [
        dict(period_end="2024-03-31", public_date="2024-04-20", claim_id="Q1-original", value=100),
        dict(period_end="2024-03-31", public_date="2024-07-20", claim_id="Q1-revision", value=111),
        dict(period_end="2024-06-30", public_date="2024-07-19", claim_id="Q2-original", value=130),
    ]
    visible = select_training(observations, "2024-06-30", "2024-09-30", lambda date: date[5:7])
    assert list(visible) == ["03"]
    assert visible["03"]["claim_id"] == "Q1-original"
    newer = select_training(observations, "2024-09-30", "2024-12-31", lambda date: date[5:7])
    assert newer["03"]["claim_id"] == "Q1-revision"


def test_same_day_conflicting_vintages_fail_closed():
    common = dict(period_end="2024-03-31", public_date="2024-04-20")
    with pytest.raises(ValueError, match="same release-day vintage"):
        select_training([common | {"claim_id": "a", "value": 100}, common | {"claim_id": "b", "value": 111}],
                        "2024-06-30", "2024-09-30", lambda _: 0)


def test_linear_predictor_uses_calendar_time_and_enforces_nonnegative_output():
    training = {p: {"value": 200. - 10 * (p - 10)} for p in (10, 12, 15, 18)}
    forecast = point_predictions(training, 20)
    assert forecast["linear_trend"] == pytest.approx(100.)
    assert point_predictions(training, 35)["linear_trend"] == 0.
    assert forecast["equal_weight"] == pytest.approx((120 + 162.5 + 100) / 3.)


def test_late_second_issuer_prevents_paired_residual_admission():
    forecast = dict(origin="2025-03-31", target_end="2025-06-30", method="linear_trend")
    earlier = forecast | dict(target_end="2024-12-31", issuer="MP", target_public_date="2025-02-20")
    late = earlier | dict(issuer="Lynas", target_public_date="2025-04-01")
    assert list(calibration_blocks(forecast, [earlier, late], ("MP",))) == ["2024-12-31"]
    assert calibration_blocks(forecast, [earlier, late], ("MP", "Lynas")) == {}
    late["target_public_date"] = "2025-03-31"
    assert len(calibration_blocks(forecast, [earlier, late], ("MP", "Lynas"))["2024-12-31"]) == 2


def test_rank_envelopes_expose_unbounded_small_calibration_levels():
    assert rank_interval(100, 50, [], .5) == (0, None, 1)
    assert rank_interval(100, 50, [1, 4, 3], .80) == (0, None, 4)
    assert rank_interval(100, 50, [1, 4, 3, 2], .80) == (0, 300, 4)
    assert rank_interval(100, 50, [1] * 18, .95) == (0, None, 19)
    assert rank_interval(100, 50, [1] * 19, .95) == (50, 150, 19)


def test_archived_origins_and_selected_comparisons_are_reproducible():
    def rows(name):
        with (OUT / f"{name}.csv").open(newline="") as stream:
            return list(csv.DictReader(stream))

    point = rows("point_predictions")
    assert len(point) == 56
    assert all(row["last_training_period"] <= row["origin"] < row["target_end"]
               and row["max_training_public_date"] <= row["origin"] < row["target_public_date"] for row in point)
    eligibility = rows("origin_eligibility")
    mp_early = next(row for row in eligibility if row["target_end"] == "2024-09-30" and row["issuer"] == "MP")
    assert mp_early["n_train"] == "3" and mp_early["common_target_scored"] == "False"
    probability = rows("distribution_scores")
    mp = next(row for row in probability if (row["issuer"], row["method"], row["calibration"])
              == ("MP", "linear_trend", "paired_calendar"))
    assert mp["n_matched_targets"] == "5"
    assert float(mp["mean_crps"]) == pytest.approx(38.345987464)
    intervals = rows("intervals")
    assert all(not row["upper"] and not row["covered"] for row in intervals
               if row["nominal_level"] == "0.950000000")
