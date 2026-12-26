"""How the attribution threshold depends on the period, the unit and the labels left open. All windows are reported.

For periods 0 and 1 let W be recorded under the restrictor's origin and N be all imports. If an amount A of the goods
under other labels in period 1 was really under the restrictor's control, its true share fell whenever A < T, with
T = N1 W0 / N0 - W1. Goods mislabelled in period 0 only raise the true earlier share, so the rule is safe against them.
"""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import run_lag_allocation as lots  # noqa: E402
from weaponized.rare_earths import lag_allocation as la  # noqa: E402

OUT = ROOT / "outputs/empirical/attribution_windows"
GERMAN_2024 = {("Germany", "2024-04"), ("Germany", "2024-06")}      # flagged earlier for implausible unit values


def rows(path):
    with (ROOT / path).open(newline="") as f:
        return list(csv.DictReader(f))


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{float(v):.8g}" if isinstance(v, (float, Q)) else v for k, v in r.items()} for r in table)


def compare(before, after, restrictor, labels):
    """`before` and `after` map origins to amounts. `labels` are the other origins that may hide the restrictor's goods."""
    N, W = [sum(x.values()) for x in (before, after)], [x[restrictor] for x in (before, after)]
    need = N[1] * W[0] / N[0] - W[1]
    rise = sum(after.get(o, Q(0)) - before.get(o, Q(0)) for o in labels)
    label = sum(after.get(o, Q(0)) for o in labels)
    other = N[1] - W[1]
    return dict(share_before_percent=100 * W[0] / N[0], share_after_percent=100 * W[1] / N[1], amount_that_cancels=need,
                part_of_the_labels_rise=need / rise if rise > 0 else "", part_of_the_labels_later_total=need / label,
                part_of_all_other_labels=need / other, fall_survives_any_attribution_of_these_labels=need > label, recorded_share_fell=need > 0,
                lowest_possible_change_points=-100 * other / N[1], highest_possible_change_points=100 * (1 - W[0] / N[0]))


def magnets(unit, months, skip=frozenset()):
    out = {}
    for r in MONTHLY:
        if r["month"] in months and (r["country"], r["month"]) not in skip:
            out[r["country"]] = out.get(r["country"], Q(0)) + Q(r[unit])
    return out


def span(year, first, last):
    return [f"{year}-{m:02d}" for m in range(first, last + 1)]


def least_value_gap(price, least_lag, side):
    """Smallest relative gap between free-on-board and customs values at which an impossible case becomes possible. Numerical.

    side "exports": every month's export value may be off by the gap. side "arrivals": every arrival's customs value may be.
    """
    cell, cents = lots.load(), 1e3
    first = la.index(lots.LATE[0]) - 2
    sent = [m for m in lots.SENT if la.index(m) >= first]
    line = {r["month"].replace("-", ""): (Q(r["mass_kg"]), Q(r["customs_value_usd"])) for r in MONTHLY if int(r["partner_code"]) == lots.JAPAN}
    heading = {m: cell["us_imports_from_japan", lots.JAPAN, m] for m in lots.LATE}
    exports = {("direct", m): cell["exports_magnets", lots.US, m] for m in sent} | {("onward", m): tuple(a + b for a, b in zip(*(cell["exports_magnets", c, m] for c in (lots.CANADA, lots.MEXICO)))) for m in sent}
    arrivals = {(m, "sintered"): line[m] for m in lots.LATE} | {(m, "other"): tuple(a - b for a, b in zip(heading[m], line[m])) for m in lots.LATE}
    arcs, A, b, E, c, _ = la.joint_system(exports, arrivals, least_lag, 2, price)
    n, value = 2 * len(arcs), [v for _, v in exports.values()]
    a, e, b, c = la.dense(A, n), la.dense(E, n), np.array(b, float), np.array(c, float)
    # The rows of A come in fours per export node: mass, value, high price of the rest, low price of the rest.
    slack = np.zeros(len(b))
    if side == "exports":
        for i, v in enumerate(value):
            slack[4 * i + 1] = slack[4 * i + 2] = slack[4 * i + 3] = -float(v)
    a = np.c_[a, slack]
    mass, worth = np.arange(0, len(c), 2), np.arange(1, len(c), 2)
    equal, right = np.c_[e, np.zeros(len(c))], c
    if side == "arrivals":
        a = np.vstack([a] + [np.c_[s * e[worth], -c[worth]] for s in (1, -1)])
        b = np.r_[b, c[worth], -c[worth]]
        equal, right = equal[mass], c[mass]
    found = linprog(np.r_[np.zeros(n), 1], A_ub=a / cents, b_ub=b / cents, A_eq=equal / cents, b_eq=right / cents, method="highs")
    if not found.success:
        raise ArithmeticError(found.message)
    return found.x[-1]


