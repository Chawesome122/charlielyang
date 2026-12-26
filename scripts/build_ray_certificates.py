"""Search for pinned equilibria along rays of responses: beta_2 = 0 and beta_1 from 0 up to a stated size.

Writes certificates/stronger_response.json.gz. The three parameter sets are hypothetical: Examples 1, 2 and 4 of the
paper. They were chosen because a stronger adaptation response raises long-run leverage there (Theorem 4 gives the sign
near zero). The numbers written here are proposals. certificates/verify_ray.py proves every statement about them.
"""

import argparse
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

from weaponized.game.analytic_feedback import Cell, propose, region, two_step  # noqa: E402

BASE = dict(cost=["1", "1"], h=["1/20", "1/20"], b=["1/5", "1/5"])
# parameters, lower corners of the box just below the capabilities at rest without a response, largest response, cells
RAYS = {
    "example 1": (dict(a=["1/2", "1/2"], damage=["1", "1/2"], q=["1/20", "4/5"], growth=["3/10", "1/20"], delta=["3/50", "3/20"],
                       kappa=["1", "1"], discount=["1/20", "1/5"]), ("41/50", "6/25"), Q(2, 5), 8),
    "example 2": (dict(a=["3/5", "2/5"], damage=["2", "1/2"], q=["1/20", "3/4"], growth=["6/25", "1/20"], delta=["3/50", "1/10"],
                       kappa=["1/2", "1/2"], discount=["1/10", "1/5"]), ("79/100", "8/25"), Q(3, 10), 6),
    "example 4": (dict(a=["1/5", "3/10"], damage=["4/5", "1/10"], q=["0", "3/5"], growth=["3/10", "1/20"], delta=["1/20", "1/10"],
                       kappa=["1/2", "1/2"], discount=["1/20", "3/10"]), ("17/20", "33/100"), Q(7, 10), 14)}
DEGREE = 8
START = np.array([.93, .36, .4, .4, .5, .5, .4, 1.])


def tune(parameters, moves, lower, evaluations=250):
    """Centers and radii that make the transport ratio small. Centers may leave the box."""
    number = lambda v: tuple(float(Q(x)) for x in v)
    c, m = {k: number(v) for k, v in parameters.items()}, [{k: number(v) for k, v in s.items()} for s in moves]
    box = region(c, m, number(lower))

    def unpack(x):
        if np.any(x[:2] < (.1, .02)) or np.any(x[:2] > 1.6) or np.any(x[2:4] < .01) or np.any(x[2:4] > .99) or np.any(np.abs(x[4:]) > 6):
            return None
        far = np.array([max(z - lo, hi - z) for z, (lo, hi) in zip(x, box)])
        return x[:4], far * (1.0002 + np.abs(x[4:]))

    def loss(x):
        got = unpack(x)
        if got is None:
            return 10.
        cell = Cell(c, *got, m, 3, 1)
        with np.errstate(all="ignore"):
            value = two_step(cell, cell.newton(steps=3, tol=1e-6))["theta"]
        return value if np.isfinite(value) else 10.

    x, step = START, np.array([.08, .05, .08, .08, .3, .3, .3, .3])
    for shrink in (1, 2):
        best = minimize(loss, x, method="Nelder-Mead", options=dict(maxfev=evaluations, xatol=1e-4, fatol=1e-5, adaptive=True,
                                                                    initial_simplex=np.vstack([x, x + np.diag(step / shrink)])))
        x = best.x
    return box, *unpack(x), best.fun, x


def build(job):
    ray, k = job
    game, lower, top, cells = RAYS[ray]
    half = top / cells / 2
    middle = half * (2 * k + 1)
    parameters = BASE | game | dict(beta=[str(middle), "0"])
    moves = [{"beta": [str(half * Q(5, 4)), "0"]}, {"beta": ["0", "1/1000"]}]
    cert, _ = propose(f"{ray}: {middle - half} to {middle + half}", parameters, moves, DEGREE, 3, lower=lower, tuned=tune(parameters, moves, lower))
    return cert | dict(ray=ray, tile=[str(middle), "0", str(half)])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", default=str(ROOT / "certificates/stronger_response.json.gz"))
    args = parser.parse_args(argv)
    with ProcessPoolExecutor(args.workers) as pool:
        cells = list(pool.map(build, [(ray, k) for ray, row in RAYS.items() for k in range(row[3])]))
    with open(args.out, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as z:
        z.write((json.dumps({"certificates": cells}, separators=(",", ":")) + "\n").encode())
    print(len(cells), "cells", Path(args.out).stat().st_size, "bytes")


if __name__ == "__main__":
    main()
