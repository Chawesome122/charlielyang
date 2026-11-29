from datetime import date
from pathlib import Path
import json

from bs4 import BeautifulSoup
import pytest

from scripts.build_mp_separation_ramp import read_cells
from weaponized.rare_earths.separation_hindcast import period_end, rolling_quarter_hindcast, training_panel


def test_original_scope_checks_current_year_and_retains_na():
    template = '''<table><tr><th>For the three months ended September 30,</th></tr>
    <tr><th>{}</th><th>2022</th></tr>
    <tr><td>NdPr Production Volume (MTs)</td><td>50</td><td>N/A</td></tr></table>'''
    source = dict(period='2023Q3', source_id='x', source_url='https://www.sec.gov/', sha256='x',
                  info_public_date='2023-11-02')
    values = read_cells(BeautifulSoup(template.format('2023'), 'html.parser'), source)
    assert [(r['period'], r['value']) for r in values] == [('2023Q3', 50), ('2022Q3', None)]
    with pytest.raises(ValueError, match='Year header mismatch'):
        read_cells(BeautifulSoup(template.format('2024'), 'html.parser'), source)


def observation(quarter, clock, quantity):
    return dict(period_kind='quarter', period=quarter, period_end=period_end(quarter).isoformat(),
                value=quantity, claim_id=quarter+clock, info_public_date=clock)


def test_historical_months_are_unavailable_until_the_actual_release():
    first = observation('2025Q2', '2025-08-07', 14)
    correction = observation('2025Q2', '2026-08-07', 25)
    assert training_panel([first, correction], date(2025, 6, 30)) == []
    assert training_panel([first, correction], date(2025, 9, 30)) == [first]
    with pytest.raises(ValueError, match='Inconsistent visible'):
        training_panel([first, correction], date(2026, 9, 30))


def test_changing_the_unseen_outcome_changes_scoring_only():
    book = json.loads(Path('codebooks/mp_separation_ramp.json').read_text())
    book.update(first_target_candidate='2025Q1', last_target_candidate='2025Q1')
    # Fixed small numerical grid for this fixture rather than the research grid.
    book['speed_grid_per_quarter']['count'] = 3
    book['logistic_midpoint_grid_quarters']['count'] = 3
    history = [observation('2023Q4', '2024-02-22', 5), observation('2024Q1', '2024-05-02', 6),
               observation('2024Q2', '2024-08-01', 8), observation('2024Q3', '2024-11-07', 9),
               observation('2024Q4', '2025-02-20', 11)]
    base, _ = rolling_quarter_hindcast(history+[observation('2025Q1', '2025-05-08', 12)], book)
    changed, _ = rolling_quarter_hindcast(history+[observation('2025Q1', '2025-05-08', 20)], book)
    assert len(base) == 5 and all(x['quarters_from_last_training']==2 for x in base)
    assert [x['prediction'] for x in base] == [x['prediction'] for x in changed]
    assert [x['error'] for x in base] != [x['error'] for x in changed]
