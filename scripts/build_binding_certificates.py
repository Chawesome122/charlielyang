"""Search for the complementarity certificate and for equilibria whose action limits bind.

Writes certificates/complementarity.json (the registered scenario, needs the weighted
norm) and certificates/binding.json.gz (complementarity with weaker responses on a
box that starts at zero capability). Only accepted certificates are kept. Refusals
go to outputs/scenario/binding_actions/search_log.csv.
"""

import argparse
import csv
import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates"), str(ROOT / "scripts")]

import verify_binding  # noqa: E402
import verify_weighted  # noqa: E402
from build_feedback_certificates import registered  # noqa: E402
from verify_certificate import Refused  # noqa: E402

from weaponized.game.analytic_feedback import Cell, propose, simplex, tune, two_step  # noqa: E402

OUT = ROOT / "outputs/scenario/binding_actions"
TOP = "9/10"
SHARES = np.array([e for e in simplex(4, 16) if sum(e) == 16], float) / 16


def floats(p):
    return {k: tuple(float(Fraction(x)) for x in v) for k, v in p.items()}


def long_exponent_loss(cell, v):
    """Spectral radius of the strategic loop for very long monomials, the quantity the weighted norm approaches."""
    _, u, f, g = cell.residual(v)
    mu = cell._speeds(f)
    if mu.min() <= 0:
        return dict(theta=np.inf)
    rest = np.array([np.abs(f[l]).sum() / cell.radii[l] - abs(mu[l]) for l in range(4)]) / mu
    cross = [np.abs(x).sum() for x in cell.cross(u, g)]
    feed = np.array([[cross[i] * cell.c["kappa"][k] / cell.radii[2 + k] * abs(cell.inverse[1 - i, k]) / mu[2 + k] for k in range(2)] for i in range(2)])
    a, b, c, d = feed[0, 0] * SHARES[:, 2], feed[0, 1] * SHARES[:, 3], feed[1, 0] * SHARES[:, 2], feed[1, 1] * SHARES[:, 3]
    return dict(theta=float((SHARES @ rest + (a + d) / 2 + np.sqrt((a - d)**2 / 4 + b * c)).max()))


def positive_two_step(cell, v):
    return two_step(cell, v) if cell._speeds(cell.residual(v)[2]).min() > 0 else dict(theta=np.inf)


def complementarity(job):
    parameters = registered(q_u="0.4", q_c="0.4")
    tuned = tune(floats(parameters), (), evaluations=600, polish=100, measure=long_exponent_loss)
    cert, _ = propose("complementarity", parameters, (), 14, 3, tuned=tuned)
    return cert | dict(weight=dict(C=["5", "5"], R="12", theta="99/100", rounds=60))


def binding(job):
    parameters = registered(q_u="0.4", q_c="0.4", beta_c=job["beta"][0], beta_u=job["beta"][1])
    half = job["half"]
    moves = [{"beta": [half, "0"]}, {"beta": ["0", half]}] if half else []
    c, m = floats(parameters), [floats(x) for x in moves]
    box = [(0., float(Fraction(TOP)))] * 2 + [(0., 1.)] * 2
    starts = [np.array([.5, .5, .5, .5, .02, .02, 1., 1.]), np.array([.5, .5, .3, .3, .02, .02, 2., 2.])]
    box, center, radii, loss, x = tune(c, m, box=box, starts=starts, evaluations=150, polish=20, measure=positive_two_step)
    radii = np.array(radii)
    for l in (0, 1):                                      # room for second derivatives at the edge of the box
        radii[l] = max(radii[l], job.get("room", 1.05) * max(center[l], box[l][1] - center[l]))
    cert, _ = propose(job["name"], parameters, moves, job["degree"], 3, lower=("0", "0"), tuned=(box, center, radii, loss, x))
    cert["box"] = [["0", TOP], ["0", TOP], ["0", "1"], ["0", "1"]]
    return cert | dict(grid=[9, 9, 1, 1], splits=job["splits"])


def attempt(job):
    began = time.time()
    cert = (binding if job["kind"] == "binding" else complementarity)(job)
    module = verify_binding if job["kind"] == "binding" else verify_weighted
    try:
        module.verify(cert)
        reason = ""
    except Refused as why:
        cert, reason = None, str(why)
    return cert, dict(name=job["name"], degree=job["degree"], accepted=not reason, reason=reason), round(time.time() - began)


def jobs():
    yield dict(kind="weighted", name="complementarity", degree=14)
    third = Fraction(3, 10)
    for x, y in ((0, 0), (third, third), (-third, -third), (third, -third), (-third, third), (Fraction(2, 5), Fraction(2, 5))):
        yield dict(kind="binding", name=f"binding[{x},{y}]", beta=(str(x), str(y)), half=None, degree=12 if x else 9, splits=[[0, 1], [0, 1], [2, 3]] if x else [[0, 1]])
    for x in (-3, -1, 1, 3):
        for y in (-3, -1, 1, 3):
            yield dict(kind="binding", name=f"binding_square[{x}/20,{y}/20]+-1/20", beta=(f"{x}/20", f"{y}/20"), half="1/20", degree=8, room=1.2, splits=[[0, 1], [0, 1], [2, 3]])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--match", default="")
    args = parser.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    chosen, kept, log = [j for j in jobs() if args.match in j["name"]], [], []
    with ProcessPoolExecutor(args.workers) as pool:
        for cert, row, seconds in pool.map(attempt, chosen):
            log.append(row)
            print(row, seconds, "s", flush=True)
            if cert:
                kept.append(cert)
    if args.match:
        return
    single = [c for c in kept if "weight" in c]
    if single:
        (ROOT / "certificates/complementarity.json").write_text(json.dumps(single[0], separators=(",", ":")) + "\n")
    with open(ROOT / "certificates/binding.json.gz", "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as f:
        f.write(json.dumps(dict(certificates=[c for c in kept if "weight" not in c]), separators=(",", ":")).encode())
    with (OUT / "search_log.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, log[0], lineterminator="\n")
        w.writeheader()
        w.writerows(log)


if __name__ == "__main__":
    main()
