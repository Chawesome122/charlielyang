"""Complete the registered peer comparison: supplied values for two U.S. suppliers, KLA from its own filings.

Two measures are reported side by side: the change in China sales, which the registered rule classifies,
and China's share of each issuer's own revenue, which it does not. Neither identifies a licensing effect.
"""

import csv
import json
from hashlib import sha256
from fractions import Fraction as F
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.semiconductors.kla_revenue import CHINA, check_total, regional_revenue
from weaponized.semiconductors.peer_panel import add, fiscal_months, periods, rule_text, subtract
from weaponized.semiconductors.peer_sales import classify, printed_interval, relative_change, share_interval

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/equipment_peer_panel"
PEERS = ["Applied Materials", "Lam Research", "KLA", "Tokyo Electron"]
UNITS = {"Applied Materials": "USD million", "Lam Research": "USD thousand", "KLA": "USD thousand", "Tokyo Electron": "JPY billion", "ASML": "EUR million"}
CONTRASTS = {
    "2026H1 against 2025H1": (("2025Q1", "2025Q2"), ("2026Q1", "2026Q2"), "registered primary"),
    "2026H1 against 2025H2": (("2025Q3", "2025Q4"), ("2026Q1", "2026Q2"), "registered secondary"),
    "2026Q2 against 2024Q2": (("2024Q2",), ("2026Q2",), "registered secondary"),
    "2025Q4 against 2024Q3": (("2024Q3",), ("2025Q4",), "registered secondary"),
    "2026Q1 against 2025Q1": (("2025Q1",), ("2026Q1",), "exploratory"),
    "2026Q2 against 2025Q2": (("2025Q2",), ("2026Q2",), "exploratory"),
    "2025H2 against 2024H2": (("2024Q3", "2024Q4"), ("2025Q3", "2025Q4"), "exploratory"),
}


def rows(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in table)


def kla():
    """KLA's tagged revenue by region. The filings are outside Git, so a checkout without them uses the committed table.

    With the filings present every value is read again and must equal the committed table.
    """
    path, fields = ROOT / "data/processed/kla/regional_revenue.csv", ("source_id", "period_end", "months", "region", "usd_thousand")
    sources = json.loads((ROOT / "metadata/kla_sources.json").read_text())
    reread = all((ROOT / s["archive_path"]).exists() for s in sources)
    if reread:
        table, seen = [], {}
        for s in sources:
            data = (ROOT / s["archive_path"]).read_bytes()
            if sha256(data).hexdigest() != s["sha256"]:
                raise ValueError(s["source_id"])
            found = regional_revenue(data)
            check_total(found)
            for (end, n, region), v in sorted(found.items()):
                if seen.setdefault((end, n, region), v) != v:
                    raise ValueError(f"Two filings disagree on {end}, {n} months, {region}")
                table.append(dict(zip(fields, (s["source_id"], end, str(n), region, str(v)))))
        if path.exists() and rows("data/processed/kla/regional_revenue.csv") != table:
            raise ValueError("The committed KLA table differs from the filings")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fields, lineterminator="\n")
            w.writeheader()
            w.writerows(table)
    return {(r["period_end"], int(r["months"]), r["region"]): int(r["usd_thousand"]) for r in rows("data/processed/kla/regional_revenue.csv")}, reread


def kla_rows(table, region):
    """Rows in the shape of the supplied table, from fiscal 2024 on."""
    kinds = {3: "quarter", 9: "year_to_date", 12: "fiscal_year"}
    return [dict(measure=kinds[n], period_end=end, china_revenue=v, rounding_unit=1) for (end, n, r), v in table.items()
            if r == region and n in kinds and end >= ("2024-06-30" if n == 12 else "2023-09-30")]


def tokyo(text, width=F(1, 2)):
    """At the usual width the interval also allows the issuer to cut off the last digit."""
    return printed_interval(F(text)) if width == F(1, 2) else (F(text) - width / 10, F(text) + width / 10)


def asml(width=F(1, 2)):
    """Unrounded inputs: printed total sales and the printed whole percentage for China."""
    out = {}
    for r in rows("data/processed/semiconductor_longitudinal/quarterly_bounds.csv"):
        if r["quarter"] >= "2023Q2":
            total, step, pct = F(r["total_eur_m"]), 2 * width * F(r["half_step_eur_m"]), F(r["china_pct"])
            out[r["quarter"]] = ((total - step, total + step), ((pct - width) / 100, (pct + width) / 100))
    return out


