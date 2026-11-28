"""Quarterly Lynas native Dy/Tb output and source-vintaged views."""

import re

from weaponized.rare_earths.followup import FREEZE
from weaponized.rare_earths.reported_output import fiscal_quarter_end

FISCAL_HEADER = re.compile(r"Q[1-4] FY\d{2}")
QUANTITY = re.compile(r"(?<!\S)(?:[0-9][\d,]*t|[-–—])(?=\s|$)")


def parse_dy_tb_table(page, report_quarter_end):
    """Read a five-column row that may span two physical PDF lines."""
    lines = page.splitlines()
    labels = [i for i, line in enumerate(lines) if "Production Volume Dy & Tb" in line]
    if len(labels) != 1:
        raise ValueError("Expected one Lynas Dy and Tb production row")
    end = labels[0]
    start = next((i for i in range(end - 1, -1, -1) if lines[i].startswith("Ready for Sale")), None)
    if start is None:
        raise ValueError("Expected the ready-for-sale row group")
    headers = [(line, list(FISCAL_HEADER.finditer(line))) for line in lines[:start]]
    headers = [(line, matches) for line, matches in headers if len(matches) == 5]
    if len(headers) != 1:
        raise ValueError("Expected a unique five-quarter header")
    header, columns = headers[0]
    labels = [m[0] for m in columns]
    dates = [fiscal_quarter_end(label) for label in labels]
    quarter_indices = [int(label[-2:]) * 4 + int(label[1]) for label in labels]
    if any(b != a + 1 for a, b in zip(quarter_indices, quarter_indices[1:])) or dates[-1] != report_quarter_end:
        raise ValueError("Quarter header is nonconsecutive or mismatched")

    group = lines[start:end + 1]
    cells = {}
    for line in group:
        for match in QUANTITY.finditer(line):
            position = match.start()
            distances = [abs(position - column.start()) for column in columns]
            index = min(range(len(columns)), key=distances.__getitem__)
            if distances[index] > 5 or index in cells:
                raise ValueError("Misaligned or repeated heavy output cell")
            cells[index] = match[0]
    if len(cells) != len(columns):
        raise ValueError("Expected exactly one native quantity or dash per quarter")

    return [
        dict(
            fiscal_quarter=label, period_end=period, report_period_end=report_quarter_end,
            product_basis="combined_sale_ready_Dy_and_Tb",
            native_cell_token=cells[i], native_unit="reported product tonnes",
            native_quantity=int(cells[i][:-1].replace(",", "")) if cells[i].endswith("t") else None,
            cell_status="reported_value" if cells[i].endswith("t") else "displayed_dash",
            comparative=period != report_quarter_end,
            header_quote=" ".join(header.split()), quote=" ".join(" ".join(group).split()),
        )
        for i, (label, period) in enumerate(zip(labels, dates, strict=True))
    ]


def visible_quarters(rows, origin):
    """Filter period and release clocks before selecting one version per quarter."""
    if origin > FREEZE.isoformat():
        raise ValueError("Information freeze exceeded")
    visible = {}
    for row in sorted(rows, key=lambda r: (r["period_end"], r["info_public_date"])):
        period = row["period_end"]
        if row["info_public_date"] <= origin and period <= origin:
            if period in visible and row["info_public_date"] == visible[period]["info_public_date"]:
                raise ValueError("Ambiguous same-day versions of a fiscal-quarter cell")
            visible[period] = row
    return list(visible.values())
