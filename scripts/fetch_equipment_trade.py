"""Archive annual trade in chip-making machines (HS 8486.20) between China and its main suppliers.

UN annual files are current versions. Each reporter's release clock is stored beside them.
The design is fixed in configs/claude_iteration5.yaml. Every request uses a generic client name.
"""

import json
import time
from pathlib import Path

import yaml

from fetch_second_iteration_sources import UN, get, store

ROOT = Path(__file__).resolve().parents[1]
CUTOFF = "2026-10-11"


def main():
    plan = yaml.safe_load((ROOT / "configs/claude_iteration5.yaml").read_text())["equipment_trade"]
    out, skipped = [], []
    for reporter, flow in [(plan["reporter_primary"], "M"), *((r, "X") for r in (*plan["mirror_reporters"], *plan["exploratory"]["mirror_reporters_added"]))]:
        url = f"{UN}/getDA/C/A/HS?reporterCode={reporter}"
        clock = get(url)
        release = {r["period"]: (r["firstReleased"][:10], r["lastReleased"][:10]) for r in json.loads(clock)["data"]}
        out.append(store("equipment_trade", ".json", f"UN-8486-{reporter}-CLOCKS", url, clock, series="release_clocks", reporter=reporter, period=""))
        for year in plan["years"]:
            if year not in release or release[year][1] > CUTOFF:
                skipped.append(dict(reporter=reporter, period=year, last_released=release.get(year, ("", "none"))[1]))
                continue
            time.sleep(3)
            partner = "" if flow == "M" else f"&partnerCode={plan['reporter_primary']}"
            url = f"{UN}/preview/C/A/HS?reporterCode={reporter}&period={year}&cmdCode=848620&flowCode={flow}{partner}&customsCode=C00&motCode=0&partner2Code=0"
            data = get(url)
            body = json.loads(data)
            if body.get("error") or not body["count"] < 500:
                raise ValueError(f"Incomplete answer for {reporter} {year}")
            out.append(store("equipment_trade", ".json", f"UN-8486-{reporter}-{flow}-{year}", url, data, series="annual", reporter=reporter, flow=flow, period=str(year),
                             first_released=release[year][0], last_released=release[year][1], eligible_from_date=release[year][1], rows=body["count"]))
            print(reporter, year, body["count"], release[year], flush=True)
        time.sleep(3)
    (ROOT / "metadata/equipment_trade_sources.json").write_text(json.dumps(dict(sources=out, not_admitted=skipped), indent=1) + "\n")
    print("not admitted", skipped)


if __name__ == "__main__":
    main()
