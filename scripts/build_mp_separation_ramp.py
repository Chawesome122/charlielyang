"""Build the contemporaneous finished oxide series and execute its ramp comparison."""

from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import numpy as np
import pandas as pd

from weaponized.io.original_text import normalize_evidence
from weaponized.rare_earths.producer_measurement import volume_cell
from weaponized.rare_earths.separation_hindcast import period_end, rolling_quarter_hindcast

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/processed/mp_separation_ramp'
MARKERS = ('March 31,', 'June 30,', 'September 30,', 'December 31,')
LABEL = 'NdPr Production Volume (MTs)'


def read_cells(soup, source):
    """Select native quantity cells under verified quarter/annual and year headings."""
    quarter = source['period']
    year, q = int(quarter[:4]), int(quarter[-1])
    quarter_label = 'For the three months ended ' + MARKERS[q-1]
    annual_label = 'For the year ended December 31,'
    metric = []
    for t, table in enumerate(soup.find_all('table'), 1):
        text = normalize_evidence(table.get_text(' ', strip=True))
        if LABEL not in text or (quarter_label not in text and annual_label not in text):
            continue
        head = [quarter] if quarter_label in text else []
        if annual_label in text:
            if q != 4:
                raise ValueError('Annual comparator in a non-fourth-quarter release')
            head.append(f'{year}FY')
        rows = table.find_all('tr')
        token_rows = [([normalize_evidence(td.get_text(' ', strip=True)) for td in row.find_all(['td', 'th'], recursive=False)], row)
                      for row in rows]
        year_bands = [[cell for cell in cells if re.fullmatch(r'20\d{2}', cell)] for cells, _ in token_rows]
        if [str(year), str(year-1)] * len(head) not in year_bands:
            raise ValueError(f'Year header mismatch for {quarter} table {t}')
        for n, (cells, row) in enumerate(token_rows, 1):
            cells = [cell for cell in cells if cell]
            if not cells or cells[0] != LABEL:
                continue
            values = cells[1:1+2*len(head)]
            if len(values) != 2*len(head):
                raise ValueError('Missing current or year-ago native cells')
            for i, period in enumerate(head):
                for j in (0,1):
                    window = f'{year-j}{period[4:]}'
                    end = f'{year-j}-12-31' if window.endswith('FY') else period_end(window).isoformat()
                    token = values[2*i+j]
                    result = volume_cell(token)
                    metric.append(dict(
                        claim_id=f"{source['source_id']}:{window}", source_id=source['source_id'],
                        source_url=source['source_url'], source_sha256=source['sha256'],
                        info_public_date=source['info_public_date'], period=window, period_end=end,
                        period_kind='annual' if window.endswith('FY') else 'quarter',
                        scope='finished_packaged_NdPr_oxide_at_Mountain_Pass', native_unit='issuer_metric_tonnes',
                        native_token=token, comparative=j==1, **result,
                        locator=f'Original EX-99.1 HTML table {t}; row {n}; {window}',
                        quote=normalize_evidence(row.get_text(' ', strip=True)),
                    ))
    targets = [row for row in metric if row['period']==quarter]
    if len(targets)!=1 or targets[0]['value'] is None or len(metric)!=len({r['claim_id'] for r in metric}):
        raise ValueError(f'Expected one numeric current-quarter original cell for {quarter}')
    return metric


def original_soup(source, freeze):
    payload = (ROOT / source['archive_path']).read_bytes()
    if sha256(payload).hexdigest() != source['sha256']:
        raise ValueError(f"Original hash mismatch: {source['source_id']}")
    if date.fromisoformat(source['info_public_date']) > freeze:
        raise ValueError('Post-freeze document entered the output panel')
    return BeautifulSoup(payload, 'html.parser')


