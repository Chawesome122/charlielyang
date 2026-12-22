"""Compare Tokyo Electron's and ASML's China sales under the rule fixed before acquisition."""

import csv
import json
import subprocess
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from weaponized.semiconductors.peer_sales import (calendar, classify, printed_interval, regional_table, relative_change, report_identity, share_interval)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/equipment_peers"
DATA = ROOT / "data/processed/tokyo_electron"
CONTRASTS = {
    "2026H1 against 2025H1": (("2025Q1", "2025Q2"), ("2026Q1", "2026Q2")),
    "2026H1 against 2025H2": (("2025Q3", "2025Q4"), ("2026Q1", "2026Q2")),
    "2026Q2 against 2024Q2": (("2024Q2",), ("2026Q2",)),
    "2025Q4 against 2024Q3": (("2024Q3",), ("2025Q4",)),
}
CUTOFF = "2026-10-11"
MISSING = {
    "Applied Materials": "ir.appliedmaterials.com refused the automated request (HTTP 403)",
    "Lam Research": "www.sec.gov refused the undeclared automated request (HTTP 403)",
    "KLA": "investor site not reachable and www.sec.gov refused the automated request (HTTP 403)",
}


def write(name, rows, folder=OUT):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{float(v):.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def elsewhere_asml(total, pct):
    """Sales outside China. Totals from 2026 are printed in tenths of a billion euros."""
    half = 50 if total % 100 == 0 else .5
    return (total - half) * (99.5 - pct) / 100, (total + half) * (100.5 - pct) / 100


def tokyo_electron():
    """Use the committed transcription. Where the issuer's reports are present, repeat the extraction and compare."""
    files = [DATA / "regional_sales.csv", DATA / "report_index.csv"]
    records = [r for r in json.loads((ROOT / "metadata/tokyo_electron_sources.json").read_text()) if r["kind"] == "presentations"]
    present = all((ROOT / r["archive_path"]).exists() for r in records)
    if present:
        tel, reports = extract(records)
        fresh = [[dict(quarter=q, region=k, jpy_billion=f"{float(v):.1f}") for q, row in tel.items() for k, v in row.items()], [{k: str(v) for k, v in r.items()} for r in reports]]
        for path, rows in zip(files, fresh):
            if path.exists():
                with path.open(encoding="utf-8") as f:
                    if list(csv.DictReader(f)) != rows:
                        raise ValueError(f"Committed transcription differs from the reports: {path.name}")
            else:
                write(path.stem, rows, DATA)
    tables = []
    for path in files:
        with path.open(encoding="utf-8") as f:
            tables.append(list(csv.DictReader(f)))
    values = {}
    for r in tables[0]:
        values.setdefault(r["quarter"], {})[r["region"]] = Fraction(r["jpy_billion"])
    return values, tables[1], present


def extract(records):
    """Every eligible quarterly table, with a check that later reports did not revise a value."""
    values, reports = {}, []
    for record in records:
        data = (ROOT / record["archive_path"]).read_bytes()
        if sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"Changed source {record['source_id']}")
        text = subprocess.run(["pdftotext", "-layout", str(ROOT / record["archive_path"]), "-"], capture_output=True, text=True, check=True).stdout
        quarter, day = report_identity(text)
        printed = datetime.strptime(day, "%B %d, %Y").date().isoformat()
        if printed > CUTOFF:
            raise ValueError("Report after the information cutoff")
        try:
            page, table = regional_table(text, quarter)
        except ValueError:
            reports.append(dict(source_id=record["source_id"], printed_date=printed, page="", quarters=0, sha256=record["sha256"]))
            continue
        reports.append(dict(source_id=record["source_id"], printed_date=printed, page=page, quarters=len(table), sha256=record["sha256"]))
        for q, row in table.items():
            if values.setdefault(q, row) != row:
                raise ValueError(f"Revised value for {q}")
    return {calendar(q): row for q, row in sorted(values.items())}, sorted(reports, key=lambda r: r["printed_date"])


