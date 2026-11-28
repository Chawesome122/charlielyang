"""Read sale-ready Dy/Tb cells and scope the announced JARE offtake."""

import json
from pathlib import Path

import pandas as pd

from weaponized.io.original_text import verified_original_text
from weaponized.rare_earths.followup import FREEZE, extract_claims, source_clocks
from weaponized.rare_earths.lynas_heavy_supply import parse_dy_tb_table, visible_quarters

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/lynas_heavy_supply"
# Original indexed issuer dates and files are in the existing source registry.
TABLES = {
    "LYNAS-61294157": (5, "2025-09-30"),
    "LYNAS-61307803": (4, "2025-12-31"),
    "LYNAS-61321239": (5, "2026-03-31"),
    "LYNAS-61334860": (4, "2026-06-30"),
}


def main():
    reports = pd.read_csv(ROOT / "metadata/additional_rare_earth_sources.csv").set_index("source_id")
    versions = []
    for source_id, (page, period) in TABLES.items():
        source = reports.loc[source_id]
        public = source.publication_date
        if not (period < public <= FREEZE.isoformat()):
            raise ValueError("Invalid quarterly public clock")
        original = verified_original_text(ROOT / source.archive_path, source.sha256)
        page_text = original.split("\f")[page - 1]
        for row in parse_dy_tb_table(page_text, period):
            versions.append(row | dict(
                claim_id=f"{source_id}:DYTB:{row['period_end']}",
                info_public_date=public, source_id=source_id, source_sha256=source.sha256,
                locator=f"PDF page {page}, Ready for Sale Production Volume Dy & Tb",
                pdf_page=page, source_url=source.final_url, retrieved_utc=source.retrieval_timestamp,
            ))

    sources = {r["source_id"]: r for r in json.loads((ROOT / "metadata/lynas_heavy_supply_sources.json").read_text())}
    sid = next(iter(sources))
    clocks = source_clocks(ROOT, sources)
    specs = []
    for name, role, pattern in [
        ("ndpr_ceiling", "conditional_availability",
         r"provide up to (?P<value>7,200) tonnes per annum of NdPr to Japanese industry to 2038, subject to no opportunity loss to Lynas"),
        ("ndpr_firm", "announced_firm_commitment",
         r"firm commitment to purchase (?P<value>5,000) tonnes NdPr per annum"),
        ("hre_availability_share", "conditional_availability",
         r"(?P<value>75)% of all HRE oxides produced by Lynas will be made available to Japanese industry"),
        ("hre_firm_share", "announced_firm_commitment",
         r"purchase the equivalent of (?P<value>50)% of all HRE oxides produced by Lynas for Japanese industry"),
        ("ndpr_floor", "contract_price_floor",
         r"market-based offtake price with a price floor of US\$(?P<value>110)/kg NdPr"),
        ("customer_terms", "customer_terms_to_be_agreed",
         r"The volumes and prices of NdPr and HRE which are supplied to customers will be agreed by Lynas, JARE and each customer"),
    ]:
        specs.append(dict(
            claim_id=f"LYNAS-JARE:{name}", source_id=sid, evidence_role=role,
            event_date_lower=None, event_date_upper=None, locator="PDF page 1, Offtake volume, price and upside sharing arrangement",
            pattern=pattern,
        ))
    claims, values = extract_claims(ROOT, specs, sources, clocks)
    units = {
        "ndpr_ceiling": "NdPr tonnes per annum", "ndpr_firm": "NdPr tonnes per annum",
        "hre_availability_share": "percent of all Lynas HRE oxide production",
        "hre_firm_share": "percent of all Lynas HRE oxide production", "ndpr_floor": "USD/kg NdPr",
    }
    for row in claims:
        row.update(quantity=values[row["claim_id"]].get("value"), native_unit=units.get(row["claim_id"].split(":")[1]),
                   delivered_volume=None, element_specific_allocation=None)

    freeze = visible_quarters(versions, FREEZE.isoformat())
    origins = sorted({row["info_public_date"] for row in versions} | {
        "2025-10-29", "2026-01-20", "2026-04-20", "2026-07-21", FREEZE.isoformat(),
    })
    replay = [row | dict(origin=origin) for origin in origins for row in visible_quarters(versions, origin)]
    reported = [row for row in freeze if row["native_quantity"] is not None]
    if len(reported) != len(TABLES) or any(row["fiscal_quarter"] not in {f"Q{i} FY26" for i in range(1, 5)} for row in reported):
        raise ValueError("The four native FY26 rows are required for a fiscal-year sum")
    for period in {row["period_end"] for row in versions}:
        tokens = {row["native_cell_token"] for row in versions if row["period_end"] == period}
        if len(tokens) != 1:
            raise ValueError(f"Preserve and adjudicate a comparative heavy-table change: {period}")

    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("production_versions", versions), ("production_asof_freeze", freeze),
                       ("production_vintages", replay), ("jare_contract_terms", claims)):
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False)

    exhibit = [
        r"\begin{tabular}{lrrrr}",
        r"\toprule FY2026 fiscal quarter & Q1 & Q2 & Q3 & Q4 \\",
        r"\midrule Sale-ready Dy and Tb (reported tonnes) & "
        + " & ".join(str(row["native_quantity"]) for row in reported) + r" \\",
        r"\bottomrule",
        r"\end{tabular}",
    ]
    (ROOT / "manuscript/lynas_heavy_supply_table.tex").write_text("\n".join(exhibit) + "\n")
    report = dict(
        passed=True, production_sources=len(TABLES), native_cells=len(versions),
        displayed_dash_cells=sum(row["cell_status"] == "displayed_dash" for row in versions),
        production_vintage_rows=len(replay), contract_claims=len(claims),
        fiscal_year_sum_native_tonnes=sum(row["native_quantity"] for row in reported),
        quarter_tonnes=[row["native_quantity"] for row in reported],
        independent_grade_split_identified=False, empirical_service_identified=False,
        actual_customer_dispatch_identified=False, contract_allocation_identified=False,
    )
    (ROOT / "outputs/diagnostics/lynas_heavy_supply_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
