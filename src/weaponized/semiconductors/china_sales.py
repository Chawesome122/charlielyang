"""China ship-to totals and normalized comparisons from rounded issuer margins."""

from fractions import Fraction as F

from weaponized.game.relative_leverage import bounded_month_slice


def china_total(total, half_step, china_pct, error=F(1, 2)):
    """Sharp interval for total system sales shipped to China.

    The technology margins cannot narrow it: any China share is compatible
    with any technology split of worldwide sales.
    """
    total, half_step, china_pct, error = map(F, (total, half_step, china_pct, error))
    if not 0 <= half_step < total or not 0 <= china_pct <= 100 or error < 0:
        raise ValueError("Invalid issuer margins")
    return ((total - half_step) * max(F(0), china_pct - error) / 100,
            (total + half_step) * min(F(100), china_pct + error) / 100)


def add(intervals):
    """Minkowski sum: no restriction ties rounding errors across quarters."""
    intervals = list(intervals)
    if not intervals:
        raise ValueError("No intervals")
    return sum(i[0] for i in intervals), sum(i[1] for i in intervals)


def change(before, after):
    return after[0] - before[1], after[1] - before[0]


def direction(interval):
    return "decrease" if interval[1] < 0 else "increase" if interval[0] > 0 else "unresolved"


def retention(before, after):
    """Range of after/before. None marks an unbounded or undefined endpoint."""
    if not (0 <= before[0] <= before[1] and 0 <= after[0] <= after[1]) or before[1] <= 0:
        raise ValueError("Expected nonnegative ordered supports with a possible positive baseline")
    return after[0] / before[1], after[1] / before[0] if before[0] > 0 else None


def ordering(equipment, magnet):
    """Compare two separately normalized ranges at equal weight growth."""
    if equipment[1] is not None and magnet[0] is not None and equipment[1] < magnet[0]:
        return "equipment_lower"
    if magnet[1] is not None and equipment[0] is not None and magnet[1] < equipment[0]:
        return "magnet_lower"
    return "unresolved"


def align(months, start, end, cap):
    """Mass inside an issuer period from monthly totals.

    cap limits any day's mass to that multiple of its month's daily mean. None
    leaves within-month timing unrestricted.
    """
    lo = hi = F(0)
    covered = 0
    for first, last, mass in months:
        days = max(0, (min(end, last) - max(start, first)).days + 1)
        if not days:
            continue
        covered += days
        a, b = bounded_month_slice(F(mass), days, (last - first).days + 1, cap)
        lo, hi = lo + a, hi + b
    if covered != (end - start).days + 1:
        raise ValueError("Issuer period is not fully covered by monthly records")
    return F(lo), F(hi)


def breakeven_error(resolved, upper=F(20), steps=40):
    """Largest common percentage-point radius at which a result still holds.

    ``resolved`` must be monotone: once lost, wider error never restores it.
    """
    lo, hi = F(0), upper
    if not resolved(lo):
        return None
    if resolved(hi):
        return hi
    for _ in range(steps):
        mid = (lo + hi) / 2
        if resolved(mid):
            lo = mid
        else:
            hi = mid
    return lo