def main():
    tel, reports, reread = tokyo_electron()
    series, rows = {"ASML": {}, "Tokyo Electron": {}}, []
    with (ROOT / "outputs/empirical/china_system_sales/quarterly_intervals.csv").open() as f:
        for r in csv.DictReader(f):
            if r["quarter"] in tel:
                pct = float(r["china_pct"])
                series["ASML"][r["quarter"]] = (float(r["china_total_lower_r0.5"]), float(r["china_total_upper_r0.5"]), (pct - .5) / 100, (pct + .5) / 100,
                                                float(r["total_eur_m"]), *elsewhere_asml(float(r["total_eur_m"]), pct))
    for q, regions in tel.items():
        parts = {k: printed_interval(v) for k, v in regions.items()}
        amount, share = parts["China"], share_interval(parts["China"], list(parts.values()))
        series["Tokyo Electron"][q] = (*map(float, amount), *map(float, share), float(sum(regions.values())),
                                         *(float(sum(v[k] for name, v in parts.items() if name != "China")) for k in (0, 1)))
    for issuer, s in series.items():
        for q, v in s.items():
            rows.append(dict(issuer=issuer, unit="EUR million" if issuer == "ASML" else "JPY billion", quarter=q, china_lower=v[0], china_upper=v[1],
                             china_share_lower=v[2], china_share_upper=v[3], printed_total=v[4]))
    write("quarterly", rows)

    contrasts, primary = [], []
    for name, (before, after) in CONTRASTS.items():
        for issuer, s in series.items():
            china = relative_change([s[q][:2] for q in before], [s[q][:2] for q in after])
            rest = relative_change([s[q][5:] for q in before], [s[q][5:] for q in after])
            share = [[sum(s[q][k] * s[q][4] for q in qs) / sum(s[q][4] for q in qs) for k in (2, 3)] for qs in (before, after)]
            contrasts.append(dict(contrast=name, issuer=issuer, china_change_lower=china[0], china_change_upper=china[1], elsewhere_change_lower=rest[0],
                                  elsewhere_change_upper=rest[1], share_before=sum(share[0]) / 2, share_after=sum(share[1]) / 2))
            if issuer != "ASML" and name.startswith("2026H1 against 2025H1"):
                primary.append(china)
    write("contrasts", contrasts)

    # Does the choice of supplier change which side kept more of its flow?
    magnets = {}
    with (ROOT / "data/processed/monthly_magnet_trade/country_month.csv").open() as f:
        for r in csv.DictReader(f):
            if r["partner_code"] == "156":
                q = f"{r['month'][:4]}Q{(int(r['month'][5:]) + 2) // 3}"
                magnets[q] = magnets.get(q, 0) + float(r["mass_kg"])
    ranking = []
    for a in magnets:
        for b in magnets:
            if a < b and a[-1] == b[-1] and all(q in series["ASML"] for q in (a, b)):
                kept = magnets[b] / magnets[a]
                row = dict(before=a, after=b, magnet_mass_retained=kept)
                for issuer, s in series.items():
                    lo, hi = (1 + x for x in relative_change([s[a][:2]], [s[b][:2]]))
                    key = issuer.lower().replace(" ", "_")
                    row |= {f"{key}_lower": lo, f"{key}_upper": hi,
                            f"{key}_ranking": "equipment_kept_less" if hi < kept else "equipment_kept_more" if lo > kept else "unresolved"}
                ranking.append(row)
    write("supplier_ranking", ranking)
    disagree = sum(r["asml_ranking"] != r["tokyo_electron_ranking"] for r in ranking)

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
    quarters = list(tel)
    for (issuer, s), color in zip(series.items(), ("#257de0", "#f47230")):
        mid = [sum(s[q][:2]) / 2 for q in quarters]
        base = sum(mid[quarters.index(q)] for q in ("2025Q1", "2025Q2")) / 2
        axes[0].plot(quarters, [100 * m / base for m in mid], color=color, lw=2, marker="o", ms=4, label=issuer)
        axes[1].plot(quarters, [50 * (s[q][2] + s[q][3]) for q in quarters], color=color, lw=2, marker="o", ms=4)
    for ax, title in zip(axes, ("China sales, first half of 2025 = 100", "China's share of the issuer's sales (%)")):
        ax.set_title(title, fontsize=9, loc="left", color="#191919")
        ax.set_ylim(0)
        ax.set_xticks(quarters[::4], quarters[::4])
        ax.grid(axis="y", color="#e6e6e6", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#666666")
        ax.tick_params(colors="#666666", labelsize=8, length=0)
    axes[0].legend(frameon=False, fontsize=8, loc="lower left")
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"equipment_peers.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)

    result = dict(classification="empirical_descriptive", passed=True, peers_available=["Tokyo Electron"], peers_missing=MISSING,
                  predefined_rule="configs/claude_iteration2.yaml, equipment_peers", rule_outcome=classify(primary),
                  quarters=[quarters[0], quarters[-1]], later_reports_revised_a_value=False, reports_with_table=sum(int(r["quarters"]) > 0 for r in reports), information_cutoff=CUTOFF, contrasts=contrasts,
                  same_quarter_rankings=len(ranking), rankings_that_depend_on_supplier=disagree,
                  controlled_tools_identified=False, installed_access_identified=False, domestic_capability_identified=False, causal_effect_identified=False,
                  other_peers_acquired=False,
                  category_difference="ASML's split covers net system sales. Tokyo Electron's split covers all net sales, including parts and services.",
                  nonidentification="Sales by destination do not measure controlled tools, installed access, yield or domestic capability.")
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    for c in contrasts:
        print({k: round(v, 4) if isinstance(v, float) else v for k, v in c.items()})
    print("rankings that change with supplier:", disagree, "of", len(ranking))
    print(result["rule_outcome"], "original reports reread:", reread)


if __name__ == "__main__":
    main()
