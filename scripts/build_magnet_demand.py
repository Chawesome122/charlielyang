"""Build annual source-vintaged demand context and scope tests from official originals."""

from datetime import date, datetime
from decimal import Decimal
import json
from pathlib import Path
import re

import pandas as pd

from weaponized.io.original_text import normalize_evidence, verified_original_text
from weaponized.rare_earths.followup import FREEZE
from weaponized.rare_earths.magnet_demand import (
    application_additivity, compare_application_tables, read_application_table,
    read_iea_magnet_element_table, read_reference_grades,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/processed/magnet_demand"
DOE = "DOE-NDFEB-2022"
COMMERCE = "DOC-NDFEB-232-FR"
IEA = "IEA-REE-2025"


def provenance(sources, sid, locator, page=None):
    source = sources[sid]
    return {field: source[field] for field in ("source_id", "source_url", "info_public_date", "retrieved_utc")} | dict(
        source_sha256=source["sha256"], locator=locator, pdf_page=page,
    )


def main():
    registry = json.loads((ROOT / "metadata/magnet_demand_sources.json").read_text())
    sources = {row["source_id"]: row for row in registry}
    originals = {}
    for sid, source in sources.items():
        public = date.fromisoformat(source["info_public_date"])
        retrieved = datetime.fromisoformat(source["retrieved_utc"])
        if not public <= min(FREEZE, retrieved.date()):
            raise ValueError(f"Invalid pre-freeze public/by-retrieval clocks for {sid}")
        originals[sid] = verified_original_text(ROOT / source["archive_path"], source["sha256"])
    doe = originals[DOE].split("\f")
    commerce = originals[COMMERCE].split("\f")
    iea = normalize_evidence(originals[IEA])
    if ("February 24, 2022" not in doe[0] or "February 24, 2022" not in originals["DOE-CLEAN-SUPPLY-2022"]
            or "Tuesday, February 14, 2023" not in commerce[0] or "Published 21 May 2025" not in iea):
        raise ValueError("Expected public clocks missing from original archived source")

    units_doe = read_application_table(doe[45], DOE)
    units_commerce = read_application_table(commerce[12], COMMERCE)
    demand_tables = []
    for sid, page, rows in ((DOE, 46, units_doe), (COMMERCE, 13, units_commerce)):
        table = "Table 10" if sid == DOE else "Table 2"
        for row in rows:
            row.update(provenance(sources, sid, f"PDF page {page}, {table}, {row['application']}", page))
            row["claim_id"] = f"{sid}:{row['application']}:{row['valid_year']}"
            row["independent_observation"] = False
        demand_tables.extend(rows)
    comparison = compare_application_tables(units_doe, units_commerce)
    additivity = application_additivity(units_doe)
    if normalize_evidence(doe[45]).count("of tonnes (kt)") != 1:
        raise ValueError("DOE native table unit label not found")

    grades = read_reference_grades(doe[28])
    for row in grades:
        row.update(provenance(sources, DOE, "PDF page 29, Table 2, reference NdFeB grades", 29))
        row["claim_id"] = f"{DOE}:GRADE:{row['grade_suffix']}"
    trade_title = "directly imported about 7,500 tons of"
    trade_scope = "sintered NdFeB magnets in 2021.119"
    if (trade_title not in commerce[12] or trade_scope not in commerce[12]
            or "refer to metric tons, unless otherwise noted." not in commerce[11]):
        raise ValueError("Commerce direct import quantity, year, or unit definition absent")
    trade = [provenance(sources, COMMERCE, "PDF page 13, Section 6.2, direct imports", 13) | dict(
        claim_id=f"{COMMERCE}:DIRECT:2021", source_quote=trade_title, scope_quote=trade_scope,
        valid_year=2021, native_quantity="7,500", amount_is_approximate=True,
        native_unit="metric tons of sintered NdFeB magnets", geography="United States",
        measurement="direct_gross_imports", embedded_imports_included=False, demand_substitution_allowed=False,
    )]

    iea_rows = read_iea_magnet_element_table(iea)
    for row in iea_rows:
        row.update(provenance(sources, IEA, "STEPS table, Nd, Pr, Dy and Tb", None))
        row["claim_id"] = f"{IEA}:{row['series']}:{row['valid_year']}"
    annual = [row for row in units_doe if row["valid_year"] == 2020]
    historical_table = {row["application"]: Decimal(row["native_quantity"]) for row in annual}
    combined_rows = demand_tables + grades + trade + iea_rows
    origin_dates = sorted({FREEZE.isoformat(), "2020-12-31", "2022-02-23", "2023-02-13", "2025-05-20"}
                          | {row["info_public_date"] for row in registry})
    replay = [dict(origin=origin, claim_id=row["claim_id"], source_id=row["source_id"],
                   info_public_date=row["info_public_date"], evidence_public=row["info_public_date"] <= origin,
                   quarterly_weighted_demand_admitted=False)
              for origin in origin_dates for row in combined_rows]

    # One finite composition comparison conditional on a published application-to-grade example.
    if "Hybrid and electric traction drives" not in doe[31]:
        raise ValueError("DOE grade example no longer supports the hypothetical mapping")
    selected = next(row for row in grades if row["grade_suffix"] == "EH")
    grade_estimate = re.fullmatch(r"([0-9.]+)% - ([0-9.]+)%", selected["native_dy_wt_percent"])
    if not grade_estimate or selected["native_dy_wt_percent"] != grades[-1]["native_dy_wt_percent"]:
        raise ValueError("DOE EH/AH example no longer shares the selected Dy band")
    low, high = [Decimal(s) for s in grade_estimate.groups()]
    ev_tonnes = historical_table["electric_vehicles"] * 1000
    sensitivities = [dict(
        case="2020_ev_all_at_legacy_eh_ah_recipe", native_application_kt=str(historical_table["electric_vehicles"]),
        elemental_dy_tonnes_low=str(ev_tonnes * low / 100), elemental_dy_tonnes_high=str(ev_tonnes * high / 100),
        evidence_class="conditional_illustration", assumption="All source-estimated EV magnets use DOE's illustrative EH/AH legacy Dy band",
        demand_claim_id=f"{DOE}:electric_vehicles:2020", grade_claim_id=f"{DOE}:GRADE:EH",
        mapping_locator="PDF page 32, Table 4, example for EHz/AH", empirical_bound=False,
    )]
    OUT.mkdir(parents=True, exist_ok=True)
    tables = {
        "application_demand": demand_tables, "application_reproduction": comparison,
        "application_additivity": additivity, "reference_grades": grades, "direct_import_quote": trade,
        "global_element_demand": iea_rows, "public_origin_replay": replay, "conditional_ev_dy": sensitivities,
    }
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False)
    report = dict(
        passed=True, sources=len(registry), annual_application_versions=len(demand_tables),
        exact_tables_reproductions=len(comparison), independent_extra_estimates=0,
        public_origin_rows=len(replay), reference_grade_rows=len(grades), global_element_rows=len(iea_rows),
        US_2020_selected_application_kt=str(historical_table["total"]),
        US_2020_selected_application_excluding_bonded_kt=str(historical_table["total"] - historical_table["bonded_magnets"]),
        US_2021_reported_approximate_direct_import_metric_tons=7500,
        world_2024_magnet_element_demand_kt=next(row["native_quantity"] for row in iea_rows
                                                if row["series"] == "Total demand" and row["valid_year"] == 2024),
        conditional_ev_dy_tonnes=[sensitivities[0][k] for k in ("elemental_dy_tonnes_low", "elemental_dy_tonnes_high")],
        grade_bloc_quarterly_demand_rows_eligible=0, empirical_service_identified=False,
    )
    (ROOT / "outputs/diagnostics/magnet_demand_validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
