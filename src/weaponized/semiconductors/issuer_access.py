"""Build vintaged product-level observations from named issuer filings."""

from datetime import date
from decimal import Decimal
import re

from weaponized.rare_earths.followup import FREEZE, extract_claims, source_clocks, verified_html


LICENSE = "observed_issuer_licence_grant"
SHIPMENT = "observed_issuer_shipments"
NO_REVENUE_OR_SHIPMENT = "observed_issuer_no_revenue_or_shipments"
PROGRAM_REVENUE = "observed_issuer_program_revenue"
PROGRAM_REVENUE_SHARE = "observed_issuer_program_revenue_share"
CHINA_SALES_SCOPE = "China_based_customers_issuer_sales"
IMPORT = {"observed_issuer_import_constraint", "issuer_import_status_unknown"}


def load_observations(root, sources, specs):
    clocks = source_clocks(root, sources)
    for sid, clock in clocks.items():
        source = sources[sid]
        index = verified_html(root, sources[clock["public_clock_source_id"]])
        fields = {
            node.get_text(strip=True): node.find_next_sibling().get_text(strip=True)
            for node in index.select("div.infoHead")
        }
        if fields["Accepted"] != source["accepted_edgar"] or fields["Period of Report"] != source["period_of_report"]:
            raise ValueError(f"EDGAR report metadata mismatch: {sid}")
        clock.update(accepted_edgar=fields["Accepted"], reported_period_end=fields["Period of Report"])

    rows, values = extract_claims(root, specs, sources, clocks, preserve_native_tokens=True)
    for row in rows:
        token = values[row["claim_id"]].get("value")
        zero = values[row["claim_id"]].get("zero")
        if zero is not None:
            if row["quantity_qualifier"] != "reported_zero" or token is not None:
                raise ValueError(f"Native zero metadata mismatch: {row['claim_id']}")
            token = zero
            amount = Decimal(0)
        elif token is not None:
            if re.fullmatch(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?", token) is None:
                raise ValueError(f"Unrecognized native numerical token: {row['claim_id']}")
            amount = Decimal(token.replace(",", ""))
        else:
            amount = None
        if (amount is None) != (row["native_unit"] is None):
            raise ValueError(f"Expected native quantity and unit together: {row['claim_id']}")
        row.update(native_token=token, native_quantity=amount)
    return rows, list(clocks.values())


def _latest(rows, roles):
    return max(
        (row for row in rows if row["evidence_role"] in roles),
        key=lambda row: (row["info_public_date"], row["claim_id"]),
        default=None,
    )


def replay_access(rows, origin):
    """Report the last disclosed stages while leaving target usability unmeasured."""
    if not isinstance(origin, date) or origin > FREEZE:
        raise ValueError("An information origin must be a date on or before the freeze")
    output = []
    public = origin.isoformat()
    for issuer, product in sorted({(row["issuer"], row["product"]) for row in rows}):
        visible = [
            row for row in rows
            if row["issuer"] == issuer and row["product"] == product
            and row["info_public_date"] <= public
        ]
        licence = _latest(visible, {LICENSE})
        shipping = _latest(visible, {SHIPMENT, NO_REVENUE_OR_SHIPMENT})
        revenue = _latest(visible, {PROGRAM_REVENUE, NO_REVENUE_OR_SHIPMENT})
        revenue_share = _latest(visible, {PROGRAM_REVENUE_SHARE})
        china_sales = _latest(
            [row for row in visible if row["destination_scope"] == CHINA_SALES_SCOPE],
            {"observed_issuer_sales"},
        )
        import_status = _latest(visible, IMPORT)
        output.append(dict(
            origin=public, issuer=issuer, product=product, visible_claims=len(visible),
            latest_licence_evidence=licence["claim_id"] if licence else None,
            latest_program_shipment_evidence=shipping["claim_id"] if shipping else None,
            latest_program_shipment_statement_positive=None if shipping is None else shipping["evidence_role"] == SHIPMENT,
            latest_program_revenue_evidence=revenue["claim_id"] if revenue else None,
            latest_program_revenue_native=revenue["native_quantity"] if revenue else None,
            latest_program_revenue_unit=revenue["native_unit"] if revenue else None,
            latest_program_revenue_share_evidence=revenue_share["claim_id"] if revenue_share else None,
            latest_observed_china_sales_evidence=china_sales["claim_id"] if china_sales else None,
            latest_observed_china_sales_native=china_sales["native_quantity"] if china_sales else None,
            latest_issuer_import_evidence=import_status["claim_id"] if import_status else None,
            confirmed_import_units=None, qualified_user_installations=None, target_access_score=None,
        ))
    return output


def compare_printed_quantities(rows):
    observations = {row["claim_id"]: row for row in rows}
    share = observations["SCA:h200_platform_revenue_share"]
    platform = observations["SCA:nvidia_global_data_center_q2"]
    if (
        share["source_id"] != platform["source_id"]
        or share["event_date_lower"] != platform["event_date_lower"]
        or share["event_date_upper"] != platform["event_date_upper"]
        or share["quantity_qualifier"] != "strict_upper"
        or share["native_unit"] != "percent_of_global_issuer_Data_Center_platform_revenue"
        or platform["native_unit"] != "USD_million"
        or platform["destination_scope"] != "global_issuer_Data_Center_platform"
        or not Decimal(0) < share["native_quantity"] < Decimal(100)
        or platform["native_quantity"] <= 0
    ):
        raise ValueError("H200 revenue share and platform denominator do not have the expected scopes")

    charge, reversal, net = (observations[f"SCA:mi308_{item}"] for item in (
        "charge_q2", "reversal_q4", "net_charge",
    ))
    if any(
        row["native_unit"] != "USD_million"
        or row["destination_scope"] != "issuer_inventory_and_related_charges"
        or row["quantity_qualifier"] != "approximate_point"
        or row["source_id"] != net["source_id"]
        for row in (charge, reversal, net)
    ):
        raise ValueError("MI308 accounting figures differ in source, scope, precision or unit")
    net_calculated = charge["native_quantity"] - reversal["native_quantity"]
    if net_calculated != net["native_quantity"]:
        raise ValueError("Displayed MI308 charges and reversal do not reproduce the reported net charge")

    return [
        dict(
            check="h200_licensed_shipment_revenue_upper_using_printed_denominator",
            evidence=f"{share['claim_id']}|{platform['claim_id']}",
            relation="<", calculated_native=platform["native_quantity"] * share["native_quantity"] / 100,
            reported_native=None, native_unit="USD_million", info_public_date=share["info_public_date"],
            scope="issuer_revenue_on_reported_licensed_shipments_not_shipment_counts_or_access_score",
            passed=True,
        ),
        dict(
            check="mi308_approximate_inventory_charge_reconciliation",
            evidence="|".join(row["claim_id"] for row in (charge, reversal, net)),
            relation="matches_displayed_rounded_amount", calculated_native=net_calculated,
            reported_native=net["native_quantity"], native_unit="USD_million", info_public_date=net["info_public_date"],
            scope="inventory_accounting_not_revenue_or_physical_shipment", passed=True,
        ),
    ]
