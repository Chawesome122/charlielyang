import csv
from pathlib import Path

import pytest

from weaponized.rare_earths.china_ree_legal import replay_phases, suspension_targets

ROOT = Path(__file__).resolve().parents[1]


def test_numbered_suspension_scope_is_exact():
    quote = "经批准，自即日起至2026年11月10日，商务部、海关总署公告2025年第55号、56号、57号、58号，及商务部公告2025年第61号、62号暂停实施。"
    targets, start, end = suspension_targets(quote, "2025-11-07")
    assert targets == [55, 56, 57, 58, 61, 62]
    assert (start, end) == ("2025-11-07", "2026-11-10")
    with pytest.raises(ValueError, match="targets"):
        suspension_targets(quote.replace("55号", "18号"), "2025-11-07")


def test_selected_phase_replay_masks_later_suspension():
    phase = {
        "info_public_date": "2025-10-09",
        "printed_effective_date": "2025-11-08",
        "suspension_start": "2025-11-07",
        "suspension_stated_through": "2026-11-10",
        "suspension_claim_id": "CHINA-REE:70:enumerated_suspension",
    }
    rows = replay_phases([phase], ["2025-10-08", "2025-11-06", "2025-11-07"], "2026-10-11")
    assert [r["status"] for r in rows] == ["announced_not_effective", "suspended_before_scheduled_effect"]
    assert rows[0]["suspension_claim_id"] is None
    assert rows[1]["suspension_claim_id"] == phase["suspension_claim_id"]
    with pytest.raises(ValueError, match="cutoff"):
        replay_phases([phase], ["2026-10-12"], "2026-10-11")


def test_selected_catalog_rows_keep_explicit_pages():
    path = ROOT / "data/processed/china_ree_legal/catalog_tb_dy_rows.csv"
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 16
    assert {row["pdf_page"] for row in rows} <= {"55", "56"}
    assert all(row["linked_request_url"] != row["source_url"] for row in rows)
