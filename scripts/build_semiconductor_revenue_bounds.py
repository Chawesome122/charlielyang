"""Bound accounting attribution without treating revenue as functional chip access."""

import csv
from datetime import date, timedelta
from decimal import Decimal
import json
from pathlib import Path
import re

from weaponized.io.original_text import normalize_evidence, verified_original_text

ROOT = Path(__file__).resolve().parents[1]
MODULE = "semiconductor_revenue_bounds"
FREEZE = date(2026, 10, 11)
GEO = "China (including Hong Kong)"


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def source_cells(root):
    registry = json.loads((root / "metadata/semiconductor_access_sources.json").read_text())
    sources = {row["source_id"]: row for row in registry}
    clocks = {row["source_id"]: row for row in read_csv(root / "data/processed/semiconductor_access/source_clocks.csv")}
    specs = json.loads((root / f"codebooks/{MODULE}.json").read_text())
    cells = []
    for spec in specs:
        key = spec["source_id"]
        source, clock = sources[key], clocks[key]
        public = clock["info_public_date"]
        if source["info_public_date"] != public or date.fromisoformat(public) > FREEZE:
            raise ValueError(f"Geography table and EDGAR clock failed to agree at {key}")
        text = normalize_evidence(verified_original_text(root / source["archive_path"], source["sha256"]))
        basis = spec["geography_basis"]
        anchor = f"{spec['header']} (In millions) Geographic Revenue based upon Customer {basis.capitalize()} Location"
        match = re.search(re.escape(anchor) + r".{0,275}?" + re.escape(spec["row"]) + r" Other", text)
        if text.count(anchor) != 1 or match is None:
            raise ValueError(f"Geography basis, period or exact China/Hong Kong table row changed at {key}")
        amounts = [int(token.replace(",", "")) for token in spec["row"].removeprefix(GEO).split()]
        for period, amount in zip(spec["periods"], amounts, strict=True):
            cells.append(dict(
                claim_id=f"{key}:{basis}:{period}", source_id=key, source_sha256=source["sha256"],
                source_url=source["source_url"], retrieved_utc=source["retrieved_utc"],
                info_public_date=public, public_clock_source_id=clock["public_clock_source_id"],
                public_clock_sha256=clock["public_clock_sha256"], locator=f"Segment disclosure, {basis} geography table, {period}",
                quote=spec["row"], geography=GEO, period=period, geography_basis=basis,
                reported_revenue_usd_million=amount, original_at_vintage_bytes_certified=False,
            ))
    return cells


def known_cells(claims, origin):
    """Prefer the earliest archived version of an exact period and definition."""
    cells = {}
    for row in sorted(claims, key=lambda row: row["info_public_date"]):
        if row["info_public_date"] > origin:
            continue
        key = row["geography_basis"], row["period"]
        if key in cells:
            raise ValueError(f"Review a repeated revenue-period vintage before selecting {key}")
        cells[key] = row
    return cells


def amount(cells, basis, period):
    return cells[basis, period]["reported_revenue_usd_million"]


def percent(numerator, denominator):
    return (100 * Decimal(numerator) / Decimal(denominator)).quantize(Decimal("0.000001"))


def geography_comparison(claims):
    cells = known_cells(claims, FREEZE.isoformat())
    h1_by_difference = amount(cells, "headquarters", "FY2026NINE") - amount(cells, "headquarters", "FY2026Q3")
    comparisons = []
    for basis, first, second, half in (
        ("billing", "FY2026Q1", "FY2026Q2", "FY2026H1"),
        ("headquarters", "FY2026Q1", "FY2026Q2", "FY2026H1"),
    ):
        q1, q2, h1 = [amount(cells, basis, key) for key in (first, second, half)]
        if q1 + q2 != h1 or (basis == "headquarters" and h1_by_difference != h1):
            raise ValueError(f"NVIDIA's same-basis half-year identities failed at {basis}")
        comparisons.append(dict(
            geography_basis=basis, units="displayed millions of USD",
            fy2026_q1=q1, fy2026_q2=q2, fy2026_h1=h1, q2_minus_q1=q2 - q1,
            sequential_change_percent=percent(q2 - q1, q1),
            q2_direct_print_public_date=cells[basis, second]["info_public_date"],
            direct_cell_ids="|".join(cells[basis, key]["claim_id"] for key in (first, second, half)),
            shipping_location_identified=False,
        ))
    return comparisons


def time_replay(claims, program_public):
    publication_dates = {date.fromisoformat(row["info_public_date"]) for row in claims}
    publication_dates.add(date.fromisoformat(program_public))
    origins = {FREEZE} | publication_dates | {day - timedelta(days=1) for day in publication_dates}
    replay = []
    for origin in sorted(origins):
        asof = origin.isoformat()
        cells = known_cells(claims, asof)
        nine, q3, q1, q2 = (cells.get(("headquarters", key))
                            for key in ("FY2026NINE", "FY2026Q3", "FY2026Q1", "FY2026Q2"))
        half = nine["reported_revenue_usd_million"] - q3["reported_revenue_usd_million"] if nine and q3 else None
        inferred = half - q1["reported_revenue_usd_million"] if half is not None and q1 else None
        direct = q2["reported_revenue_usd_million"] if q2 else None
        if direct is not None and direct != inferred:
            raise ValueError("Later displayed quarterly amount disagrees with replayed same-basis reconstruction")
        replay.append(dict(
            origin=asof, records_visible=len(cells),
            fy2026_h1_headquarters_derived_usd_million=half, fy2026_q2_headquarters_derived_usd_million=inferred,
            fy2026_q2_headquarters_direct_usd_million=direct, licensed_h200_bound_visible=program_public <= asof,
        ))
    return replay


