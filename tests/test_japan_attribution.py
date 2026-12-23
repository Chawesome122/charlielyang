import csv
import json
from hashlib import sha256
from pathlib import Path

import pytest

from weaponized.rare_earths import japan_attribution as ja

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    return list(csv.DictReader((ROOT / path).open(encoding="utf-8")))


def test_cancelling_mass_restores_the_earlier_share():
    c0, m0, t0, c1, m1, t1 = 90., 5., 100., 95., 14., 120.
    move = ja.reallocation_to_cancel(c0, t0, c1, t1)
    assert ja.share_if_reallocated(c1, t1, move) == pytest.approx(c0 / t0)
    x = ja.common_fraction_to_cancel(c0, m0, t0, c1, m1, t1)
    assert (c0 + x * m0) / t0 == pytest.approx((c1 + x * m1) / t1)


def test_split_conserves_mass_and_turns_at_the_critical_share():
    line, shipped, cancel = 194., 157., 62.
    s = ja.critical_direct_share(line, shipped, cancel)
    for share, answer in ((s - .001, True), (s + .001, False)):
        r = ja.split(line, shipped, share, 20., cancel)
        assert r["direct_from_japan_most"] + r["third_country_dispatch_most"] + r["unexplained_least"] == pytest.approx(line)
        assert r["cancels_with_residual_alone"] is answer
    assert ja.residual(10., 50.) == 0


def test_thresholds_follow_from_the_monthly_tables():
    cells = rows("data/processed/monthly_magnet_trade/country_month.csv")
    tot = lambda y, months, code=None: sum(float(r["mass_kg"]) for r in cells if r["month"][:4] == y and int(r["month"][5:]) in months and code in (None, r["partner_code"])) / 1000
    late = range(8, 13)
    need = tot("2024", late, "156") / tot("2024", late) * tot("2025", late) - tot("2025", late, "156")
    out = [r for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["window"].startswith("August")]
    assert [float(r["reallocation_that_cancels_t"]) for r in out] == pytest.approx([need] * 3, rel=1e-5)
    # The fall in Chinese tonnage to 2026 exceeds everything recorded as Japanese
    early = range(1, 8)
    assert tot("2024", early, "156") - tot("2026", early, "156") > tot("2026", early, "392")
    a = json.loads((ROOT / "outputs/empirical/japan_attribution/analysis.json").read_text())
    assert not (a["manufacture_identified"] or a["misdeclaration_identified"] or a["dispatch_country_identified"])


def test_definition_pages_are_the_archived_bytes_and_carry_the_quotations():
    for r in json.loads((ROOT / "metadata/japan_trade_definitions_sources.json").read_text()):
        data = (ROOT / r["archive_path"]).read_bytes()
        assert sha256(data).hexdigest() == r["sha256"] and r["quotation"] in data.decode() and not r["published_by_cutoff_verified"]