def revenue_shares(data):
    """China's part of each issuer's own revenue over the first halves of 2025 and 2026, from native figures."""
    extra = {(r["issuer"], r["period"]): (F(r["value"]), F(r["error"])) for r in rows("data/processed/equipment_peers/referee_transcription.csv") if r["use"] == "half_year_total"}
    kla_total = periods(kla_rows(kla()[0], "total"))[0]
    regions = {}
    for r in rows("data/processed/tokyo_electron/regional_sales.csv"):
        regions.setdefault(r["quarter"], {})[r["region"]] = tokyo(r["jpy_billion"])
    out = []
    for issuer in ["ASML", *PEERS]:
        for half in ("2025H1", "2026H1"):
            qs = [half[:4] + q for q in ("Q1", "Q2")]
            china = level(data[issuer], qs)
            if issuer == "ASML":
                parts = [asml()[q] for q in qs]
                corners = [(sum(t[i] * s[k] for (t, s), i in zip(parts, pick)) / sum(t[i] for (t, _), i in zip(parts, pick))) for k in (0, 1) for pick in ((0, 0), (0, 1), (1, 0), (1, 1))]
                low, high, total = min(corners), max(corners), add(*(t for t, _ in parts))
            elif issuer == "Tokyo Electron":
                summed = {name: add(*(regions[q][name] for q in qs)) for name in regions[qs[0]]}
                (low, high), total = share_interval(summed["China"], list(summed.values())), add(*summed.values())
            else:
                if issuer == "KLA":
                    total = add(*(kla_total[q][0] for q in qs))
                else:
                    v, e = extra[issuer, half]
                    total = v - e, v + e
                low, high = china[0] / total[1], china[1] / total[0]
            out.append(dict(issuer=issuer, unit=UNITS[issuer], period=half, china_lower=float(china[0]), china_upper=float(china[1]), total_lower=float(total[0]), total_upper=float(total[1]),
                            china_share_lower=float(low), china_share_upper=float(high),
                            total_source="referee_transcription" if issuer in PEERS[:2] else "same source as the China figure"))
    return out


def with_extension(data):
    """The panel with the referee's further pre-cutoff quarters. Kept apart from the registered comparison."""
    out = {i: (dict(q), dict(h)) for i, (q, h) in data.items()}
    for r in rows("data/processed/equipment_peers/referee_transcription.csv"):
        if r["use"] == "extension":
            v, e = F(r["value"]), F(r["error"])
            if r["period"] in out[r["issuer"]][0]:
                raise ValueError("The extension may only add quarters")
            out[r["issuer"]][0][r["period"]] = ((v - e, v + e), "referee transcription", None)
    return out


def panel(width=F(1, 2)):
    """Quarterly and half-year intervals by issuer. Nothing is summed across issuers.

    `width` is the error of each printed figure in displayed units, for every issuer and for ASML's percentages.
    """
    supplied, out = rows("data/processed/equipment_peers/supervisor_transcription.csv"), {}
    for name in PEERS[:2]:
        out[name] = periods([r for r in supplied if r["issuer"] == name], width)
    out["KLA"] = periods(kla_rows(kla()[0], CHINA), width)
    out["Tokyo Electron"] = ({r["quarter"]: (tokyo(r["jpy_billion"], width), "printed", None)
                              for r in rows("data/processed/tokyo_electron/regional_sales.csv") if r["region"] == "China"}, {})
    out["ASML"] = ({q: ((total[0] * share[0], total[1] * share[1]), "total times rounded share", None) for q, (total, share) in asml(width).items()}, {})
    return out


def level(series, quarters):
    """The sum over these quarters, from single quarters or a disclosed half. None when undisclosed."""
    single, halves = series
    if all(q in single for q in quarters):
        return add(*(single[q][0] for q in quarters))
    if len(quarters) == 2 and quarters[0].endswith("Q3"):
        found = halves.get(quarters[0][:4] + "H2")
        return found and found[0]
    return None


