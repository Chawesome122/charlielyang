"""Archive Japan's reported magnet trade and Tokyo Electron's quarterly reports.

UN monthly files are current versions. Their release clocks are stored beside them.
Every request uses a generic client name.
"""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UN = "https://comtradeapi.un.org/public/v1"
TEL = "https://www.tel.com/ir/library/report/"
MONTHS = [f"{y}{m:02d}" for y in (2024, 2025, 2026) for m in range(1, 13) if (y, m) <= (2026, 7)]
EXPORTER_MONTHS = [f"{y}{m:02d}" for y in (2024, 2025) for m in range(6, 13)]
# (name, flow, code, partner). An empty partner returns every partner.
SERIES = (("exports_magnets", "X", "850511", ""), ("imports_magnets", "M", "850511", ""),
          ("imports_rare_earth_metals", "M", "280530", ""), ("imports_rare_earth_compounds", "M", "284690", ""))
# fiscal quarter -> folder and file. FY2027 Q2 was published after the information cutoff and is not listed.
FOLDERS = {"fy23q3": "a4fd9v000000007q", "fy23q4": "a4fd9v000000004h", "fy24q1": "ta7l33000000009p", "fy24q2": "plgm7r000000003e",
           "fy24q3": "a5hghd00000000bq", "fy24q4": "ll4pka00000000l9", "fy25q1": "tpc8u500000000s3", "fy25q2": "o6kifa00000000nf",
           "fy25q3": "c2l1qi00000000sj", "fy25q4": "l8gqgo00000000gl", "fy26q1": "cpkomu00000000kv", "fy26q2": "n0n82r00000000hl",
           "fy26q3": "qemr4i00000000dj", "fy26q4": "pjuomj00000000tf", "fy27q1": "i242su0000000goz"}


def get(url):
    for wait in (3, 8, 20, None):
        try:
            with urlopen(Request(url, headers={"User-Agent": "AcademicResearchReplication/1.0"}), timeout=60) as r:
                return r.read()
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)


def store(folder, suffix, source_id, url, data, **extra):
    digest = sha256(data).hexdigest()
    path = ROOT / "data/raw" / folder / f"{digest}{suffix}"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(data)
    return dict(source_id=source_id, source_url=url, archive_path=str(path.relative_to(ROOT)), sha256=digest, size=len(data),
                retrieved_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), original_at_vintage_bytes_certified=False, **extra)


def trade():
    url = f"{UN}/getDA/C/M/HS?reporterCode=392"
    clock = get(url)
    release = {str(r["period"]): (r["firstReleased"][:10], r["lastReleased"][:10]) for r in json.loads(clock)["data"]}
    out = [store("japan_magnet_trade", ".json", "UN-JP-RELEASE-CLOCKS", url, clock, period="", series="release_clocks", first_released="", last_released="")]
    for name, flow, code, partner in SERIES:
        for month in MONTHS:
            url = f"{UN}/preview/C/M/HS?reporterCode=392&period={month}&cmdCode={code}&flowCode={flow}" + (f"&partnerCode={partner}" if partner else "")
            data = get(url)
            body = json.loads(data)
            if body.get("error") or body["count"] >= 500:
                raise ValueError(f"Incomplete answer for {name} {month}")
            first, last = release[month]
            out.append(store("japan_magnet_trade", ".json", f"UN-JP-{name}-{month}", url, data, period=month, series=name, first_released=first, last_released=last))
            time.sleep(.7)
    return out


def mirror():
    """United States imports under the same six-digit heading, for the matched comparison."""
    url = f"{UN}/getDA/C/M/HS?reporterCode=842"
    clock = get(url)
    release = {str(r["period"]): (r["firstReleased"][:10], r["lastReleased"][:10]) for r in json.loads(clock)["data"]}
    out = [store("us_magnet_mirror", ".json", "UN-US-RELEASE-CLOCKS", url, clock, period="", series="us_release_clocks", first_released="", last_released="")]
    for month in MONTHS:
        url = f"{UN}/preview/C/M/HS?reporterCode=842&period={month}&cmdCode=850511&flowCode=M&partnerCode=392"
        data = get(url)
        if json.loads(data).get("error"):
            raise ValueError(month)
        first, last = release[month]
        out.append(store("us_magnet_mirror", ".json", f"UN-US-imports_from_japan-{month}", url, data, period=month, series="us_imports_from_japan",
                         first_released=first, last_released=last))
        time.sleep(1.5)
    return out


def exporters():
    """Every reporting country's exports of the heading to the United States, with each country's release clock."""
    out = []
    for month in EXPORTER_MONTHS:
        for series, url in (("exports_to_us", f"{UN}/preview/C/M/HS?period={month}&cmdCode=850511&flowCode=X&partnerCode=842"),
                            ("exporter_clocks", f"{UN}/getDA/C/M/HS?period={month}")):
            data = get(url)
            body = json.loads(data)
            if body.get("error") or (series == "exports_to_us" and body["count"] >= 500):
                raise ValueError(f"Incomplete answer for {series} {month}")
            out.append(store("world_magnet_exports", ".json", f"UN-{series}-{month}", url, data, period=month, series=series))
            time.sleep(1.5)
    return out


def reports():
    out = []
    for quarter, folder in FOLDERS.items():
        for kind in ("presentations", "tanshin"):
            url = f"{TEL}{folder}-att/{quarter}{kind}-e.pdf"
            out.append(store("tokyo_electron", ".pdf", f"TEL-{quarter.upper()}-{kind.upper()}", url, get(url), fiscal_quarter=quarter.upper(), kind=kind))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("trade", "reports", "mirror", "exporters"))
    args = parser.parse_args()
    jobs = {"trade": (trade, "japan_magnet_trade"), "reports": (reports, "tokyo_electron"), "mirror": (mirror, "us_magnet_mirror"),
            "exporters": (exporters, "world_magnet_exports")}
    with ThreadPoolExecutor(2) as pool:
        for (_, name), rows in zip([j for k, j in jobs.items() if args.only in (None, k)],
                                   pool.map(lambda j: j[0](), [j for k, j in jobs.items() if args.only in (None, k)])):
            (ROOT / f"metadata/{name}_sources.json").write_text(json.dumps(rows, indent=1) + "\n")
            print(name, len(rows))


if __name__ == "__main__":
    main()
