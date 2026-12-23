"""Mass accounting for U.S. entries recorded as Japanese-origin sintered magnets.

All masses are for one window. The U.S. line (sintered neodymium) is nested in heading
8505.11, the only heading Japan reports. `direct_share` is the sintered part of Japan's
direct heading exports to the United States.
"""


def direct_part(line, shipped, direct_share):
    """Largest part of the U.S. line that Japan's direct shipments can supply."""
    return min(line, direct_share * shipped)


def residual(line, shipped, direct_share=1.):
    """Recorded as Japanese, yet not suppliable by the direct shipments of the window."""
    return line - direct_part(line, shipped, direct_share)


def reallocation_to_cancel(china_before, total_before, china_after, total_after):
    """Mass that must be Chinese-made, though recorded as Japanese, for China's share not to have fallen."""
    return china_before / total_before * total_after - china_after


def share_if_reallocated(china_after, total_after, moved):
    return (china_after + moved) / total_after


def common_fraction_to_cancel(china_before, line_before, total_before, china_after, line_after, total_after):
    """Fraction of the recorded Japanese flow, the same in both years, that must be Chinese-made for no change in China's share."""
    return (china_before / total_before - china_after / total_after) / (line_after / total_after - line_before / total_before)


def split(line, shipped, direct_share, third_country_room, cancel):
    """Bounds for each category of the recorded flow under one set of assumptions."""
    direct = direct_part(line, shipped, direct_share)
    left = line - direct
    via = min(left, third_country_room)
    return dict(direct_from_japan_most=direct, not_in_direct_records_least=left, third_country_dispatch_most=via, unexplained_least=left - via,
                cancels_with_residual_alone=left >= cancel, fraction_of_residual_needed=cancel / left if left > 0 else None)


def critical_direct_share(line, shipped, cancel):
    """The share decline can vanish without touching direct shipments only if `direct_share` is at most this."""
    return (line - cancel) / shipped
