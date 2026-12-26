"""Standalone recalculation of the attribution and shipping numbers in the two case studies.

Standard library only. It imports nothing from this project and reads the monthly and yearly tables, not the results.
Usage: python certificates/verify_attribution.py [repository folder]

1. Restrictor share W/N in two periods. Goods that would have to be the restrictor's under other labels for its true share not
   to have fallen: T = N1 W0/N0 - W1. Recomputed for every window in outputs/empirical/attribution_windows/windows.csv.
2. The largest part of Japan's direct magnet exports that can be the U.S. sintered line at a lag of one or two months, by maximum flow
   (the project uses an earliest-first rule), and the least part of the labelled arrivals that did not come directly.
The program checks arithmetic from the tables. It cannot tell whether the tables are right, or what any label means.
"""

import csv
import json
import sys
from collections import deque
from fractions import Fraction as Q
from pathlib import Path


class Refused(Exception):
    pass


def rows(root, path):
    with (Path(root) / path).open(newline="") as f:
        return list(csv.DictReader(f))


def close(found, printed, what):
    if printed == "" or abs(float(found) - float(printed)) > 1e-6 * max(1, abs(float(printed))):
        raise Refused(f"{what}: recalculated {float(found):.8g}, saved {printed}")


def month(k):                              # months counted from year 0
    return f"{k // 12}{k % 12 + 1:02d}"


def number(label):
    return int(label[:4]) * 12 + int(label[4:]) - 1


def flow(supply, demand, low, high):
    """Largest amount that can go from export months to arrival months with a lag in [low, high], by augmenting paths."""
    room = {}
    for m, v in supply.items():
        room["source", m] = v
        room[m, "source"] = Q(0)
        for lag in range(low, high + 1):
            to = "to" + month(number(m) + lag)
            if to[2:] in demand:
                room[m, to], room[to, m] = v, Q(0)
    for m, v in demand.items():
        room["to" + m, "sink"], room["sink", "to" + m] = v, Q(0)
    near = {}
    for a, b in room:
        near.setdefault(a, []).append(b)
    total = Q(0)
    while True:
        came, queue = {"source": None}, deque(["source"])
        while queue and "sink" not in came:
            a = queue.popleft()
            for b in near[a]:
                if b not in came and room[a, b] > 0:
                    came[b] = a
                    queue.append(b)
        if "sink" not in came:
            return total
        path, b = [], "sink"
        while came[b] is not None:
            path.append((came[b], b))
            b = came[b]
        push = min(room[e] for e in path)
        for a, b in path:
            room[a, b] -= push
            room[b, a] += push
        total += push


def windows(root):
    monthly = rows(root, "data/processed/monthly_magnet_trade/country_month.csv")
    totals = {r["year"]: Q(r["total_usd_million"]) for r in rows(root, "outputs/empirical/equipment_trade/concentration.csv")}
    machines = {(r["year"], r["origin"]): Q(r["imports_usd_million"]) for r in rows(root, "outputs/empirical/equipment_trade/china_imports_by_origin.csv")}
    names = {n: i + 1 for i, n in enumerate("January February March April May June July August September October November December".split())}
    out = []
    for r in rows(root, "outputs/empirical/attribution_windows/windows.csv"):
        labels = r["labels"].split(" and ")
        if r["channel"].startswith("magnets"):
            first, last = (names[x] for x in r["months"].split(" to "))
            def amount(year, origins=None):
                skip = {("Germany", "2024-04"), ("Germany", "2024-06")} if r["without_two_german_records"] == "True" else set()
                return sum((Q(x[r["unit"]]) for x in monthly if x["month"][:4] == year and first <= int(x["month"][5:]) <= last and (origins is None or x["country"] in origins) and (x["country"], x["month"]) not in skip), Q(0))
            holder = "China"
        else:
            def amount(year, origins=None):
                return totals[year] if origins is None else sum(machines.get((year, o), Q(0)) for o in origins)
            holder = "United States"
        N0, N1, W0, W1 = amount(r["before"]), amount(r["after"]), amount(r["before"], [holder]), amount(r["after"], [holder])
        need, L0, L1 = N1 * W0 / N0 - W1, amount(r["before"], labels), amount(r["after"], labels)
        where = f"{r['channel']}, {r['months']} {r['before']}/{r['after']}, {r['unit']}, {r['labels']}"
        close(100 * W0 / N0, r["share_before_percent"], where)
        close(100 * W1 / N1, r["share_after_percent"], where)
        close(need, r["amount_that_cancels"], where)
        close(need / (L1 - L0), r["part_of_the_labels_rise"], where)
        close(need / (N1 - W1), r["part_of_all_other_labels"], where)
        if (r["fall_survives_any_attribution_of_these_labels"] == "True") != (need > L1):
            raise Refused(where)
        # the rule itself: moving exactly `need` restores the old share, a little less does not
        if (W1 + need) / N1 != W0 / N0:
            raise Refused("rule")
        out.append((where, float(need / (L1 - L0))))
    return out


def shipping(root):
    exports = {r["month"]: Q(r["japan_exports_to_us_kg"]) for r in rows(root, "outputs/empirical/japan_exports/monthly.csv") if r["released_by_cutoff"] == "True"}
    arrivals = {r["month"].replace("-", ""): Q(r["mass_kg"]) for r in rows(root, "data/processed/monthly_magnet_trade/country_month.csv") if r["country"] == "Japan"}
    part = {}
    for r in rows(root, "outputs/empirical/attribution_windows/sintered_ceiling.csv"):
        low, high = int(r["lag_min_months"]), int(r["lag_max_months"])
        sent = [month(k) for k in range(number(r["first_export_month"]), number(r["last_export_month"]) + 1)]
        got = [month(k) for k in range(number(sent[0]) + low, number(sent[-1]) + high + 1)]
        most = flow({m: exports[m] for m in sent}, {m: arrivals[m] for m in got}, low, high) / sum(exports[m] for m in sent)
        close(most, r["largest_sintered_part_of_direct_exports"], f"ceiling {sent[0]}")
        part[low, sent[0], sent[-1]] = most
    out = []
    for r in rows(root, "outputs/empirical/attribution_windows/direct_shipments.csv"):
        start, end = {"August to December 2025": ("202508", "202512"), "August 2025 to January 2026": ("202508", "202601")}[r["arrivals"]]
        late = {month(k): arrivals[month(k)] for k in range(number(start), number(end) + 1)}
        sent = {month(k): exports[month(k)] for k in range(number(start) - 2, number(end))}
        ceiling = Q(1)
        if "June to November 2024" in r["assumption"]:
            ceiling = part[1, "202406", "202411"]
        elif "any six months" in r["assumption"]:
            ceiling = max(v for (low, first, last), v in part.items() if low == 1 and number(last) + 2 <= number("202507"))
        close(ceiling, r["sintered_part_at_most"], "ceiling used")
        most = min(flow(sent, late, 1, 2), ceiling * sum(sent.values()))
        left = sum(late.values()) - most
        close(left, r["not_direct_at_least_kg"], r["arrivals"])
        out.append((r["arrivals"], r["assumption"], float(100 * left / sum(late.values()))))
    return out


def main(root):
    result = dict(passed=True, windows=windows(root), not_direct_at_least_percent=shipping(root), not_recomputed=["the value-gap bound, which needs a linear program"])
    print(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    except Refused as why:
        print(json.dumps(dict(passed=False, refused=str(why))))
        raise SystemExit(1)
