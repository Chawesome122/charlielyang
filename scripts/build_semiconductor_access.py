"""Reproduce selected issuer licence, shipment and revenue measurements offline."""

import csv
from datetime import date, timedelta
import json
from pathlib import Path

from weaponized.rare_earths.followup import FREEZE
from weaponized.semiconductors.issuer_access import (
    LICENSE,
    SHIPMENT,
    compare_printed_quantities,
    load_observations,
    replay_access,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/semiconductor_access"


def main():
    sources = {
        row["source_id"]: row for row in json.loads(
            (ROOT / "metadata/semiconductor_access_sources.json").read_text()
        )
    }
    specs = json.loads((ROOT / "codebooks/semiconductor_access_claims.json").read_text())
    claims, clocks = load_observations(ROOT, sources, specs)
    checks = compare_printed_quantities(claims)
    origins = {FREEZE}
    for row in clocks:
        public = date.fromisoformat(row["info_public_date"])
        origins.update((public - timedelta(days=1), public))
    replay = [row for origin in sorted(origins) for row in replay_access(claims, origin)]

    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (
        ("claims", claims), ("source_clocks", clocks),
        ("measurement_checks", checks), ("vintage_replay", replay),
    ):
        with (OUT / f"{name}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    report = dict(
        passed=True, freeze=FREEZE.isoformat(),
        classification="source_reported_product_specific_semiconductor_access_events",
        source_snapshots=len(clocks), issuer_documents=len({row["source_id"] for row in claims}),
        source_claims=len(claims), information_origins=len(origins), replay_rows=len(replay),
        product_licence_grants=sorted({row["product"] for row in claims if row["evidence_role"] == LICENSE}),
        products_with_positive_shipment_statements=sorted({
            row["product"] for row in claims if row["evidence_role"] == SHIPMENT
        }),
        descriptive_measurement_checks=len(checks),
        h200_upper_bound_from_displayed_global_platform_revenue_usd_million=str(checks[0]["calculated_native"]),
        observed_import_unit_quantity=False, buyer_deployment_identified=False,
        licence_denominator_identified=False, usable_foreign_access_score_identified=False,
        domestic_capability_identified=False, causal_comparison_identified=False,
    )
    report_path = ROOT / "outputs/diagnostics/semiconductor_access_validation.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
