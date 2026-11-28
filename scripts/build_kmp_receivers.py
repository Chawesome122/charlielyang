"""Rebuild the archived magnet-plant chronology and KMP recipient scope audit."""

import csv
from datetime import date, timedelta
import json
from pathlib import Path

import pandas as pd

from weaponized.rare_earths.followup import FREEZE
from weaponized.rare_earths.kmp_receivers import (
    audit_episode_scope,
    load_operator_releases,
    visible_plant_evidence,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/kmp_receivers"


def main():
    sources = {
        row["source_id"]: row for row in json.loads(
            (ROOT / "metadata/kmp_receivers_sources.json").read_text()
        )
    }
    specs = json.loads((ROOT / "codebooks/kmp_receivers_claims.json").read_text())
    claims, clocks = load_operator_releases(ROOT, sources, specs)
    with (ROOT / "data/processed/kmp_shipments/route_episodes.csv").open() as stream:
        episodes = audit_episode_scope(csv.DictReader(stream), claims)
    links = {row["claim_id"]: row for row in claims}
    origins = {FREEZE}
    for clock in clocks.values():
        public = date.fromisoformat(clock["info_public_date"])
        origins.update((public - timedelta(days=1), public))
    replay = []
    for origin in sorted(origins):
        for observation in visible_plant_evidence(claims, origin):
            replay.append(dict(
                origin=origin.isoformat(), claim_id=observation["claim_id"],
                facility=observation["facility"], evidence_role=observation["evidence_role"],
                info_public_date=observation["info_public_date"],
            ))
    lead = date.fromisoformat(links["KMR:narva_commercial"]["info_public_date"])
    sample = date.fromisoformat(links["KMR:narva_samples_opening"]["info_public_date"])
    last_sample = date.fromisoformat(links["KMR:narva_samples_q2"]["info_public_date"])

    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("claims", claims), ("source_clocks", list(clocks.values())),
        ("episode_audit", episodes), ("origin_replay", replay),
    ]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False)
    result = dict(
        passed=True, source_clocks=len(clocks), source_claims=len(claims),
        named_kmp_episodes_screened=len(episodes), origin_replay_rows=len(replay),
        calendar_origins=len(origins),
        same_site_supplier_scope_matches=sum(
            row["identity_scope"] == "supplier_names_operator_site" for row in episodes
        ),
        operator_matched_input_receipts=sum(row["operator_matched_input_receipt"] for row in episodes),
        lot_to_magnet_matches=sum(row["lot_to_magnet_link"] for row in episodes),
        narva_commercial_delivery_public_by=lead.isoformat(),
        narva_earliest_selected_sample_release_to_commercial_release_days=(lead-sample).days,
        narva_latest_selected_sample_release_to_commercial_release_days=(lead-last_sample).days,
        observed_magnet_delivery_mass_identified=False,
        empirical_service_identified=False,
        representative_first_exit_identified=False,
    )
    (ROOT / "outputs/diagnostics/kmp_receivers_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