def changes(data):
    out = {}
    for name, (before, after, status) in CONTRASTS.items():
        for issuer in ["ASML", *PEERS]:
            a, b = level(data[issuer], before), level(data[issuer], after)
            out[name, issuer] = relative_change([a], [b]) if a and b else None
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = panel()
    result, wide = changes(data), changes(panel(F(1)))
    quarterly = [dict(issuer=i, unit=UNITS[i], period=q, china_lower=float(v[0]), china_upper=float(v[1]), derivation=how, period_end=end or "")
                 for i in ["ASML", *PEERS] for part in data[i] for q, (v, how, end) in sorted(part.items())]
    write("china_revenue", quarterly)
    contrasts = [dict(contrast=n, status=CONTRASTS[n][2], issuer=i, change_lower="" if v is None else float(v[0]), change_upper="" if v is None else float(v[1]),
                      disclosed=v is not None, change_lower_full_unit="" if v is None else float(wide[n, i][0]), change_upper_full_unit="" if v is None else float(wide[n, i][1]))
                 for (n, i), v in result.items()]
    write("contrasts", contrasts)

    # KLA is the only U.S. peer whose sales outside China can be read from an original
    tagged, reread = kla()
    supplied = [r for r in rows("data/processed/equipment_peers/supervisor_transcription.csv") if r["issuer"] == "KLA"]
    months = {"quarter": 3, "year_to_date": 9, "fiscal_year": 12}
    if any(tagged[r["period_end"], months[r["measure"]], CHINA] != int(r["china_revenue"]) for r in supplied):
        raise ValueError("A supplied KLA value differs from the filing")
    china, total = data["KLA"][0], periods(kla_rows(tagged, "total"))[0]
    abroad = {q: subtract(total[q][0], china[q][0]) for q in china}
    write("kla_regions", [dict(quarter=q, china_usd_thousand=int(sum(china[q][0]) / 2), elsewhere_usd_thousand=int(sum(abroad[q]) / 2),
                               china_share=float(sum(china[q][0]) / sum(total[q][0])), derivation=china[q][1]) for q in sorted(china)])
    outside = {n: [float(x) for x in relative_change([abroad[q] for q in b], [abroad[q] for q in a])] for n, (b, a, _) in CONTRASTS.items()}
    known = lambda table, n: [table[n, i] for i in PEERS if table[n, i] is not None]
    primary = "2026H1 against 2025H1"
    outcomes = [dict(contrast=n, status=CONTRASTS[n][2], peers=len(known(result, n)), rule_wording=rule_text(known(result, n)),
                     full_unit_rounding=rule_text(known(wide, n))) for n in CONTRASTS]
    write("rule_sensitivity", outcomes)
    shares = revenue_shares(data)
    write("revenue_shares", shares)
    more = changes(with_extension(data))
    extension = [dict(contrast=n, issuer=i, change_lower=float(v[0]), change_upper=float(v[1]), new_in_extension=result[n, i] is None) for (n, i), v in more.items() if v is not None]
    write("extension_contrasts", extension)
    extended_rule = {n: rule_text(known(more, n)) for n in CONTRASTS}
    level_of = {(r["issuer"], r["period"]): r for r in shares}

    # Chinese magnet mass arriving in the United States, by calendar quarter and by each issuer's own months
    magnets = {r["month"]: F(r["mass_kg"]) for r in rows("data/processed/monthly_magnet_trade/country_month.csv") if r["partner_code"] == "156"}
    calendar_months = lambda q: [f"{q[:4]}-{3 * int(q[-1]) - k:02d}" for k in (2, 1, 0)]
    ranking = []
    for name in ("2026Q1 against 2025Q1", "2026Q2 against 2025Q2", primary, "2025H2 against 2024H2"):
        before, after, _ = CONTRASTS[name]
        for issuer in ["ASML", *PEERS]:
            if result[name, issuer] is None:
                continue
            lo, hi = (1 + x for x in result[name, issuer])
            single = data[issuer][0]
            for basis in ("calendar", "issuer fiscal months"):
                if basis == "calendar":
                    pick = calendar_months
                elif issuer == "Applied Materials" and all(q in single for q in before + after):
                    pick = lambda q: fiscal_months(single[q][2])
                else:
                    continue
                kept = sum(magnets[m] for q in after for m in pick(q)) / sum(magnets[m] for q in before for m in pick(q))
                ranking.append(dict(contrast=name, issuer=issuer, magnet_months=basis, magnet_mass_retained=float(kept), equipment_retained_lower=float(lo),
                                    equipment_retained_upper=float(hi), ranking="equipment_kept_less" if hi < kept else "equipment_kept_more" if lo > kept else "unresolved"))
    write("supplier_ranking", ranking)

    fig, ax = plt.subplots(figsize=(6.4, 2.9), constrained_layout=True)
    names = ["ASML", "Tokyo Electron", "KLA", "Applied Materials", "Lam Research"]
    looks = (("2026H1 against 2025H1", "From first half of 2025", "#257de0", -.17), ("2026H1 against 2025H2", "From second half of 2025", "#f47230", .17))
    for contrast, label, color, dy in looks:
        for k, i in enumerate(names):
            v = result[contrast, i]
            if v is None:
                ax.text(1, k + dy, "not supplied", va="center", fontsize=7, color="#666666")
                continue
            lo, hi = (100 * float(x) for x in v)
            mid = (lo + hi) / 2
            ax.barh(k + dy, mid, height=.28, color=color, label=label if k == 0 else None)
            if hi - lo > 1:
                ax.plot([lo, hi], [k + dy] * 2, color="#191919", lw=1.2)
            text = f"{lo:.0f} to {hi:.0f}" if hi - lo > 1 else f"{mid:.1f}"
            ax.text((lo if mid < 0 else hi) + (-1 if mid < 0 else 1), k + dy, text.replace("-", "\u2212"), va="center", ha="right" if mid < 0 else "left", fontsize=7.5, color="#191919")
    ax.axvline(0, color="#666666", lw=.8)
    ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(-75, 32)
    ax.set_xlabel("Change in China sales in the first half of 2026 (%)", fontsize=8, color="#666666")
    ax.grid(axis="x", color="#e6e6e6", lw=.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(colors="#666666", labelsize=8, length=0)
    ax.legend(frameon=False, fontsize=7.5, loc="lower left")
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"equipment_peer_panel.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)

    sources = json.loads((ROOT / "metadata/equipment_peer_sources.json").read_text())
    analysis = dict(
        classification="empirical_descriptive", passed=True, information_cutoff="2026-10-11", rule="configs/claude_iteration2.yaml, equipment_peers",
        registered_outcome=classify(known(result, primary)), peers_in_primary=PEERS, outcomes=outcomes, contrasts=contrasts,
        missing_contrasts=[f"{n}: {i}" for (n, i), v in result.items() if v is None],
        two_estimands=dict(change_in_china_sales="classified by the registered rule", china_share_of_own_revenue="reported beside it and never classified: the registered text mentions both a share and sums"),
        all_five_revenue_shares_fell=all(level_of[i, "2026H1"]["china_share_upper"] < level_of[i, "2025H1"]["china_share_lower"] for i in ["ASML", *PEERS]),
        extension=dict(status="retrospective extension, outside the registered comparison", added=sum(r["new_in_extension"] for r in extension), rule_wording_if_added=extended_rule),
        provenance={
            "ASML": dict(first_extraction="issuer slide images, hashed", originals_in_git=True),
            "Tokyo Electron": dict(first_extraction="issuer PDF files, hashed", originals_in_git=False),
            "KLA": dict(first_extraction="issuer filings, hashed", originals_in_git=False),
            "Applied Materials": dict(first_extraction=sources["provenance_label"], originals_in_git=False),
            "Lam Research": dict(first_extraction=sources["provenance_label"], originals_in_git=False)},
        verification_note="Whether this run read the originals again is recorded in outputs/diagnostics/equipment_source_check.json, because it depends on the checkout. A run without them uses the committed tables.",
        independent_check=sources["independent_check_note"], original_bytes_verified_for_all_us_peers=False,
        supplied_kla_values_equal_to_committed_kla_table=len(supplied),
        kla_change_outside_china=outside, pooled_index=False,
        controlled_tools_identified=False, installed_access_identified=False, domestic_capability_identified=False, causal_effect_identified=False,
        reading="In sales, three of four chosen peers rose year on year and ASML fell by 27 to 35 percent. As a share of own revenue China fell for all five. Neither shows why.")
    (OUT / "analysis.json").write_text(json.dumps(analysis, indent=1) + "\n")
    held = {name: all((ROOT / x["archive_path"]).exists() for x in json.loads((ROOT / f"metadata/{name}_sources.json").read_text())) for name in ("kla", "tokyo_electron")}
    (ROOT / "outputs/diagnostics/equipment_source_check.json").write_text(json.dumps(dict(
        meaning="State of this run only. It differs between a checkout that holds the issuer files and one that does not.",
        kla_filings_present=held["kla"], kla_filings_hashed_and_read_again_in_this_run=reread, kla_values_compared_with="filings" if reread else "committed table only",
        tokyo_electron_reports_present=held["tokyo_electron"], tokyo_electron_reports_read_again_by_this_script=False, applied_materials_and_lam_originals_ever_held=False), indent=1) + "\n")
    for c in contrasts:
        if c["disclosed"]:
            print(f"{c['contrast']:24} {c['issuer']:18} {100 * c['change_lower']:8.3f} {100 * c['change_upper']:8.3f}")
    for r in outcomes + ranking + shares + [r for r in extension if r["new_in_extension"]] + [extended_rule]:
        print(list(r.values()))
    print(analysis["registered_outcome"])


if __name__ == "__main__":
    main()
