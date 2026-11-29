"""Audit the Mountain Pass–Independence–GM evidence through the freeze."""

from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urljoin, urlsplit

from bs4 import BeautifulSoup
import pandas as pd

from weaponized.io.original_text import normalize_evidence
from weaponized.rare_earths.followup import FREEZE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/processed/independence_route'
REVENUE_WINDOWS = {
    'IND-MP-Q125': ('2025Q1', '2024Q1'),
    'IND-MP-Q225': ('2025Q2', '2024Q2', '2025H1', '2024H1'),
    'IND-MP-Q325': ('2025Q3', '2024Q3', '2025YTDQ3', '2024YTDQ3'),
    'IND-MP-FY25': ('2025FY', '2024FY', '2023FY'),
    'IND-MP-Q126': ('2026Q1', '2025Q1'),
    'IND-MP-Q226': ('2026Q2', '2025Q2', '2026H1', '2025H1'),
}
HEADERS = {'Q1': 'For the three months ended March 31,',
           'Q2': 'For the three months ended June 30,',
           'Q3': 'For the three months ended September 30,',
           'FY': 'For the year ended December 31,'}
PREPAYMENT = re.compile(r'prepayments for the sale of magnetic precursor products \(i\.e\., NdPr metal\) totaling \$([\d.]+) million\. As of this same date, we had sold \$([\d.]+) million of magnetic precursor products to GM and remain obligated to transfer the remaining \$([\d.]+) million')
NDPR_SALES = 'sales of NdPr metal produced at the Independence Facility under the long-term supply agreement with GM'
FINISHED_EXPECTATION = 'we currently anticipate that we will begin sales of finished magnets to GM in 2026'


def provenance(s, sub_id, quote, locator, role, **details):
    return dict(claim_id=f"{s['source_id']}:{sub_id}", source_id=s['source_id'], source_url=s['source_url'],
                source_sha256=s['sha256'], info_public_date=s['info_public_date'], locator=locator,
                quote=quote, evidence_role=role, **details)


def revenue_cells(source, soup, windows):
    """Extract positional native cells from the uniquely labeled revenue note."""
    header = HEADERS[windows[0][4:]]
    found = []
    for ordinal, table in enumerate(soup.find_all('table'), 1):
        t = normalize_evidence(table.get_text(' ', strip=True))
        if not all(k in t for k in (header, '(in thousands)', 'Revenue category by segment', 'Magnetics segment')):
            continue
        rows = {}
        year_header = None
        for n, row in enumerate(table.find_all('tr'), 1):
            cells = [normalize_evidence(cell.get_text(' ', strip=True))
                     for cell in row.find_all(['td', 'th'], recursive=False)]
            cells = [cell for cell in cells if cell and cell != '$']
            if cells and cells[0] == '(in thousands)':
                year_header = cells[1:]
            if cells and cells[0] in {'Magnetic precursor products', 'Total Magnetics segment revenue'}:
                if cells[0] in rows:
                    raise ValueError('Duplicate financial row in the original table')
                rows[cells[0]] = (n, normalize_evidence(row.get_text(' ', strip=True)), cells[1:])
        if 'Magnetic precursor products' in rows and year_header == [window[:4] for window in windows]:
            found.append((ordinal, rows))
    if len(found) != 1:
        raise ValueError(f"Expected single original revenue-category table for {source['source_id']}")
    table, rows = found[0]
    numbers = rows['Magnetic precursor products'][2]
    if len(numbers) != len(windows):
        raise ValueError('Native revenue period columns changed')
    if 'Total Magnetics segment revenue' in rows and rows['Total Magnetics segment revenue'][2] != numbers:
        raise ValueError('Printed segment total differs from its precursor category')
    if not all(re.fullmatch(r'\d{1,3}(?:,\d{3})*|—', value) for value in numbers):
        raise ValueError('Unexpected printed revenue unit or token')
    row, quote, _ = rows['Magnetic precursor products']
    return [provenance(source, window, quote, f'HTML table {table}; row {row}; {window}',
                       'recognized_precursor_product_revenue', period=window, native_token=token,
                       native_unit='USD_thousands', value_usd_thousands=None if token=='—' else int(token.replace(',', '')))
            for window, token in zip(windows, numbers, strict=True)]


def rounded_difference(earlier, later, exact):
    """Each printed tenth-of-million snapshot contributes half a rounding step."""
    difference = later - earlier
    return difference, abs(difference - exact) <= Decimal('0.10')


