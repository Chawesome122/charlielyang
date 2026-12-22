"""Tokyo Electron's reported net sales to China beside ASML's system sales, each against its own past."""

import re
from fractions import Fraction as F

ROW = re.compile(r"^\s*(Japan|North America|Europe|South Korea|Taiwan|(?:Southeast Asia|S\.E\. Asia), Others|China)((?:\s+\d{1,3}\.\d){1,})\s*$")
REPORT = re.compile(r"(?:Q(\d) )?FY(20\d\d) \(")
DATE = re.compile(r"((?:January|February|April|May|July|August|October|November) \d{1,2}, 20\d\d)")


def shift(quarter, k):
    """Move a (fiscal year, quarter) pair by k quarters."""
    n = quarter[0] * 4 + quarter[1] - 1 + k
    return n // 4, n % 4 + 1


def calendar(quarter):
    """Fiscal year N runs from April of N-1 to March of N."""
    year, q = quarter
    return f"{year}Q1" if q == 4 else f"{year - 1}Q{q + 1}"


def report_identity(text):
    """Fiscal quarter and announcement date printed on the first page. A full-year report covers Q4."""
    head = text[:2500]
    m, d = REPORT.search(head), DATE.search(text)
    if not m or not d:
        raise ValueError("Report title or date not found")
    return (int(m[2]), int(m[1] or 4)), d[1]


def regional_table(text, report):
    """Quarterly net sales in all seven regions. The last column is the report's own quarter."""
    for page, body in enumerate(text.split("\f"), 1):
        if not re.search(r"Net Sales by Region", body):
            continue
        rows = {}
        for line in body.splitlines():
            m = ROW.match(line)
            if m:
                rows["Southeast Asia, Others" if "Asia" in m[1] else m[1]] = [F(x) for x in m[2].split()]
        if len(rows) == 7 and len({len(v) for v in rows.values()}) == 1:
            n = len(rows["China"])
            return page, {shift(report, k - n + 1): {name: v[k] for name, v in rows.items()} for k in range(n)}
    raise ValueError("Regional net sales table not found")


def printed_interval(value, step=F(1, 10)):
    """Contains the amount whether the issuer rounded to the nearest step or cut off the remainder."""
    return value - step / 2, value + step


def relative_change(before, after):
    """Bounds on after/before - 1 for sums of positive intervals."""
    a, b = ([sum(x[i] for x in xs) for i in (0, 1)] for xs in (before, after))
    if a[0] <= 0 or b[0] < 0:
        raise ValueError("Expected positive intervals")
    return b[0] / a[1] - 1, b[1] / a[0] - 1


def share_interval(part, whole_parts):
    """China's share when every region is known only to an interval."""
    others = [x for x in whole_parts if x is not part]
    lo = part[0] / (part[0] + sum(x[1] for x in others))
    hi = part[1] / (part[1] + sum(x[0] for x in others))
    return lo, hi


def classify(changes, peers=4):
    """Rule fixed in configs/claude_iteration2.yaml. Missing peers never relax it."""
    down, up = sum(c[1] < 0 for c in changes), sum(c[0] > 0 for c in changes)
    if down >= 3:
        return "multi_firm_decline"
    if down <= 1 and up >= 3:
        return "asml_specific_decline"
    return "mixed" if len(changes) == peers else "undetermined_missing_peers"
