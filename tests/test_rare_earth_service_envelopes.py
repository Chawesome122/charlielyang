import numpy as np
import pytest

from weaponized.rare_earths.service_envelopes import (
    CapacityPath, qualification_receipts, relaxed_mix_bound, solve_service, two_period_service,
)


def example(raw=(100., 0.), import_cap=(0., 0.), storage=(0., 0.), cap=200.):
    return CapacityPath(np.asarray(raw)[:, None], np.array([.5]), np.full(2, cap),
                        np.asarray(import_cap), np.full(2, 150.), np.array([storage[0]]), storage[1])


def test_elements_or_magnets_can_move_across_time_once_only():
    for storage in ((50., 0.), (0., 150.)):
        result = solve_service(example(storage=storage))
        assert result.level == pytest.approx(200. / 300.)
        assert sum(result.delivered) == pytest.approx(200.)
        assert sum(result.produced) * .5 == pytest.approx(100.)
    assert solve_service(example()).level == 0.


def test_inverse_share_is_explicitly_infeasible_over_one_and_makes_service_feasible_below_one():
    small = example(raw=(0., 0.), import_cap=(50., 25.))
    assert solve_service(small, required_service=.9).level == pytest.approx(135. / 25.)
    assert solve_service(small, eligible_share=1.).level == pytest.approx(25. / 150.)
    big = example(raw=(0., 0.), import_cap=(200., 180.))
    share = solve_service(big, required_service=.9).level
    assert share == pytest.approx(.75)
    assert solve_service(big, eligible_share=share).level == pytest.approx(.9)
    assert solve_service(example(), required_service=.9) is None


def test_qualification_releases_only_finite_stock_in_the_certified_period():
    assert qualification_receipts((3., 7., 1., 4.), 2, True, 6.).tolist() == [0., 0., 7., 4.]
    assert qualification_receipts((3., 7., 1., 4.), 2, False, 6.).tolist() == [0., 0., 1., 4.]
    result = solve_service(example(storage=(50., 0.)), window=[1])
    assert result.delivered.tolist() == pytest.approx([0., 100.])


def test_finite_route_caps_dominate_unlimited_raw_input():
    result = solve_service(example(raw=(1000., 1000.), cap=60.))
    assert result.level == pytest.approx(.4)
    assert result.produced.tolist() == pytest.approx([60., 60.])


def test_least_direct_imports_at_the_maximum_common_floor():
    abundant = example(raw=(100., 50.), import_cap=(200., 200.))
    result = solve_service(abundant, eligible_share=1.)
    assert result.level == 1.
    assert result.direct_used.tolist() == pytest.approx([0., 50.])
    assert result.delivered.tolist() == pytest.approx([150., 150.])


def test_joint_timing_cut_cannot_spend_one_origin_in_two_quarters():
    # The last origin can only arrive outside the two-quarter window.
    cuts = two_period_service([0., 20.], [100., 100.], [100., 500.],
                              [[True, True], [False, False]], 1.)
    assert cuts == pytest.approx([1., 1., 1.2, .6])
    restricted = two_period_service([0., 20.], [100., 100.], [100.], [[False, True]], 1.)
    assert min(restricted) == 0.


def test_grade_mix_relaxation_obeys_both_element_cuts():
    recipe = .295, .258, .042
    # Dy-limited high grade, all high grade, then no usable heavy element.
    assert relaxed_mix_bound(55.3, 4.2, *recipe) == pytest.approx([200., 100.])
    assert relaxed_mix_bound(25.8, 120., *recipe) == pytest.approx([100., 100.])
    assert relaxed_mix_bound(29.5, 0., *recipe) == pytest.approx([100., 0.])
    with pytest.raises(ValueError):
        relaxed_mix_bound(29.5, 0., .258, .295, .042)


def test_invalid_windows_and_noninteger_release_dates_rejected():
    with pytest.raises(ValueError):
        solve_service(example(), window=[0, 0])
    with pytest.raises(ValueError):
        qualification_receipts((10., 0.), .5, True, 10.)
