"""Build a bounded administrative selection roster from named official DOE lists."""

import csv
from datetime import date, timedelta
import json
from pathlib import Path

from weaponized.rare_earths.followup import FREEZE
from weaponized.rare_earths.project_population import read_announcement, selection_group

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/project_population"


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    records = [
        json.loads(line) for line in
        (ROOT / "metadata/project_population_acquisitions.jsonl").read_text().splitlines()
    ]
    articles = {
        record["source"]: read_announcement(ROOT, record)
        for record in records
        if record["disposition"] == "admitted_current_official_html_snapshot"
    }
    specs = json.loads((ROOT / "codebooks/project_population_selection_groups.json").read_text())
    roster = []
    groups = []
    for spec in specs:
        article, clock = articles[spec["source"]]
        rows = selection_group(article, clock, spec)
        roster.extend(rows)
        explicit = sum(row["project_rare_earth_scope"] == "explicitly described in project row" for row in rows)
        groups.append({
            "call": spec["call"], "selection_group": spec["group"],
            "announcement_framing": spec["announcement_framing"],
            "named_selections": len(rows), "explicit_project_rare_earth_scope": explicit,
            "project_material_scope_undetermined": len(rows) - explicit,
            "unselected_application_count": None,
        } | clock)
    if len({row["claim_id"] for row in roster}) != len(roster):
        raise ValueError("Ambiguous selection row identifiers")

    origins = {FREEZE}
    for _, clock in articles.values():
        public = date.fromisoformat(clock["info_public_date"])
        origins.update([public - timedelta(days=1), public])
    replay = [{
        "origin": origin.isoformat(),
        "visible_selection_rows": sum(row["info_public_date"] <= origin.isoformat() for row in roster),
        "physical_projects_at_risk": None,
    } for origin in sorted(origins)]
    result = {
        "passed": True,
        "official_announcements": len(articles),
        "calls": len({row["call"] for row in groups}),
        "selection_groups": len(groups),
        "named_selection_rows": len(roster),
        "explicit_project_rare_earth_scope": sum(row["explicit_project_rare_earth_scope"] for row in groups),
        "project_material_scope_undetermined": sum(row["project_material_scope_undetermined"] for row in groups),
        "information_origins": len(replay),
        "industry_population_identified": False,
        "eligible_first_exit_spells": 0,
        "award_commitments_verified": 0,
    }

    OUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUT / "selection_rows.csv", roster)
    write_csv(OUT / "selection_groups.csv", groups)
    write_csv(OUT / "selection_vintages.csv", replay)
    path = ROOT / "outputs/diagnostics/project_population_validation.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
