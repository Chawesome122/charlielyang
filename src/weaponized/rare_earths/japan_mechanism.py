"""What recorded weights, values and published recipes say about Japan's added magnet flow.

Everything is arithmetic on recorded totals and quoted terms. Nothing here traces an
input lot, identifies a grade or shows independence from Chinese material.
"""

import math

# Mass of oxide per unit contained metal, from standard atomic weights.
OXIDE = {"NdPr_low": 336.482 / (2 * 144.242), "Dy": 372.998 / (2 * 162.500)}
OXIDE["NdPr_high"] = 1021.44 / (6 * 140.908)     # Pr6O11


def split_log_change(first, last):
    """Exact log split of a mass change into pieces and average weight, and value into three parts."""
    logs = {k: math.log(last[k] / first[k]) for k in ("items", "mass_kg", "customs_value_usd")}
    return dict(pieces=logs["items"], weight_per_piece=logs["mass_kg"] - logs["items"], mass=logs["mass_kg"],
                price_per_kg=logs["customs_value_usd"] - logs["mass_kg"], value=logs["customs_value_usd"])


def added_flow(first, last, retained):
    """Totals of the flow in the later period that is not a retained share of the earlier flow.

    The retained part keeps its earlier weight per piece and dollar price per kilogram.
    """
    if not 0 <= retained <= 1:
        raise ValueError("The retained share lies in [0, 1]")
    out = {k: last[k] - retained * first[k] for k in ("items", "mass_kg", "customs_value_usd")}
    out["usd_per_kg"] = out["customs_value_usd"] / out["mass_kg"]
    out["grams_per_item"] = 1000 * out["mass_kg"] / out["items"] if out["items"] > 0 else math.inf
    return out


def step(series, first_late):
    """Compare every month from ``first_late`` onward with every earlier month."""
    early = [v for m, v in series if m < first_late]
    late = [v for m, v in series if m >= first_late]
    return dict(first_late_month=first_late, early_months=len(early), late_months=len(late), early_mean=sum(early) / len(early),
                late_mean=sum(late) / len(late), early_max=max(early), late_min=min(late),
                share_of_pairs_late_higher=sum(b > a for a in early for b in late) / (len(early) * len(late)))


def percent_range(text):
    """Parse a printed composition such as '<0.5%', '4.2%' or '8.5% - 11%' as a fraction interval."""
    t = text.replace("%", "").replace(" ", "")
    if t.startswith("<"):
        return 0., float(t[1:]) / 100
    low, _, high = t.partition("-")
    return float(low) / 100, float(high or low) / 100


def content(mass_kg, ndpr, dy):
    """Contained metal and the oxide that would hold the same metal, with no processing loss."""
    return dict(ndpr_metal_t=(mass_kg * ndpr[0] / 1000, mass_kg * ndpr[1] / 1000),
                ndpr_oxide_t=(mass_kg * ndpr[0] * OXIDE["NdPr_low"] / 1000, mass_kg * ndpr[1] * OXIDE["NdPr_high"] / 1000),
                dy_oxide_t=(mass_kg * dy[0] * OXIDE["Dy"] / 1000, mass_kg * dy[1] * OXIDE["Dy"] / 1000))


def opening_stock(needs, supplies, lead, recovery=1.):
    """Oxide that must already be in stock before the first period for every period's need to be met.

    `needs` and `supplies` are oxide tonnes by period, in the same order. Output of period t can be used
    from period t + lead on. A fraction `recovery` of each tonne reaches the magnet. Stock left at the end
    of a period carries over. The answer is the largest cumulative shortfall, or zero.
    """
    if len(needs) != len(supplies) or lead < 0 or not 0 < recovery <= 1:
        raise ValueError("Use equal periods, a lead of zero or more and a recovery in (0, 1]")
    need = have = worst = 0.
    for t, n in enumerate(needs):
        need += n / recovery
        have += supplies[t - lead] if t >= lead else 0.
        worst = max(worst, need - have)
    return worst
