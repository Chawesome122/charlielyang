"""China-destination ASML system sales and separately normalized comparisons."""

import csv
from datetime import date, timedelta
from fractions import Fraction as F
from itertools import combinations
import json
from pathlib import Path

from weaponized.semiconductors.china_sales import (
    add, align, breakeven_error, change, china_total, direction, ordering, retention,
)
from weaponized.semiconductors.longitudinal import intersection

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/china_system_sales"
ERRORS = (F(1, 2), F(1), F(2))
DEFINITIONS = ("china_total_system_sales", "china_arfi_euv_intersection")
TREATMENTS = ("own_reporting_periods", None, 1, 2, 4, 8)
# FY2025 Form 20-F geographic table: total net sales to China, EUR millions.
# These include installed-base sales, so they bound system sales from above.
ANNUAL_TOTAL_NET_SALES = {2023: "7251.8", 2024: "10195.1", 2025: "9519.7"}
ANNUAL_SOURCE = "03028b86994ff3b86cbed123764ff8b0a16cbccba4100419a3e6b7b7c3fd890f"


def read(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def show(v):
    if isinstance(v, F):
        return f"{float(v):.9g}"
    return "" if v is None else v


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: show(v) for k, v in r.items()} for r in rows)


def interval(row, definition, error):
    args = row["total_eur_m"], row["half_step_eur_m"], row["china_pct"]
    if definition == DEFINITIONS[0]:
        return china_total(*args, error)
    # The original routine uses Decimal; all inputs here have finite decimals.
    lo, hi = intersection(*args, (row["arfi_pct"], row["euv_pct"]), error=f"{float(error):g}" if error.denominator in (1, 2) else str(float(error)))
    return F(lo), F(hi)


def exact_intersection(row, error):
    """Rational version for continuous break-even search, equal at registered radii."""
    t, h, c, a, e = (F(row[k]) for k in ("total_eur_m", "half_step_eur_m", "china_pct", "arfi_pct", "euv_pct"))
    low = max(F(0), c - error + max(F(0), a - error) + max(F(0), e - error) - 100)
    return (t - h) * low / 100, (t + h) * min(c + error, a + e + 2 * error, F(100)) / 100


def supports(rows, error):
    result = {d: {r["quarter"]: interval(r, d, error) for r in rows} for d in DEFINITIONS}
    for r in rows:
        if result[DEFINITIONS[1]][r["quarter"]] != exact_intersection(r, error):
            raise ArithmeticError("Two implementations of the joint interval disagree")
        joint, total = (result[d][r["quarter"]] for d in reversed(DEFINITIONS))
        if joint[1] > total[1] or joint[0] > total[0]:
            raise ArithmeticError("The narrower category exceeds the China total")
    return result


def level_rows(rows, sup):
    out = []
    for r in rows:
        q = r["quarter"]
        item = dict(quarter=q, period_end=r["period_end"], info_public_date=r["info_public_date"], amount_label=r["amount_label"],
                    total_eur_m=r["total_eur_m"], china_pct=r["china_pct"])
        for d, short in zip(DEFINITIONS, ("china_total", "arfi_euv")):
            for e in ERRORS:
                lo, hi = sup[e][d][q]
                item |= {f"{short}_lower_r{float(e):g}": lo, f"{short}_upper_r{float(e):g}": hi}
        out.append(item | dict(source_sha256=r["source_sha256"]))
    return out


def pair_rows(rows, sup):
    out = []
    labels = {r["quarter"]: r["amount_label"] for r in rows}
    order = [r["quarter"] for r in rows]
    for a, b in combinations(order, 2):
        for d in DEFINITIONS:
            for e in ERRORS:
                delta = change(sup[e][d][a], sup[e][d][b])
                ret = retention(sup[e][d][a], sup[e][d][b])
                out.append(dict(definition=d, error_points=e, before=a, after=b, distance_quarters=order.index(b) - order.index(a),
                                same_quarter=a[-2:] == b[-2:], common_amount_label="net system sales" in (labels[a].lower(),) and labels[a] == labels[b],
                                change_lower_eur_m=delta[0], change_upper_eur_m=delta[1],
                                retention_lower=ret[0], retention_upper=ret[1], direction=direction(delta)))
    return out


