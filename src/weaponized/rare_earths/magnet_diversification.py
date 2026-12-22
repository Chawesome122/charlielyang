"""Matched-window comparisons of recorded import origins.

Cells are (month, partner) -> (pieces, kilograms, nominal customs dollars).
Every treatment is applied to both sides of a comparison and the untreated
record is never overwritten.
"""

from statistics import median
import math

CHINA = 156
GERMANY = 276
JAPAN = 392
ANOMALY_CELLS = frozenset({("2024-04", GERMANY), ("2024-06", GERMANY)})
MEASURES = ("items", "mass_kg", "customs_value_usd")


def keep(month, partner, variant):
    """Is this recorded cell inside a named sensitivity?"""
    if variant == "all_origins":
        return True
    if variant == "germany_excluded":
        return partner != GERMANY
    if variant == "germany_two_cells_removed":
        return (month, partner) not in ANOMALY_CELLS
    if variant == "germany_april_june_all_years":
        return not (partner == GERMANY and month[5:] in {"04", "06"})
    if variant == "japan_excluded":
        return partner != JAPAN
    if variant == "germany_and_japan_excluded":
        return partner not in {GERMANY, JAPAN}
    raise ValueError(f"Unregistered sensitivity {variant}")


VARIANTS = ("all_origins", "germany_excluded", "germany_two_cells_removed",
            "germany_april_june_all_years", "japan_excluded", "germany_and_japan_excluded")


def totals(cells, months, variant="all_origins", measure="mass_kg"):
    """Origin totals. A month without any recorded cell is an error, not a zero."""
    months = set(months)
    if not months or months - {m for m, _ in cells}:
        raise ValueError("Requested window is not fully observed")
    out = {}
    for (month, partner), row in cells.items():
        if month in months and keep(month, partner, variant):
            out[partner] = out.get(partner, 0) + row[measure]
    return out


def composition(by_origin):
    """China share and squared-share concentration for one basket."""
    total = sum(by_origin.values())
    if total <= 0:
        raise ValueError("Empty basket")
    china = by_origin.get(CHINA, 0)
    other = total - china
    hhi = sum(v * v for v in by_origin.values()) / total**2
    within = sum(v * v for k, v in by_origin.items() if k != CHINA) / other**2 if other else None
    return dict(total=total, china=china, nonchina=other, china_share=china / total, hhi=hhi,
                effective_origins=1 / hhi, nonchina_hhi=within,
                effective_nonchina_origins=1 / within if within else None)


def growth_contributions(before, after):
    """Exact additive decomposition of the change outside China, by origin.

    The final column decomposes the change in China's share: every origin's
    share change enters with the opposite sign and the terms sum to it.
    """
    t0, t1 = sum(before.values()), sum(after.values())
    n0, n1 = t0 - before.get(CHINA, 0), t1 - after.get(CHINA, 0)
    rows = []
    for partner in sorted((set(before) | set(after)) - {CHINA}):
        a, b = before.get(partner, 0), after.get(partner, 0)
        rows.append(dict(partner_code=partner, before=a, after=b, change=b - a,
                         contribution_to_nonchina_growth=(b - a) / n0,
                         share_of_nonchina_change=(b - a) / (n1 - n0) if n1 != n0 else None,
                         contribution_to_china_share_change=-(b / t1 - a / t0)))
    return rows


def breakeven_eligibility_ratio(before_nonchina, after_nonchina):
    """How far mean eligibility may fall before eligible mass stops rising.

    Eligible independent mass is e_t * N_t with unknown e_t in [0, 1]. It rises
    between the dates exactly when e_1/e_0 exceeds this ratio.
    """
    if min(before_nonchina, after_nonchina) <= 0:
        raise ValueError("Positive alternative-origin mass required")
    return before_nonchina / after_nonchina


def uncertain_mass_share_bounds(before, after, disputed_before):
    """Sharp change in China's share if disputed baseline mass is overstated.

    True mass of the disputed baseline cells is any amount from zero to its
    record. China's baseline share is monotone in it, so endpoints suffice.
    """
    china0, total0 = before.get(CHINA, 0), sum(before.values())
    share1 = after.get(CHINA, 0) / sum(after.values())
    if not 0 <= disputed_before <= total0 - china0:
        raise ValueError("Disputed mass must lie inside the alternative-origin record")
    ends = (share1 - china0 / total0, share1 - china0 / (total0 - disputed_before))
    return min(ends), max(ends)


def tie_mass(before, after):
    """Baseline non-China mass at which China's share would be unchanged."""
    c1, t1 = after.get(CHINA, 0), sum(after.values())
    return before.get(CHINA, 0) * (t1 - c1) / c1


def robust_scores(values):
    """Leave-one-out robust z of logs, using the other months' median and MAD."""
    logs = [math.log(v) for v in values]
    scores = []
    for i, x in enumerate(logs):
        rest = logs[:i] + logs[i + 1:]
        centre = median(rest)
        spread = 1.4826 * median(abs(v - centre) for v in rest)
        scores.append((x - centre) / spread if spread else math.copysign(math.inf, x - centre) if x != centre else 0.)
    return scores


def contiguous_windows(first, last):
    return [(a, b) for a in range(first, last + 1) for b in range(a, last + 1)]
