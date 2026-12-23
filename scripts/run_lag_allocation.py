"""Test which mixed shipping times are compatible with the recorded totals of Japanese-origin magnets.

Mass alone, then mass and value together. Every result is a statement about totals. None is a route.
"""

import csv
import json
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

from weaponized.rare_earths import lag_allocation as la

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/lag_allocation"
US, CANADA, MEXICO, JAPAN = 842, 124, 484, 392
YEAR = [f"2025{m:02d}" for m in range(1, 13)]
LATE = YEAR[7:]
SENT = ["202411", "202412"] + YEAR


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{float(v):.10g}" if isinstance(v, (float, Q)) else v for k, v in r.items()} for r in table)


def load():
    """(kg, USD) by month from the archived files, as printed decimals. A missing cell is a reported zero in these files."""
    out = {}
    listed = [r for name in ("japan_magnet_trade", "us_magnet_mirror") for r in json.loads((ROOT / f"metadata/{name}_sources.json").read_text())]
    for r in listed:
        if r["series"] not in ("exports_magnets", "us_imports_from_japan") or r["period"] not in SENT:
            continue
        data = (ROOT / r["archive_path"]).read_bytes()
        if sha256(data).hexdigest() != r["sha256"]:
            raise ValueError(f"Changed source {r['source_id']}")
        if r["last_released"] > "2026-10-11":
            raise ValueError("a file released after the cutoff")
        rows = json.loads(data, parse_float=Q)["data"]
        for partner in (US, CANADA, MEXICO) if r["series"] == "exports_magnets" else (JAPAN,):
            hit = {(x["netWgt"], x["fobvalue"] if x["fobvalue"] is not None else x["primaryValue"]) for x in rows
                   if x["partnerCode"] == partner and x["cmdCode"] == "850511" and x["partner2Code"] == 0 and x["motCode"] == 0 and x["customsCode"] == "C00"}
            if len(hit) > 1:
                raise ValueError("more than one total")
            out[r["series"], partner, r["period"]] = tuple(Q(v or 0) for v in hit.pop()) if hit else (Q(0), Q(0))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cell = load()
    direct = {m: cell["exports_magnets", US, m] for m in SENT}
    onward = {m: tuple(a + b for a, b in zip(cell["exports_magnets", CANADA, m], cell["exports_magnets", MEXICO, m])) for m in SENT}
    heading = {m: cell["us_imports_from_japan", JAPAN, m] for m in YEAR}
    with (ROOT / "data/processed/monthly_magnet_trade/country_month.csv").open() as f:
        line = {r["month"].replace("-", ""): (Q(r["mass_kg"]), Q(r["customs_value_usd"])) for r in csv.DictReader(f) if int(r["partner_code"]) == JAPAN}
    line = {m: line[m] for m in YEAR}
    # The committed monthly table must show the same numbers
    with (ROOT / "outputs/empirical/japan_exports/monthly.csv").open() as f:
        for r in csv.DictReader(f):
            if r["month"] in SENT and abs(Q(r["japan_exports_to_us_kg"]) - direct[r["month"]][0]) > Q(1, 1000):
                raise ValueError("the monthly table disagrees with the source")

    coverage, arcs = [], []
    for lo, hi in ((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2)):
        flows, short = la.earliest_first({m: v[0] for m, v in direct.items()}, {m: line[m][0] for m in LATE}, lo, hi)
        missing = sum(short.values())
        coverage.append(dict(lag_min_months=lo, lag_max_months=hi, same_lag_for_all_lots=lo == hi, sintered_line_kg=sum(line[m][0] for m in LATE), covered_kg=sum(flows.values()),
                             uncovered_kg=missing, covers_the_line=missing == 0))
        if (lo, hi) == (1, 2):
            arcs += [dict(example="sintered line, August to December 2025", route="direct", exported=s, arrived=d, line="sintered", kg=v) for (s, d), v in sorted(flows.items(), key=lambda x: (x[0][1], x[0][0]))]
            used = {s: sum(v for (t, _), v in flows.items() if t == s) for s in direct}
            share = sum(used.values()) / sum(direct[s][0] for s in direct if used[s])
    write("coverage", coverage)

    grams = lambda table: {m: int(v[0] * 1000) if (v[0] * 1000).denominator == 1 else None for m, v in table.items()}
    tables = [grams(t) for t in (direct, onward, line, heading)]
    if any(v is None for t in tables for v in t.values()):
        raise ValueError("a weight is finer than a gram")
    whole = la.whole_heading(*tables, 1, 2)
    arcs += [dict(example="whole heading, every month of 2025", route=r, exported=s, arrived=d, line=k, kg=Q(v, 1000)) for (r, s, d, k), v in sorted(whole.items(), key=lambda x: (x[0][2], x[0]))]
    write("allocations", arcs)

    joint = []
    for price in ((10, 175), (20, 100)):
        for name, least in (("both routes one or two months", dict(direct=1, onward=1)), ("direct one or two, onward two", dict(direct=1, onward=2)), ("direct zero to two, onward one or two", dict(direct=0, onward=1))):
            for span, months in (("January to December", YEAR), ("August to December", LATE)):
                first = la.index(months[0])
                sent = [m for m in SENT if la.index(m) >= first - 2]
                exports = {("direct", m): direct[m] for m in sent} | {("onward", m): onward[m] for m in sent}
                arrivals = {(m, "sintered"): line[m] for m in months} | {(m, "other"): tuple(a - b for a, b in zip(heading[m], line[m])) for m in months}
                status, gap = la.joint_status(la.joint_system(exports, arrivals, least, 2, price))
                joint.append(dict(unit_value_low_usd_per_kg=price[0], unit_value_high_usd_per_kg=price[1], shipping=name, arrivals=span, status=status))
                print(joint[-1], None if gap is None else float(gap))
    write("mass_and_value", joint)

    result = dict(classification="empirical_feasibility_of_totals", passed=True, information_cutoff="2026-10-11", window_chosen_after_seeing_the_step=True,
                  one_common_lag_covers_the_line=any(r["covers_the_line"] for r in coverage if r["same_lag_for_all_lots"]), mixed_lags_of_one_and_two_months_cover_the_line=next(r["covers_the_line"] for r in coverage if (r["lag_min_months"], r["lag_max_months"]) == (1, 2)),
                  part_of_the_exports_used_that_must_be_sintered=float(share), whole_heading_2025_covered=whole is not None,
                  onward_kg_at_least=sum(v for a, v in whole.items() if a[0] == "onward") / 1000, joint_mass_and_value_cases=len(joint), joint_cases_feasible=sum(r["status"] == "feasible" for r in joint),
                  joint_cases_certified_infeasible=sum(r["status"] == "infeasible, certified" for r in joint), found_by="independent AI referee, review of commit 78773f8",
                  actual_route_identified=False, displacement_modelled=False, stocks_before_the_window_modelled=False, misdeclaration_shown=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in coverage + arcs[:12]:
        print([str(v) if not isinstance(v, Q) else float(v) for v in r.values()])


if __name__ == "__main__":
    main()
