"""Build a vintage-aware receiver-side check for named KMP episodes."""

from datetime import date

from weaponized.io.original_text import normalize_evidence, verified_original_text
from weaponized.rare_earths.followup import FREEZE, extract_claims


OBSERVED_PLANT_ROLES = {
    "observed_qualification_samples",
    "observed_production_count_milestone",
    "observed_commercial_delivery",
    "observed_commercial_production",
    "observed_commissioning",
}

# A corporate match need not identify a delivery plant or a manufacturing lot.
EPISODE_SCOPE = {
    "noveon_2025_june_alloy": (
        "Noveon Magnetics", "no_operator_milestone_selected", None,
    ),
    "vac_2025_june_alloy": (
        "Vacuumschmelze", "corporate_group_only", "KMR:sumter_commercial",
    ),
    "usare_2025_q2_sample": (
        "USA Rare Earth", "corporate_group_only", "KMR:stillwater_commissioning",
    ),
    "gkn_2025_june_sample": (
        "GKN", "no_operator_milestone_selected", None,
    ),
    "magnequench_2025_completed_metal_order": (
        "Magnequench", "corporate_group_only", "KMR:narva_commercial",
    ),
    "neo_2025_q3_hre_shipment": (
        "Magnequench / Neo Narva, Estonia", "supplier_names_operator_site", "KMR:narva_commercial",
    ),
    "neo_2025_december_dy_delivery": (
        "Neo Performance Materials", "corporate_group_only", "KMR:narva_commercial",
    ),
}


def load_operator_releases(root, sources, specs):
    """Check the dated title or release dateline in each exact source snapshot."""
    clocks = {}
    for sid, source in sources.items():
        public = date.fromisoformat(source["info_public_date"])
        if public > FREEZE:
            raise ValueError(f"Source was published after the freeze: {sid}")
        archive = root / source["archive_path"]
        text = normalize_evidence(verified_original_text(archive, source["sha256"]))
        title = source["title"]
        display = f"{public:%B} {public.day}, {public.year}"
        style = source["clock_style"]
        if style == "heading_then_date":
            anchor = f"{title} {display}"
        elif style == "date_then_heading":
            anchor = f"{public:%d.%m.%Y} {title}"
        elif style == "globe_newswire_stillwater":
            anchor = f"STILLWATER, Okla., {display} (GLOBE NEWSWIRE)"
            if title not in text:
                raise ValueError(f"Unexpected issuer release title: {sid}")
        else:
            raise ValueError(f"Unreviewed clock format: {sid}")
        if anchor not in text:
            raise ValueError(f"Archived release has no registered publication anchor: {sid}")
        clocks[sid] = {
            "source_id": sid,
            "info_public_date": public.isoformat(),
            "public_clock_source_id": sid,
            "public_clock_sha256": source["sha256"],
            "publication_basis": source["publication_basis"],
            "public_clock_locator": anchor,
            "issuer": source["issuer"],
            "original_at_vintage_bytes_certified": False,
        }

    claims, tokens = extract_claims(root, specs, sources, clocks, preserve_native_tokens=True)
    for claim in claims:
        token = tokens[claim["claim_id"]].get("token")
        if (token is None) != (claim["native_unit"] is None):
            raise ValueError(f"Unpaired native token and unit: {claim['claim_id']}")
        claim["native_quantity_token"] = token
        claim["observed_delivered_mass"] = None
    return claims, clocks


def visible_plant_evidence(claims, origin):
    if origin > FREEZE:
        raise ValueError("Information origin exceeds the freeze")
    current = origin.isoformat()
    return [
        row for row in claims
        if row["evidence_role"] in OBSERVED_PLANT_ROLES
        and row["info_public_date"] <= current
        and row["event_date_upper"] <= current
    ]


def audit_episode_scope(producer_rows, operator_claims):
    """Compare site and issuer scope without joining undocumented material lots."""
    episodes = {}
    for row in producer_rows:
        episode = row["episode_id"]
        if episode not in EPISODE_SCOPE:
            raise ValueError(f"Unreviewed KMP episode: {episode}")
        expected, _, _ = EPISODE_SCOPE[episode]
        if row["counterparty_or_scope"] != expected:
            raise ValueError(f"Counterparty changed for {episode}")
        episodes.setdefault(episode, []).append(row)
    if episodes.keys() != EPISODE_SCOPE.keys():
        raise ValueError("Episode ledger differs from the reviewed scope")

    by_id = {row["claim_id"]: row for row in operator_claims}
    results = []
    for episode, rows in episodes.items():
        customer, scope, operator_id = EPISODE_SCOPE[episode]
        operator = by_id[operator_id] if operator_id else None
        results.append({
            "episode_id": episode,
            "producer_claim_ids": ";".join(row["claim_id"] for row in rows),
            "producer_evidence_public_by": max(row["info_public_date"] for row in rows),
            "customer_or_recipient": customer,
            "operator_claim_id": operator_id,
            "operator_evidence_public_by": operator["info_public_date"] if operator else None,
            "identity_scope": scope,
            "has_separate_supplier_reported_receipt": any(
                row["evidence_role"] in {"observed_named_receipt", "observed_sample_receipt"}
                for row in rows
            ),
            "operator_matched_input_receipt": False,
            "lot_to_magnet_link": False,
            "qualified_magnet_delivery_mass_from_episode": None,
        })
    return results
