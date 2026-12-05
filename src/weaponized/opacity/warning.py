"""Legal warning paths and partial-identification bounds for a selected corpus."""

from dataclasses import dataclass
from datetime import date
from fractions import Fraction


@dataclass(frozen=True)
class WarningPhase:
    phase_id: str
    notice_number: str
    publication: date
    effective: date
    suspension: date | None

    def __post_init__(self):
        if self.effective < self.publication or (self.suspension and self.suspension < self.publication):
            raise ValueError(f"Invalid chronology for {self.phase_id}")

    @property
    def announced_days(self):
        return (self.effective - self.publication).days

    def as_of(self, day):
        """Replay only dates already disclosed by the observed instruments."""
        if day < self.publication:
            return "undisclosed"
        if self.suspension is not None and self.suspension <= day:
            if self.suspension <= self.effective:
                return "suspended_before_printed_effect"
            return "printed_effect_then_suspension"
        if day < self.effective:
            return "announced_future_effect"
        return "printed_effect_reached"

    def observed_path(self, cutoff):
        state = self.as_of(cutoff)
        if state == "undisclosed":
            raise ValueError(f"After-cutoff phase in observed path: {self.phase_id}")
        published_suspension = self.suspension if self.suspension and self.suspension <= cutoff else None
        before_effect = state == "suspended_before_printed_effect"
        after_effect = state == "printed_effect_then_suspension"
        return dict(
            state_at_cutoff=state,
            announced_warning_days=self.announced_days,
            waiting_days_before_suspension=(published_suspension - self.publication).days if before_effect else None,
            planned_days_remaining_at_suspension=(self.effective - published_suspension).days if before_effect else None,
            days_from_printed_effect_to_suspension=(published_suspension - self.effective).days if after_effect else None,
            operative_warning_days=self.announced_days if state in
            {"printed_effect_reached", "printed_effect_then_suspension"} else None,
        )


def weighted_mean_bounds(values, ratio):
    """Sharp mean bounds for arbitrary positive weights with max/min <= ratio.

    Rescale weights to [1, ratio]. Each extremum assigns the high weight
    to a prefix or suffix of sorted outcomes, including ties. For a fixed
    endpoint mean, the derivative in each weight has the sign of that
    outcome minus the mean; a tied outcome can be moved to either endpoint.
    """
    if not values or ratio < 1:
        raise ValueError("Outcomes and a weight ratio >= 1 are required")
    ordered = sorted(Fraction(value) for value in values)
    width = Fraction(ratio) - 1
    n = len(ordered)
    total = sum(ordered)
    means = []
    for prefix_size in range(n + 1):
        added = width * sum(ordered[:prefix_size])
        means.append((total + added) / (n + width * prefix_size))
        added = width * sum(ordered[n - prefix_size:])
        means.append((total + added) / (n + width * prefix_size))
    return min(means), max(means)


def majority_weight_breakpoint(values):
    """Largest finite relative weight ratio preserving at least one-half."""
    positive = sum(max(Fraction(value) - Fraction(1, 2), 0) for value in values)
    negative = sum(max(Fraction(1, 2) - Fraction(value), 0) for value in values)
    if not negative:
        return None
    return positive / negative


def missing_binary_bounds(short, total, missing):
    """Sharp share bounds under a cap on omitted eligible binary observations."""
    if not 0 <= short <= total or total <= 0 or missing < 0:
        raise ValueError("Invalid observed or omitted event count")
    return Fraction(short, total + missing), Fraction(short + missing, total + missing)


def score_interval_one_known(score, index_weight):
    """Bound the complete-score functional under bounded unknown indicators."""
    score, index_weight = Fraction(score), Fraction(index_weight)
    if not 0 <= score <= 4 or not 0 < index_weight <= 1:
        raise ValueError("Expected a score in [0,4] and a positive normalized weight")
    lower = 25 * index_weight * score
    return lower, lower + 100 * (1 - index_weight)
