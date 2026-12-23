"""Exact long-run statements on the whole certified response square, and a summary of the retention tie.

certificates/verify_rest.py decides everything. This script runs it on all cells and condenses its output.
"""

import csv
import json
import subprocess
import sys
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/rest_state"
QUESTIONS = {
    "dL_0_0": (-1, "U.S. long-run leverage falls when China adapts more"), "dL_1_1": (-1, "Chinese long-run leverage falls when the U.S. adapts more"),
    "dL_0_1": (-1, "U.S. long-run leverage falls when the U.S. adapts more"), "dL_1_0": (-1, "Chinese long-run leverage falls when China adapts more"),
    "dKept_0_0": (-1, "The share of U.S. leverage kept falls when China adapts more"), "dKept_1_1": (-1, "The share of Chinese leverage kept falls when the U.S. adapts more"),
    "dGap_0": (-1, "The U.S. relative advantage in retention falls when China adapts more"), "dGap_1": (1, "The U.S. relative advantage in retention rises when the U.S. adapts more")}


def directed(x, way):
    """Four decimals, rounded outward."""
    n = x * 10**4
    n = n.numerator // n.denominator if way == ROUND_FLOOR else -(-n.numerator // n.denominator)
    return f"{Decimal(n).scaleb(-4):f}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = OUT / "tiles.json"
    code = subprocess.call([sys.executable, str(ROOT / "certificates/verify_rest.py"), str(ROOT / "certificates/response_square.json.gz"), "--json", str(raw), "--workers", "4"])
    tiles = json.loads(raw.read_text())
    good = [t for t in tiles if "refused" not in t]
    area = lambda t: (float(Q(t["beta"][0][1]) - Q(t["beta"][0][0]))) * float(Q(t["beta"][1][1]) - Q(t["beta"][1][0]))
    total = sum(map(area, tiles))
    table = []
    for key, (want, words) in QUESTIONS.items():
        decided = [t for t in good if (Q(t[key][1]) < 0 if want < 0 else Q(t[key][0]) > 0)]
        table.append(dict(quantity=key, statement=words, decided_tiles=len(decided), tiles=len(tiles), decided_area_share=round(sum(map(area, decided)) / total, 6),
                          lowest=directed(min(Q(t[key][0]) for t in good), ROUND_FLOOR), highest=directed(max(Q(t[key][1]) for t in good), ROUND_CEILING)))
    with (OUT / "signs.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in table)
    near = [t for t in good if Q(t["gap"][0]) <= 0 <= Q(t["gap"][1])]            # tiles the tie may cross
    slopes = [(-Q(t["dGap_0"][1]) / Q(t["dGap_1"][1]), -Q(t["dGap_0"][0]) / Q(t["dGap_1"][0])) for t in near if Q(t["dGap_1"][0]) > 0 and Q(t["dGap_0"][1]) < 0]
    monotone = all(r["decided_tiles"] == r["tiles"] for r in table if r["quantity"].startswith("dGap"))
    result = dict(classification="hypothetical_scenario", passed=code == 0 and len(good) == len(tiles), tiles=len(tiles), tiles_with_one_attracting_rest_state=len(good),
                  slowest_contraction_rate=min(float(Q(t["contraction_rate"])) if isinstance(t["contraction_rate"], str) else float(t["contraction_rate"]) for t in good) if good else None,
                  contraction_rate_is_negative_log_norm=True, retention_gap_monotone_everywhere=monotone, tie_is_one_increasing_curve=monotone,
                  tie_slope_bounds=[float(min(a for a, _ in slopes)), float(max(b for _, b in slopes))] if slopes else None,
                  tiles_the_tie_may_cross=len(near), rest_state_unique_for_this_policy_only=True, global_equilibrium_uniqueness=False, parameters_empirical=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in table:
        print(*r.values())
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
