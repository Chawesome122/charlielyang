"""Complete the registered peer comparison with the supplied values for the three U.S. suppliers."""

import csv
import json
from fractions import Fraction as F
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.semiconductors.peer_panel import add, fiscal_months, periods, rule_text
from weaponized.semiconductors.peer_sales import classify, printed_interval, relative_change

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


def panel(width=F(1, 2)):
    """Quarterly and half-year intervals by issuer. Nothing is summed across issuers."""
    supplied, out = rows("data/processed/equipment_peers/supervisor_transcription.csv"), {}
    for name in PEERS[:3]:
        out[name] = periods([r for r in supplied if r["issuer"] == name], width)
    out["Tokyo Electron"] = ({r["quarter"]: (printed_interval(F(r["jpy_billion"])), "printed", None)
                              for r in rows("data/processed/tokyo_electron/regional_sales.csv") if r["region"] == "China"}, {})
    out["ASML"] = ({r["quarter"]: ((F(r["china_lower"]), F(r["china_upper"])), "total times rounded share", None)
                    for r in rows("outputs/empirical/equipment_peers/quarterly.csv") if r["issuer"] == "ASML"}, {})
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
                      disclosed=v is not None) for (n, i), v in result.items()]
    write("contrasts", contrasts)
    known = lambda table, n: [table[n, i] for i in PEERS if table[n, i] is not None]
    primary = "2026H1 against 2025H1"
    outcomes = [dict(contrast=n, status=CONTRASTS[n][2], peers=len(known(result, n)), rule_wording=rule_text(known(result, n)),
                     full_unit_rounding=rule_text(known(wide, n))) for n in CONTRASTS]
    write("rule_sensitivity", outcomes)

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
        provenance={i: "issuer PDF with archived hash" if i in ("ASML", "Tokyo Electron") else sources["provenance_label"] for i in ["ASML", *PEERS]},
        original_bytes_verified_for_us_peers=False, us_peer_non_china_revenue_available=False, pooled_index=False,
        controlled_tools_identified=False, installed_access_identified=False, domestic_capability_identified=False, causal_effect_identified=False,
        reading="The severe year-on-year fall was not shared by the four chosen peers. It does not show that ASML alone declined, or why.")
    (OUT / "analysis.json").write_text(json.dumps(analysis, indent=1) + "\n")
    for c in contrasts:
        if c["disclosed"]:
            print(f"{c['contrast']:24} {c['issuer']:18} {100 * c['change_lower']:8.3f} {100 * c['change_upper']:8.3f}")
    for r in outcomes + ranking:
        print(list(r.values()))
    print(analysis["registered_outcome"])


if __name__ == "__main__":
    main()
