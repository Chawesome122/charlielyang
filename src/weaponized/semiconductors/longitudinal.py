"""Partial identification from the issuer's distinct sales margins."""

from decimal import Decimal as D


def intersection(total, half_step, china, technologies, error=D("0.5")):
    """Sharp closed bounds from selected margins only, in nominal EUR millions.

    China and each mutually exclusive technology have the same percentage
    point error radius. Other-origin and other-technology splits are free.
    """
    total, half_step, china, error = map(D, (total, half_step, china, error))
    tech = tuple(map(D, technologies))
    if (not tech or any(not x.is_finite() for x in (total, half_step, china, error, *tech))
            or not 0 <= half_step < total or error < 0
            or any(not 0 <= x <= 100 for x in (china, *tech))):
        raise ValueError("Invalid issuer margins")
    t_min = sum(max(0, x - error) for x in tech)
    t_max = min(100, sum(x + error for x in tech))
    if t_min > t_max:
        raise ValueError("Incompatible technology margins")
    low = max(0, china - error + t_min - 100)
    high = min(china + error, t_max)
    return ((total - half_step) * low / 100, (total + half_step) * high / 100)


def measure(row):
    """Keep the reported monetary margins and the worldwide physical counts distinct."""
    a, e = row["arfi_pct"], row["euv_pct"]
    args = row["total_eur_m"], row["half_step_eur_m"], row["china_pct"]
    lo, hi = intersection(*args, (a, e))
    a_lo, a_hi = intersection(*args, (a,))
    e_lo, e_hi = intersection(*args, (e,))
    wide_lo, wide_hi = intersection(*args, (a, e), error=2)
    return dict(row, lower_eur_m=lo, upper_eur_m=hi, arfi_lower_eur_m=a_lo, arfi_upper_eur_m=a_hi,
                euv_lower_eur_m=e_lo, euv_upper_eur_m=e_hi, stress_lower_eur_m=wide_lo, stress_upper_eur_m=wide_hi)


def contrast(earlier, later, distance):
    """Difference across two quarters with no restrictions tying their allocations."""
    out = dict(earlier=earlier["quarter"], later=later["quarter"], distance_quarters=distance,
               same_fiscal_quarter=distance % 4 == 0, info_public_date=later["info_public_date"],
               common_net_label=earlier["amount_label"] == later["amount_label"] == "Net system sales")
    for prefix in ("", "arfi_", "euv_", "stress_"):
        lo = later[prefix + "lower_eur_m"] - earlier[prefix + "upper_eur_m"]
        hi = later[prefix + "upper_eur_m"] - earlier[prefix + "lower_eur_m"]
        out[prefix + "change_lower_eur_m"] = lo
        out[prefix + "change_upper_eur_m"] = hi
        out[prefix + "direction"] = "decrease" if hi < 0 else "increase" if lo > 0 else "unresolved"
    return out
