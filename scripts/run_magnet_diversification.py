"""Matched-season import composition with every registered origin sensitivity."""

import csv
import json
from collections import defaultdict
from pathlib import Path

import yaml

from weaponized.rare_earths.magnet_diversification import (
    ANOMALY_CELLS, CHINA, GERMANY, JAPAN, MEASURES, VARIANTS, breakeven_eligibility_ratio, composition,
    contiguous_windows, growth_contributions, robust_scores, tie_mass, totals, uncertain_mass_share_bounds,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/processed/monthly_magnet_trade/country_month.csv"
OUT = ROOT / "outputs/empirical/magnet_diversification"
UN_RAW = ROOT / "data/raw/magnet_tariff_trade"
# Months the earlier audit set aside because the UN preview repeats partner keys.
UN_LINE_MONTHS = ("2024-01", "2024-02", "2024-03", "2025-08", "2025-09", "2025-10")


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def load():
    cells, names = {}, {}
    with SOURCE.open(newline="", encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            key = r["month"], int(r["partner_code"])
            if key in cells:
                raise ValueError("Duplicate origin-month")
            cells[key] = {m: int(r[m]) for m in MEASURES}
            names[key[1]] = r["country"]
    if len(cells) != 724 or sum(c["customs_value_usd"] for c in cells.values()) != 629_984_330:
        raise ArithmeticError("Panel no longer equals the admitted workbook")
    return cells, names


def span(year, a, b):
    return [f"{year}-{m:02d}" for m in range(a, b + 1)]


def level_rows(cells):
    rows = []
    for variant in VARIANTS:
        for year in (2024, 2025, 2026):
            for measure in MEASURES:
                rows.append(dict(window="January-July", year=year, variant=variant, measure=measure,
                                 **composition(totals(cells, span(year, 1, 7), variant, measure))))
    return rows


def contrast(cells, m0, m1, variant, measure):
    a = composition(totals(cells, m0, variant, measure))
    b = composition(totals(cells, m1, variant, measure))
    return dict(china_share_before=a["china_share"], china_share_after=b["china_share"],
                china_share_change_pp=100 * (b["china_share"] - a["china_share"]),
                china_growth=b["china"] / a["china"] - 1, nonchina_growth=b["nonchina"] / a["nonchina"] - 1,
                total_growth=b["total"] / a["total"] - 1, hhi_change=b["hhi"] - a["hhi"],
                effective_nonchina_change=b["effective_nonchina_origins"] - a["effective_nonchina_origins"])


def window_rows(cells):
    rows = []
    for y0, y1, last in ((2024, 2026, 7), (2024, 2025, 12), (2025, 2026, 7)):
        for a, b in contiguous_windows(1, last):
            for variant in VARIANTS:
                for measure in ("mass_kg", "customs_value_usd", "items"):
                    rows.append(dict(before_year=y0, after_year=y1, first_month=a, last_month=b, months=b - a + 1,
                                     variant=variant, measure=measure,
                                     **contrast(cells, span(y0, a, b), span(y1, a, b), variant, measure)))
    return rows


def summarize_windows(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["before_year"], r["after_year"], r["variant"], r["measure"]].append(r)
    out = []
    for (y0, y1, variant, measure), g in groups.items():
        full = max(g, key=lambda r: r["months"])
        exceptions = [f"{r['first_month']}-{r['last_month']}" for r in g if r["china_share_change_pp"] >= 0]
        out.append(dict(before_year=y0, after_year=y1, variant=variant, measure=measure, windows=len(g),
                        china_share_falls=len(g) - len(exceptions),
                        nonchina_rises=sum(r["nonchina_growth"] > 0 for r in g),
                        concentration_falls=sum(r["hhi_change"] < 0 for r in g),
                        minimum_share_change_pp=min(r["china_share_change_pp"] for r in g),
                        maximum_share_change_pp=max(r["china_share_change_pp"] for r in g),
                        longest_window_share_change_pp=full["china_share_change_pp"],
                        longest_window_nonchina_growth=full["nonchina_growth"],
                        share_not_lower_windows=";".join(exceptions)))
    return out


def rolling_rows(cells):
    months = sorted({m for m, _ in cells})
    rows = []
    for variant in VARIANTS:
        for end in range(12, len(months) + 1):
            window = months[end - 12:end]
            mass = composition(totals(cells, window, variant))
            value = composition(totals(cells, window, variant, "customs_value_usd"))
            rows.append(dict(variant=variant, first_month=window[0], last_month=window[-1],
                             china_mass_share=mass["china_share"], nonchina_kg=mass["nonchina"],
                             china_kg=mass["china"], mass_hhi=mass["hhi"], china_value_share=value["china_share"],
                             nonchina_value_usd=value["nonchina"]))
    return rows


def rolling_pairs(rows):
    """All later-minus-earlier pairs of twelve-month windows, including overlaps."""
    out = []
    for variant in VARIANTS:
        g = [r for r in rows if r["variant"] == variant]
        for kind in ("all", "at_most_five_shared_months"):
            pairs = [(a, b) for i, a in enumerate(g) for j, b in enumerate(g) if j > i and (kind == "all" or j - i >= 7)]
            out.append(dict(variant=variant, pair_set=kind, pairs=len(pairs),
                            mass_share_falls=sum(b["china_mass_share"] < a["china_mass_share"] for a, b in pairs),
                            value_share_falls=sum(b["china_value_share"] < a["china_value_share"] for a, b in pairs),
                            nonchina_mass_rises=sum(b["nonchina_kg"] > a["nonchina_kg"] for a, b in pairs),
                            first_mass_share=g[0]["china_mass_share"], last_mass_share=g[-1]["china_mass_share"],
                            peak_mass_share=max(r["china_mass_share"] for r in g),
                            peak_window_end=max(g, key=lambda r: r["china_mass_share"])["last_month"]))
    return out


def decomposition(cells, names):
    rows = []
    for y0, y1 in ((2024, 2026), (2024, 2025), (2025, 2026)):
        for variant in ("all_origins", "germany_excluded"):
            for measure in ("mass_kg", "customs_value_usd"):
                a, b = (totals(cells, span(y, 1, 7), variant, measure) for y in (y0, y1))
                part = growth_contributions(a, b)
                c0, c1 = composition(a), composition(b)
                if abs(sum(r["contribution_to_china_share_change"] for r in part) - (c1["china_share"] - c0["china_share"])) > 1e-12:
                    raise ArithmeticError("Share decomposition does not close")
                if sum(r["change"] for r in part) != c1["nonchina"] - c0["nonchina"]:
                    raise ArithmeticError("Mass decomposition does not close")
                rows += [dict(before_year=y0, after_year=y1, variant=variant, measure=measure,
                              country=names[r["partner_code"]], **r)
                         for r in sorted(part, key=lambda r: -abs(r["change"]))]
    return rows


def screen(cells, names):
    """Apply one outlier rule to all origins, so Germany is not singled out."""
    rows, by_origin = [], defaultdict(list)
    for (month, partner), r in sorted(cells.items()):
        if min(r.values()) > 0:
            by_origin[partner].append((month, r))
    for partner, series in sorted(by_origin.items()):
        if len(series) < 12:
            continue
        ratios = dict(usd_per_kg=[r["customs_value_usd"] / r["mass_kg"] for _, r in series],
                      grams_per_item=[1000 * r["mass_kg"] / r["items"] for _, r in series],
                      usd_per_item=[r["customs_value_usd"] / r["items"] for _, r in series])
        z = {k: robust_scores(v) for k, v in ratios.items()}
        for i, (month, r) in enumerate(series):
            price, weight, unit = (abs(z[k][i]) > 3.5 for k in ("usd_per_kg", "grams_per_item", "usd_per_item"))
            rows.append(dict(month=month, country=names[partner], partner_code=partner, positive_months=len(series), **r,
                             **{k: v[i] for k, v in ratios.items()}, **{f"z_{k}": v[i] for k, v in z.items()},
                             both_weight_ratios_flagged=price and weight, value_per_item_flagged=unit,
                             influential=r["mass_kg"] >= 1000,
                             pattern_points_to_kilograms=price and weight and not unit and r["mass_kg"] >= 1000))
    return rows


def german_cells(cells, scored):
    """Implied kilograms if a flagged cell had a typical German ratio."""
    germany = [r for r in scored if r["partner_code"] == GERMANY]
    normal = [r for r in germany if (r["month"], GERMANY) not in ANOMALY_CELLS]
    order = sorted(r["usd_per_kg"] for r in normal)
    weights = sorted(r["grams_per_item"] for r in normal)
    world = sorted(r["customs_value_usd"] / r["mass_kg"] for r in cells.values() if r["mass_kg"] >= 1000)
    rows = []
    for r in germany:
        if (r["month"], GERMANY) not in ANOMALY_CELLS:
            continue
        rows.append(dict(month=r["month"], recorded_kg=r["mass_kg"], items=r["items"], customs_value_usd=r["customs_value_usd"],
                         usd_per_kg=r["usd_per_kg"], grams_per_item=r["grams_per_item"], usd_per_item=r["usd_per_item"],
                         z_usd_per_kg=r["z_usd_per_kg"], z_grams_per_item=r["z_grams_per_item"], z_usd_per_item=r["z_usd_per_item"],
                         other_german_min_usd_per_kg=order[0], other_german_median_usd_per_kg=order[len(order) // 2],
                         other_german_max_grams_per_item=weights[-1],
                         implied_kg_at_median_price=r["customs_value_usd"] / order[len(order) // 2],
                         implied_kg_at_lowest_other_price=r["customs_value_usd"] / order[0],
                         implied_kg_at_median_piece_weight=r["items"] * weights[len(weights) // 2] / 1000,
                         implied_kg_at_highest_other_piece_weight=r["items"] * weights[-1] / 1000,
                         panel_cells_of_one_tonne_or_more=len(world),
                         panel_cells_at_or_below_this_price=sum(p <= r["usd_per_kg"] for p in world),
                         un_positive_net_weight_available=False, reporting_error_established=False))
    return rows


def un_line_check(cells, names):
    """Sum repeated UN lines in the six months whose rows carry net weight."""
    lines = defaultdict(lambda: [0, 0, 0, 0])
    captured = {}
    for path in sorted(UN_RAW.glob("*.json")):
        payload = json.loads(path.read_text())
        rows = payload.get("data") if isinstance(payload, dict) else None
        if not rows or "partnerCode" not in rows[0]:
            continue
        for r in rows:
            month = f"{r['period'] // 100}-{r['period'] % 100:02d}"
            if month in UN_LINE_MONTHS and r["cmdCode"] == "8505110070" and r["flowCode"] == "M":
                if captured.setdefault(month, path.stem) != path.stem:
                    raise ValueError("A month is drawn from two archived responses")
                entry = lines[month, r["partnerCode"]]
                for j, v in enumerate((r["qty"], r["netWgt"] or 0, r["fobvalue"], 1)):
                    entry[j] += v
    rows = []
    for month in UN_LINE_MONTHS:
        for partner in sorted({p for m, p in cells if m == month} | {p for m, p in lines if m == month}):
            d, u = cells.get((month, partner)), lines.get((month, partner))
            rows.append(dict(month=month, country=names.get(partner, "unmapped"), partner_code=partner,
                             present_both=bool(d and u), un_lines=u[3] if u else 0,
                             dataweb_items=d["items"] if d else "", un_items=int(u[0]) if u else "",
                             dataweb_kg=d["mass_kg"] if d else "", un_net_weight_kg=int(u[1]) if u else "",
                             dataweb_customs_usd=d["customs_value_usd"] if d else "", un_fob_usd=int(u[2]) if u else "",
                             kg_exact=bool(d and u and d["mass_kg"] == u[1]),
                             all_three_exact=bool(d and u and (d["items"], d["mass_kg"], d["customs_value_usd"]) == tuple(u[:3])),
                             un_response_sha256=captured[month]))
    return rows


def interpretation(cells):
    """What the recorded composition can and cannot say about qualified supply."""
    rows = []
    for y0, y1 in ((2024, 2026), (2025, 2026)):
        for variant in VARIANTS:
            a, b = (totals(cells, span(y, 1, 7), variant) for y in (y0, y1))
            n0, n1 = composition(a)["nonchina"], composition(b)["nonchina"]
            rows.append(dict(before_year=y0, after_year=y1, variant=variant, nonchina_before_kg=n0, nonchina_after_kg=n1,
                             growth_ratio=n1 / n0, breakeven_eligibility_ratio=breakeven_eligibility_ratio(n0, n1),
                             qualified_independent_mass_after_lower_kg=0, qualified_independent_mass_after_upper_kg=n1,
                             eligibility_observed=False))
    return rows


def disputed_mass(cells):
    rows = []
    for base in ("all_origins", "japan_excluded"):
        for first, last, y1 in ((1, 7, 2026), (4, 6, 2026), (4, 6, 2025), (1, 7, 2025)):
            a, b = (totals(cells, span(y, first, last), base) for y in (2024, y1))
            disputed = sum(cells[c]["mass_kg"] for c in ANOMALY_CELLS if first <= int(c[0][5:]) <= last)
            lo, hi = uncertain_mass_share_bounds(a, b, disputed)
            n0 = composition(a)["nonchina"]
            rows.append(dict(basket=base, first_month=first, last_month=last, after_year=y1, disputed_recorded_kg=disputed,
                             share_change_lower_pp=100 * lo, share_change_upper_pp=100 * hi,
                             sign_identified=lo > 0 or hi < 0,
                             baseline_nonchina_kg=n0, tie_baseline_nonchina_kg=tie_mass(a, b),
                             disputed_mass_that_must_be_spurious_kg=n0 - tie_mass(a, b)))
    return rows


def leading_origins(cells, names):
    """Annualized-season unit values for the origins behind the recorded gain."""
    rows = []
    for partner in (CHINA, JAPAN, GERMANY, 246, 158, 704, 608, 458, 699):
        for year in (2024, 2025, 2026):
            part = {m: totals(cells, span(year, 1, 7), measure=m).get(partner, 0) for m in MEASURES}
            rows.append(dict(country=names[partner], partner_code=partner, year=year, **part,
                             usd_per_kg=part["customs_value_usd"] / part["mass_kg"],
                             grams_per_item=1000 * part["mass_kg"] / part["items"],
                             upstream_origin_observed=False))
    return rows


def figure(rolling, parts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, blue, orange, aqua = "#191919", "#666666", "#257de0", "#f47230", "#00b894"
    plt.rcParams.update({"font.size": 9, "text.color": ink, "axes.labelcolor": muted, "xtick.color": muted, "ytick.color": muted})
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.9), gridspec_kw={"width_ratios": [1.15, 1]})
    for variant, key, label, color, style in (
            ("all_origins", "china_mass_share", "Mass, all origins", blue, "-"),
            ("germany_excluded", "china_mass_share", "Mass, without Germany", orange, "-"),
            ("all_origins", "china_value_share", "Customs value, all origins", aqua, "-")):
        y = [100 * r[key] for r in rolling if r["variant"] == variant]
        a.plot(range(len(y)), y, style, color=color, lw=2, label=label)
        a.plot([len(y) - 1], [y[-1]], "o", ms=6, color=color, mec="white", mew=1.5)
        a.annotate(f"{y[-1]:.1f}", (len(y) - 1, y[-1]), xytext=(7, 0), textcoords="offset points", va="center", fontsize=8.5)
    ends = [r["last_month"] for r in rolling if r["variant"] == "all_origins"]
    ticks = [i for i, m in enumerate(ends) if m[5:] in {"12", "06"}]
    a.set_xticks(ticks, [ends[i] for i in ticks])
    a.set(xlim=(-.4, len(ends) + .9), ylim=(70, 96), ylabel="China share, %", xlabel="Twelve months ending")
    a.legend(frameon=False, fontsize=8.3, loc="lower left")
    a.set_title("A   Rolling twelve-month share", loc="left", fontsize=10, weight="bold", color=ink)
    g = [r for r in parts if (r["before_year"], r["after_year"], r["variant"], r["measure"]) == (2024, 2026, "all_origins", "mass_kg")]
    top = sorted(g, key=lambda r: -abs(r["change"]))[:8]
    top.sort(key=lambda r: r["change"])
    rest = sum(r["change"] for r in g) - sum(r["change"] for r in top)
    names = [r["country"] for r in top] + ["All remaining"]
    values = [r["change"] / 1000 for r in top] + [rest / 1000]
    b.barh(range(len(names)), values, height=.62, color=[orange if v < 0 else blue for v in values])
    b.set_yticks(range(len(names)), names)
    for i, v in enumerate(values):
        b.annotate(f"{v:+.0f}", (v, i), xytext=(4 if v >= 0 else -4, 0), textcoords="offset points", va="center",
                   ha="left" if v >= 0 else "right", fontsize=8.5)
    b.axvline(0, color=muted, lw=.8)
    b.set(xlim=(-310, 360), xlabel="Change in recorded mass, tonnes")
    b.set_title("B   January–July 2024 to 2026, outside China", loc="left", fontsize=10, weight="bold", color=ink)
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
    a.grid(axis="y", color="#e6e6e6", lw=.7)
    b.grid(axis="x", color="#e6e6e6", lw=.7)
    b.set_axisbelow(True)
    fig.tight_layout(w_pad=2)
    fig.savefig(OUT / "origin_change.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    spec = yaml.safe_load((ROOT / "configs/claude_iteration1.yaml").read_text())["magnet_diversification"]
    if set(spec["variants"]) != set(VARIANTS):
        raise ValueError("Registered sensitivities differ from the implementation")
    cells, names = load()
    levels, windows, rolling = level_rows(cells), window_rows(cells), rolling_rows(cells)
    parts, scored = decomposition(cells, names), screen(cells, names)
    summary, pairs, disputed = summarize_windows(windows), rolling_pairs(rolling), disputed_mass(cells)
    un = un_line_check(cells, names)
    german = german_cells(cells, scored)
    for name, rows in (("january_july_levels", levels), ("window_contrasts", windows), ("window_summary", summary),
                       ("rolling_twelve_months", rolling), ("rolling_pair_summary", pairs), ("origin_decomposition", parts),
                       ("unit_ratio_screen", scored), ("germany_flagged_cells", german), ("un_line_weight_check", un),
                       ("eligibility_breakeven", interpretation(cells)), ("disputed_mass_bounds", disputed),
                       ("leading_origin_unit_values", leading_origins(cells, names))):
        write(name, rows)
    figure(rolling, parts)
    both = [r for r in un if r["present_both"]]
    result = dict(passed=True, causal_effect_identified=False, qualified_independence_identified=False,
                  historical_forecast_origin_eligible=False, reporting_error_established=False,
                  original_cells_altered=0, origin_months=len(cells),
                  screened_origin_months=len(scored), cells_pointing_to_kilograms=[
                      f"{r['country']} {r['month']}" for r in scored if r["pattern_points_to_kilograms"]],
                  un_line_months=list(UN_LINE_MONTHS), un_compared_origin_months=len(both),
                  un_kg_exact=sum(r["kg_exact"] for r in both), un_all_three_exact=sum(r["all_three_exact"] for r in both),
                  un_germany_kg_exact_months=[r["month"] for r in both if r["partner_code"] == GERMANY and r["kg_exact"]],
                  window_contrasts=len(windows))
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