def summarize_pairs(pairs):
    out = []
    for d in DEFINITIONS:
        for e in ERRORS:
            for name, use in (("all_18_quarters", lambda r: True), ("15_common_label_quarters", lambda r: r["common_amount_label"]),
                              ("one_year_same_quarter_common_label", lambda r: r["common_amount_label"] and r["distance_quarters"] == 4),
                              ("two_year_same_quarter_common_label", lambda r: r["common_amount_label"] and r["distance_quarters"] == 8),
                              ("ending_2026Q2_common_label", lambda r: r["common_amount_label"] and r["after"] == "2026Q2"),
                              ("ending_2025Q4_common_label", lambda r: r["common_amount_label"] and r["after"] == "2025Q4"),
                              ("ending_2026Q1_common_label", lambda r: r["common_amount_label"] and r["after"] == "2026Q1")):
                g = [r for r in pairs if r["definition"] == d and r["error_points"] == e and use(r)]
                out.append(dict(definition=d, error_points=e, comparison_set=name, pairs=len(g),
                                **{k: sum(r["direction"] == k for r in g) for k in ("increase", "decrease", "unresolved")}))
    return out


def rolling_rows(rows, sup):
    q = [r["quarter"] for r in rows]
    out = []
    for d in DEFINITIONS:
        for e in ERRORS:
            sums = [(q[i - 3], q[i], add(sup[e][d][x] for x in q[i - 3:i + 1])) for i in range(3, len(q))]
            for j, (a, b, v) in enumerate(sums):
                item = dict(definition=d, error_points=e, first_quarter=a, last_quarter=b, lower_eur_m=v[0], upper_eur_m=v[1])
                prior = sums[j - 4][2] if j >= 4 else None
                delta = change(prior, v) if prior else (None, None)
                out.append(item | dict(yoy_change_lower_eur_m=delta[0], yoy_change_upper_eur_m=delta[1],
                                       yoy_direction=direction(delta) if prior else ""))
    return out


def peaks(rows, sup):
    out = []
    for d in DEFINITIONS:
        for e in ERRORS:
            s = sup[e][d]
            top = max(v[0] for v in s.values())
            possible = [q for q, v in s.items() if v[1] >= top]
            out.append(dict(definition=d, error_points=e, quarters_that_could_be_peak=";".join(possible),
                            peak_quarter_unique=len(possible) == 1))
    return out


def annual_check(sup):
    out = []
    for year, printed in ANNUAL_TOTAL_NET_SALES.items():
        lo, hi = add(sup[F(1, 2)][DEFINITIONS[0]][f"{year}Q{i}"] for i in range(1, 5))
        if lo > F(printed):
            raise ArithmeticError("Quarterly system-sales floor exceeds the annual total that contains it")
        out.append(dict(year=year, china_system_sales_lower_eur_m=lo, china_system_sales_upper_eur_m=hi,
                        annual_china_total_net_sales_eur_m=F(printed), implied_other_china_sales_lower_eur_m=F(printed) - hi,
                        implied_other_china_sales_upper_eur_m=F(printed) - lo, annual_source_sha256=ANNUAL_SOURCE,
                        annual_total_includes_installed_base_sales=True))
    return out


def periods(rows):
    return {b["quarter"]: (date.fromisoformat(a["period_end"]) + timedelta(days=1), date.fromisoformat(b["period_end"]))
            for a, b in zip(rows, rows[1:])}


def magnet_support(calendar, monthly, period, quarters, cap, field):
    if cap == "own_reporting_periods":
        return (sum(F(calendar[q][field]) for q in quarters),) * 2
    months = [(date.fromisoformat(r["month_start"]), date.fromisoformat(r["month_end"]), r[field]) for r in monthly]
    return align(months, period[quarters[0]][0], period[quarters[-1]][1], cap)


