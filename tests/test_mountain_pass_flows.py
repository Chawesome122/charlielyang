from decimal import Decimal

from bs4 import BeautifulSoup
import pytest

from weaponized.rare_earths.mountain_pass_flows import decimal_token, recovery_check, unique_table


def test_caption_scope_uses_nearest_applicable_year():
    table = '<div><table><tr><td>Recovery (%)</td></tr></table></div>'
    soup = BeautifulSoup(f'<div><b>Concentrator Production Summary - 2024</b>{table}'
                         f'<b>Concentrator Production Summary - 2025</b>{table}</div>', 'html.parser')
    ordinal, _ = unique_table(soup, 'Concentrator Production Summary - 2024', ('Recovery (%)',))
    assert ordinal == 1


def test_native_quantities_do_not_accept_changed_units_or_bad_grouping():
    assert decimal_token('13,700') == 13700
    assert decimal_token('0.004') == Decimal('0.004')
    with pytest.raises(ValueError, match='Invalid positive native'):
        decimal_token('13,70')
    with pytest.raises(ValueError, match='Invalid positive native'):
        decimal_token('13,700%')


def test_printed_partition_and_recovery_are_distinct_checks():
    def check(feed, reported, total, unroasted, roasted, wip):
        return recovery_check(dict(period_start='2024-03-01', period_end='2024-03-31', row_kind='month', claim_id='test',
                                   feed_contained_treo_metric_tonnes=feed, reported_treo_recovery_pct=Decimal(reported),
                                   produced_contained_treo_metric_tonnes=total,
                                   unroasted_4000_contained_treo_metric_tonnes=unroasted,
                                   roasted_4050_contained_treo_metric_tonnes=roasted,
                                   roasted_wip_contained_treo_metric_tonnes=wip))
    mismatch = check(5937, '64.1', 3829, 2937, 83, 809)
    assert mismatch['product_partition_difference'] == 0
    assert not mismatch['recovery_ratio_rounding_compatible']
    compatible = check(5907, '72.5', 4279, 2453, 28, 1798)
    assert compatible['recovery_ratio_rounding_compatible']