def licensed_contribution(old, new, denominator, rate, rounding_radius=Decimal(0)):
    """Explore feasible overlap between a revenue component and a geographic partition."""
    if (not 0 < rate < 1 or rounding_radius < 0 or min(old, new, denominator) < rounding_radius):
        raise ValueError("Invalid reporting-scale bounds")
    gross_lower = new - old - 2 * rounding_radius
    if gross_lower <= 0:
        raise ValueError("Positive geography increase required for attribution shares")
    worldwide_limit = rate * (denominator + rounding_radius)
    if worldwide_limit >= new - rounding_radius:
        raise ValueError("The H200 cap must be tighter than possible current regional revenue")
    return dict(
        geography_increase_lower_usd_million=gross_lower,
        geography_increase_upper_usd_million=new - old + 2 * rounding_radius,
        licensed_revenue_upper_usd_million=worldwide_limit, licensed_revenue_upper_open=True,
        residual_increase_lower_usd_million=gross_lower - worldwide_limit, residual_lower_open=True,
        residual_increase_upper_usd_million=new - old + 2 * rounding_radius,
        residual_fraction_lower=Decimal(1) - worldwide_limit / gross_lower,
        residual_fraction_lower_open=True,
    )


def build(root=ROOT):
    claims = source_cells(root)
    comparisons = geography_comparison(claims)
    access = {row["claim_id"]: row for row in read_csv(root / "data/processed/semiconductor_access/claims.csv")}
    cap = access["SCA:h200_platform_revenue_share"]
    platform = access["SCA:nvidia_global_data_center_q2"]
    start = access["SCA:h200_license"]
    if (cap["source_id"], platform["source_id"], cap["reported_period_end"], platform["reported_period_end"],
            cap["native_unit"], platform["native_unit"]) != (
            "NVDA-2026-Q2", "NVDA-2026-Q2", "2026-07-26", "2026-07-26", "percent_of_global_issuer_Data_Center_platform_revenue", "USD_million"):
        raise ValueError("The existing H200 cap has a different fiscal period, denominator or unit")
    if (cap["quantity_qualifier"] != "strict_upper" or start["event_date_lower"] <= "2025-07-27"
            or max(cap["info_public_date"], platform["info_public_date"], start["info_public_date"]) > FREEZE.isoformat()):
        raise ValueError("The existing H200 cap changed scope or is unavailable at the freeze")
    cells = known_cells(claims, FREEZE.isoformat())
    base = (cells["headquarters", "FY2026Q2"], cells["headquarters", "FY2027Q2"])
    old, new = (Decimal(row["reported_revenue_usd_million"]) for row in base)
    denominator = Decimal(platform["native_quantity"])
    rate = Decimal(cap["native_quantity"]) / 100
    expected_limit = licensed_contribution(old, new, denominator, rate)["licensed_revenue_upper_usd_million"]
    original = read_csv(root / "data/processed/semiconductor_access/measurement_checks.csv")[0]
    if Decimal(original["calculated_native"]) != expected_limit:
        raise ValueError("Independent printed H200 cap reconciliation disagrees")
    bound_public = max(*(row["info_public_date"] for row in base), cap["info_public_date"], platform["info_public_date"])
    bounds = [dict(scale=scale, rounding_radius_usd_million=radius, info_public_date=bound_public,
                   geography=GEO, earlier_revenue_usd_million=old, later_revenue_usd_million=new,
                   geography_source_cells="|".join(row["claim_id"] for row in base), program_cap_claim=cap["claim_id"],
                   program_baseline_claim=start["claim_id"], platform_claim=platform["claim_id"],
                   **licensed_contribution(old, new, denominator, rate, radius),
                   causal_contribution_identified=False, physical_chip_units_identified=False,
                   functional_capability_or_access_identified=False)
              for scale, radius in (("displayed_values", Decimal(0)), ("nearest_million_sensitivity", Decimal("0.5")))]
    replay = time_replay(claims, bound_public)
    out = root / f"data/processed/{MODULE}"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("claims", claims), ("geography_comparison", comparisons),
                       ("attribution_bounds", bounds), ("origin_replay", replay)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    result = dict(passed=True, freeze=str(FREEZE), source_cells=len(claims), distinct_original_issuer_filings=5,
                  same_basis_accounting_checks=3, replay_origins=len(replay), attribution_bound_cases=len(bounds),
                  displayed_revenue_increase_usd_million="3895",
                  residual_increase_strictly_above_usd_million=str(bounds[0]["residual_increase_lower_usd_million"]),
                  rounding_residual_increase_strictly_above_usd_million=str(bounds[1]["residual_increase_lower_usd_million"]),
                  foreign_access_score_identified=False, domestic_capability_identified=False,
                  causal_effect_estimated=False, estimated_forecast_cells=0)
    (root / f"outputs/diagnostics/{MODULE}_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    build()
