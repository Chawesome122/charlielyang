from decimal import Decimal
import json
from pathlib import Path

import pytest

from weaponized.io.original_text import verified_original_text
from weaponized.rare_earths.magnet_demand import (
    application_additivity, compare_application_tables, read_application_table,
    read_iea_magnet_element_table, read_reference_grades,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {row["source_id"]: row for row in json.loads((ROOT / "metadata/magnet_demand_sources.json").read_text())}
DOE = "DOE-NDFEB-2022"
COMMERCE = "DOC-NDFEB-232-FR"


def original(sid):
    source = SOURCES[sid]
    return verified_original_text(ROOT / source["archive_path"], source["sha256"])


def test_application_native_amounts_reproduce_without_claiming_independent_observations():
    doe = read_application_table(original(DOE).split("\f")[45], DOE)
    doc = read_application_table(original(COMMERCE).split("\f")[12], COMMERCE)
    for records, source in ((doe, DOE), (doc, COMMERCE)):
        for row in records:
            row["claim_id"] = f"{source}:{row['application']}:{row['valid_year']}"
    comparisons = compare_application_tables(doe, doc)
    assert len(comparisons) == 24
    assert all(row["same_underlying_doe_estimate"] for row in comparisons)
    assert all(row["demand_grade"] is None and row["quarter"] is None for row in doe + doc)
    assert [Decimal(row["component_less_printed_kt"]) for row in application_additivity(doe)] == [
        Decimal("0"), Decimal("-0.1"), Decimal("0.2"),
    ]
    doc[0]["native_quantity"] = "0.1"
    with pytest.raises(ValueError, match="reproduction disagrees"):
        compare_application_tables(doe, doc)


def test_swapped_year_or_application_labels_do_not_silently_shift_row_assignments():
    page = original(DOE).split("\f")[45]
    wrong_application = page.replace("Electric vehicles", "Industrial motors", 1)
    with pytest.raises(ValueError, match="row label electric_vehicles"):
        read_application_table(wrong_application, DOE)
    wrong_year = page.replace("Demand in 2030", "Demand in 2050", 1)
    with pytest.raises(ValueError, match="year columns"):
        read_application_table(wrong_year, DOE)


def test_reference_grades_preserve_native_range_and_unknown_terbium():
    grades = read_reference_grades(original(DOE).split("\f")[28])
    assert [row["maximum_operating_temp_C"] for row in grades] == ["80", "100", "120", "150", "180", "200", "220"]
    assert [row["native_dy_wt_percent"] for row in grades[-2:]] == ["8.5% - 11%"] * 2
    assert grades[0]["native_dy_wt_percent"] == "<0.5%"
    assert all(row["native_tb_wt_percent"] is None for row in grades)


def test_iea_elements_remain_distinct_from_qualified_magnets_and_future_scenarios():
    rows = read_iea_magnet_element_table(original("IEA-REE-2025"))
    row = next(r for r in rows if r["valid_year"] == 2024 and r["series"] == "Total demand")
    assert row["native_quantity"] == "91"
    assert row["geography"] == "World"
    assert row["native_unit"] == "kt rare-earth elements"
    assert all(r["demand_grade"] is None for r in rows)
    assert all(r["estimate_class"] == "published_STEPS_scenario" for r in rows if r["valid_year"] > 2024)