def document_link(index_url, href):
    """Resolve the SEC's inline viewer to its exact archived document path."""
    target = urlsplit(urljoin(index_url, href))
    if target.path == '/ix' and target.hostname == 'www.sec.gov':
        document = parse_qs(target.query).get('doc', [])
        if len(document) == 1 and document[0].startswith('/Archives/'):
            return urljoin(index_url, document[0])
    return target.geturl()


def main():
    sources = {r['source_id']: r for r in json.loads((ROOT/'metadata/independence_route_sources.json').read_text())}
    html = {}
    soups = {}
    for sid, source in sources.items():
        public = date.fromisoformat(source['info_public_date'])
        if public > FREEZE:
            raise ValueError('Post-freeze source in the Independence evidence registry')
        path = ROOT/source['archive_path']
        payload = path.read_bytes()
        if sha256(payload).hexdigest() != source['sha256']:
            raise ValueError(f'Original hash mismatch for {sid}')
        soups[sid] = BeautifulSoup(payload, 'html.parser')
        html[sid] = normalize_evidence(soups[sid].get_text(' ', strip=True))
    old_sources = json.loads((ROOT/'data/processed/rare_earths/source_index.json').read_text())
    existing_clocks = [old_sources['RE-MP-10K2025']['publication_date'],
                       next(r['info_public_date'] for r in json.loads((ROOT/'metadata/mountain_pass_flows_sources.json').read_text())
                            if r['source_id']=='MP-FLOW-10Q2026Q2')]
    if [sources[sid]['info_public_date'] for sid in ('IND-MP-FY25','IND-MP-Q226')] != existing_clocks:
        raise ValueError('Reused filing clocks disagree with prior validated releases')
    for sid, ix in sources.items():
        if not sid.endswith('-INDEX'):
            continue
        source = sources[sid.removesuffix('-INDEX')]
        if (f"Filing Date {source['info_public_date']}" not in html[sid] or
            not any(document_link(ix['source_url'], link['href']) == source['source_url']
                    for link in soups[sid].find_all('a', href=True))):
            raise ValueError('SEC filing index date or document link disagrees with archived original')
    if not all('December 9, 2021' in html[sid] for sid in ('IND-MP-GM-2021','IND-MP-PROJECT-2021')):
        raise ValueError('Original agreement announcement dateline mismatch')
    for old in ('IND-MP-Q125','IND-MP-Q225','IND-MP-Q325','IND-MP-FY25','IND-MP-Q126','IND-MP-Q226'):
        if NDPR_SALES not in html[old]:
            raise ValueError(f'Observed NdPr metal and buyer scope absent from {old}')
    revenue = [row for sid, periods in REVENUE_WINDOWS.items() for row in revenue_cells(sources[sid], soups[sid], periods)]
    values = {}
    for row in revenue:
        if row['value_usd_thousands'] is None:
            continue
        prior = values.setdefault(row['period'], row['value_usd_thousands'])
        if prior != row['value_usd_thousands']:
            raise ValueError('Selected issuer revenue versions disagree')
    accepted_exhibit = html['IND-MP-Q226-RELEASE']
    if 'Magnetic precursor products revenue $ 16,524 $ 19,861' not in accepted_exhibit:
        raise ValueError('August 6 original earnings release does not verify comparative quarter revenue')
    for window in ('2026Q2','2025Q2'):
        revenue.append(provenance(sources['IND-MP-Q226-RELEASE'], window,
                     'Magnetic precursor products revenue $ 16,524 $ 19,861',
                     f'SEC Exhibit 99.1; Magnetics Segment Results; {window}', 'recognized_precursor_product_revenue',
                     period=window, native_token=f'{values[window]:,}', native_unit='USD_thousands', value_usd_thousands=values[window]))

    accounting = []
    for sid, quarter in (('IND-MP-FY25','2025Q4'),('IND-MP-Q126','2026Q1'),('IND-MP-Q226','2026Q2')):
        match = PREPAYMENT.search(html[sid])
        if match is None or FINISHED_EXPECTATION not in html[sid]:
            raise ValueError('GM prepayment identity or expected finished-magnet language absent')
        prepayment, sold, remaining = map(Decimal, match.groups())
        if sold + remaining != prepayment:
            raise ValueError('Printed GM prepayment and reported sales/remaining balances disagree')
        accounting.append(provenance(sources[sid], 'GM-payment', match[0], 'MD&A; Magnetics segment; GM prepayments',
                          'precursor_contract_dollar_snapshot', quarter=quarter, prepayments_usd_million=prepayment,
                          cumulative_reported_sales_usd_million=sold, remaining_usd_million=remaining))

    q4 = values['2025FY']-values['2025YTDQ3']
    rollups = [dict(period='2025H1', difference_usd_thousands=values['2025Q1']+values['2025Q2']-values['2025H1']),
               dict(period='2025YTDQ3', difference_usd_thousands=values['2025H1']+values['2025Q3']-values['2025YTDQ3']),
               dict(period='2026H1', difference_usd_thousands=values['2026Q1']+values['2026Q2']-values['2026H1'])]
    if any(entry['difference_usd_thousands'] for entry in rollups):
        raise ValueError('Native dollar rollup disagrees with the source')
    for i in (1,2):
        older, later = accounting[i-1:i+1]
        exact = Decimal(values[later['quarter']])/1000
        change, compatible = rounded_difference(older['cumulative_reported_sales_usd_million'],
                                                later['cumulative_reported_sales_usd_million'], exact)
        if not compatible:
            raise ValueError('Quarterly recognized revenue disagrees with the rounded value bridge')
        later.update(quarter_sales_change_usd_million=change, quarterly_precursor_revenue_usd_million=exact,
                     compatible_with_rounded_change=compatible)

    clauses = [
        ('IND-MP-GM-2021','agreement','MP Materials will supply U.S.-sourced and manufactured rare earth materials, alloy and finished magnets', 'planned_long_term_supply_agreement'),
        ('IND-MP-PROJECT-2021','design','approximately 1,000 tonnes of finished NdFeB magnets per year with the potential to power approximately 500,000 EV motors annually', 'design_output_and_motor_equivalent'),
        ('IND-MP-Q125','buyer',NDPR_SALES,'observed_precursor_sales_to_named_buyer'),
        ('IND-MP-Q125','custody','the product remains in the physical possession of the Company','bill_and_hold_custody'),
        ('IND-MP-FY25','oxide','starting in the fourth quarter of 2025, the Materials segment began to supply the Magnetics segment with NdPr oxide produced at Mountain Pass', 'observed_internal_oxide_route_without_lot_match'),
        ('IND-MP-Q226','manufacture','beginning in December 2025, commenced manufacturing NdFeB permanent magnets', 'observed_manufacturing_start'),
        ('IND-MP-Q226','no-kpi','we have not established any KPIs for its operations', 'no_independence_magnetics_kpi'),
        ('IND-MP-Q226-RELEASE','samples','additional deliveries for customer qualification and regulatory testing', 'observed_test_deliveries_without_named_receipt'),
        ('IND-MP-Q226','sale-expected',FINISHED_EXPECTATION,'planned_finished_sales'),
        ('IND-MP-Q226','hold-2026','revenue under bill-and-hold arrangements of $ 51.3 million and $ 94.6 million', 'broader_bill_and_hold_revenue_not_precursor_totals'),
    ]
    stage = []
    for sid, sub, quote, role in clauses:
        if quote not in html[sid]:
            raise ValueError(f'Exact original wording missing for {sid}/{sub}')
        stage.append(provenance(sources[sid], sub, quote, 'Original release or consolidated filing, exact subject sentence', role,
                                capacity_admitted=False, physical_lot_match_admitted=False))
    assert all(row['info_public_date'] <= FREEZE.isoformat() for row in stage)

    claims = revenue + accounting + stage
    origins = sorted({FREEZE, *[date.fromisoformat(row['info_public_date']) for row in claims],
                      *[date.fromisoformat(row['info_public_date']) - timedelta(days=1) for row in stage]})
    vintage = [dict(origin=origin, claim_id=row['claim_id'], public_at_origin=row['info_public_date']<=origin.isoformat(),
                    service_input_admitted=False) for origin in origins for row in claims]
    OUT.mkdir(parents=True, exist_ok=True)
    tables = {'claims':claims,'revenue_vintages':revenue,'contract_balance':accounting,
              'dollar_rollup_checks':rollups,'qualification_scope':stage,'origin_replay':vintage}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(OUT/f'{name}.csv',index=False)
    report = dict(passed=True, source_records=len(sources), original_claims=len(claims), recognized_revenue_versions=len(revenue),
                  tested_rollups=len(rollups), tested_contract_snapshots=len(accounting), tested_contract_changes=2,
                  inferred_2025Q4_revenue_usd_thousands=q4, origin_replay_rows=len(vintage),
                  observed_named_precursor_sales=True, observed_testing_deliveries=True,
                  named_finished_receiver_lot_matched=False, observed_commercial_finished_magnet_tonnes=False,
                  grade_demand_matched=False, empirical_service_identified=False)
    (ROOT/'outputs/diagnostics/independence_route_validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
