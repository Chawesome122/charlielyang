"""Partial identification for fixed-workload evidence and rounded issuer amounts."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class DecodePoint:
    target_ms: int
    prompt_tokens: int
    output_tokens: int
    batch_size: int
    achieved_ms: Decimal
    tokens_per_second_per_npu: int


def reported_workload_record(points, prompt_tokens, output_tokens, latency_threshold_ms):
    """Select the best reported feasible point under a strict latency cap.

    The record supplies a lower limit on feasible performance if the reported
    point reproduces. There is no implied upper limit on untested configurations.
    """
    eligible = [
        point for point in points
        if point.prompt_tokens == prompt_tokens
        and point.output_tokens == output_tokens
        and point.achieved_ms < latency_threshold_ms
    ]
    return max(eligible, key=lambda p: p.tokens_per_second_per_npu, default=None)


def unable_to_ship_share(sales, unable, half_rounding_unit):
    """Return the displayed ratio and sharp rounding limits for the two cells."""
    if half_rounding_unit < 0 or min(sales, unable) <= half_rounding_unit:
        raise ValueError("Rounded source cells and their lower endpoints must be positive")
    denominator = sales + unable
    return (
        unable / denominator,
        (unable - half_rounding_unit) / denominator,
        (unable + half_rounding_unit) / denominator,
    )
