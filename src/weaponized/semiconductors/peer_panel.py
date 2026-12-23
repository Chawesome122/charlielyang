"""Peer China revenue from quarterly, year-to-date and annual disclosures, with exact rounding bounds."""

from datetime import date, timedelta
from fractions import Fraction as F


def calendar_label(end, months=3):
    """Calendar quarter holding most days of a fiscal quarter that ends on this date."""
    if months != 3:
        raise ValueError("Only fiscal quarters have a calendar-quarter label")
    counts = {}
    for k in range(91):
        d = end - timedelta(days=k)
        label = f"{d.year}Q{(d.month + 2) // 3}"
        counts[label] = counts.get(label, 0) + 1
    return max(counts, key=counts.get)


def interval(value, unit, width=F(1, 2)):
    return F(value) - width * F(unit), F(value) + width * F(unit)


def add(*xs):
    return sum(x[0] for x in xs), sum(x[1] for x in xs)


def subtract(a, b):
    """Each printed total carries its own rounding error, so the errors add."""
    return a[0] - b[1], a[1] - b[0]


def periods(rows, width=F(1, 2)):
    """Printed quarters, the June quarter (year less nine months) and the preceding half (nine months less March).

    Halves are keyed 'YYYYH2' by the calendar half that holds the September and December quarters.
    """
    printed = {(r["measure"], date.fromisoformat(r["period_end"])): interval(r["china_revenue"], r["rounding_unit"], width) for r in rows}
    quarters, halves = {}, {}
    for (kind, end), v in printed.items():
        if kind == "quarter":
            quarters[calendar_label(end)] = (v, "printed", end)
    for (kind, end), v in printed.items():
        if kind == "fiscal_year":
            nine = [(e, x) for (k, e), x in printed.items() if k == "year_to_date" and 80 <= (end - e).days <= 100]
            if len(nine) != 1:
                raise ValueError("Expected one nine-month total for the fiscal year")
            quarters[calendar_label(end)] = (subtract(v, nine[0][1]), "fiscal year less nine months", end)
        elif kind == "year_to_date":
            halves[f"{end.year - 1}H2"] = (subtract(v, printed["quarter", end]), "nine months less March quarter", end)
    return quarters, halves


def rule_text(changes):
    """The registered wording applied to any contrast. Counts already sufficient hold whatever a missing peer did."""
    down, up = sum(hi < 0 for lo, hi in changes), sum(lo > 0 for lo, hi in changes)
    missing = 4 - len(changes)
    if down >= 3:
        return "multi_firm_decline"
    if up >= 3 and down + missing <= 1:
        return "asml_specific_decline"
    return "mixed" if not missing else "undetermined_missing_peers"


def fiscal_months(end):
    """The three calendar months closest to a fiscal quarter. An end before mid-month belongs to the month before."""
    anchor = end - timedelta(days=14)
    return [f"{(anchor.year * 12 + anchor.month - 1 - k) // 12}-{(anchor.month - 1 - k) % 12 + 1:02d}" for k in (2, 1, 0)]
