"""Build a source-vintaged physical ledger for the Mountain Pass concentrator."""

import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup

from weaponized.io.original_text import normalize_evidence
from weaponized.io.supplied_evidence import incorporated_report_link, source_pages
from weaponized.rare_earths.mountain_pass_flows import (
    MASS_MEASURES, assay_rows, concentrator_rows, decimal_token, native_cells, recovery_check,
)

ROOT = Path(__file__).resolve().parents[1]
MODULE = 'mountain_pass_flows'
OUT = ROOT / 'data/processed' / MODULE
FREEZE = '2026-10-11'


def read_json(relative):
    return json.loads((ROOT / relative).read_text())


def verify_payload(source):
    content = (ROOT / source['archive_path']).read_bytes()
    if hashlib.sha256(content).hexdigest() != source['sha256'] or len(content) != source['bytes']:
        raise ValueError(f"Archive bytes changed: {source['source_id']}")
    return content


def adjudicate_clocks(sources, html):
    previous = read_json('data/processed/rare_earths/source_index.json')
    parent = previous['RE-MP-10K2025']
    trs = sources['MP-FLOW-TRS2025']
    q2 = sources['MP-FLOW-10Q2026Q2']
    index = html['MP-FLOW-TRS-FILING']
    index_fields = [normalize_evidence(x.get_text(' ', strip=True)) for x in index.select('.infoHead,.info')]
    if ('Filing Date', trs['info_public_date']) not in set(zip(index_fields, index_fields[1:])):
        raise ValueError('Technical report does not match EDGAR parent filing clock')
    if '0001801368-26-000008' not in index.title.get_text() or parent['publication_date'] != trs['info_public_date']:
        raise ValueError('Technical exhibit parent identifier or dates disagree')
    incorporated_report_link(verify_payload(parent), parent['url'], trs['source_url'])
    submission = previous['RE-MP-SUBMISSIONS']
    recent = json.loads(verify_payload(submission))['filings']['recent']
    i = recent['accessionNumber'].index('0001801368-26-000048')
    if (recent['form'][i], recent['reportDate'][i], recent['filingDate'][i], recent['primaryDocument'][i]) != (
        '10-Q', '2026-06-30', q2['info_public_date'], q2['source_url'].rsplit('/', 1)[-1]
    ):
        raise ValueError('Original quarterly filing disagrees with the independent SEC submission clock')
    if max(s['info_public_date'] for s in sources.values()) > FREEZE:
        raise ValueError('Post-freeze source in the observed physical ledger')


def q2_kpi_rows(soup, pdf_page):
    matches = []
    for ordinal, table in enumerate(soup.find_all('table'), 1):
        text = normalize_evidence(table.get_text(' ', strip=True))
        if 'For the three months ended June 30,' not in text or 'For the six months ended June 30,' not in text:
            continue
        for row_ordinal, row in enumerate(table.find_all('tr'), 1):
            cells = [cell for cell in native_cells(row) if cell]
            if cells and cells[0] == 'REO Production Volume (MTs)' and 'NdPr Production Volume (MTs)' in text:
                matches.append((ordinal, row_ordinal, cells))
    if len(matches) != 1:
        raise ValueError('Missing or ambiguous 10-Q KPI table')
    ordinal, row, cells = matches[0]
    expected = ' '.join(cells).replace(' (5) %', ' (5)%').replace(' (16) %', ' (16)%')
    if re.sub(r'\s*%', '%', expected) not in re.sub(r'\s*%', '%', pdf_page):
        raise ValueError('Original 10-Q KPI row disagrees with supplied PDF')
    keys = [('2026Q2', '2026-04-01', '2026-06-30'), ('2025Q2', '2025-04-01', '2025-06-30'),
            ('2026H1', '2026-01-01', '2026-06-30'), ('2025H1', '2025-01-01', '2025-06-30')]
    return [dict(claim_id=f'MP_FLOW:10Q:{label}', period_label=label, period_start=start, period_end=end,
                 native_metric_tonnes=decimal_token(cells[column]), source_cell_token=cells[column],
                 html_table_ordinal=ordinal, html_row_ordinal=row, supplied_pdf_page=66, quote=' '.join(cells),
                 locator=f'HTML table {ordinal}; row {row}; REO Production Volume; {label}')
            for (label, start, end), column in zip(keys, (1, 2, 6, 7), strict=True)]


