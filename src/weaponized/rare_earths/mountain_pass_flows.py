"""Mountain Pass native concentrator streams and bounded drill-assay evidence."""

import calendar
from datetime import date
from decimal import Decimal
import re

from weaponized.io.original_text import normalize_evidence


MEASURES = (
    'ore_feed_wet_short_tons', 'ore_feed_wet_metric_tonnes', 'feed_treo_grade_pct',
    'feed_contained_treo_metric_tonnes', 'concentrate_treo_grade_pct', 'reported_treo_recovery_pct',
    'unroasted_4000_contained_treo_metric_tonnes', 'roasted_4050_contained_treo_metric_tonnes',
    'roasted_wip_contained_treo_metric_tonnes', 'produced_contained_treo_metric_tonnes',
)
MASS_MEASURES = tuple(name for name in MEASURES if not name.endswith('_pct'))
ASSAY_OXIDES = {'Pr6O11': 'Pr', 'Nd2O3': 'Nd', 'Tb4O7': 'Tb', 'Dy2O3': 'Dy'}
NATIVE_TOKEN = r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'


def decimal_token(token):
    if not re.fullmatch(NATIVE_TOKEN, token):
        raise ValueError(f'Invalid positive native quantity token {token!r}')
    return Decimal(token.replace(',', ''))


def native_cells(row):
    return [normalize_evidence(cell.get_text(' ', strip=True))
            for cell in row.find_all(['td', 'th'], recursive=False)]


def unique_table(soup, caption_fragment, header_terms):
    matches = []
    caption_prefix = caption_fragment.rsplit(' - ', 1)[0]
    for ordinal, table in enumerate(soup.find_all('table'), 1):
        rows = table.find_all('tr', recursive=False)
        if not rows or not all(term in normalize_evidence(table.get_text(' ', strip=True)) for term in header_terms):
            continue
        caption = table.find_previous(string=lambda text: text and caption_prefix in normalize_evidence(text))
        if caption is None or caption_fragment not in normalize_evidence(caption):
            continue
        # EDGAR's exhibit places these wide tables in the same outer page container as the caption.
        if table.parent.parent is not caption.find_parent('div'):
            if table.parent.parent is not caption.find_parent('div').parent:
                continue
        matches.append((ordinal, rows))
    if len(matches) != 1:
        raise ValueError(f'Expected one table for {caption_fragment!r}, found {len(matches)}')
    return matches[0]


def concentrator_rows(soup, pdf_page, year, months):
    caption = f'Concentrator Production Summary - {year}'
    table_number = '14-2' if year == 2024 else '14-3'
    if f'Table {table_number}: {caption}' not in pdf_page:
        raise ValueError('Verified PDF table name or year is missing')
    pdf_body = pdf_page.split(f'Table {table_number}: {caption}', 1)[1].split('Source: MP Materials, 2025', 1)[0]
    ordinal, html_rows = unique_table(soup, caption, ('Tons ¹', 'Tonnes ¹', 'Unroasted', 'WIP', 'Recovery (%)'))
    expected = [calendar.month_name[n] for n in range(1, months + 1)] + ['Total']
    selected = []
    for row_ordinal, row in enumerate(html_rows, 1):
        cells = [cell for cell in native_cells(row) if cell]
        if not cells or cells[0] not in expected:
            continue
        label, *tokens = cells
        if len(tokens) != len(MEASURES) or ' '.join(cells) not in pdf_body:
            raise ValueError(f'Table {table_number} {label} does not match the PDF copy at page 203')
        numbers = dict(zip(MEASURES, map(decimal_token, tokens), strict=True))
        if any(not 0 <= numbers[key] <= 100 for key in MEASURES if key.endswith('_pct')):
            raise ValueError('Percent outside native range')
        period_month = len(selected) + 1 if label != 'Total' else months
        start_month = period_month if label != 'Total' else 1
        start = date(year, start_month, 1).isoformat()
        end = date(year, period_month, calendar.monthrange(year, period_month)[1]).isoformat()
        selected.append(dict(
            claim_id=f'MP_FLOW:{table_number}:{label}', period_start=start, period_end=end,
            row_label=label, row_kind='month' if label != 'Total' else 'printed_total',
            source_table=table_number, html_table_ordinal=ordinal, html_row_ordinal=row_ordinal,
            locator=f'HTML table {ordinal}; printed Table {table_number}; row {row_ordinal} ({label})',
            supplied_pdf_page=203, quote=' '.join(cells), **numbers,
        ))
    if [row['row_label'] for row in selected] != expected:
        raise ValueError(f'Table {table_number} dates are missing, duplicate, or out of order')
    return selected


