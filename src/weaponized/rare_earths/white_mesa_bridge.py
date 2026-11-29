"""Replay reported White Mesa quantities without admitting a physical ledger."""

from datetime import date
from decimal import Decimal
import re

from weaponized.io.original_text import normalize_evidence, verified_original_text
from weaponized.rare_earths.followup import FREEZE, extract_claims, source_clocks, verified_html

STOCK = "observed_reported_separated_stock"
SALE = "observed_reported_cumulative_sampling_sale"


def material_clocks(root, sources):
    """Verify the two printed date formats on the September issuer release."""
    finished = sources["WM-POSCO-FINISHED"]
    day = date.fromisoformat(finished["info_public_date"])
    if day > FREEZE or finished["public_clock_source_id"] != finished["source_id"]:
        raise ValueError("Invalid finished-magnet announcement clock")
    html = verified_html(root, finished)
    title = html.title.get_text(strip=True)
    title_clock = f"{day:%b} {day.day}, {day.year}"
    if (
        finished["publication_basis"] != "issuer_release_title_and_dateline"
        or finished["dateline"] != f"Sept. {day.day}, {day.year}"
        or day.month != 9
        or not title.endswith(f" - {title_clock}")
        or f"DENVER , {finished['dateline']} /CNW/" not in normalize_evidence(html.get_text(" ", strip=True))
    ):
        raise ValueError("Finished-magnet announcement title and dateline disagree")
    other = {sid: source for sid, source in sources.items() if sid != finished["source_id"]}
    clocks = source_clocks(root, other)
    clocks[finished["source_id"]] = dict(
        source_id=finished["source_id"], info_public_date=day.isoformat(),
        public_clock_source_id=finished["source_id"], public_clock_sha256=finished["sha256"],
        publication_basis=finished["publication_basis"],
        public_clock_locator="Issuer release HTML title and article dateline",
        original_at_vintage_bytes_certified=False,
    )
    return clocks


def load_material(root, specs, sources):
    clocks = material_clocks(root, sources)
    claims, values = extract_claims(root, specs, sources, clocks, preserve_native_tokens=True)
    for row in claims:
        value = values[row["claim_id"]].get("value")
        if (value is None) != (row["native_unit"] is None):
            raise ValueError(f"Quantity/unit mismatch: {row['claim_id']}")
        quantity = Decimal(5) if value == "five" else Decimal(value) if value is not None else None
        row.update(native_quantity=quantity, native_quantity_token=value)
    return claims, clocks


def _require(row, role, product):
    if (row["evidence_role"], row["product"], row["native_unit"]) != (role, product, "tonnes"):
        raise ValueError(f"Incompatible report arithmetic: {row['claim_id']}")


def native_report_bridge(open_stock, close_stock, start_sales, end_sales):
    """Compute a report arithmetic comparison with a separate admission field."""
    for row in (open_stock, close_stock):
        _require(row, STOCK, "separated_ndpr_native_form_unspecified")
        if row["event_date_lower"] != row["event_date_upper"]:
            raise ValueError("Stock date must be explicit")
    for row in (start_sales, end_sales):
        _require(row, SALE, "ndpr_native_form_unspecified")
    if (
        open_stock["source_id"] != start_sales["source_id"]
        or close_stock["source_id"] != end_sales["source_id"]
        or open_stock["event_date_upper"] != start_sales["event_date_upper"]
        or close_stock["event_date_upper"] != end_sales["event_date_upper"]
        or open_stock["event_date_upper"] >= close_stock["event_date_upper"]
        or start_sales["event_date_lower"] != end_sales["event_date_lower"]
    ):
        raise ValueError("Mismatched periods and issuer reports in inventory bridge")
    change = close_stock["native_quantity"] - open_stock["native_quantity"]
    sales_increment = end_sales["native_quantity"] - start_sales["native_quantity"]
    return dict(
        start_date=open_stock["event_date_upper"], end_date=close_stock["event_date_upper"],
        information_public_by=max(row["info_public_date"] for row in (open_stock, close_stock, start_sales, end_sales)),
        open_stock_claim=open_stock["claim_id"], close_stock_claim=close_stock["claim_id"],
        open_sales_claim=start_sales["claim_id"], close_sales_claim=end_sales["claim_id"],
        native_unit="tonnes", reported_open_stock=open_stock["native_quantity"],
        reported_close_stock=close_stock["native_quantity"], reported_stock_change=change,
        cumulative_sampling_sales_difference=sales_increment,
        stock_change_plus_sampling_sales_difference=change + sales_increment,
        numerical_precision_not_identified=True, physical_product_basis_not_identified=True,
        admitted_physical_stock=None, admitted_physical_non_sales_flow=None,
        classification="reported_quantity_arithmetic_approximate_stocks_unknown_product_basis",
    )


def as_of_replay(claims, origins):
    rows = []
    for origin in sorted(origins):
        if origin > FREEZE:
            raise ValueError("Information cutoff exceeded")
        day = origin.isoformat()
        visible = [row for row in claims if row["info_public_date"] <= day]
        stocks = [row for row in visible if row["evidence_role"] == STOCK]
        annual_sales = [row for row in visible if row["evidence_role"] == SALE
                        and row["event_date_upper"] == "2025-12-31"]
        latest_stock_day = max((row["event_date_upper"] for row in stocks), default=None)
        rows.append(dict(
            origin=day, latest_dated_stock_asof=latest_stock_day,
            latest_dated_stock_claims="|".join(row["claim_id"] for row in stocks if row["event_date_upper"] == latest_stock_day),
            annual_sales_claims="|".join(row["claim_id"] for row in annual_sales),
            annual_sales_reported_values="|".join(str(row["native_quantity"]) for row in annual_sales),
            exact_qty_aligned_across_annual_sources=len({row["native_quantity"] for row in annual_sales}) == 1 if len(annual_sales) > 1 else None,
            independently_linked_lot=None, admitted_opening_stock=None,
        ))
    return rows


def selected_stock_disclosures(root, sources):
    """Count the specific dated statement in selected SEC reporting periods."""
    pattern = r"As of ([A-Z][a-z]+ [0-9]+, 20[0-9]{2}), approximately ([0-9,.]+) tonnes of separated NdPr remain in inventory\."
    rows = []
    for key in ("WM-Q1-2025", "WM-Q2-2025", "WM-Q3-2025", "WM-FY-2025", "WM-Q1-2026", "RE-FU-EF-Q2-HTML"):
        source = sources[key]
        text = verified_original_text(root / source["archive_path"], source["sha256"])
        matches = sorted(set(re.findall(pattern, normalize_evidence(text))))
        rows.append(dict(
            source_id=key, info_public_date=source["info_public_date"],
            source_sha256=source["sha256"], exact_dated_statement_matches=len(matches),
            extract_date_labels="|".join(value[0] for value in matches),
            coverage="selected_exact_separated_ndpr_inventory_statement",
            operational_stock_or_survival_inferred_from_missing=False,
        ))
    return rows
