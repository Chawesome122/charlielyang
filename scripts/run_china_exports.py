"""China's annual magnet exports by destination, set against U.S. records of Chinese origin.

One accounting identity is used. China's exports to the United States less U.S. imports of Chinese origin equal
direct Chinese shipments the U.S. records under another origin, less Chinese goods arriving from third countries,
plus timing and valuation differences. The parts are not separately observed.
"""

import csv
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/china_exports"
US, CHINA, JAPAN, WORLD = 842, 156, 392, 0
# East Asian and North American trading partners. The list was written after the 2025 file had been seen.
HUBS = {392: "Japan", 704: "Vietnam", 490: "Taiwan", 344: "Hong Kong", 410: "Korea", 764: "Thailand", 458: "Malaysia", 702: "Singapore", 608: "Philippines",
        484: "Mexico", 124: "Canada"}


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.3f}" if isinstance(v, float) else "" if v is None else v for k, v in r.items()} for r in table)


def archived(source):
    data = (ROOT / source["archive_path"]).read_bytes()
    if sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(source["source_id"])
    return json.loads(data)


def partners(body):
    """One row per partner. Identical repeats count once and conflicts are an error."""
    out = {}
    for d in body["data"]:
        row = (d["netWgt"], d["fobvalue"], bool(d["isNetWgtEstimated"]))
        if out.setdefault(d["partnerCode"], row) != row:
            raise ValueError("Conflicting partner rows")
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = json.loads((ROOT / "metadata/annual_magnet_exports_sources.json").read_text())
    table = {(s["series"], int(s["period"])): partners(archived(s)) for s in sources if s["period"]}
    late = [s["source_id"] for s in sources if s["period"] and s["last_released"] > "2026-10-11"]
    if late:
        raise ValueError(f"Released after the cutoff: {late}")
    line = {}
    with (ROOT / "data/processed/monthly_magnet_trade/country_month.csv").open() as f:
        for r in csv.DictReader(f):
            line[int(r["month"][:4]), int(r["partner_code"])] = line.get((int(r["month"][:4]), int(r["partner_code"])), 0) + float(r["mass_kg"]) / 1000

    mirror = []
    for year in (2023, 2024, 2025):
        (kg, fob, est), (_, customs, _) = table["china_exports", year][US], table["us_imports", year][CHINA]
        mirror.append(dict(year=year, china_exports_to_us_usd_million=fob / 1e6, us_imports_of_chinese_origin_usd_million=customs / 1e6, difference_usd_million=(fob - customs) / 1e6,
                           us_imports_of_japanese_origin_usd_million=table["us_imports", year][JAPAN][1] / 1e6, china_exports_to_us_t=kg / 1000, china_mass_estimated=est,
                           us_sintered_line_chinese_origin_t=line.get((year, CHINA)), us_sintered_line_japanese_origin_t=line.get((year, JAPAN))))
    write("mirror", mirror)

    before, after = table["china_exports", 2024], table["china_exports", 2025]
    changes = []
    for code in sorted((set(before) | set(after)) - {WORLD}):
        a, b = before.get(code, (0, 0, False)), after.get(code, (0, 0, False))
        changes.append(dict(partner_code=code, hub=HUBS.get(code, ""), china_exports_2024_t=a[0] / 1000, china_exports_2025_t=b[0] / 1000, change_t=(b[0] - a[0]) / 1000,
                            change_usd_million=(b[1] - a[1]) / 1e6, mass_estimated=a[2] or b[2]))
    write("destination_changes", sorted(changes, key=lambda r: -r["change_t"]))

    # Japan's own record of the same shipments
    japan = {2024: 0., 2025: 0.}
    for s in json.loads((ROOT / "metadata/japan_magnet_trade_sources.json").read_text()):
        if s["series"] == "imports_magnets" and int(s["period"][:4]) in japan:
            found = {d["netWgt"] for d in archived(s)["data"] if d["partnerCode"] == CHINA and d["partner2Code"] == 0 and d["customsCode"] == "C00" and d["motCode"] == 0}
            if len(found) != 1:
                raise ValueError(s["source_id"])
            japan[int(s["period"][:4])] += found.pop() / 1000

    taiwan, vietnam = table["taiwan_exports", 2024], table["vietnam_exports", 2023]
    others = [dict(reporter=n, latest_year=y, exports_to_us_usd_million=t[US][1] / 1e6, exports_to_us_t=t[US][0] / 1000, exports_to_japan_usd_million=t[JAPAN][1] / 1e6,
                   exports_total_usd_million=t[WORLD][1] / 1e6, mass_estimated=t[US][2], us_imports_of_that_origin_usd_million=table["us_imports", y][c][1] / 1e6)
              for n, y, t, c in (("Taiwan", 2024, taiwan, 490), ("Vietnam", 2023, vietnam, 704))]
    write("taiwan_vietnam", others)

    risers = [r["hub"] for r in changes if r["hub"] and r["change_t"] > 0]
    d24, d25 = mirror[1]["difference_usd_million"], mirror[2]["difference_usd_million"]
    out = dict(classification="empirical_descriptive", passed=True, information_cutoff="2026-10-11", hub_list_fixed_before_data=False, difference_2024_usd_million=d24, difference_2025_usd_million=d25,
               difference_change_usd_million=d25 - d24, japanese_origin_gain_usd_million=mirror[2]["us_imports_of_japanese_origin_usd_million"] - mirror[1]["us_imports_of_japanese_origin_usd_million"],
               hubs_with_more_chinese_magnets=risers, hub_changes_t={r["hub"]: round(r["change_t"], 1) for r in changes if r["hub"]},
               japan_recorded_imports_from_china_t=japan, monthly_chinese_exports_2025_available=False, vietnam_after_2023_available=False, taiwan_2025_available=False,
               dispatch_route_identified=False, misdeclaration_shown=False, misdeclaration_excluded=False, china_content_identified=False, original_at_vintage_bytes_certified=False)
    (OUT / "analysis.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    for r in mirror + others:
        print(r)


if __name__ == "__main__":
    main()
