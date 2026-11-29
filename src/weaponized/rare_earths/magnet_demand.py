"""Native annual demand tables and explicitly conditional magnet-grade sensitivities."""

from decimal import Decimal
import re

from weaponized.io.original_text import normalize_evidence

YEARS = (2020, 2030, 2050)
APPLICATIONS = {
    "offshore_wind": r"Of\s*f\s*shore wind turbines",
    "electric_vehicles": r"Electric vehicles",
    "consumer_electronics": r"Consumer electronics",
    "industrial_motors": r"Industrial motors",
    "non_drivetrain_motors": r"Non-drivetrain motors in",
    "other_sintered": r"Other sintered magnets",
    "bonded_magnets": r"Bonded magnets",
    "total": r"Total",
}
NUMERIC = r"[0-9]+(?:\.[0-9]+)?"


def read_application_table(page, source):
    if source == "DOE-NDFEB-2022":
        start = "Table 10. Expected magnets contained in U.S. demand"
        end = "Figure 16. Projected U.S. domestic NdFeB demand"
        prefix = r"(?:Yes|No|-)"
        percent = "%"
    elif source == "DOC-NDFEB-232-FR":
        start = "TABLE 2—TOTAL U.S. DEMAND FOR SELECTED NdFeB MAGNET APPLICATIONS"
        end = "* The figures presented represent total"
        prefix = r"\.{3,}"
        percent = ""
    else:
        raise ValueError(f"Unknown demand table source: {source}")
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError(f"Demand table delimiters missing or ambiguous in {source}")
    table = page.split(start, 1)[1].split(end, 1)[0]
    values = r"\s+".join([rf"({NUMERIC})\s+({NUMERIC}){percent}"] * len(YEARS))
    pattern = re.compile(rf"{prefix}[ \t]+{values}[ \t]*$", flags=re.M)
    matches = list(pattern.finditer(table))
    if len(matches) != len(APPLICATIONS):
        raise ValueError(f"Expected eight application rows in {source}, found {len(matches)}")
    header = table[:matches[0].start()]
    years = tuple(map(int, re.findall(r"\bin (2020|2030|2050)\b", header)))
    if years != YEARS:
        raise ValueError(f"Expected demand year columns are absent or shifted in {source}")
    previous = 0
    rows = []
    for (label, application), match in zip(APPLICATIONS.items(), matches, strict=True):
        preceding = table[previous:match.start()]
        title = re.search(application, preceding, flags=re.I)
        if title is None:
            raise ValueError(f"Demand row label {label} is absent or displaced in {source}")
        quote = normalize_evidence(table[previous + title.start():match.end()])
        previous = match.end()
        numbers = match.groups()
        for i, year in enumerate(YEARS):
            rows.append(dict(
                application=label, valid_year=year, native_quantity=numbers[2 * i],
                native_share_percent=numbers[2 * i + 1],
                estimate_class="reported_model_baseline" if year == 2020 else "published_high_growth_scenario",
                geography="United States", native_unit="kt of NdFeB magnets contained in demand",
                demand_scope="selected applications; direct plus embedded",
                demand_grade=None, quarter=None, strategic_weight=None, source_quote=quote,
            ))
    return rows


def compare_application_tables(primary, reproduced):
    """Verify reproduction, preserving different original display precision."""
    fields = ("application", "valid_year", "native_quantity", "native_share_percent")
    checks = []
    for a, b in zip(primary, reproduced, strict=True):
        if any(a[f] != b[f] for f in fields[:2]) or any(Decimal(a[f]) != Decimal(b[f]) for f in fields[2:]):
            raise ValueError("Commerce reproduction disagrees with the DOE demand row")
        checks.append({f: a[f] for f in fields[:2]} | {
            "doe_claim_id": a["claim_id"], "commerce_claim_id": b["claim_id"],
            "same_numeric_amount_and_share": True, "same_underlying_doe_estimate": True,
        })
    return checks


def application_additivity(rows):
    result = []
    for year in YEARS:
        year_rows = [row for row in rows if row["valid_year"] == year]
        total = next(row for row in year_rows if row["application"] == "total")
        components = [row for row in year_rows if row["application"] != "total"]
        quantity_sum = sum(Decimal(row["native_quantity"]) for row in components)
        share_sum = sum(Decimal(row["native_share_percent"]) for row in components)
        result.append(dict(
            valid_year=year, component_kt=str(quantity_sum), printed_total_kt=total["native_quantity"],
            component_less_printed_kt=str(quantity_sum - Decimal(total["native_quantity"])),
            component_share_percent=str(share_sum), printed_total_share_percent=total["native_share_percent"],
            total_claim_id=total["claim_id"],
        ))
    return result


def read_reference_grades(page):
    start = "Table 2. Maximum operating temperature and associated Dy content of NdFeB magnet grades"
    end = "Manufacturers have made widespread efforts"
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError("DOE magnet-grade table delimiters missing or ambiguous")
    table = page.split(start, 1)[1].split(end, 1)[0]
    lines = [line.strip() for line in table.splitlines() if line.strip()]
    if len(lines) != 10 or not lines[0].startswith("Suffix") or not lines[6].startswith("(wt. %)"):
        raise ValueError("Unexpected layout for DOE magnet-grade table")
    suffixes = re.split(r"\s{2,}", lines[0])[1:]
    temperatures, dysprosium, ndpr = [re.split(r"\s{2,}", lines[i]) for i in (2, 5, 8)]
    if suffixes != ["No suffix", "M", "H", "SH", "UH", "EH", "AH"]:
        raise ValueError("DOE magnet grade columns are missing or shifted")
    return [dict(
        grade_suffix=suffix, maximum_operating_temp_C=temp, native_dy_wt_percent=dy,
        native_ndpr_wt_percent=combined, native_tb_wt_percent=None,
        evidence_class="legacy_reference_composition_not_operating_recipe",
        source_quote=normalize_evidence(table),
    ) for suffix, temp, dy, combined in zip(suffixes, temperatures, dysprosium, ndpr, strict=True)]


def read_iea_magnet_element_table(text):
    start = "Nd Pr Dy Tb Rare earth elements Top three producers 2030 STEPS 2021 2024 2030 2040"
    end = "Share of top three mining countries"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError("IEA magnet element basket or year labels absent or ambiguous")
    contents = text.split(start, 1)[1].split(end, 1)[0]
    rows = []
    for label in ("Cleantech demand", "Other uses", "Total demand", "Secondary supply and reuse", "Primary supply requirements"):
        match = re.search(rf"{label} \(kt\)(\s+\d+)(\s+\d+)(\s+\d+)(\s+\d+)", contents)
        if match is None:
            raise ValueError(f"IEA native demand table entry missing: {label}")
        for year, amount in zip((2021, 2024, 2030, 2040), match.groups(), strict=True):
            rows.append(dict(
                series=label, valid_year=year, native_quantity=amount.strip(), native_unit="kt rare-earth elements",
                geography="World", element_basket="Nd, Pr, Dy, Tb", demand_grade=None, quarter=None,
                estimate_class="published_historical_summary" if year <= 2024 else "published_STEPS_scenario",
                source_quote=match.group(),
            ))
    return rows
