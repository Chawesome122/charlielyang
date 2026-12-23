"""Mass accounting for U.S. entries recorded as Japanese-origin sintered magnets.

All masses are for one window. The U.S. line (sintered neodymium) is nested in heading
8505.11, the only heading Japan reports.

Direction of the bounds. Japan's exports give the MOST that could have come directly. So
line - direct_most is the LEAST that came some other way, and never the most. Up to the whole
line may have come some other way. Only a matched direct flow that is known not to be
Chinese-made lowers the most that can be Chinese-made.
"""


def direct_most(line, shipped, sintered_share=1.):
    """Largest part of the U.S. line that Japan's direct shipments can supply, by mass."""
    return min(line, sintered_share * shipped)


def not_direct_least(line, shipped, sintered_share=1.):
    """Least mass of the line that direct shipments of the window did not supply. Not an upper bound."""
    return line - direct_most(line, shipped, sintered_share)


def reallocation_to_cancel(china_before, total_before, china_after, total_after):
    """Mass that must be Chinese-made, though recorded as Japanese, for China's share not to have fallen."""
    return china_before / total_before * total_after - china_after


def share_if_reallocated(china_after, total_after, moved):
    return (china_after + moved) / total_after


def common_fraction_to_cancel(china_before, line_before, total_before, china_after, line_after, total_after):
    """Fraction of the recorded Japanese flow, the same in both years, that must be Chinese-made for no change in China's share."""
    return (china_before / total_before - china_after / total_after) / (line_after / total_after - line_before / total_before)


def direct_match_that_secures(line, cancel):
    """The share fell for certain only if MORE than this mass is matched to direct entries that are not Chinese-made."""
    return line - cancel


def chinese_part(line, cancel, matched_not_chinese):
    """Interval for the Chinese-made part of the line, and what it implies for the sign of the share change."""
    if not 0 <= matched_not_chinese <= line:
        raise ValueError("the matched mass must lie between zero and the line")
    most = line - matched_not_chinese
    return dict(chinese_made_least=0., chinese_made_most=most, share_fall_is_certain=most < cancel)
