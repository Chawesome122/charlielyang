"""The two-channel comparison: the attribution identity, the demand paths and an independent integration."""

import csv
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_two_channels as tc  # noqa: E402


def test_threshold_leaves_the_share_unchanged():
    w, n, rise = (30., 20.), (100., 110.), 25.
    part = tc.threshold(w, rise, n)
    assert (w[1] + part * rise) / n[1] == pytest.approx(w[0] / n[0])


def test_magnet_threshold_agrees_with_the_raw_monthly_file():
    late = {"China": [0., 0.], "Japan": [0., 0.], "all": [0., 0.]}
    for r in csv.DictReader((ROOT / "data/processed/monthly_magnet_trade/country_month.csv").open()):
        for k, y in enumerate(("2024", "2025")):
            if f"{y}-08" <= r["month"] <= f"{y}-12":
                late["all"][k] += float(r["mass_kg"])
                for name, code in (("China", "156"), ("Japan", "392")):
                    late[name][k] += float(r["mass_kg"]) * (r["partner_code"] == code)
    saved = {r["channel"]: r for r in csv.DictReader((ROOT / "outputs/empirical/two_channels/attribution.csv").open())}
    assert tc.threshold(late["China"], late["Japan"][1] - late["Japan"][0], late["all"]) == pytest.approx(float(saved["magnets"]["part_of_rise_that_cancels"]), rel=1e-4)


@pytest.mark.parametrize("response", [-.7, 0., .7])
def test_dependence_against_an_independent_solver(response):
    g, d, k, u, start, onset, first, window = .12, .08, .5, .66, .25, 2022.7644, 2021., (2025., 2026.)

    def law(t, z):
        return [g * (1 - z[0]) * np.exp(response * z[1]) - d * z[0], k * (u * (t >= onset) - z[1])]
    a = solve_ivp(law, (first, onset - 1e-12), [start, 0.], rtol=1e-11, atol=1e-13)
    b = solve_ivp(law, (onset, window[1]), a.y[:, -1], rtol=1e-11, atol=1e-13, dense_output=True)
    t = np.linspace(*window, 20001)
    mean = np.trapezoid(1 - b.sol(t)[0], t) / (window[1] - window[0])
    assert tc.mean_dependence(g, d, k, response, u, start, onset, window, first) == pytest.approx(mean, abs=2e-6)


def test_every_response_reproduces_the_record():
    """Demand times remaining dependence returns the recorded change for every row."""
    flow = {r["channel"]: float(r["original_change_percent"]) for r in csv.DictReader((ROOT / "outputs/empirical/two_channels/recorded_flows.csv").open())}
    table = list(csv.DictReader((ROOT / "outputs/scenario/flow_equivalence/demand_requirement.csv").open()))
    assert len(table) == 24
    for r in table:
        change = (1 + float(r["demand_change_that_fits_percent"]) / 100) * (1 + float(r["dependence_change_percent"]) / 100) - 1
        assert 100 * change == pytest.approx(flow[r["channel"]], abs=1e-5)
