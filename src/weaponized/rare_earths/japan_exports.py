"""Match U.S. import records of Japanese-origin magnets to Japan's own export records."""


def shift_month(month, k):
    n = int(month[:4]) * 12 + int(month[4:]) - 1 + k
    return f"{n // 12}{n % 12 + 1:02d}"


def cell(body, partner, flow, code):
    """One complete partner row. Duplicated identical rows count once, and conflicting rows are an error."""
    rows = {(d["netWgt"], d["primaryValue"], d["fobvalue"], bool(d["isNetWgtEstimated"])) for d in body["data"]
            if d["partnerCode"] == partner and d["flowCode"] == flow and d["cmdCode"] == code and d["partner2Code"] == 0
            and d["customsCode"] == "C00" and d["motCode"] == 0}
    if len(rows) > 1:
        raise ValueError("Conflicting rows for one partner")
    if not rows:
        return None
    weight, primary, fob, estimated = rows.pop()
    return dict(mass_kg=None if weight is None else float(weight), value_usd=float(fob if fob is not None else primary), mass_estimated=estimated)


def total(series, months, key="mass_kg"):
    """Sum over months. An absent partner row is a zero only for destination screens, never for the main flows."""
    return sum(series[m][key] for m in months)


def unmatched(recorded, shipped, months, lag):
    """Imports in a window less everything shipped directly in the window moved back by `lag` months.

    A positive number is mass or value that the direct shipments of that window cannot supply.
    """
    return recorded(months) - shipped([shift_month(m, -lag) for m in months])


def exporter_rows(body, partner, code):
    """One total row per reporting country, with the same duplicate and conflict rule as `cell`."""
    reporters = {d["reporterCode"] for d in body["data"]}
    split = {r: dict(data=[d for d in body["data"] if d["reporterCode"] == r]) for r in reporters}
    rows = {r: cell(b, partner, "X", code) for r, b in split.items()}
    return {r: v for r, v in rows.items() if v}


def matched_change(series, before, after, key="mass_kg"):
    """Change over calendar months reported in both years, with the number of matched months. None if none match."""
    pairs = [(a, b) for a, b in zip(before, after)
             if a in series and b in series and None not in (series[a][key], series[b][key])]
    if not pairs:
        return None, 0
    return sum(series[b][key] - series[a][key] for a, b in pairs), len(pairs)
