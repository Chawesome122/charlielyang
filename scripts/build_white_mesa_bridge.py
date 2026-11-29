"""Build a frozen ledger comparison for selected NdPr stock and route evidence."""

from datetime import date, timedelta
import json
from pathlib import Path

import pandas as pd

from weaponized.rare_earths.followup import FREEZE
from weaponized.rare_earths.white_mesa_bridge import (
    as_of_replay, load_material, native_report_bridge, selected_stock_disclosures,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/white_mesa_bridge"


def main():
    sources = {row["source_id"]: row for row in json.loads(
        (ROOT / "metadata/white_mesa_bridge_sources.json").read_text()
    )}
    specs = json.loads((ROOT / "codebooks/white_mesa_bridge_claims.json").read_text())
    claims, clocks = load_material(ROOT, specs, sources)
    by_id = {row["claim_id"].removeprefix("WMB:"): row for row in claims}
    bridges = [
        native_report_bridge(by_id[f"{start}_separated_stock"], by_id[f"{end}_separated_stock"],
                             by_id[f"{start}_sample_sales"], by_id[f"{end}_sample_sales"])
        for start, end in (("q1", "q2"), ("q2", "q3"), ("q3", "fy"))
    ]
    origins = {FREEZE}
    for row in claims:
        public = date.fromisoformat(row["info_public_date"])
        origins.update((public - timedelta(days=1), public))
    replay = as_of_replay(claims, origins)
    inventory_screen = selected_stock_disclosures(ROOT, sources)
    emt = [row for row in claims if row["source_id"] == "EMT-OCT-424B3"]

    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("claims", claims), ("source_clocks", list(clocks.values())), ("stock_sales_bridges", bridges),
        ("origin_replay", replay), ("stock_disclosure_screen", inventory_screen), ("emt_october_crosscheck", emt),
    ]:
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False)

    result = dict(
        passed=True, source_artifacts=len(sources), source_claims=len(claims), origin_replays=len(replay),
        stock_sales_bridges=len(bridges), latest_selected_dated_stock_asof=replay[-1]["latest_dated_stock_asof"],
        q4_reported_stock_change_native_tonnes=str(bridges[-1]["reported_stock_change"]),
        q4_reported_sampling_sales_difference_native_tonnes=str(bridges[-1]["cumulative_sampling_sales_difference"]),
        q4_stock_change_plus_reported_sampling_sales_difference_native_tonnes=str(bridges[-1]["stock_change_plus_sampling_sales_difference"]),
        q4_reported_quantity_arithmetic_is_physical_flow=False,
        annual_sales_reported_quantities_exactly_align=replay[-1]["exact_qty_aligned_across_annual_sources"],
        printed_intermediate_grade="45H", returned_intermediate_sample_kg=int(by_id["returned_block_sample"]["native_quantity"]),
        original_september_batch_public_by=by_id["conversion_oxide_input"]["info_public_date"],
        emt_october_document_public_by=by_id["oct_trial_note"]["info_public_date"],
        emt_explicit_metric_values_in_october_document=sorted({int(row["native_quantity"]) for row in emt if row["native_unit"] == "metric_tonnes"}),
        emt_unspecified_tons_in_october_document=int(by_id["oct_trial_management_generic"]["native_quantity"]),
        emt_independent_lot_reconciliation=False, final_magnet_grade_identified=False,
        measured_opening_stock_at_freeze_admitted=False, empirical_service_identified=False,
    )
    (ROOT / "outputs/diagnostics/white_mesa_bridge_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
