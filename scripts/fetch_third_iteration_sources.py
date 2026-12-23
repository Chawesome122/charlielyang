"""Archive KLA's periodic reports and the annual magnet exports of China, Taiwan and Vietnam.

UN annual files are current versions. Each reporter's release clock is stored beside them.
KLA's reports stay outside Git. Every request uses a generic client name.
"""

import argparse
import json
import time
from pathlib import Path

from fetch_second_iteration_sources import UN, get, store

ROOT = Path(__file__).resolve().parents[1]
KLA = "https://ir.kla.com/sec-filings/all-sec-filings/content/"
# (period end, form, accession number, filing date printed in KLA's own list)
FILINGS = (("2024-03-31", "10-Q", "0000319201-24-000012", "2024-04-26"), ("2024-06-30", "10-K", "0000319201-24-000021", "2024-08-05"),
           ("2024-09-30", "10-Q", "0000319201-24-000027", "2024-10-31"), ("2024-12-31", "10-Q", "0000319201-25-000006", "2025-01-31"),
           ("2025-03-31", "10-Q", "0000319201-25-000012", "2025-05-01"), ("2025-06-30", "10-K", "0000319201-25-000024", "2025-08-08"),
           ("2025-09-30", "10-Q", "0000319201-25-000034", "2025-10-31"), ("2025-12-31", "10-Q", "0000319201-26-000008", "2026-01-30"),
           ("2026-03-31", "10-Q", "0000319201-26-000016", "2026-04-30"), ("2026-06-30", "10-K", "0000319201-26-000027", "2026-08-06"))
# (series, reporter, flow, years)
ANNUAL = (("china_exports", 156, "X", (2023, 2024, 2025)), ("taiwan_exports", 490, "X", (2023, 2024)), ("vietnam_exports", 704, "X", (2023,)),
          ("us_imports", 842, "M", (2023, 2024, 2025)))


def whole_page(url):
    """KLA's server sometimes closes the connection early without an error, so an unfinished page is asked for again."""
    for _ in range(8):
        data = get(url)
        if data.rstrip().endswith(b"</html>"):
            return data
        time.sleep(2)
    raise ValueError(f"Incomplete page: {url}")


def reports():
    out = []
    for end, form, number, filed in FILINGS:
        url = f"{KLA}{number}/klac-{end.replace('-', '')}.htm"
        out.append(store("kla", ".htm", f"KLA-{form}-{end}", url, whole_page(url), form=form, period_end=end, info_public_date=filed))
        time.sleep(1)
    return out


def annual():
    out = []
    for series, reporter, flow, years in ANNUAL:
        url = f"{UN}/getDA/C/A/HS?reporterCode={reporter}"
        clock = get(url)
        release = {r["period"]: (r["firstReleased"][:10], r["lastReleased"][:10]) for r in json.loads(clock)["data"]}
        out.append(store("annual_magnet_exports", ".json", f"UN-{series}-CLOCKS", url, clock, series="release_clocks", period=""))
        for year in years:
            time.sleep(3)
            url = f"{UN}/preview/C/A/HS?reporterCode={reporter}&period={year}&cmdCode=850511&flowCode={flow}&customsCode=C00&motCode=0&partner2Code=0"
            data = get(url)
            body = json.loads(data)
            if body.get("error") or not 0 < body["count"] < 500:
                raise ValueError(f"Incomplete answer for {series} {year}")
            first, last = release[year]
            out.append(store("annual_magnet_exports", ".json", f"UN-{series}-{year}", url, data, series=series, period=str(year), first_released=first,
                             last_released=last, eligible_from_date=last))
        time.sleep(3)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("kla", "annual_magnet_exports"))
    only = parser.parse_args().only
    for name, job in (("kla", reports), ("annual_magnet_exports", annual)):
        if only in (None, name):
            rows = job()
            (ROOT / f"metadata/{name}_sources.json").write_text(json.dumps(rows, indent=1) + "\n")
            print(name, len(rows), [r.get("last_released") for r in rows])


if __name__ == "__main__":
    main()
