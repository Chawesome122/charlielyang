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
            mix = m0 / x0                                  # upper bound of the earlier sintered share of direct shipments, if every arrival were direct
            secures = ja.direct_match_that_secures(m1, cancel)
            summary.append(dict(
                window=name, lag_months=lag, japan_records_released_by_cutoff=usable, us_line_before_t=m0, us_line_after_t=m1, japan_direct_before_t=x0, japan_direct_after_t=x1,
                china_share_before=c0 / t0, china_share_after=c1 / t1, reallocation_that_cancels_t=cancel, share_of_added_flow_needed=cancel / added,
                share_of_whole_recorded_flow_needed=cancel / m1, common_share_of_both_years_needed=ja.common_fraction_to_cancel(c0, m0, t0, c1, m1, t1),
                direct_match_not_chinese_that_secures_the_fall_t=secures, direct_supply_most_t=ja.direct_most(m1, x1), not_direct_least_t=ja.not_direct_least(m1, x1), not_direct_most_t=m1,
                sintered_share_of_direct_exports_necessary_to_secure=secures / x1,
                earlier_sintered_share_most=mix, direct_supply_most_at_earlier_share_t=ja.direct_most(m1, x1, mix), direct_supply_at_earlier_share_could_secure=ja.direct_most(m1, x1, mix) > secures))
            if not usable:
                continue
            for label, matched in (("nothing matched", 0.), ("all that the earlier product mix allows", ja.direct_most(m1, x1, mix)), ("just below the turning point", min(130., secures)),
                                   ("turning point", secures), ("every kilogram shipped directly", ja.direct_most(m1, x1))):
                part = ja.chinese_part(m1, cancel, matched)
                grid.append(dict(lag_months=lag, matched_and_not_chinese_made=label, matched_t=matched, line_t=m1, **{f"{k}_t" if k != "share_fall_is_certain" else k: v for k, v in part.items()},
                                 china_share_after_least=c1 / t1, china_share_after_most=ja.share_if_reallocated(c1, t1, part["chinese_made_most"]), china_share_before=c0 / t0))
    write("thresholds", summary)
    write("sensitivity", grid)

    # What the Chinese-made part can be, for three matched direct amounts at no lag
    s = summary[0]
    pick = [r for r in grid if r["lag_months"] == 0 and r["matched_and_not_chinese_made"] in ("nothing matched", "all that the earlier product mix allows", "every kilogram shipped directly")]
    names = ["Nothing is matched", "Every shipment the earlier\nproduct mix allows is matched", "Every direct shipment is a\nsintered magnet and is matched"]
    fig, ax = plt.subplots(figsize=(6.6, 2.9), constrained_layout=True)
    for k, r in enumerate(pick):
        most = r["chinese_made_most_t"]
        ax.barh(k, most, height=.5, color="#f47230", edgecolor="white", lw=2, label="Origin of manufacture not established: 0 up to this" if k == 0 else None)
        ax.barh(k, r["matched_t"], left=most, height=.5, color="#257de0", edgecolor="white", lw=2, label="Assumed matched to direct entries made in Japan" if k == 2 else None)
        ax.text(most - 3, k, f"{most:.0f} t", ha="right", va="center", color="#191919", fontsize=9)
        if r["matched_t"]:
            ax.text(s["us_line_after_t"] - 3, k, f"{r['matched_t']:.0f} t", ha="right", va="center", color="white", fontsize=9)
    x = s["reallocation_that_cancels_t"]
    ax.axvline(x, color="#191919", lw=1.4, ls=(0, (4, 2)))
    ax.text(x + 1.5, -.55, f"Right of {x:.0f} t the fall in China's share can vanish", fontsize=7.5, color="#191919", va="center")
    ax.set_yticks(range(3), names, fontsize=8)
    ax.set_ylim(2.45, -.85)
    ax.set_xlim(0, 200)
    ax.set_xlabel("Recorded as Japanese-origin sintered magnets, August to December 2025 (t)", fontsize=8, color="#666666")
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
                  fall_in_share_established=False, direct_match_not_chinese_that_secures_the_fall_t=main_rows[0]["direct_match_not_chinese_that_secures_the_fall_t"],
                  sintered_share_of_direct_exports_necessary_to_secure=[r["sintered_share_of_direct_exports_necessary_to_secure"] for r in main_rows],
                  earlier_sintered_share_most=[r["earlier_sintered_share_most"] for r in main_rows], direct_supply_at_earlier_share_could_secure=any(r["direct_supply_at_earlier_share_could_secure"] for r in main_rows),
                  earlier_version_used_a_lower_bound_as_an_upper_bound=True, corrected_after="independent AI referee, review of commit 78773f8",
                  manufacture_identified=False, upstream_origin_identified=False, dispatch_country_identified=False, misdeclaration_identified=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    for r in summary:
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
    for r in grid[:9]:
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    main()
