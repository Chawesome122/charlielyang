from decimal import Decimal

from bs4 import BeautifulSoup
import pytest

from scripts.build_independence_route import document_link, revenue_cells, rounded_difference


def test_resolve_sec_viewer_without_accepting_unrelated_document():
    index = 'https://www.sec.gov/Archives/edgar/data/1/0000000001-25-000001-index.htm'
    raw = '/Archives/edgar/data/1/report.htm'
    assert document_link(index, f'/ix?doc={raw}') == 'https://www.sec.gov' + raw
    assert document_link(index, '/ix?doc=https://example.org/report.htm') != 'https://example.org/report.htm'


def test_reported_note_keeps_dashes_and_checks_years_without_a_required_segment_total():
    template = '''<table>
    <tr><th>For the three months ended March 31,</th></tr>
    <tr><th>(in thousands)</th><th>{}</th><th>2024</th></tr>
    <tr><td>Revenue category by segment</td></tr><tr><td>Magnetics segment</td></tr>
    <tr><td>Magnetic precursor products</td><td>$</td><td>5,191</td><td>—</td></tr>
    </table>'''
    source = dict(source_id='source', source_url='https://www.sec.gov/', sha256='hash', info_public_date='2025-05-09')
    windows = ('2025Q1', '2024Q1')
    result = revenue_cells(source, BeautifulSoup(template.format(2025), 'html.parser'), windows)
    assert [row['value_usd_thousands'] for row in result] == [5191, None]
    assert result[1]['native_token'] == '—'
    with pytest.raises(ValueError, match='single original revenue-category table'):
        revenue_cells(source, BeautifulSoup(template.format(2026), 'html.parser'), windows)


def test_rounding_interval_carries_both_source_endpoints():
    before, after = map(Decimal, ('66.9', '87.9'))
    assert rounded_difference(before, after, Decimal('21.078')) == (Decimal('21.0'), True)
    assert rounded_difference(before, after, Decimal('21.101')) == (Decimal('21.0'), False)
