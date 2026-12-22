"""Certificates that hold while responses, growth rates and depreciation rates all vary at once."""

import csv
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

from build_feedback_certificates import ROOT, exact, propose, registered

# center response pair, response half-width, relative half-width of each rate, state and parameter degree
CASES = (("0", "0", "1/5", "1/10", 5, 2), ("7/10", "7/10", "1/40", "1/40", 7, 2), ("-7/10", "-7/10", "1/40", "1/40", 7, 2),
         ("7/10", "-7/10", "1/100", "1/100", 7, 2),
         ("7/10", "7/10", "1/100", "1/100", 7, 2), ("-7/10", "-7/10", "1/200", "1/200", 7, 2), ("7/10", "-7/10", "1/400", "1/400", 7, 2))


def build(case):
    x, y, width, share, degree, order = case
    p = registered() | dict(beta=[x, y])
    moves = [{"beta": [width, "0"]}, {"beta": ["0", width]}]
    for name in ("growth", "delta"):
        for i in range(2):
            step = ["0", "0"]
            step[i] = str(Q(p[name][i]) * Q(share))
            moves.append({name: step})
    cert, _ = propose(f"region: responses ({float(Q(x)):+.2f},{float(Q(y)):+.2f}) +-{float(Q(width)):g}, rates +-{float(Q(share)):.2%}",
                      p, moves, degree, order)
    try:
        result = exact.verify(cert, extra=2)
        return cert, dict(name=cert["name"], accepted=True, reason=f"contraction {float(result['contraction']):.2e}")
    except exact.Refused as why:
        return None, dict(name=cert["name"], accepted=False, reason=str(why))


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(build, CASES, chunksize=1))
    text = json.dumps({"certificates": [c for c, _ in found if c]}, separators=(",", ":")) + "\n"
    with open(ROOT / "certificates/parameter_regions.json.gz", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
        g.write(text.encode())
    with open(ROOT / "outputs/scenario/feedback_certificates/search_log_regions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["name", "accepted", "reason"], lineterminator="\n")
        w.writeheader()
        w.writerows(r for _, r in found)
    for _, r in found:
        print(r)