def orderings(rows, sup):
    calendar = {r["quarter"]: r for r in read("data/processed/monthly_magnet_trade/quarterly_rollups.csv") if r["quarter_complete"] == "True"}
    monthly = read("data/processed/monthly_magnet_trade/monthly_rollups.csv")
    period = periods(rows)
    q = [x for x in (r["quarter"] for r in rows) if x in calendar]
    if len(q) != 10:
        raise ValueError("Unexpected common support")
    comparisons = [("same_quarter" if a[-2:] == b[-2:] else "different_quarter", (a,), (b,)) for a, b in combinations(q, 2)]
    windows = [tuple(q[i:i + 4]) for i in range(len(q) - 3)]
    comparisons += [("four_quarter_total", a, b) for a, b in combinations(windows, 2)]
    cache, out = {}, []
    for kind, a, b in comparisons:
        for field in ("china_mass_kg", "china_customs_value_usd"):
            for cap in TREATMENTS:
                for w in (a, b):
                    if (w, cap, field) not in cache:
                        cache[w, cap, field] = magnet_support(calendar, monthly, period, w, cap, field)
                magnet = retention(cache[a, cap, field], cache[b, cap, field])
                for d in DEFINITIONS:
                    for e in ERRORS:
                        equipment = retention(add(sup[e][d][x] for x in a), add(sup[e][d][x] for x in b))
                        out.append(dict(comparison=kind, before="-".join(sorted({a[0], a[-1]})), after="-".join(sorted({b[0], b[-1]})),
                                        magnet_measure=field, equipment_definition=d, error_points=e,
                                        daily_peak_multiple="unrestricted" if cap is None else cap,
                                        equipment_retention_lower=equipment[0], equipment_retention_upper=equipment[1],
                                        magnet_retention_lower=magnet[0], magnet_retention_upper=magnet[1],
                                        weight_growth_threshold=magnet[0] / equipment[1] if equipment[1] else None,
                                        ordering=ordering(equipment, magnet), national_or_policy_ranking=False))
    return out, cache


def summarize_orderings(rows):
    keys = sorted({(r["comparison"], r["magnet_measure"], r["equipment_definition"], r["error_points"], str(r["daily_peak_multiple"])) for r in rows})
    out = []
    for key in keys:
        g = [r for r in rows if (r["comparison"], r["magnet_measure"], r["equipment_definition"], r["error_points"], str(r["daily_peak_multiple"])) == key]
        out.append(dict(zip(("comparison", "magnet_measure", "equipment_definition", "error_points", "daily_peak_multiple"), key))
                   | dict(pairs=len(g), **{k: sum(r["ordering"] == k for r in g) for k in ("equipment_lower", "magnet_lower", "unresolved")}))
    return out


def thresholds(rows, cache):
    """Rounding radius at which each named 2024Q2-2026Q2 statement fails."""
    r = {x["quarter"]: x for x in rows}

    def support(d, q, e):
        if d == DEFINITIONS[0]:
            return china_total(r[q]["total_eur_m"], r[q]["half_step_eur_m"], r[q]["china_pct"], e)
        return exact_intersection(r[q], e)

    out = []
    for d in DEFINITIONS:
        falls = breakeven_error(lambda e: direction(change(support(d, "2024Q2", e), support(d, "2026Q2", e))) == "decrease")
        out.append(dict(definition=d, statement="sales fell 2024Q2 to 2026Q2", date_treatment="", breakeven_error_points=falls))
        for cap in TREATMENTS:
            magnet = retention(cache[("2024Q2",), cap, "china_mass_kg"], cache[("2026Q2",), cap, "china_mass_kg"])
            limit = breakeven_error(lambda e: ordering(retention(support(d, "2024Q2", e), support(d, "2026Q2", e)), magnet) == "equipment_lower")
            out.append(dict(definition=d, statement="equipment margin retained less than China magnet mass",
                            date_treatment="unrestricted" if cap is None else cap, breakeven_error_points=limit))
    return out


