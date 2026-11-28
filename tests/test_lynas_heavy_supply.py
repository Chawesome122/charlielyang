import re
from pathlib import Path

import pandas as pd
import pytest

from weaponized.io.original_text import verified_original_text
from weaponized.rare_earths.lynas_heavy_supply import parse_dy_tb_table, visible_quarters

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def july_page():
    sources = pd.read_csv(ROOT / "metadata/additional_rare_earth_sources.csv").set_index("source_id")
    source = sources.loc["LYNAS-61334860"]
    return verified_original_text(ROOT / source.archive_path, source.sha256).split("\f")[3]


def test_split_layout_keeps_fiscal_quarter_order_and_preserves_dash(july_page):
    rows = parse_dy_tb_table(july_page, "2026-06-30")
    assert [r["native_cell_token"] for r in rows] == ["-", "9t", "26t", "8t", "19t"]
    assert rows[0]["native_quantity"] is None
    assert rows[0]["period_end"] == "2025-06-30"
    assert rows[-1]["period_end"] == "2026-06-30"


def test_table_rejects_wrong_endpoint_or_invalid_cell_alignment(july_page):
    with pytest.raises(ValueError, match="mismatched"):
        parse_dy_tb_table(july_page, "2026-03-31")
    invalid = re.sub(r"(?m)^Ready for Sale +8t$", "Ready for Sale".ljust(70) + "8t", july_page)
    with pytest.raises(ValueError, match="Misaligned|exactly one"):
        parse_dy_tb_table(invalid, "2026-06-30")


def test_publication_date_controls_visibility(july_page):
    rows = [r | {"info_public_date": "2026-07-22"} for r in parse_dy_tb_table(july_page, "2026-06-30")]
    assert visible_quarters(rows, "2026-07-21") == []
    assert len(visible_quarters(rows, "2026-07-22")) == 5
    with pytest.raises(ValueError, match="freeze"):
        visible_quarters(rows, "2026-10-12")
