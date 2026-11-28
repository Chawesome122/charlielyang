"""Build EM&T finite receipt evidence and documented route admission checks."""

from datetime import date, timedelta
import json
from pathlib import Path

import pandas as pd

from weaponized.rare_earths.emt_material import MASS_ROLE, load_material, receipt_as_of
from weaponized.rare_earths.followup import FREEZE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/emt_material"


def main():
    sources = {row["source_id"]: row for row in json.loads(
        (ROOT / "metadata/emt_material_sources.json").read_text()
    )}
    specs = json.loads((ROOT / "codebooks/emt_material_claims.json").read_text())
    claims, clocks = load_material(ROOT, specs, sources)
    by_id = {row["claim_id"].removeprefix("EMT:"): row for row in claims}
    mass_versions = [row for row in claims if row["evidence_role"] == MASS_ROLE]
    origins = {FREEZE}
    for clock in clocks.values():
        public = date.fromisoformat(clock["info_public_date"])
        origins.update((public - timedelta(days=1), public))
    vintages = [receipt_as_of(claims, origin) for origin in sorted(origins)]
    if vintages[-1]["metric_reported_values"] != "4|5":
        raise ValueError("Conflicting explicit shipment mass values were lost")

    payment = by_id["trial_payment_note"]
    note_qty = by_id["trial_mass_note"]
    if (
        payment["source_id"] != note_qty["source_id"]
        or payment["event_date_lower"] != note_qty["event_date_lower"]
        or payment["event_date_upper"] != note_qty["event_date_upper"]
        or payment["native_unit"] != "USD"
        or note_qty["native_unit"] != "metric_tons"
    ):
        raise ValueError("The source-local transaction and mass bases no longer match")
    note_cost = payment["native_quantity"] / note_qty["native_quantity"]
    total = by_id["pohang_total_target"]
    sintered = by_id["pohang_sintered_subset"]
    if (
        total["source_id"] != sintered["source_id"] or total["quote"] != sintered["quote"]
        or total["native_unit"] != sintered["native_unit"]
        or not sintered["native_quantity"] <= total["native_quantity"]
    ):
        raise ValueError("Sintered capacity subset is incompatible with the reported total")
    descriptions = [
        dict(record_type="source_local_trial_cost", numerator_claim=payment["claim_id"],
             denominator_claim=note_qty["claim_id"], native_dollars_per_reported_metric_ton=str(note_cost),
             reported_subset_is_in_total=None, empirical_mass_admitted=False),
        dict(record_type="nested_pohang_nameplate_target", numerator_claim=sintered["claim_id"],
             denominator_claim=total["claim_id"], native_dollars_per_reported_metric_ton=None,
             reported_subset_is_in_total=True, empirical_mass_admitted=False),
    ]
    routes = [
        dict(stage="contract_and_metal_source", claim_id="EMT:senri_agreement",
             reported_episode="Senri contract and SRE Vietnam metal source"),
        dict(stage="reported_origin", claim_id="EMT:issuer_feedstock_origin",
             reported_episode="issuer describes ore-to-metal sourcing"),
        dict(stage="received_metal", claim_id="EMT:trial_mass_note",
             reported_episode="South Korean trial receipt with conflicting mass presentations"),
        dict(stage="intended_conversion", claim_id="EMT:intended_conversion",
             reported_episode="future alloy and magnet conversion in South Korea"),
        dict(stage="reported_output_qualification", claim_id="EMT:six_grade_quality_claim",
             reported_episode="six issuer-reported grades without linkage to trial feed"),
    ]
    for route in routes:
        row = by_id[route["claim_id"].removeprefix("EMT:")]
        route.update(
            info_public_date=row["info_public_date"], event_date_upper=row["event_date_upper"],
            independently_linked_lot_id=None, accepted_stock_quantity=None,
            operating_yield=None, qualified_magnet_delivery=None, recurring_route_capacity=None,
        )

    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("source_clocks", list(clocks.values())), ("claims", claims),
        ("mass_versions", mass_versions), ("origin_replay", vintages),
        ("measurement_checks", descriptions), ("route_episodes", routes),
    ]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False)

    result = dict(
        passed=True, source_artifacts=len(sources), source_documents=sum(
            row["publication_basis"] == "sec_filing_index" for row in clocks.values()
        ), source_claims=len(claims), mass_versions=len(mass_versions), information_origins=len(vintages),
        explicit_metric_mass_conflict=True, exact_note_local_cost_usd_per_reported_metric_ton=str(note_cost),
        capacity_scope_checks=1, source_local_cost_checks=1, route_episodes=len(routes),
        empirical_service_identified=False, linked_input_lots_identified=False,
        opening_stock_admitted=False, operating_recovery_identified=False,
        stable_route_capacity_identified=False, qualified_magnet_delivery_identified=False,
    )
    (ROOT / "outputs/diagnostics/emt_material_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
