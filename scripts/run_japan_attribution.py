"""Bound what the recorded Japanese-origin magnet flow can contain, under named assumptions."""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.rare_earths import japan_attribution as ja
from weaponized.rare_earths.japan_exports import shift_month

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/japan_attribution"
CHINA, JAPAN = "156", "392"


def rows(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else "" if v is None else v for k, v in r.items()} for r in table)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    monthly = {r["month"]: r for r in rows("outputs/empirical/japan_exports/monthly.csv")}
    line = {}
    for r in rows("data/processed/monthly_magnet_trade/country_month.csv"):
        m = r["month"].replace("-", "")
        for key in (r["partner_code"], "all"):
            line[key, m] = line.get((key, m), 0.) + float(r["mass_kg"]) / 1000
    recorded = lambda key, ms: sum(line.get((key, m), 0.) for m in ms)
    shipped = lambda ms: sum(float(monthly[m]["japan_exports_to_us_kg"]) for m in ms) / 1000
    screen = {int(r["lag_months"]): r for r in rows("outputs/empirical/japan_exports/third_country_screen.csv") if r["unit"] == "t"}

    pairs = {"August to December, 2024 to 2025": ([f"2024{m:02d}" for m in range(8, 13)], [f"2025{m:02d}" for m in range(8, 13)], True),
             "January to July, 2024 to 2026": ([f"2024{m:02d}" for m in range(1, 8)], [f"2026{m:02d}" for m in range(1, 8)], False)}
    summary, grid = [], []
    for name, (before, after, usable) in pairs.items():
        c0, t0, c1, t1 = recorded(CHINA, before), recorded("all", before), recorded(CHINA, after), recorded("all", after)
        cancel, added = ja.reallocation_to_cancel(c0, t0, c1, t1), recorded(JAPAN, after) - recorded(JAPAN, before)
        for lag in (0, 1, 2):
            back = [[shift_month(m, -lag) for m in ms] for ms in (before, after)]
            if any(m not in monthly for ms in back for m in ms):
                continue
            x0, x1, m0, m1 = shipped(back[0]), shipped(back[1]), recorded(JAPAN, before), recorded(JAPAN, after)
            mix = m0 / x0                                  # upper bound of the earlier sintered share of direct shipments
            least = ja.residual(m1, x1)
            summary.append(dict(
                window=name, lag_months=lag, japan_records_released_by_cutoff=usable, us_line_before_t=m0, us_line_after_t=m1, japan_direct_before_t=x0, japan_direct_after_t=x1,
                china_share_before=c0 / t0, china_share_after=c1 / t1, reallocation_that_cancels_t=cancel, share_of_added_flow_needed=cancel / added,
                share_of_whole_recorded_flow_needed=cancel / m1, common_share_of_both_years_needed=ja.common_fraction_to_cancel(c0, m0, t0, c1, m1, t1), residual_least_t=least, china_share_if_least_residual_is_chinese=ja.share_if_reallocated(c1, t1, least),
                decline_survives_if_only_least_residual_moves=ja.share_if_reallocated(c1, t1, least) < c0 / t0, earlier_sintered_mix_most=mix,
                residual_at_earlier_mix_t=ja.residual(m1, x1, mix), share_of_that_residual_needed=cancel / ja.residual(m1, x1, mix),
                critical_direct_share=ja.critical_direct_share(m1, x1, cancel)))
            if not usable:
                continue
            for label, share in (("all direct shipments were sintered magnets", 1.), ("critical share", ja.critical_direct_share(m1, x1, cancel)), ("same mix as a year earlier, at most", mix)):
                for route, room in (("rises in other countries' exports only", float(screen[lag]["sum_of_rises_only"])),
                                    ("same, with late files", float(screen[lag]["sum_of_rises_with_late_files"])),
                                    ("displacement or unread countries allowed", float("inf"))):
                    grid.append(dict(lag_months=lag, direct_shipments=label, direct_share=share, third_country_assumption=route, **ja.split(m1, x1, share, room, cancel)))
    write("thresholds", summary)
    write("sensitivity", grid)

    # Kilograms by category in the main window at no lag, for the figure
    s = summary[0]
    fig, ax = plt.subplots(figsize=(6.6, 2.7), constrained_layout=True)
    bars = [("All direct shipments\nwere sintered magnets", s["residual_least_t"]), ("Same product mix\nas a year earlier", s["residual_at_earlier_mix_t"])]
    for k, (label, left) in enumerate(bars):
        direct = s["us_line_after_t"] - left
        ax.barh(k, direct, height=.5, color="#257de0", edgecolor="white", lw=2, label="Could have come directly from Japan" if k == 0 else None)
        ax.barh(k, left, left=direct, height=.5, color="#f47230", edgecolor="white", lw=2, label="Not in Japan's direct export records" if k == 0 else None)
        ax.text(3, k, f"{direct:.0f} t", ha="left", va="center", color="white", fontsize=9)
        ax.text(direct + left - 3, k, f"{left:.0f} t", ha="right", va="center", color="#191919", fontsize=9)
    x = s["us_line_after_t"] - s["reallocation_that_cancels_t"]
    ax.axvline(x, color="#191919", lw=1.4, ls=(0, (4, 2)))
    ax.text(x + 1.5, -.52, f"{s['reallocation_that_cancels_t']:.0f} t to the right of this line\nwould cancel the fall in China's share", fontsize=7.5, color="#191919", va="center")
    ax.set_yticks(range(2), [b[0] for b in bars], fontsize=8)
    ax.set_ylim(1.45, -.85)
    ax.set_xlim(0, 200)
    ax.set_xlabel("U.S. entries recorded as Japanese-origin sintered magnets, August to December 2025 (t)", fontsize=8, color="#666666")
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", lw=.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors="#666666", labelsize=8, length=0)
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, fontsize=8, loc="outside lower center", ncols=2)
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"japan_attribution.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)

    main_rows = [r for r in summary if r["japan_records_released_by_cutoff"]]
    result = dict(classification="empirical_partial_identification", passed=True, information_cutoff="2026-10-11", window_chosen_after_seeing_the_step=True,
                  decline_survives_when_direct_shipments_are_taken_as_japanese_made=all(r["decline_survives_if_only_least_residual_moves"] for r in main_rows),
                  critical_direct_share=[r["critical_direct_share"] for r in main_rows], earlier_sintered_mix_most=[r["earlier_sintered_mix_most"] for r in main_rows],
                  manufacture_identified=False, upstream_origin_identified=False, dispatch_country_identified=False, misdeclaration_identified=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    for r in summary:
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
    for r in grid[:9]:
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    main()
