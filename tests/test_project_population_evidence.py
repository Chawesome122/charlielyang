import json
from pathlib import Path

import pytest

from weaponized.rare_earths.project_population import read_announcement, selection_group

ROOT = Path(__file__).resolve().parents[1]


def test_revised_doe_snapshot_has_conservative_public_clock():
    path = ROOT / "metadata/project_population_acquisitions.jsonl"
    sources = {r["source"]: r for r in map(json.loads, path.read_text().splitlines())}
    release = sources["doe_demo_selection"]
    _, clock = read_announcement(ROOT, release)
    assert clock["display_announcement_date"] == "2026-06-02"
    assert clock["info_public_date"] == "2026-06-15"
    with pytest.raises(ValueError, match="clock"):
        read_announcement(ROOT, release | {"info_public_date": "2026-06-02"})


def test_selection_groups_verify_counts_and_preserve_missing_status():
    path = ROOT / "metadata/project_population_acquisitions.jsonl"
    releases = {r["source"]: r for r in map(json.loads, path.read_text().splitlines())}
    specs = json.loads((ROOT / "codebooks/project_population_selection_groups.json").read_text())
    rows = []
    for spec in specs:
        article, clock = read_announcement(ROOT, releases[spec["source"]])
        rows.extend(selection_group(article, clock, spec))
        with pytest.raises(ValueError, match="selection count"):
            selection_group(article, clock, spec | {"named_selection_count": -1})
    assert len(rows) == 16
    assert sum(row["project_rare_earth_scope"] == "explicitly described in project row" for row in rows) == 2
    assert all(not row["award_commitment_or_disbursement_verified"] and not row["first_exit_risk_set_eligible"]
               for row in rows)
