"""Checks on the Japanese export match and the Tokyo Electron comparison."""

from fractions import Fraction as F

import pytest

from weaponized.rare_earths.japan_exports import cell, exporter_rows, matched_change, shift_month, unmatched
from weaponized.semiconductors.peer_sales import calendar, classify, printed_interval, regional_table, relative_change, share_interval, shift


def row(**k):
    return dict(partnerCode=842, flowCode="X", cmdCode="850511", partner2Code=0, customsCode="C00", motCode=0, netWgt=5., primaryValue=9., fobvalue=8.,
                isNetWgtEstimated=False) | k


def test_partner_rows_are_not_double_counted_and_conflicts_stop():
    assert cell(dict(data=[row(), row(), row(motCode=1000, netWgt=3.)]), 842, "X", "850511") == dict(mass_kg=5., value_usd=8., mass_estimated=False)
    assert cell(dict(data=[row()]), 156, "X", "850511") is None
    with pytest.raises(ValueError):
        cell(dict(data=[row(), row(netWgt=6.)]), 842, "X", "850511")


def test_lag_uses_earlier_shipments():
    assert shift_month("202501", -1) == "202412" and shift_month("202411", 2) == "202501"
    shipped = {"202407": 1, "202408": 10, "202409": 100}
    recorded = {"202408": 50, "202409": 60}
    gap = lambda lag: unmatched(lambda q: sum(recorded[m] for m in q), lambda q: sum(shipped[m] for m in q), ["202408", "202409"], lag)
    assert gap(0) == 0 and gap(1) == 99


def test_third_country_change_uses_only_months_reported_in_both_years():
    row = dict(partnerCode=842, flowCode="X", cmdCode="850511", partner2Code=0, customsCode="C00", motCode=0, isNetWgtEstimated=False, fobvalue=None)
    body = dict(data=[row | dict(reporterCode=1, netWgt=5, primaryValue=50), row | dict(reporterCode=2, netWgt=None, primaryValue=7)])
    rows = exporter_rows(body, 842, "850511")
    assert rows[1]["mass_kg"] == 5 and rows[2]["mass_kg"] is None
    series = {"202408": rows[1], "202508": dict(mass_kg=8., value_usd=60.), "202409": rows[1], "202410": rows[2], "202510": rows[1]}
    before, after = ["202408", "202409", "202410"], ["202508", "202509", "202510"]
    assert matched_change(series, before, after) == (3, 1)
    assert matched_change(series, before, after, "value_usd") == (53, 2)
    assert matched_change({}, before, after) == (None, 0)


def test_fiscal_quarters():
    assert calendar((2027, 1)) == "2026Q2" and calendar((2026, 4)) == "2026Q1" and calendar((2026, 3)) == "2025Q4"
    assert shift((2026, 1), -1) == (2025, 4)


def test_regional_table_keeps_the_report_quarter_last():
    names = ["Japan", "North America", "Europe", "South Korea", "Taiwan", "Southeast Asia, Others", "China"]
    text = "cover\fComposition of Net Sales by Region (Quarterly)\n" + "\n".join(f"{n}   {i}.0  {i}.5" for i, n in enumerate(names, 1))
    page, table = regional_table(text, (2027, 1))
    assert page == 2 and table[(2027, 1)]["China"] == F("7.5") and table[(2026, 4)]["China"] == 7
    with pytest.raises(ValueError):
        regional_table(text.replace("Taiwan   5.0  5.5", ""), (2027, 1))


def test_intervals_hold_for_rounding_and_truncation():
    low, high = printed_interval(F("10.0"))
    assert low <= F("9.95") and high >= F("10.09")
    lo, hi = relative_change([(F(10), F(11))], [(F(5), F(6))])
    assert lo == F(5, 11) - 1 and hi == F(6, 10) - 1
    parts = [(F(1), F(2)), (F(3), F(4))]
    assert share_interval(parts[0], parts) == (F(1, 5), F(2, 5))


def test_missing_peers_never_relax_the_rule():
    assert classify([(-.1, -.05)]) == "undetermined_missing_peers"
    assert classify([(-.1, -.05)] * 3) == "multi_firm_decline"
    assert classify([(-.1, -.05), (.1, .2), (.1, .2), (.1, .2)]) == "asml_specific_decline"
    assert classify([(-.1, -.05), (-.1, .05), (.1, .2), (.1, .2)]) == "mixed"
