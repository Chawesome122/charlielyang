"""Read both trade records on one construction: what relabelling and what demand would explain them."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
MEASURED, MODEL = ROOT / "outputs/empirical/two_channels", ROOT / "outputs/scenario/flow_equivalence"


def rows(path):
    with (ROOT / path).open(newline="") as f:
        return list(csv.DictReader(f))


def write(path, table):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: round(v, 6) if isinstance(v, float) else v for k, v in r.items()} for r in table)


def threshold(original, rise, total):
    """Part of the rise that must belong to the original controller for its share of the total not to have changed."""
    return (total[1] * original[0] / total[0] - original[1]) / rise


def mean_dependence(growth, depreciation, speed, response, restriction, start, onset, window, first, step=1 / 480):
    """Average of 1 - r over a window, for capability starting at `start` at time `first` and a restriction from `onset`."""
    def slope(t, r):
        s = restriction * (1 - np.exp(-speed * max(t - onset, 0.)))
        return growth * (1 - r) * np.exp(response * s) - depreciation * r
    n = round((window[1] - first) / step)
    h = (window[1] - first) / n
    r, t, area, length = start, first, 0., 0.
    for i in range(n):
        a = slope(t, r)
        b = slope(t + h / 2, r + h * a / 2)
        c = slope(t + h / 2, r + h * b / 2)
        d = slope(t + h, r + h * c)
        after = r + h * (a + 2 * b + 2 * c + d) / 6
        if t + h / 2 > window[0]:
            area += h * (1 - (r + after) / 2)
            length += h
        r, t = after, first + (i + 1) * h
    return area / length


def main():
    for folder in (MEASURED, MODEL):
        folder.mkdir(parents=True, exist_ok=True)
    plan = yaml.safe_load((ROOT / "configs/claude_integration.yaml").read_text())
    base = yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"]

    late = next(r for r in rows("outputs/empirical/japan_attribution/thresholds.csv") if r["window"] == plan["attribution"]["magnets"]["window"] and r["lag_months"] == "0")
    jan = {r["year"]: r for r in rows("outputs/empirical/magnet_diversification/january_july_levels.csv") if (r["variant"], r["measure"]) == ("all_origins", "mass_kg")}
    imports = {(int(r["year"]), r["origin"]): float(r["imports_usd_million"]) for r in rows("outputs/empirical/equipment_trade/china_imports_by_origin.csv")}
    totals = {int(r["year"]): float(r["total_usd_million"]) for r in rows("outputs/empirical/equipment_trade/concentration.csv")}

    japan = [float(late[f"us_line_{k}_t"]) for k in ("before", "after")]
    share = [float(late[f"china_share_{k}"]) for k in ("before", "after")]
    monthly = rows("data/processed/monthly_magnet_trade/country_month.csv")
    magnets = [sum(float(r["mass_kg"]) for r in monthly if f"{y}-08" <= r["month"] <= f"{y}-12") / 1e3 for y in (2024, 2025)]
    y0, y1 = plan["attribution"]["machines"]["years"]
    us, malaysia, machines = ([d[y] for y in (y0, y1)] for d in ({y: imports[y, "United States"] for y in totals}, {y: imports[y, "Malaysia"] for y in totals}, totals))
    cancel = {"magnets": float(late["share_of_added_flow_needed"]), "machines": threshold(us, malaysia[1] - malaysia[0], machines)}
    # The change in the original controller's share, in points, is linear in the attributed part of the rise.
    recorded = {"magnets": 100 * (share[1] - share[0]), "machines": 100 * (us[1] / machines[1] - us[0] / machines[0])}
    table = [dict(channel=c, recorded_share_change_points=recorded[c], share_change_if_whole_rise_attributed_points=recorded[c] * (1 - 1 / cancel[c]), part_of_rise_that_cancels=cancel[c],
                  direction_identified=not 0 < cancel[c] < 1, rising_label=plan["attribution"][c]["rising_label"], rise=(japan if c == "magnets" else malaysia)[1] - (japan if c == "magnets" else malaysia)[0],
                  total_before=(magnets if c == "magnets" else machines)[0], total_after=(magnets if c == "magnets" else machines)[1],
                  unit=plan["attribution"][c]["unit"]) for c in ("magnets", "machines")]
    write(MEASURED / "attribution.csv", table)

    flow = {"magnets": [float(jan[y]["china"]) / 1e3 for y in ("2024", "2026")], "machines": [imports[y, "United States"] for y in (2021, 2025)]}
    whole = {"magnets": [float(jan[y]["total"]) / 1e3 for y in ("2024", "2026")], "machines": [totals[y] for y in (2021, 2025)]}
    swings = {"magnets": [float(jan[y]["total"]) for y in ("2024", "2025", "2026")], "machines": [totals[y] for y in range(2021, 2026)]}
    # Two German records of 2024 have implausible unit values. The totals are also shown without them.
    odd = sum(float(r["mass_kg"]) for r in monthly if (r["country"], r["month"]) in {("Germany", "2024-04"), ("Germany", "2024-06")})
    clean = {"magnets": [swings["magnets"][0] - odd, *swings["magnets"][1:]], "machines": swings["machines"]}
    write(MEASURED / "recorded_flows.csv", [dict(channel=c, original_before=flow[c][0], original_after=flow[c][1], original_change_percent=100 * (flow[c][1] / flow[c][0] - 1), all_origins_change_percent=100 * (whole[c][1] / whole[c][0] - 1),
          largest_one_year_change_all_origins_percent=100 * max((b / a - 1 for a, b in zip(swings[c], swings[c][1:])), key=abs),
          all_origins_change_without_two_german_records_percent=100 * (clean[c][-1] / clean[c][0] - 1), largest_one_year_change_without_two_german_records_percent=100 * max((b / a - 1 for a, b in zip(clean[c], clean[c][1:])), key=abs)) for c in flow])
    demand = []
    for c in flow:
        q = plan["demand"][c]
        i = q["target"]
        g, d, k = (float(base[f"{n}_{i}"]) for n in ("g", "delta", "kappa"))
        for start in plan["demand"]["starts"]:
            r0 = g / (g + d) if start == "rest" else start
            for v in plan["demand"]["restrictions"]:
                for b in plan["demand"]["responses"]:
                    before, after = (mean_dependence(g, d, k, b, v, r0, q["onset"], q[w], q["before"][0]) for w in ("before", "after"))
                    demand.append(dict(channel=c, start=str(start), restriction=v, response=b, dependence_change_percent=100 * (after / before - 1), demand_change_that_fits_percent=100 * (flow[c][1] / flow[c][0] * before / after - 1)))
    write(MODEL / "demand_requirement.csv", demand)
    span = {}
    for c in flow:
        for v in plan["demand"]["restrictions"]:
            gaps = []
            for start in plan["demand"]["starts"]:
                part = [1 + r["demand_change_that_fits_percent"] / 100 for r in demand if (r["channel"], r["start"], r["restriction"]) == (c, str(start), v)]
                gaps.append(100 * (max(part) / min(part) - 1))
            span[f"{c}, restriction {v}"] = [round(x, 3) for x in gaps]

    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7), constrained_layout=True)
    names = {"magnets": "China's share of U.S. magnet imports", "machines": "U.S. share of China's machine imports"}
    for ax, r in zip(axes, table):
        ends = [r["recorded_share_change_points"], r["share_change_if_whole_rise_attributed_points"]]
        ax.axhline(0, color="#9a9a9a", lw=.8)
        ax.plot([0, 100], ends, color="#257de0", lw=2)
        x = 100 * r["part_of_rise_that_cancels"]
        ax.plot([0, x], [ends[0], 0], "o", color="#257de0", ms=6, mec="white", mew=1)
        ax.annotate("As recorded", (0, ends[0]), xytext=(9, -5), textcoords="offset points", fontsize=8, color="#333333")
        ax.annotate(f"No change at {x:.0f}%", (x, 0), xytext=(-6, 7), textcoords="offset points", ha="right", fontsize=8, color="#333333")
        ax.set_title(names[r["channel"]], fontsize=8.5, color="#222222", loc="left")
        ax.set_xlabel(f"Part of the added {'Japanese' if r['channel'] == 'magnets' else 'Malaysian'} label\nmade under the original control, percent", fontsize=8, color="#444444")
        ax.set_xlim(-3, 103)
        ax.set_ylim(1.22 * ends[0], 1.35 * ends[1])
        ax.grid(axis="y", color="#e6e6e6", lw=.7)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(colors="#444444", labelsize=8, length=0)
    axes[0].set_ylabel("Change in share, points", fontsize=8, color="#444444")
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(MEASURED / f"attribution.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)

    (MEASURED / "analysis.json").write_text(json.dumps(dict(classification="retrospective_partial_identification", passed=True, exploratory=True, registered_before_data=False, control_observed=False, policy_effect_identified=False,
                                                             part_of_rise_that_cancels={c: round(v, 6) for c, v in cancel.items()}), indent=1) + "\n")
    (MODEL / "analysis.json").write_text(json.dumps(dict(classification="scenario_compatibility_of_a_record_with_every_response", passed=True, parameters_calibrated=False, response_identified=False,
                                                          demand_gap_between_responses_percent=span), indent=1) + "\n")
    print((MODEL / "analysis.json").read_text())
    for r in table + demand + rows("outputs/empirical/two_channels/recorded_flows.csv"):
        print([round(v, 3) if isinstance(v, float) else v for v in r.values()])


if __name__ == "__main__":
    main()
