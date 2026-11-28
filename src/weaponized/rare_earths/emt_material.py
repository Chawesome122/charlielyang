"""Source-bound EM&T material receipts and physical admission limits."""

from datetime import date
from decimal import Decimal
import re

from weaponized.rare_earths.followup import FREEZE, extract_claims, source_clocks

RECEIPT_ROLE = "observed_reported_receipt"
MASS_ROLE = "observed_reported_shipment_mass"


def load_material(root, specs, sources):
    clocks = source_clocks(root, sources)
    claims, values = extract_claims(root, specs, sources, clocks, preserve_native_tokens=True)
    for row in claims:
        token = values[row["claim_id"]].get("value")
        if (token is None) != (row["native_unit"] is None):
            raise ValueError(f"Native value and unit disagree: {row['claim_id']}")
        native_value = None
        if token in {"five", "six"}:
            native_value = Decimal({"five": 5, "six": 6}[token])
        elif token is not None:
            if re.fullmatch(r"[0-9]+|[1-9][0-9]{0,2}(?:,[0-9]{3})+", token) is None:
                raise ValueError(f"Unrecognized native value: {token}")
            native_value = Decimal(token.replace(",", ""))
        row.update(native_quantity_token=token, native_quantity=native_value)
    return claims, clocks


def receipt_as_of(claims, origin):
    """Compare like units for the disclosed first-receipt episode."""
    if origin > FREEZE:
        raise ValueError("Information cutoff exceeded")
    origin_text = origin.isoformat()
    visible = [row for row in claims if row["info_public_date"] <= origin_text]
    reported = [row for row in visible if row["evidence_role"] == MASS_ROLE]
    metric_values = sorted({
        row["native_quantity"] for row in reported if row["native_unit"] == "metric_tons"
    })
    return dict(
        origin=origin_text,
        reported_receipt_visible=any(
            row["evidence_role"] in {MASS_ROLE, RECEIPT_ROLE} for row in visible
        ),
        metric_reported_values="|".join(map(str, metric_values)),
        explicit_metric_conflict=len(metric_values) > 1,
        unspecified_tons_statements=sum(row["native_unit"] == "tons_unspecified" for row in reported),
        visible_mass_claims="|".join(row["claim_id"] for row in reported),
        selected_empirical_mass=None,
        independently_linked_lot_id=None,
        output_delivery=None,
    )
