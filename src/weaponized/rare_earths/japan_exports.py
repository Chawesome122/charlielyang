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
    return dict(mass_kg=float(weight), value_usd=float(fob if fob is not None else primary), mass_estimated=estimated)


def total(series, months, key="mass_kg"):
    """Sum over months. An absent partner row is a zero only for destination screens, never for the main flows."""
    return sum(series[m][key] for m in months)


def unmatched(recorded, shipped, months, lag):
    """Imports in a window less everything shipped directly in the window moved back by `lag` months.

    A positive number is mass or value that the direct shipments of that window cannot supply.
    """
    return recorded(months) - shipped([shift_month(m, -lag) for m in months])
