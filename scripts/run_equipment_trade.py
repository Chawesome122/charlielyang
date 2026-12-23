"""China's recorded trade in chip-making machines by origin: did foreign access shrink in value, and from whom?

The questions and the classification were fixed in configs/claude_iteration5.yaml before the files were requested.
Customs value is not capability, controlled status, installation or quality.
"""

import csv
import json
from hashlib import sha256
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/equipment_trade"
NAMES = {528: "Netherlands", 392: "Japan", 842: "United States", 410: "Korea", 276: "Germany", 702: "Singapore", 458: "Malaysia", 490: "Taiwan", 156: "China (returned goods)"}
CONTROLLING = (528, 392, 842)
CUTOFF = "2026-10-11"


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.4f}" if isinstance(v, float) else "" if v is None else v for k, v in r.items()} for r in rows)


def partners(source):
    data = (ROOT / source["archive_path"]).read_bytes()
    if sha256(data).hexdigest() != source["sha256"] or source["last_released"] > CUTOFF:
        raise ValueError(source["source_id"])
    out = {}
    for d in json.loads(data)["data"]:
        if out.setdefault(d["partnerCode"], d["primaryValue"]) != d["primaryValue"]:
            raise ValueError("Conflicting partner rows")
    return out


def classify(total, origins):
    """The registered wording. Changes are fractions."""
    if total < -.05:
        return "aggregate_decline"
    return "origin_specific" if min(origins) < -.10 else "no_decline"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plan = yaml.safe_load((ROOT / "configs/claude_iteration5.yaml").read_text())["equipment_trade"]
    sources = [s for s in json.loads((ROOT / "metadata/equipment_trade_sources.json").read_text())["sources"] if s["series"] == "annual"]
    china = {int(s["period"]): partners(s) for s in sources if s["flow"] == "M"}
    mirror = {(s["reporter"], int(s["period"])): partners(s).get(156) for s in sources if s["flow"] == "X"}
    years = sorted(china)
    for y in years:
        parts = sum(v for k, v in china[y].items() if k)
        if abs(parts / china[y][0] - 1) > 1e-4:
            raise ValueError(f"Origins do not sum to the total in {y}")

    levels = [dict(year=y, origin_code=k, origin=NAMES.get(k, str(k)), imports_usd_million=v / 1e6, share_percent=100 * v / china[y][0]) for y in years for k, v in sorted(china[y].items(), key=lambda x: -x[1]) if k]
    write("china_imports_by_origin", levels)
    concentration = [dict(year=y, total_usd_million=china[y][0] / 1e6, three_controlling_origins_percent=100 * sum(china[y].get(k, 0) for k in CONTROLLING) / china[y][0],
                          largest_origin=NAMES.get(max((k for k in china[y] if k), key=china[y].get), ""), largest_percent=100 * max(v for k, v in china[y].items() if k) / china[y][0],
                          largest_if_removed_leaves_percent=100 - 100 * max(v for k, v in china[y].items() if k) / china[y][0]) for y in years]
    write("concentration", concentration)

    both = []
    for (k, y), out in sorted(mirror.items()):
        got = china.get(y, {}).get(k)
        if got and out:
            both.append(dict(year=y, origin=NAMES[k], china_records_usd_million=got / 1e6, exporter_records_usd_million=out / 1e6, ratio_importer_to_exporter=got / out))
    write("mirror", both)

    changes = []
    for a, b in ((2023, 2024), (2024, 2025), (2023, 2025)):
        if a not in china or b not in china:
            continue
        for k in (0, *plan["mirror_reporters"], 458, 490):
            x, y = china[a].get(k), china[b].get(k)
            m = (mirror.get((k, a)), mirror.get((k, b)))
            c, e = (y / x - 1 if x and y else None), (m[1] / m[0] - 1 if all(m) else None)
            changes.append(dict(from_year=a, to_year=b, origin="All origins" if k == 0 else NAMES[k], change_usd_million=(y - x) / 1e6 if x and y else None, china_records_percent=None if c is None else 100 * c,
                                exporter_records_percent=None if e is None else 100 * e, sign_robust="" if e is None or c is None else bool(c * e > 0)))
    write("changes", changes)
    wording = {}
    for a, b in ((2024, 2025), (2023, 2025)):
        rows = {r["origin"]: r for r in changes if (r["from_year"], r["to_year"]) == (a, b)}
        if rows:
            wording[f"{a} to {b}"] = classify(rows["All origins"]["china_records_percent"] / 100, [rows[NAMES[k]]["china_records_percent"] / 100 for k in CONTROLLING])

    # Exploratory, added after the first reading: whose tools carry the Malaysian and Singaporean labels?
    us, my = ({y: china[y].get(k, 0) for y in years} for k in (842, 458))
    lost, gained = us[2024] - us[2025], my[2025] - my[2024]
    pair = [dict(year=y, china_records_malaysia_usd_million=my[y] / 1e6, malaysia_records_exports_usd_million=None if mirror.get((458, y)) is None else mirror[458, y] / 1e6,
                 china_records_singapore_usd_million=china[y].get(702, 0) / 1e6, singapore_records_exports_usd_million=mirror[702, y] / 1e6,
                 singapore_exports_not_matched_usd_million=(mirror[702, y] - china[y].get(702, 0)) / 1e6) for y in years]
    write("label_check", pair)
    kla = {}
    with (ROOT / "outputs/empirical/equipment_peer_panel/kla_regions.csv").open() as f:
        for row in csv.DictReader(f):
            kla.setdefault(int(row["quarter"][:4]), []).append(float(row["china_usd_thousand"]))
    kla = {y: sum(v) for y, v in kla.items() if len(v) == 4}
    share = lambda y, extra=0.: (sum(china[y].get(k, 0) for k in CONTROLLING) + extra) / china[y][0]
    need = share(2024) * china[2025][0] - sum(china[2025].get(k, 0) for k in CONTROLLING)
    exploratory = dict(us_origin_lost_2025_usd_million=lost / 1e6, malaysian_origin_gained_2025_usd_million=gained / 1e6, share_of_gain_that_cancels_us_origin_fall=lost / gained,
                       share_of_gain_that_restores_three_origin_share=need / gained, kla_china_revenue_change_2025_percent=100 * (kla[2025] / kla[2024] - 1))

    show = [(528, "#257de0"), (392, "#f47230"), (842, "#00b894"), (702, "#8a8f98"), (458, "#8b5fbf")]
    fig, ax = plt.subplots(figsize=(6.4, 3.1), constrained_layout=True)
    for k, color in show:
        y = [china[t].get(k, 0) / 1e9 for t in years]
        ax.plot(years, y, color=color, lw=2, marker="o", ms=5)
        ax.annotate(NAMES[k], (years[-1], y[-1]), xytext=(8, 0), textcoords="offset points", va="center", fontsize=8, color="#333333")
    ax.set_ylabel("China's recorded imports, USD billion", fontsize=8, color="#444444")
    ax.set_ylim(0)
    ax.set_xlim(years[0] - .2, years[-1] + 1.3)
    ax.set_xticks(years)
    ax.grid(axis="y", color="#e6e6e6", lw=.7)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(colors="#444444", labelsize=8, length=0)
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"equipment_trade.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)
    result = dict(classification="retrospective_observed_trade_records", passed=True, registered_wording=wording, years=years, capability_identified=False, controlled_tools_identified=False,
                  installed_access_identified=False, control_behind_origin_identified=False, exploratory=exploratory, policy_effect_identified=False, original_at_vintage_bytes_certified=False,
                  largest_mirror_gap_ratio=[min(r["ratio_importer_to_exporter"] for r in both), max(r["ratio_importer_to_exporter"] for r in both)])
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in concentration + changes + both:
        print([round(v, 3) if isinstance(v, float) else v for v in r.values()])


if __name__ == "__main__":
    main()
