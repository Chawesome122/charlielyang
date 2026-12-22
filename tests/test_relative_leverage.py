import pytest

from weaponized.game.relative_leverage import (
    delayed_activation_bound, discounted_retention, settled_ranking,
    settled_retention, zero_response_feedback_retention,
)


def test_unique_crossing_and_degenerate_settled_cases():
    assert settled_ranking(.65, .36, .45, .16) == "one_crossing"
    assert settled_retention(.65, .36, 1) < settled_retention(.45, .16, 1)
    assert settled_retention(.65, .36, 40) > settled_retention(.45, .16, 40)
    assert settled_ranking(.65, .16, .45, .16) == "first_at_least_second"
    assert settled_ranking(.45, .16, .45, .16) == "identical"
    assert discounted_retention(.65, .36, 10) < discounted_retention(.45, .16, 10)
    assert discounted_retention(.65, .36, .01) > discounted_retention(.45, .16, .01)


def test_delay_bound_is_zero_with_no_response_and_increases_in_lag():
    assert delayed_activation_bound(.1, .07, 0, .5, .5, 3, .75) == 0
    short = delayed_activation_bound(.1, .07, -.7, .5, .5, 0.1, .75)
    long = delayed_activation_bound(.1, .07, -.7, .5, .5, 0.2, .75)
    assert 0 < short < long


def test_feedback_persistence_tracks_rivals_relative_vulnerability():
    def retention(own, rival, interaction):
        return zero_response_feedback_retention(own, rival, .75, .55, .8, .8, 1, interaction)

    assert retention(.5, .45, .4) > retention(.5, .45, -.15)
    assert retention(.5, .3, .4) < retention(.5, .3, -.15)
    assert retention(.375, .275, .4) == pytest.approx(.25)


def test_matched_days_extremes_and_relative_weight_threshold():
    from weaponized.game.relative_leverage import bounded_month_slice, relative_margin_bounds

    assert bounded_month_slice(300, 28, 30) == (0, 300)
    assert bounded_month_slice(300, 28, 30, 2) == (260, 300)
    assert bounded_month_slice(300, 2, 30, 2) == (0, 40)
    assert bounded_month_slice(300, 28, 30, 1) == (280, 280)
    a, b, c = relative_margin_bounds((2, 4), (0, 1), (6, 8), (5, 7))
    assert a == (0, .5) and b == (.625, 7 / 6) and c == 1.25
    with pytest.raises(ValueError):
        relative_margin_bounds((0, 1), (0, 1), (6, 8), (5, 7))
    with pytest.raises(ValueError):
        bounded_month_slice(300, 20, 30, .99)