def figure(rows, sup, order):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, blue, orange, aqua = "#191919", "#666666", "#257de0", "#f47230", "#00b894"
    plt.rcParams.update({"font.size": 9, "text.color": ink, "axes.labelcolor": muted, "xtick.color": muted, "ytick.color": muted})
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.9), gridspec_kw={"width_ratios": [1.35, 1]})
    q = [r["quarter"] for r in rows]
    for d, color, label, shift in ((DEFINITIONS[0], blue, "All system sales to China", -.13), (DEFINITIONS[1], orange, "ArFi and EUV sales to China", .13)):
        for i, x in enumerate(q):
            lo, hi = (float(v) / 1000 for v in sup[F(1, 2)][d][x])
            a.plot([i + shift] * 2, [lo, hi], color=color, lw=4, solid_capstyle="butt", label=label if not i else None)
    a.set_xticks(range(1, len(q), 4), [q[i] for i in range(1, len(q), 4)])
    a.set(ylim=(0, 3), ylabel="EUR billion per quarter", xlim=(-.7, len(q) - .3))
    a.legend(frameon=False, fontsize=8.3, loc="upper left")
    a.set_title("A   Range allowed by the printed margins", loc="left", fontsize=10, weight="bold", color=ink)
    pick = lambda d, cap: next(r for r in order if (r["before"], r["after"], r["magnet_measure"], r["equipment_definition"], r["error_points"], r["daily_peak_multiple"])
                               == ("2024Q2", "2026Q2", "china_mass_kg", d, F(1, 2), cap))
    lines = [("All China system sales", pick(DEFINITIONS[0], 2), "equipment", blue), ("ArFi and EUV sales", pick(DEFINITIONS[1], 2), "equipment", orange),
             ("Magnets, own calendar", pick(DEFINITIONS[0], "own_reporting_periods"), "magnet", aqua),
             ("Magnets, dates matched, cap 2×", pick(DEFINITIONS[0], 2), "magnet", aqua),
             ("Magnets, dates matched, cap 8×", pick(DEFINITIONS[0], 8), "magnet", aqua),
             ("Magnets, dates matched, no cap", pick(DEFINITIONS[0], "unrestricted"), "magnet", aqua)]
    for i, (text, r, kind, color) in enumerate(lines):
        lo, hi = (100 * float(r[f"{kind}_retention_{k}"]) for k in ("lower", "upper"))
        b.plot([lo, hi], [-i, -i], color=color, lw=3, marker="o", ms=5, mec="white", mew=.8)
        b.text(-4, -i, text, ha="right", va="center", fontsize=8.5)
    b.axvline(100 * float(lines[0][1]["equipment_retention_upper"]), color=muted, lw=.8, ls=":")
    b.set(yticks=[], xlim=(0, 120), ylim=(-5.6, .6), xlabel="2026Q2 as % of 2024Q2")
    b.set_title("B   Each flow relative to its own baseline", loc="right", fontsize=10, weight="bold", color=ink)
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
    a.grid(axis="y", color="#e6e6e6", lw=.7)
    b.grid(axis="x", color="#e6e6e6", lw=.7)
    fig.subplots_adjust(left=.06, right=.985, bottom=.14, top=.9, wspace=.62)
    fig.savefig(OUT / "china_sales_and_retention.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = read("data/processed/semiconductor_longitudinal/quarterly_bounds.csv")
    if len(rows) != 18 or any(r["info_public_date"] > "2026-10-11" for r in rows):
        raise ValueError("Unexpected issuer panel")
    sup = {e: supports(rows, e) for e in ERRORS}
    pairs = pair_rows(rows, sup)
    order, cache = orderings(rows, sup)
    limits = thresholds(rows, cache)
    for name, data in (("quarterly_intervals", level_rows(rows, sup)), ("pairwise_changes", pairs), ("pairwise_summary", summarize_pairs(pairs)),
                       ("rolling_four_quarters", rolling_rows(rows, sup)), ("peak_quarters", peaks(rows, sup)), ("annual_containment", annual_check(sup)),
                       ("relative_retention", order), ("relative_retention_summary", summarize_orderings(order)), ("breakeven_errors", limits)):
        write(name, data)
    figure(rows, sup, order)
    result = dict(passed=True, quarters=len(rows), pairwise_rows=len(pairs), relative_rows=len(order),
                  controlled_tools_identified=False, installed_access_identified=False, domestic_capability_identified=False,
                  adaptation_identified=False, causal_effect_identified=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
