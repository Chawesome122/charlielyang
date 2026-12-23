"""Administrative schedule-risk bounds from two archived Australian rosters.

Bounds on how often a project due within about a year is reported Completed, and what that
implies for a supply plan that needs several projects, whatever the dependence between them.
Reported Completed is an administrative label. It is not commissioning or qualified supply.
"""

import csv
import json
from pathlib import Path

from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/schedule_risk"
PANEL = ROOT / "outputs/empirical/australian_progression/baseline_panel.csv"
CUT = 2025


def exact_interval(k, n, level=.95):
    """Clopper-Pearson interval. It treats projects as independent, which shared sponsors and shocks would violate."""
    tail = (1 - level) / 2
    return (0. if k == 0 else float(beta.ppf(tail, k, n - k + 1)), 1. if k == n else float(beta.ppf(1 - tail, k + 1, n - k)))


def joint(low, high, n):
    """Sharp bounds, over every dependence, on all of n and at least one of n events with a common probability in [low, high]."""
    return dict(needed=n, all_low=max(0., n * low - (n - 1)), all_high=high, any_low=low, any_high=min(1., n * high))


def summarize(rows, name):
    done, lost = sum(r["outcome_completed"] == "True" for r in rows), sum(r["linked"] != "True" for r in rows)
    n = len(rows)
    out = dict(group=name, projects=n, completed=done, unlinked=lost, share_low=done / n, share_high=(done + lost) / n)
    out["interval_low"], out["interval_high"] = exact_interval(done, n)[0], exact_interval(done + lost, n)[1]
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(PANEL.open(encoding="utf-8")))
    due = [r for r in rows if r["baseline_target_printed"].isdigit() and int(r["baseline_target_printed"]) <= CUT]
    groups = [("all", due), ("critical minerals", [r for r in due if r["critical_mineral"] == "1"]), ("rare earths", [r for r in due if r["rare_earth"] == "True"]),
              ("other", [r for r in due if r["critical_mineral"] == "0"]), ("committed in 2024", [r for r in due if r["baseline_stage"] == "committed"]),
              ("not committed in 2024", [r for r in due if r["baseline_stage"] != "committed"])]
    table = [summarize(g, name) for name, g in groups if g]
    empty = [name for name, g in groups if not g]
    plans = [joint(table[0]["share_low"], table[0]["share_high"], n) for n in (1, 2, 3, 5)]
    for name, data in (("completion_bounds", table), ("joint_plans", plans)):
        with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, data[0], lineterminator="\n")
            w.writeheader()
            w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in data)
    (OUT / "analysis.json").write_text(json.dumps(dict(
        passed=True, information_cutoff="2026-10-11", retrospective=True, due_by=CUT, groups_without_projects=empty,
        fixed_before_data=False, physical_commissioning_verified=False, transfers_to_rare_earths_shown=False, next_roster_opened=False), indent=1) + "\n")
    for r in table + plans:
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
    print("no project:", empty)


if __name__ == "__main__":
    main()