def main():
    book = json.loads((ROOT/'codebooks/mp_separation_ramp.json').read_text())
    freeze = date.fromisoformat(book['information_freeze'])
    sources = json.loads((ROOT/'metadata/mp_separation_ramp_sources.json').read_text())
    pairs = {(m['period'], m['document_role']):m for m in sources}
    versions = []
    for quarter in sorted({p['period'] for p in sources}):
        index, release = (pairs[quarter, role] for role in ('index','exhibit_99_1'))
        index_html = original_soup(index, freeze)
        date_text = f"Filing Date {release['info_public_date']}"
        if date_text not in normalize_evidence(index_html.get_text(' ', strip=True)) or not any(
                urljoin(index['source_url'], href['href']) == release['source_url']
                and 'EX-99.1' in href.find_parent('tr').get_text(' ', strip=True)
                for href in index_html.select('tr a[href]')):
            raise ValueError(f'Exhibit accession or filing clock not verified for {quarter}')
        versions.extend(read_cells(original_soup(release, freeze), release))
    for row in versions:
        if row['period_end'] > row['info_public_date']:
            raise ValueError('Quarter outcome released before its end')
    actuals = {r['period']:r for r in versions if not r['comparative'] and r['period_kind']=='quarter'}
    if len(actuals) != 12:
        raise ValueError('Unexpected first-release panel coverage')
    comparisons = [dict(period=row['period'], claim_id=row['claim_id'], earliest_claim_id=actuals[row['period']]['claim_id'],
                        difference=row['value']-actuals[row['period']]['value'])
                   for row in versions if row['comparative'] and row['period'] in actuals and row['value'] is not None]
    totals = []
    for row in versions:
        if row['comparative'] or row['period_kind'] != 'annual':
            continue
        year = row['period'][:4]
        same = [item['value'] for period,item in actuals.items() if period.startswith(year)]
        totals.append(dict(year=year, n_quarters=len(same), printed_annual_tonnes=row['value'],
                           sum_observed_quarter_tonnes=sum(same), difference=sum(same)-row['value'] if len(same)==4 else None))
    if any(row['difference'] for row in comparisons+totals):
        raise ValueError('Original numeric comparison needs adjudication')
    forecasts, audit = rolling_quarter_hindcast(versions, book)
    frame = pd.DataFrame(forecasts)
    scores = frame.groupby('method', sort=False).agg(origins=('origin','nunique'), mae=('abs_error','mean'),
                                                    mean_square=('square_error','mean')).reset_index()
    scores['rmse'] = np.sqrt(scores.pop('mean_square'))
    omissions = []
    for dropped in frame.target.unique():
        remaining = frame.loc[~frame.target.eq(dropped)]
        omitted_scores = remaining.groupby('method', sort=False).abs_error.mean()
        omissions.extend(dict(omitted_target=dropped, method=method, mae=value,
                              lowest_mae_after_omission=value==omitted_scores.min())
                         for method, value in omitted_scores.items())
    OUT.mkdir(parents=True, exist_ok=True)
    tables = {'claims':versions, 'archived_quarters':list(actuals.values()), 'comparative_checks':comparisons,
              'annual_checks':totals, 'rolling_origin_audit':audit, 'predictions':forecasts, 'scores':scores,
              'leave_one_target_out':omissions}
    for name, rows in tables.items():
        pd.DataFrame(rows).to_csv(OUT/f'{name}.csv', index=False, float_format='%.6f')
    display = {
        'last_observed': 'Last published quarter', 'historical_mean_step': 'Historical mean (step)',
        'nonnegative_linear': 'Linear trend', 'exponential': 'Exponential', 'logistic': 'Logistic',
    }
    lines = [r'\begin{tabular}{lrrr}\toprule', r'Method & Targets & MAE & RMSE \\\midrule']
    for row in scores.itertuples(index=False):
        lines.append(f'{display[row.method]} & {row.origins} & {row.mae:.2f} & {row.rmse:.2f}' + r' \\')
    lines.append(r'\bottomrule\end{tabular}')
    (ROOT/'manuscript/mp_separation_ramp_table.tex').write_text('\n'.join(lines)+'\n')
    result = dict(passed=True, freeze=freeze.isoformat(), source_documents=len(sources), native_cells=len(versions),
                  quarter_observations=len(actuals), prefreeze_comparative_checks=len(comparisons),
                  exact_full_year_quarter_checks=sum(r['n_quarters']==4 for r in totals),
                  candidate_origins=len(audit), eligible_origins=int(frame.origin.nunique()),
                  predictions=len(frame), scores=scores.round(6).to_dict('records'),
                  omission_lowest_mae_count=pd.DataFrame(omissions).groupby('method').lowest_mae_after_omission.sum().to_dict(),
                  nonlinear_boundary_fits=int(frame['shape_touches_grid_boundary'].eq(True).sum()),
                  stable_qualified_capacity_identified=False, production_probability_estimated=False,
                  statistical_superiority_established=False, empirical_service_identified=False,
                  commissioning_hazard_identified=False)
    (ROOT/'outputs/diagnostics/mp_separation_ramp_validation.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
