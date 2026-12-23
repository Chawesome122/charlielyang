import csv
import json
import math
from pathlib import Path

import numpy as np
import pytest

from weaponized.game import adaptation_identification as ident
from weaponized.rare_earths import japan_mechanism as jm

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    return list(csv.DictReader((ROOT / path).open(newline="", encoding="utf-8")))


def test_oxide_factors_and_recipe_parsing():
    assert jm.OXIDE["Dy"] == pytest.approx(1.1477, abs=1e-4)
    assert jm.OXIDE["NdPr_low"] == pytest.approx(1.1664, abs=1e-4)
    assert jm.OXIDE["NdPr_high"] == pytest.approx(1.2082, abs=1e-4)
    assert jm.percent_range("<0.5%") == (0, .005)
    assert jm.percent_range("8.5% - 11%") == pytest.approx((.085, .11))
    assert jm.percent_range("4.2%") == pytest.approx((.042, .042))


def test_added_flow_conserves_every_total():
    a, b = dict(items=10., mass_kg=4., customs_value_usd=100.), dict(items=12., mass_kg=9., customs_value_usd=160.)
    for share in (0, .3, 1):
        flow = jm.added_flow(a, b, share)
        assert all(flow[k] + share * a[k] == pytest.approx(b[k]) for k in a)
    with pytest.raises(ValueError):
        jm.added_flow(a, b, 1.1)
    s = jm.split_log_change(a, b)
    assert s["pieces"] + s["weight_per_piece"] == pytest.approx(s["mass"])
    assert s["mass"] + s["price_per_kg"] == pytest.approx(s["value"])


def test_japan_totals_and_grade_verdicts_from_the_monthly_source():
    cells = [r for r in rows("data/processed/monthly_magnet_trade/country_month.csv") if r["partner_code"] == "392"]
    total = lambda y, last: sum(float(r["mass_kg"]) for r in cells if r["month"][:4] == y and int(r["month"][5:]) <= last)
    assert (total("2024", 7), total("2026", 7)) == (80365, 364410)
    added = total("2026", 6) - total("2024", 6)
    grade = {r["grade"]: r for r in rows("outputs/empirical/japan_mechanism/grade_requirements.csv") if r["basis"] == "added_January_to_June"}
    assert float(grade["UH"]["dy_oxide_t_low"]) == pytest.approx(added * .065 * 372.998 / 325 / 1000, rel=1e-6)
    assert [g for g, r in grade.items() if r["pooled_need_exceeds_three_quarters"] == "yes"] == ["EH", "AH"]


def test_one_intensity_leaves_the_response_unidentified_and_two_recover_it():
    t = np.linspace(0, 60, 50)
    other = ident.equivalent_growth(.12, .7, .66, -.4)
    assert max(abs(ident.fixed_action_path(.12, .08, .7, .66, .25, x) - ident.fixed_action_path(other, .08, -.4, .66, .25, x)) for x in t) < 1e-14
    # the twin separates as soon as the action changes
    assert abs(ident.fixed_action_path(.12, .08, .7, .3, .25, 5) - ident.fixed_action_path(other, .08, -.4, .3, .25, 5)) > .01
    rate = lambda v: .12 * math.exp(-.35 * v) + .08
    assert ident.response_from_two_actions(rate(.8), rate(.2), .08, .8, .2) == pytest.approx(-.35)
    with pytest.raises(ValueError):
        ident.response_from_two_actions(.2, .2, .08, .5, .5)


def test_locked_predictions_match_their_hash_and_stay_outside_national_cells():
    import hashlib
    folder = ROOT / "outputs/empirical/australian_locked_forecast"
    info = json.loads((folder / "analysis.json").read_text())
    assert hashlib.sha256((folder / "predictions.csv").read_bytes()).hexdigest() == info["predictions_sha256"]
    assert not info["next_roster_opened"] and not info["counts_as_registered_national_forecast"]
    table = rows("outputs/empirical/australian_locked_forecast/predictions.csv")
    assert len(table) == 411 and all(0 < float(r["target_only"]) < 1 for r in table)
    assert all(r["stage_2025"] != "completed" for r in table)


def test_certified_square_has_no_gap_and_no_refusal():
    cert = [r for r in rows("outputs/scenario/feedback_certificates/certificates.csv")]
    assert cert and all(r["verified"] == "True" for r in cert)
    square = [r for r in cert if r["file"].startswith("response_square")]
    assert sum((1.5 * float(r["half_width"]))**2 for r in square) == pytest.approx(1.96, abs=1e-5)
    assert max(float(r["contraction"]) for r in square) < 1


def test_ranking_reverses_across_the_square():
    points = {r["name"]: r for r in rows("outputs/scenario/feedback_certificates/equilibrium_points.csv")}
    a, b = points["unequal +0.70,-0.70"], points["unequal -0.70,+0.70"]
    assert float(a["long_run_share_us_high"]) < float(a["long_run_share_china_low"])
    assert float(b["long_run_share_us_low"]) > float(b["long_run_share_china_high"])
