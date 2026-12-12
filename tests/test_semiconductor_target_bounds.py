from decimal import Decimal
from pathlib import Path
import csv
import runpy

import pytest

from weaponized.io.original_text import verify_original_quote
from weaponized.semiconductors.target_bounds import DecodePoint, reported_workload_record, unable_to_ship_share


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/semiconductor_target_bounds"


def read_rows(filename):
    with (OUT / filename).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def test_latency_screen_is_strict_and_respects_task_size():
    points = [
        DecodePoint(15, 4096, 256, 8, Decimal("14.9"), 538),
        DecodePoint(15, 4096, 256, 9, Decimal("15.0"), 600),
        DecodePoint(15, 1024, 1024, 96, Decimal("14.9"), 1943),
    ]
    admitted = reported_workload_record(points, 4096, 256, 15)
    assert admitted is points[0]
    assert reported_workload_record(points, 2048, 256, 15) is None


def test_h20_rounding_endpoints_are_attained_in_closure():
    sales, unable, half = map(Decimal, ("4.6", "2.5", ".05"))
    mid, low, high = unable_to_ship_share(sales, unable, half)
    assert mid == unable / (sales + unable)
    assert low == (unable - half) / (sales + half + unable - half)
    assert high == (unable + half) / (sales - half + unable + half)
    assert low < mid < high


@pytest.mark.parametrize("amounts", [("0", "2.5", ".05"), ("4.6", "2.5", "-.05")])
def test_inadmissible_common_rounding_inputs(amounts):
    with pytest.raises(ValueError):
        unable_to_ship_share(*map(Decimal, amounts))


def test_recorded_claims_are_exact_and_vintage_mask_is_reproducible(tmp_path):
    module = runpy.run_path(str(ROOT / "scripts/build_semiconductor_target_bounds.py"))
    (tmp_path / "metadata").symlink_to(ROOT / "metadata")
    (tmp_path / "data").mkdir()
    (tmp_path / "data/raw").symlink_to(ROOT / "data/raw")
    (tmp_path / "outputs/diagnostics").mkdir(parents=True)
    module["build"](tmp_path)
    for file in OUT.glob("*.csv"):
        assert file.read_bytes() == (tmp_path / "data/processed/semiconductor_target_bounds" / file.name).read_bytes()
    claims = read_rows("claims.csv")
    assert len(claims) == 14
    for row in claims:
        page = int(row["pdf_page"]) if row["pdf_page"] else None
        assert verify_original_quote(ROOT / row["archive_path"], row["source_sha256"], row["quote"], page)
    assert {"Table 4", "Table 5"} == {
        part.strip() for row in claims for part in row["locator"].split(";") if part.strip().startswith("Table")
    }
    replay = read_rows("vintage_replay.csv")
    assert len(replay) == 50
    assert all(
        (row["visible"] == "True") == (row["origin"] >= row["eligible_from_date"]) for row in replay
    )