def assay_rows(soup, pdf_page):
    caption = 'Heavy Rare Earth Summary'
    if f'Table 9-6: {caption}' not in pdf_page:
        raise ValueError('Verified PDF assay table name is absent')
    ordinal, html_rows = unique_table(soup, caption, ('Assay Grade (%)', 'Proportion of LREO+HREO+Y'))
    header = ['>5%', '2%-5%', '<2%']
    if not any([cell for cell in native_cells(row) if cell] == header * 2 for row in html_rows):
        raise ValueError('Unexpected assay column scopes')
    result = []
    for row_ordinal, row in enumerate(html_rows, 1):
        cells = [cell for cell in native_cells(row) if cell]
        if not cells:
            continue
        oxide = cells[0].replace(' ', '')
        if oxide not in ASSAY_OXIDES:
            continue
        grade, fraction = cells[1:4], cells[4:]
        if len(fraction) != 3 or not all(cell.endswith('%') for cell in fraction):
            raise ValueError('Unexpected assay row shape or denominator unit')
        if ' '.join([oxide, *cells[1:]]) not in pdf_page:
            raise ValueError('Assay values disagree with supplied PDF page 82')
        for scope, grade_token, share_token in zip(header, grade, fraction, strict=True):
            result.append(dict(
                claim_id=f'MP_FLOW:9-6:{oxide}:{scope}', element=ASSAY_OXIDES[oxide], oxide=oxide,
                treo_grade_category=scope, sample_assay_grade_pct=decimal_token(grade_token),
                share_of_lreo_hreo_y_pct=decimal_token(share_token.rstrip('%')),
                sample_count_all_oxides_and_categories=210, drilling_year=2009,
                sample_basis='limited drillhole re-assay; neither operating feed nor reserve grade',
                html_table_ordinal=ordinal, html_row_ordinal=row_ordinal,
                locator=f'HTML table {ordinal}; printed Table 9-6; row {row_ordinal} ({oxide}); {scope}',
                supplied_pdf_page=82, quote=' '.join(cells),
            ))
    if len(result) != 12 or len({row['claim_id'] for row in result}) != len(result):
        raise ValueError('Missing or repeated registered sample assays')
    return result


def recovery_check(row):
    """Can a rounded output/feed ratio and printed recovery share one value?"""
    half_tonne = Decimal('0.5')
    half_point = Decimal('0.05')
    produced = row['produced_contained_treo_metric_tonnes']
    feed = row['feed_contained_treo_metric_tonnes']
    reported = row['reported_treo_recovery_pct']
    if feed <= half_tonne:
        raise ValueError('No positive feed for recovery comparison')
    min_value = 100 * (produced - half_tonne) / (feed + half_tonne)
    max_value = 100 * (produced + half_tonne) / (feed - half_tonne)
    return dict(
        period_start=row['period_start'], period_end=row['period_end'], row_kind=row['row_kind'],
        reported_treo_recovery_pct=reported, output_to_printed_feed_pct=round(100 * produced / feed, 6),
        recovery_ratio_rounding_compatible=max_value >= reported - half_point and min_value <= reported + half_point,
        product_partition_difference=sum(row[key] for key in MEASURES[6:9]) - produced,
        routed_wip_share_pct=round(100 * row[MEASURES[8]] / produced, 6), claim_id=row['claim_id'],
    )