MONTHLY = rows("data/processed/monthly_magnet_trade/country_month.csv")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    table = []
    windows = [("August to December", span(2024, 8, 12), span(2025, 8, 12), "used in the main text, chosen after the step was seen"), ("January to July", span(2024, 1, 7), span(2026, 1, 7), "matched months"),
               ("January to July", span(2025, 1, 7), span(2026, 1, 7), "earlier period includes the first months of the rule"), ("January to December", span(2024, 1, 12), span(2025, 1, 12), "same calendar years as the machine record")]
    for name, a, b, note in windows:
        for unit in ("mass_kg", "customs_value_usd"):
            for skip in (frozenset(), GERMAN_2024):
                if skip and not any(m in a for _, m in skip):
                    continue
                table.append(dict(channel="magnets to the United States", months=name, before=a[0][:4], after=b[0][:4], unit=unit, labels="Japan", without_two_german_records=bool(skip), note=note)
                             | compare(magnets(unit, a, skip), magnets(unit, b), "China", ["Japan"]))
    total = {int(r["year"]): Q(r["total_usd_million"]) for r in rows("outputs/empirical/equipment_trade/concentration.csv")}
    named = {}
    for r in rows("outputs/empirical/equipment_trade/china_imports_by_origin.csv"):
        named.setdefault(int(r["year"]), {})[r["origin"]] = Q(r["imports_usd_million"])
    machines = {y: named[y] | {"all other origins": total[y] - sum(named[y].values())} for y in named}
    for y in range(2019, 2025):
        for labels in (["Malaysia"], ["Malaysia", "Singapore"]):
            note = {2021: "last full year before the rule", 2024: "used in the main text, fixed before the files were requested"}.get(y, "")
            table.append(dict(channel="machines to China", months="January to December", before=str(y), after="2025", unit="usd_million", labels=" and ".join(labels), without_two_german_records="", note=note)
                         | compare(machines[y], machines[2025], "United States", labels))
    write("windows", table)

    # Every run of whole months within the year, 2024 against 2025, so that no reader has to trust one choice.
    sweep = []
    for unit in ("mass_kg", "customs_value_usd"):
        for skip in (frozenset(), GERMAN_2024):
            for a in range(1, 13):
                for b in range(a, 13):
                    c = compare(magnets(unit, span(2024, a, b), skip), magnets(unit, span(2025, a, b)), "China", ["Japan"])
                    sweep.append(dict(unit=unit, without_two_german_records=bool(skip), first_month=a, last_month=b, recorded_share_change_points=c["share_after_percent"] - c["share_before_percent"], recorded_share_fell=c["recorded_share_fell"],
                                      part_of_the_labels_rise=c["part_of_the_labels_rise"] if c["recorded_share_fell"] else ""))
    write("month_runs", sweep)
    counts = {}
    for unit in ("mass_kg", "customs_value_usd"):
        for skip in (False, True):
            runs = [r for r in sweep if r["unit"] == unit and r["without_two_german_records"] == skip]
            fell = [r for r in runs if r["recorded_share_fell"]]
            known = [float(r["part_of_the_labels_rise"]) for r in fell if r["part_of_the_labels_rise"] != ""]
            counts[f"{unit}{', without two German records' if skip else ''}"] = dict(runs=len(runs), share_fell=len(fell), label_rose_too=len(known), threshold_least=min(known), threshold_largest=max(known), threshold_between_half_and_three_quarters=sum(.5 <= x <= .75 for x in known), label_alone_cannot_undo=sum(x > 1 for x in known) + len(fell) - len(known))
    odd = {k: compare(magnets("mass_kg", span(2024, a, 12), s), magnets("mass_kg", span(2025, a, 12)), "China", ["Japan"])["part_of_the_labels_rise"] for k, a, s in (("without the Japanese record of August 2024", 8, {("Japan", "2024-08")}), ("September to December", 9, frozenset()))}

    # Shipping. Only months whose Japanese file was released by the cutoff can be used.
    month = {r["month"]: r for r in rows("outputs/empirical/japan_exports/monthly.csv")}
    sent = {m: Q(r["japan_exports_to_us_kg"]) for m, r in month.items() if r["released_by_cutoff"] == "True"}
    line = {r["month"].replace("-", ""): Q(r["mass_kg"]) for r in MONTHLY if r["country"] == "Japan"}

    def covered(exports, arrivals, lo, hi):
        return sum(la.earliest_first(exports, arrivals, lo, hi)[0].values())
    ceiling = []
    for lo, hi in ((1, 2), (0, 2)):
        for n in range(la.index("202401"), la.index("202506") + 1):
            ex = [la.label(n + k) for k in range(6)]
            ar = [la.label(k) for k in range(n + lo, n + 5 + hi + 1)]
            if all(m in sent for m in ex) and all(m in line for m in ar):
                most = covered({m: sent[m] for m in ex}, {m: line[m] for m in ar}, lo, hi) / sum(sent[m] for m in ex)
                ceiling.append(dict(lag_min_months=lo, lag_max_months=hi, first_export_month=ex[0], last_export_month=ex[-1], last_arrival_month=ar[-1], largest_sintered_part_of_direct_exports=most, ends_before_the_step=ar[-1] <= "202507"))
    write("sintered_ceiling", ceiling)
    early = max((r for r in ceiling if r["lag_min_months"] == 1 and r["ends_before_the_step"]), key=lambda r: r["largest_sintered_part_of_direct_exports"])
    same = next(r for r in ceiling if r["lag_min_months"] == 1 and r["first_export_month"] == "202406")
    direct = []
    for name, ar in (("August to December 2025", [f"2025{m:02d}" for m in range(8, 13)]), ("August 2025 to January 2026", [f"2025{m:02d}" for m in range(8, 13)] + ["202601"])):
        ex = {m: sent[m] for m in (la.label(n) for n in range(la.index(ar[0]) - 2, la.index(ar[-1]))) }
        need, reach = sum(line[m] for m in ar), covered(ex, {m: line[m] for m in ar}, 1, 2)
        for rule, part in (("no limit on the product mix", Q(1)), ("mix no higher than June to November 2024 allows", same["largest_sintered_part_of_direct_exports"]), ("mix no higher than any six months before the step allow", early["largest_sintered_part_of_direct_exports"])):
            most = min(reach, part * sum(ex.values()))
            direct.append(dict(arrivals=name, assumption=rule, sintered_part_at_most=part, labelled_japanese_kg=need, direct_exports_kg=sum(ex.values()), direct_at_most_kg=most, not_direct_at_least_kg=need - most, not_direct_at_least_percent=100 * (need - most) / need))
    write("direct_shipments", direct)

    gaps = [dict(unit_value_low_usd_per_kg=lo, unit_value_high_usd_per_kg=hi, shipping=name, arrivals="August to December 2025", value_allowed_to_move=side, least_gap_percent=100 * least_value_gap((lo, hi), lag, side))
            for (lo, hi), name, lag in (((10, 175), "both routes one or two months", dict(direct=1, onward=1)), ((20, 100), "direct zero to two, onward one or two", dict(direct=0, onward=1))) for side in ("exports", "arrivals")]
    write("value_gap", gaps)

    pick = lambda **k: next(r for r in table if all(r[a] == b for a, b in k.items()))
    late, value = pick(months="August to December", unit="mass_kg"), pick(months="January to July", before="2024", unit="customs_value_usd", without_two_german_records=False)
    before_rule, year = pick(before="2021", labels="Malaysia"), pick(before="2024", labels="Malaysia")
    main_windows = [r for r in table if r["recorded_share_fell"] and not r["without_two_german_records"] and r["labels"] in ("Japan", "Malaysia") and r["before"] in ("2021", "2024", "2025")]
    result = dict(classification="retrospective_partial_identification", passed=True, exploratory=True, registered_before_data=False, control_observed=False, mislabelling_shown=False, policy_effect_identified=False,
                  found_by="internal AI audit of commit b57db04, recomputed by the lead", single_label_threshold=dict(magnets_late_2025_mass=float(late["part_of_the_labels_rise"]), magnets_january_july_value=float(value["part_of_the_labels_rise"]),
                  machines_from_2024=float(year["part_of_the_labels_rise"]), machines_from_2021=float(before_rule["part_of_the_labels_rise"])),
                  malaysian_label_alone_can_undo_the_fall_since_2021=not before_rule["fall_survives_any_attribution_of_these_labels"],
                  part_of_all_other_labels_that_cancels=[float(min(r["part_of_all_other_labels"] for r in main_windows)), float(max(r["part_of_all_other_labels"] for r in main_windows))],
                  month_runs_2024_to_2025=counts, late_2025_threshold_by_mass_if={k: float(v) for k, v in odd.items()},
                  sintered_part_like_for_like_2024=float(same["largest_sintered_part_of_direct_exports"]), sintered_part_highest_before_the_step=float(early["largest_sintered_part_of_direct_exports"]),
                  least_value_gap_percent=[min(r["least_gap_percent"] for r in gaps), max(r["least_gap_percent"] for r in gaps)])
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in table + direct:
        print([v if isinstance(v, (str, bool)) else round(float(v), 4) for k, v in r.items() if k not in ("note",)])


if __name__ == "__main__":
    main()
