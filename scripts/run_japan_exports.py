"""Set U.S. records of Japanese-origin magnets against Japan's reported exports."""

import csv
import json
from hashlib import sha256
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.rare_earths.japan_exports import cell, exporter_rows, matched_change, shift_month, total, unmatched

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/japan_exports"
CUTOFF = "2026-10-11"
US, CANADA, MEXICO, JAPAN, CHINA, WORLD = 842, 124, 484, 392, 156, 0
WINDOWS = {
    "August to December": [("2024", [f"2024{m:02d}" for m in range(8, 13)]), ("2025", [f"2025{m:02d}" for m in range(8, 13)])],
    "January to July": [(str(y), [f"{y}{m:02d}" for m in range(1, 8)]) for y in (2024, 2025, 2026)],
}


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def load(name):
    out = {}
    for r in json.loads((ROOT / f"metadata/{name}_sources.json").read_text()):
        data = (ROOT / r["archive_path"]).read_bytes()
        if sha256(data).hexdigest() != r["sha256"]:
            raise ValueError(f"Changed source {r['source_id']}")
        if r["period"]:
            out[r["series"], r["period"]] = (json.loads(data), r.get("last_released"))
    return out


def third_countries(needed):
    """Could other countries' exports to the United States carry the rise that Japan's direct exports do not show?

    `needed` maps a unit to the rise in Japanese-origin imports less the change in Japan's direct exports.
    A country counts only if its files for the matched months were last released by the cutoff.
    """
    source = load("world_magnet_exports")
    months = sorted({p for _, p in source})
    series, late, names = {}, {}, {CHINA: "China", 704: "Viet Nam", 490: "Taiwan (reported as Other Asia)"}
    for m in months:
        clock = {r["reporterCode"]: r["lastReleased"][:10] for r in source["exporter_clocks", m][0]["data"]}
        names |= {r["reporterCode"]: r["reporterDesc"] for r in source["exporter_clocks", m][0]["data"] if r["reporterCode"] not in (CHINA, 704, 490)}
        for r, row in exporter_rows(source["exports_to_us", m][0], US, "850511").items():
            if clock[r] <= CUTOFF:
                series.setdefault(r, {})[m] = row
            else:
                late.setdefault(r, {})[m] = row
    before, after = (ms for _, ms in WINDOWS["August to December"])
    rows = []
    for r in sorted(set(series) | set(late)):
        for pool, eligible in ((series, True), ({r: series.get(r, {}) | late.get(r, {})}, False)):
            if (r in late) == eligible:
                continue
            g = dict(reporter_code=r, reporter=names[r], released_by_cutoff=eligible)
            for lag in (0, 1, 2):
                b, a = ([shift_month(m, -lag) for m in ms] for ms in (before, after))
                for key, unit, scale in (("mass_kg", "t", 1e3), ("value_usd", "usd_m", 1e6)):
                    change, n = matched_change(pool.get(r, {}), b, a, key)
                    g[f"change_lag{lag}_{unit}"] = "" if change is None else change / scale
                    g[f"matched_months_lag{lag}_{unit}"] = n
            rows.append(g)
    write("third_country_exports_to_us", rows)
    others = [r for r in rows if r["reporter_code"] not in (JAPAN, CHINA) and r["released_by_cutoff"]]
    summary = []
    for lag in (0, 1, 2):
        for unit in ("t", "usd_m"):
            xs = [r[f"change_lag{lag}_{unit}"] for r in others if r[f"matched_months_lag{lag}_{unit}"]]
            # Same sum with files released after the cutoff added. A sensitivity only.
            wider = {r["reporter_code"]: r[f"change_lag{lag}_{unit}"] for r in rows if r["reporter_code"] not in (JAPAN, CHINA) and r[f"matched_months_lag{lag}_{unit}"]}
            summary.append(dict(lag_months=lag, unit=unit, countries=len(xs), rise_not_in_direct_exports=needed[lag, unit], net_change_third_countries=sum(xs),
                                sum_of_rises_only=sum(x for x in xs if x > 0), sum_of_rises_with_late_files=sum(x for x in wider.values() if x > 0),
                                rises_cover_the_gap=sum(x for x in xs if x > 0) >= needed[lag, unit]))
    write("third_country_screen", summary)
    unread = [names[c] for c in (CHINA, 704, 490) if not matched_change(series.get(c, {}), before, after, "value_usd")[1]]
    return summary, unread


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    source = load("japan_magnet_trade") | load("us_magnet_mirror")
    months = sorted({p for _, p in source})
    zero = dict(mass_kg=0., value_usd=0., mass_estimated=False)
    direct = {m: cell(source["exports_magnets", m][0], US, "X", "850511") for m in months}
    canada, mexico = ({m: cell(source["exports_magnets", m][0], p, "X", "850511") or zero for m in months} for p in (CANADA, MEXICO))
    heading = {m: cell(source["us_imports_from_japan", m][0], JAPAN, "M", "850511") for m in months}
    with (ROOT / "data/processed/monthly_magnet_trade/country_month.csv").open() as f:
        line = {r["month"].replace("-", ""): dict(mass_kg=float(r["mass_kg"]), value_usd=float(r["customs_value_usd"]))
                for r in csv.DictReader(f) if int(r["partner_code"]) == JAPAN}
    clocks = {m: max(source["exports_magnets", m][1], source["us_imports_from_japan", m][1]) for m in months}
    write("monthly", [dict(month=m, japan_exports_to_us_kg=direct[m]["mass_kg"], japan_exports_to_us_fob_usd=direct[m]["value_usd"],
                           japan_exports_to_canada_kg=canada[m]["mass_kg"], japan_exports_to_mexico_kg=mexico[m]["mass_kg"],
                           us_heading_from_japan_kg=heading[m]["mass_kg"], us_heading_mass_estimated=heading[m]["mass_estimated"],
                           us_heading_from_japan_usd=heading[m]["value_usd"], us_sintered_line_kg=line[m]["mass_kg"], us_sintered_line_usd=line[m]["value_usd"],
                           last_release=clocks[m], released_by_cutoff=clocks[m] <= CUTOFF) for m in months])

    levels, gaps = [], []
    for window, years in WINDOWS.items():
        for year, ms in years:
            levels.append(dict(window=window, year=year, all_versions_released_by_cutoff=all(clocks[m] <= CUTOFF for m in ms),
                               japan_exports_to_us_t=total(direct, ms) / 1000, japan_exports_to_canada_and_mexico_t=(total(canada, ms) + total(mexico, ms)) / 1000,
                               us_heading_t=total(heading, ms) / 1000, us_sintered_line_t=total(line, ms) / 1000,
                               japan_exports_to_us_usd_m=total(direct, ms, "value_usd") / 1e6, us_heading_usd_m=total(heading, ms, "value_usd") / 1e6,
                               us_sintered_line_usd_m=total(line, ms, "value_usd") / 1e6))
            for lag in (0, 1, 2):
                if min(ms) == months[0] and lag:
                    continue
                g = dict(window=window, year=year, lag_months=lag)
                for label, series in (("sintered_line", line), ("heading", heading)):
                    for key, unit, scale in (("mass_kg", "t", 1e3), ("value_usd", "usd_m", 1e6)):
                        g[f"{label}_less_direct_{unit}"] = unmatched(lambda q: total(series, q, key), lambda q: total(direct, q, key), ms, lag) / scale
                    g[f"{label}_less_direct_canada_mexico_t"] = unmatched(
                        lambda q: total(series, q), lambda q: sum(total(s, q) for s in (direct, canada, mexico)), ms, lag) / 1e3
                gaps.append(g)
    write("window_levels", levels)
    write("unmatched", gaps)

    upstream = []
    for name, code, label in (("imports_rare_earth_metals", "280530", "rare-earth metals and alloys"), ("imports_rare_earth_compounds", "284690", "rare-earth compounds other than cerium"),
                              ("imports_magnets", "850511", "permanent magnets of metal")):
        for year in (2024, 2025):
            ms = [m for m in months if m.startswith(str(year))]
            china, world = ([cell(source[name, m][0], p, "M", code) for m in ms] for p in (CHINA, WORLD))
            c, w = (sum(x["mass_kg"] for x in s) for s in (china, world))
            upstream.append(dict(heading=code, label=label, year=year, china_t=c / 1000, all_origins_t=w / 1000, china_mass_share=c / w,
                                 china_value_share=sum(x["value_usd"] for x in china) / sum(x["value_usd"] for x in world),
                                 released_by_cutoff=all(source[name, m][1] <= CUTOFF for m in ms)))
    write("japan_import_origins", upstream)

    # China's mass share of the sintered line when Japan's added flow is taken as recorded, or as Chinese-made material.
    mass = {}
    with (ROOT / "data/processed/monthly_magnet_trade/country_month.csv").open() as f:
        for r in csv.DictReader(f):
            mass[r["month"].replace("-", ""), int(r["partner_code"])] = float(r["mass_kg"])
    attribution = []
    for window, years in WINDOWS.items():
        (y0, first), (y1, last) = years[0], years[-1]
        china0, china1, japan0, japan1 = (sum(mass.get((m, p), 0) for m in ms) for p in (CHINA, JAPAN) for ms in (first, last))
        all0, all1 = (sum(v for (m, _), v in mass.items() if m in ms) for ms in (first, last))
        attribution.append(dict(window=window, before=y0, after=y1, japan_added_t=(japan1 - japan0) / 1000, share_before=china0 / all0,
                                share_after_as_recorded=china1 / all1, share_after_if_added_flow_is_chinese=(china1 + japan1 - japan0) / all1,
                                added_flow_fraction_that_cancels_change=(all1 * china0 / all0 - china1) / (japan1 - japan0)))
    write("attribution_bounds", attribution)

    main_ms = [ms for _, ms in WINDOWS["August to December"]]
    needed = {}
    for lag in (0, 1, 2):
        for key, unit, scale in (("mass_kg", "t", 1e3), ("value_usd", "usd_m", 1e6)):
            seen = total(heading, main_ms[1], key) - total(heading, main_ms[0], key)
            sent = [total(direct, [shift_month(m, -lag) for m in ms], key) for ms in main_ms]
            needed[lag, unit] = (seen - sent[1] + sent[0]) / scale
    screen, unread = third_countries(needed)

    late, early = (next(r for r in levels if r["window"] == "August to December" and r["year"] == y) for y in ("2025", "2024"))
    result = dict(classification="empirical_descriptive", passed=True, information_cutoff=CUTOFF,
                  main_window="August to December 2025 against 2024. All national files for these months were last released before the cutoff.",
                  main_window_fixed_before_data=False, predefined_windows="January to July of 2024, 2025 and 2026. The 2026 files were last released after the cutoff.",
                  us_line_change=late["us_sintered_line_t"] / early["us_sintered_line_t"] - 1, us_heading_value_change=late["us_heading_usd_m"] / early["us_heading_usd_m"] - 1,
                  japan_export_mass_change=late["japan_exports_to_us_t"] / early["japan_exports_to_us_t"] - 1,
                  japan_export_value_change=late["japan_exports_to_us_usd_m"] / early["japan_exports_to_us_usd_m"] - 1,
                  smallest_line_excess_t=min(g["sintered_line_less_direct_t"] for g in gaps if g["year"] == "2025" and g["window"] == "August to December"),
                  third_country_net_change_t=screen[0]["net_change_third_countries"], routes_without_matched_monthly_records=unread, dispatch_route_identified=False,
                  cause_of_gap_identified=False, china_content_identified=False, misdeclaration_shown=False,
                  original_at_vintage_bytes_certified=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")

    eligible = [m for m in months if clocks[m] <= CUTOFF]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
    x = range(len(months))
    for ax, key, scale, title in ((axes[0], "mass_kg", 1e3, "Tonnes per month"), (axes[1], "value_usd", 1e6, "Value per month (USD million)")):
        for series, color, label in ((direct, "#257de0", "Japan: exports to U.S., heading 8505.11"), (heading, "#f47230", "U.S.: imports of Japanese origin, same heading"),
                                     (line, "#00b894", "U.S.: sintered neodymium line only")):
            ys = [series[m][key] / scale for m in months]
            ax.plot(x, ys, color=color, lw=2, label=label)
        ax.axvspan(len(eligible) - .5, len(months) - .5, color="#e6e6e6", alpha=.5, lw=0)
        ax.set_title(title, fontsize=9, loc="left", color="#191919")
        ax.set_ylim(0)
        ax.set_xticks(range(0, len(months), 6), [f"{m[:4]}-{m[4:]}" for m in months[::6]])
        ax.grid(axis="y", color="#e6e6e6", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#666666")
        ax.tick_params(colors="#666666", labelsize=8, length=0)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=1, frameon=False, fontsize=8)
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"japan_exports.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)
    for rows in (levels, gaps, upstream, attribution, screen, [result]):
        for r in rows:
            print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    main()
