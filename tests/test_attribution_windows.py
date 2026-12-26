"""Every period, unit and set of labels for the attribution rule, and the shipping bounds on one rule."""

import csv
import json
import random
import sys
from fractions import Fraction as Q
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_attribution_windows as aw  # noqa: E402


def saved(name):
    return list(csv.DictReader((ROOT / f"outputs/empirical/attribution_windows/{name}.csv").open()))


def find(**k):
    hits = [r for r in saved("windows") if all(r[a] == b for a, b in k.items())]
    assert len(hits) == 1
    return hits[0]


def test_the_threshold_is_safe_against_earlier_mislabelling_and_cannot_be_raised():
    pick, tried = random.Random(3), 0
    while tried < 2000:
        before, after = ({o: Q(pick.randint(1, 99)) for o in "RAB"} for _ in range(2))
        r = aw.compare(before, after, "R", ["A"])
        need, other = r["amount_that_cancels"], after["A"] + after["B"]
        if need <= 0:
            continue
        tried += 1
        N0, N1, hidden_before = sum(before.values()), sum(after.values()), Q(pick.randint(0, 99), 99) * (before["A"] + before["B"])
        below = need * Q(pick.randint(0, 98), 99)
        assert (after["R"] + below) / N1 < (before["R"] + hidden_before) / N0
        assert need <= other and (after["R"] + need) / N1 == before["R"] / N0          # reached, so no larger amount is safe


def test_the_rise_of_the_malaysian_label_undoes_the_fall_from_2024_and_not_from_2021():
    short, long, both = (find(channel="machines to China", before=y, labels=l) for y, l in (("2024", "Malaysia"), ("2021", "Malaysia"), ("2021", "Malaysia and Singapore")))
    assert round(100 * float(short["part_of_the_labels_rise"])) == 67 and short["fall_survives_any_attribution_of_these_labels"] == "False"
    assert round(100 * float(long["part_of_the_labels_rise"])) == 130 and long["fall_survives_any_attribution_of_these_labels"] == "True"
    assert round(100 * float(both["part_of_the_labels_rise"])) == 64 and both["fall_survives_any_attribution_of_these_labels"] == "False"


def test_the_paper_prints_the_saved_windows():
    page = (ROOT / "manuscript/revised_paper.tex").read_text()
    table = page[page.index("label{tab:windows}"):page.index("The answer depends on the period")]
    for months, before, unit, line in (("August to December", "2024", "mass_kg", "Aug.--Dec., 2024 to 2025 & mass &"), ("August to December", "2024", "customs_value_usd", None), ("January to July", "2024", "mass_kg", "Jan.--July, 2024 to 2026$^{\\,a}$ & mass &"),
                                       ("January to July", "2024", "customs_value_usd", None), ("January to December", "2024", "customs_value_usd", None), ("January to December", "2024", "usd_million", None), ("January to December", "2021", "usd_million", None)):
        r = find(months=months, before=before, unit=unit, labels="Malaysia" if unit == "usd_million" else "Japan", without_two_german_records="" if unit == "usd_million" else "False")
        text = f"{float(r['share_before_percent']):.1f} to {float(r['share_after_percent']):.1f} & {100 * float(r['part_of_the_labels_rise']):.0f}\\% & {100 * float(r['part_of_all_other_labels']):.0f}\\%"
        assert (f"{line} {text}" if line else text) in table
    rose = find(months="January to December", before="2024", unit="mass_kg", without_two_german_records="False")
    assert rose["recorded_share_fell"] == "False" and "88.9 to 90.3 & \\multicolumn{2}{c}{no fall}" in table


def test_shipping_bounds_use_one_rule_and_released_files_only():
    released = {r["month"]: r["released_by_cutoff"] == "True" for r in csv.DictReader((ROOT / "outputs/empirical/japan_exports/monthly.csv").open())}
    ceiling = {(r["lag_min_months"], r["first_export_month"]): float(r["largest_sintered_part_of_direct_exports"]) for r in saved("sintered_ceiling")}
    assert all(released[m] for _, m in ceiling)
    assert round(100 * ceiling["1", "202406"]) == 51 and round(100 * ceiling["1", "202412"]) == 62
    assert max(v for (l, m), v in ceiling.items() if l == "1" and m <= "202412") == ceiling["1", "202412"]
    direct = {(r["arrivals"], round(float(r["sintered_part_at_most"]), 2)): float(r["not_direct_at_least_kg"]) / 1e3 for r in saved("direct_shipments")}
    assert direct["August to December 2025", 1.0] == 0 and round(direct["August to December 2025", .62]) == 68
    assert round(direct["August 2025 to January 2026", 1.0], 1) == 3.2 and round(direct["August 2025 to January 2026", .62]) == 91


def test_the_impossible_cases_need_values_to_agree_within_seven_percent():
    gap = [float(r["least_gap_percent"]) for r in saved("value_gap")]
    assert len(gap) == 4 and 4.5 < min(gap) < 5 and 6.5 < max(gap) < 7


def test_a_missing_label_is_refused_and_nothing_is_called_misdeclared():
    with pytest.raises(KeyError):
        aw.compare({"A": Q(1)}, {"A": Q(1), "R": Q(1)}, "R", ["A"])
    a = json.loads((ROOT / "outputs/empirical/attribution_windows/analysis.json").read_text())
    assert not a["mislabelling_shown"] and not a["control_observed"] and not a["policy_effect_identified"] and a["exploratory"]
