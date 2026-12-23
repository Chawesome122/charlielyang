"""Read KLA's revenue by ship-to region from the tags inside its own periodic reports."""

import re
from xml.etree import ElementTree

XI = "{http://www.xbrl.org/2003/instance}"
XD = "{http://xbrl.org/2006/xbrldi}"
IX = "{http://www.xbrl.org/2013/inlineXBRL}"
GEOGRAPHY = "srt:StatementGeographicalAxis"
CHINA = "country:CN"


def months(start, end):
    """Fiscal periods here begin on the first and end on the last day of a month."""
    (a, b), (c, d) = [map(int, x.split("-")[:2]) for x in (start, end)]
    return 12 * (c - a) + d - b + 1


def regional_revenue(data):
    """{(period_end, months, region): thousands}. Regions are the filer's tags, and 'total' has no dimension.

    Repeated facts must agree. Only contexts whose single dimension is geography count.
    """
    root = ElementTree.fromstring(data)
    periods = {}
    for c in root.iter(f"{XI}context"):
        dims = [(m.get("dimension"), m.text.strip()) for m in c.iter(f"{XD}explicitMember")]
        if c.find(f".//{XD}typedMember") is not None or len(dims) > 1 or (dims and dims[0][0] != GEOGRAPHY):
            continue
        start, end = c.findtext(f".//{XI}startDate"), c.findtext(f".//{XI}endDate")
        if start and end:
            periods[c.get("id")] = (end.strip(), months(start.strip(), end.strip()), dims[0][1] if dims else "total")
    out = {}
    for f in root.iter(f"{IX}nonFraction"):
        if f.get("name") not in ("us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax", "us-gaap:Revenues") or f.get("contextRef") not in periods:
            continue
        text = re.sub(r"[,\s]", "", "".join(f.itertext()))
        if not text.isdigit() or f.get("scale") != "3":
            raise ValueError("Expected a whole number of thousands")
        key = periods[f.get("contextRef")]
        if out.setdefault(key, int(text)) != int(text):
            raise ValueError(f"Conflicting values for {key}")
    return out


def check_total(table):
    """Regions must sum exactly to the reported total in every period that lists them."""
    for end, n in {k[:2] for k in table}:
        parts = [v for (e, m, r), v in table.items() if (e, m) == (end, n) and r != "total"]
        if parts and sum(parts) != table[end, n, "total"]:
            raise ValueError(f"Regions do not sum to the total for {end}, {n} months")