def write_csv(name, rows):
    with (OUT / f'{name}.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def claim_provenance(source):
    return dict(source_id=source['source_id'], source_sha256=source['sha256'], archive_path=source['archive_path'],
                source_url=source['source_url'], info_public_date=source['info_public_date'],
                retrieval_timestamp=source['retrieval_timestamp'], historical_byte_vintage_certified=False)


def compare_kpis(months, kpis):
    native_rows = list(csv.DictReader((ROOT / 'data/processed/mp_measurement/native_cell_versions.csv').open()))
    results = []
    for item in native_rows:
        if (item['source_id'], item['variable']) != ('RE-MP-10K2024', 'REO_production'):
            continue
        end = item['period_end']
        if end < '2024-03-31' or not end.startswith('2024-'):
            continue
        kind = item['table_kind']
        start_month = '01' if kind == 'annual' else f'{int(end[5:7])-2:02}'
        results.append(dict(period_label=f"2024_{kind}_{end[5:7]}", period_start=f'2024-{start_month}-01', period_end=end,
                            native_metric_tonnes=Decimal(item['value']), claim_id=item['claim_id'],
                            info_public_date=item['info_public_date']))
    results.extend(row for row in kpis if row['period_label'] in {'2025Q2', '2025H1'})
    output = []
    for comparator in results:
        chosen = [row for row in months if comparator['period_start'] <= row['period_start']
                  and row['period_end'] <= comparator['period_end']]
        published = max(row['info_public_date'] for row in chosen)
        amount = sum(row['produced_contained_treo_metric_tonnes'] for row in chosen)
        difference = amount - comparator['native_metric_tonnes']
        output.append(dict(period_label=comparator['period_label'], period_start=comparator['period_start'],
                           period_end=comparator['period_end'], published_month_count=len(chosen),
                           trs_sum_contained_treo_metric_tonnes=amount, filing_kpi_metric_tonnes=comparator['native_metric_tonnes'],
                           trs_minus_filing_kpi_metric_tonnes=difference,
                           compatible_under_whole_tonne_rounding=abs(difference) <= Decimal('0.5') * (len(chosen) + 1),
                           both_sources_public_by=max(published, comparator['info_public_date']),
                           comparator_claim_id=comparator['claim_id'],
                           same_reporting_organization=True, inventory_movement_inferred=False))
    return sorted(output, key=lambda row: (row['period_end'], row['period_start']))


def plot_flows(months):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from datetime import date

    dates = [date.fromisoformat(row['period_end']) for row in months]
    series = [[int(row[key]) for row in months] for key in MASS_MEASURES[3:6]]
    fig, ax = plt.subplots(figsize=(8.5, 3.4), layout='constrained')
    ax.stackplot(dates, *series, colors=['#d3b277', '#b86e5c', '#358193'],
                 labels=['Product 4000, unroasted', 'Product 4050, roasted', 'Roasted work in progress'])
    ax.set(ylabel='Contained TREO, metric tonnes', title='Mountain Pass monthly concentrate production',
           ylim=(0, None))
    ax.spines[['right', 'top']].set_visible(False)
    ax.legend(loc='lower left', ncol=3, fontsize=8, framealpha=0.95)
    destination = ROOT / 'outputs/empirical/rare_earths/mountain_pass_concentrator_flows.pdf'
    fig.savefig(destination)
    plt.close(fig)


def main():
    sources = {row['source_id']: row for row in read_json(f'metadata/{MODULE}_sources.json')}
    html = {key: BeautifulSoup(verify_payload(row), 'html.parser') for key, row in sources.items()}
    adjudicate_clocks(sources, html)
    copies = {row['source_id']: row for row in read_json('metadata/user_supplied_sources.json')}
    trs_copy = copies['UP-RE-MP-TRS2025-CANDIDATE']
    q2_copy = copies['UP-RE-MP-10Q2026Q2']
    trs_pages, q2_pages = source_pages(ROOT, trs_copy), source_pages(ROOT, q2_copy)
    trs = sources['MP-FLOW-TRS2025']
    primary = html[trs['source_id']]
    q2 = sources['MP-FLOW-10Q2026Q2']
    provenance = claim_provenance(trs)
    flows = [row | provenance for year, count in ((2024, 12), (2025, 9))
             for row in concentrator_rows(primary, trs_pages[202], year, count)]
    assays = [row | provenance for row in assay_rows(primary, trs_pages[81])]
    if 'limited re-assaying program of 210 five ft composite samples from eight of the 2009 Mountain Pass drillholes' not in trs_pages[80]:
        raise ValueError('Assay selection scope is unsupported')
    months = [row for row in flows if row['row_kind'] == 'month']
    totals = [row for row in flows if row['row_kind'] == 'printed_total']
    checks = [recovery_check(row) for row in flows]
    if any(row['product_partition_difference'] for row in checks):
        raise ValueError('The printed product streams no longer reconcile to the selected totals')
    kpis = [row | claim_provenance(q2) for row in q2_kpi_rows(html[q2['source_id']], q2_pages[65])]
    comparable = compare_kpis(months, kpis)
    total_checks = [dict(period_end=total['period_end'], measure=key, printed_total=total[key],
                         monthly_sum=sum(row[key] for row in months if row['period_end'][:4] == total['period_end'][:4]),
                         claim_id=total['claim_id']) for total in totals for key in MASS_MEASURES]
    for row in total_checks:
        row['monthly_minus_printed_total'] = row['monthly_sum'] - row['printed_total']
    text = normalize_evidence(primary.get_text(' ', strip=True))
    prose = 'During 2024, the concentrator processed 763,356 metric tonnes of ore'
    if prose not in text or prose not in trs_pages[201]:
        raise ValueError('Prose comparator for annual wet ore feed is missing')
    source_issues = [dict(claim_id='MP_FLOW:14.2.6:prose_feed', locator='HTML section 14.2.6; first 2024 sentence',
                          supplied_pdf_page=202, quote=prose, prose_native_metric_tonnes=763356,
                          table_wet_metric_tonnes=totals[0]['ore_feed_wet_metric_tonnes'],
                          table_minus_prose=totals[0]['ore_feed_wet_metric_tonnes']-763356,
                          same_method_or_transcription_confirmed=False) | provenance]
    OUT.mkdir(parents=True, exist_ok=True)
    tables = {'concentrator_flows': flows, 'assays': assays, 'original_quarter_kpis': kpis,
              'recovery_and_partition': checks, 'rollup_checks': total_checks, 'quarter_kpi_reconciliation': comparable,
              'prose_table_comparison': source_issues}
    for name, rows in tables.items():
        write_csv(name, rows)
    plot_flows(months)
    result = dict(passed=True, freeze=FREEZE, original_html_archives=len(sources), reported_months=len(months),
                  printed_period_totals=len(totals), drill_assay_cells=2*len(assays), quarter_kpi_comparisons=len(comparable),
                  partition_identities=len(checks), native_quantity_comparisons=len(total_checks),
                  recovery_checks_outside_print_precision=[row['period_end'] for row in checks if not row['recovery_ratio_rounding_compatible']],
                  first_period_prose_table_wet_ore_difference=int(source_issues[0]['table_minus_prose']),
                  reported_wip_contained_treo_metric_tonnes=[int(row['roasted_wip_contained_treo_metric_tonnes']) for row in totals],
                  routed_wip_shares_pct=[float(row['routed_wip_share_pct']) for row in checks if row['row_kind']=='printed_total'],
                  stock_or_separated_output_charge_observed=False, operating_element_feed_assays_observed=False,
                  empirical_service_identified=False)
    (ROOT / f'outputs/diagnostics/{MODULE}_validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
