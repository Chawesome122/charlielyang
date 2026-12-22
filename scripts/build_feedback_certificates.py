"""Search for pinned equilibrium certificates and keep those the standalone verifier accepts.

Writes certificates/points.json (common and unequal single responses, plus the
registered scenario variants) and certificates/response_square.json.gz (cells
covering every pair of responses in [-0.7, 0.7]^2). Refused proposals are kept
in outputs/scenario/feedback_certificates/search_log.csv.
"""

import argparse
import csv
import gzip
import json
import sys
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_certificate as exact  # noqa: E402
import yaml  # noqa: E402

from weaponized.game.analytic_feedback import propose  # noqa: E402

FIELDS = dict(beta=("beta_c", "beta_u"), growth=("g_c", "g_u"), delta=("delta_c", "delta_u"), kappa=("kappa_c", "kappa_u"),
              discount=("rho_u", "rho_c"), a=("a_u", "a_c"), damage=("d_u", "d_c"), cost=("k_u", "k_c"), h=("h_u", "h_c"),
              b=("b_u", "b_c"), q=("q_u", "q_c"))


def registered(**changes):
    """Exact decimal parameters from configs/game.yaml, indexed by initiator."""
    values = yaml.safe_load((ROOT / "configs/game.yaml").read_text())["parameters"] | changes
    return {name: [str(Fraction(str(values[x]))) for x in pair] for name, pair in FIELDS.items()}


def attempt(job):
    """Propose and check one cell, raising the polynomial degree when only accuracy is missing."""
    tuned, log = None, []
    for degree in job["degrees"]:
        cert, tuned = propose(job["name"], job["parameters"], job["moves"], degree, 3, tuned=tuned)
        try:
            result = exact.verify(cert)
        except exact.Refused as why:
            log.append(dict(name=job["name"], degree=degree, accepted=False, reason=str(why)))
            if "residual" not in str(why):
                break
            continue
        log.append(dict(name=job["name"], degree=degree, accepted=True, reason=f"contraction {float(result['contraction']):.2e}"))
        if result["contraction"] < Fraction(1, 20) or degree == job["degrees"][-1]:
            return cert, log
        best = cert
    return (best if any(x["accepted"] for x in log) else None), log


def square_job(x, y, half):
    """A cell a third wider than the tile it serves, so derivatives hold on the whole tile."""
    wide = half * Fraction(4, 3)
    return dict(name=f"square[{x},{y}]+-{half}", parameters=registered() | dict(beta=[str(x), str(y)]), degrees=(7, 8, 9),
                moves=[{"beta": [str(wide), "0"]}, {"beta": ["0", str(wide)]}], tile=(x, y, half))


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--only", choices=("points", "square"))
    args = parser.parse_args(argv)
    out = ROOT / "outputs/scenario/feedback_certificates"
    out.mkdir(parents=True, exist_ok=True)
    logs = []
    with ProcessPoolExecutor(args.workers) as pool:
        if args.only != "square":
            jobs = []
            common = [Fraction(k, 10) for k in range(-7, 8)] + [Fraction(-1, 20), Fraction(1, 20), Fraction(-13, 20), Fraction(13, 20)]
            for b in sorted(common):
                jobs.append(dict(name=f"common {float(b):+.2f}", parameters=registered() | dict(beta=[str(b)] * 2), moves=[], degrees=(9,)))
            for x, y in (("7/10", "-7/10"), ("-7/10", "7/10"), ("7/10", "0"), ("0", "7/10"), ("-7/10", "0"), ("0", "-7/10")):
                jobs.append(dict(name=f"unequal {float(Fraction(x)):+.2f},{float(Fraction(y)):+.2f}",
                                 parameters=registered() | dict(beta=[x, y]), moves=[], degrees=(9,)))
            for name, change in yaml.safe_load((ROOT / "configs/game.yaml").read_text())["scenarios"].items():
                if not name.startswith("adaptation"):
                    jobs.append(dict(name=f"scenario {name}", parameters=registered(**change), moves=[], degrees=(9, 10)))
            found = list(pool.map(attempt, jobs))
            logs += [x for _, log in found for x in log]
            (ROOT / "certificates/points.json").write_text(json.dumps({"certificates": [c for c, _ in found if c]}, separators=(",", ":")) + "\n")
            print("points", sum(c is not None for c, _ in found), "of", len(jobs), flush=True)
        if args.only != "points":
            quarter = Fraction(7, 40)
            start = [square_job(-Fraction(7, 10) + quarter * (2 * i + 1), -Fraction(7, 10) + quarter * (2 * j + 1), quarter)
                     for i in range(4) for j in range(4)]
            running, kept, lost = {pool.submit(attempt, j): j for j in start}, [], []
            while running:
                done, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in done:
                    job = running.pop(future)
                    cert, log = future.result()
                    logs += log
                    x, y, half = job["tile"]
                    print(job["name"], bool(cert), log[-1]["reason"], "| open", len(running), "kept", len(kept), flush=True)
                    if cert:
                        kept.append(cert | dict(tile=[str(x), str(y), str(half)]))
                    elif half > Fraction(1, 50):
                        for a in (-1, 1):
                            for b in (-1, 1):
                                new = square_job(x + a * half / 2, y + b * half / 2, half / 2)
                                running[pool.submit(attempt, new)] = new
                    else:
                        lost.append(job["name"])
            kept.sort(key=lambda c: [Fraction(q) for q in c["tile"]])
            text = json.dumps({"certificates": kept}, separators=(",", ":")) + "\n"
            with open(ROOT / "certificates/response_square.json.gz", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
                g.write(text.encode())
            print("cells", len(kept), "unresolved", lost)
    with open(out / f"search_log{'_' + args.only if args.only else ''}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["name", "degree", "accepted", "reason"], lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(logs, key=lambda r: (r["name"], r["degree"])))


if __name__ == "__main__":
    main()
