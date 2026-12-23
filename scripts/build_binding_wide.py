"""Binding-limit certificates for larger and unequal responses (fourth iteration).

Writes certificates/binding_wide.json.gz and outputs/scenario/binding_actions/search_log_wide.csv.
The search is floating point. Acceptance is decided by certificates/verify_binding.py alone.
"""

import csv
import gzip
import json
import time
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

import numpy as np

from build_binding_certificates import OUT, ROOT, floats, long_exponent_loss, positive_two_step, registered, tune, verify_binding
from verify_certificate import Refused

from weaponized.game.analytic_feedback import propose, region

# name, responses (China's capability, U.S. capability), least capability, degree, weighted norm level or None
CASES = [("wide[-3/10,-3/10]", ("-3/10", "-3/10"), "0", 12, None), ("wide[3/10,-3/10]", ("3/10", "-3/10"), "0", 12, None),
         ("wide[-3/10,3/10]", ("-3/10", "3/10"), "0", 12, None), ("wide[2/5,-2/5]", ("2/5", "-2/5"), "0", 13, "97/100"),
         ("wide[2/5,2/5]", ("2/5", "2/5"), "0", 14, "97/100"), ("wide[1/2,1/2]", ("1/2", "1/2"), "1/10", 14, "99/100"),
         ("wide[3/5,3/5]", ("3/5", "3/5"), "3/20", 14, "99/100"), ("wide[7/10,0]", ("7/10", "0"), "1/10", 14, "99/100"),
         ("wide[0,7/10]", ("0", "7/10"), "1/10", 14, "99/100"), ("wide[7/10,7/10]", ("7/10", "7/10"), "0", 14, "99/100")]


def attempt(case):
    name, beta, least, degree, theta = case
    began, lower = time.time(), (least, least)
    p = registered(q_u="0.4", q_c="0.4", beta_c=beta[0], beta_u=beta[1])
    c = floats(p)
    box = region(c, (), tuple(float(Fraction(x)) for x in lower))
    if theta:
        starts = [np.array([.5, .5, .4, .4, .02, .02, 1., 1.]), np.array([.5, .5, .3, .3, .02, .02, 2., 2.])]
        box, center, radii, loss, x = tune(c, (), box=box, starts=starts, evaluations=400, polish=80, measure=long_exponent_loss)
    else:
        starts = [np.array([.5, .5, .5, .5, .02, .02, 1., 1.]), np.array([.5, .5, .3, .3, .02, .02, 2., 2.])]
        box, center, radii, loss, x = tune(c, (), box=box, starts=starts, evaluations=150, polish=20, measure=positive_two_step)
    radii = np.array(radii)
    for l in (0, 1):                                      # room for second derivatives at the edge of the box
        radii[l] = max(radii[l], 1.03 * max(center[l] - box[l][0], box[l][1] - center[l]))
    cert, _ = propose(name, p, (), degree, 3, lower=lower, tuned=(box, center, radii, loss, x))
    cert |= dict(grid=[9, 9, 1, 1], splits=[[0, 1], [0, 1], [2, 3], [0, 1]])
    if theta:
        cert |= dict(weight=dict(C=["5", "5"], R="12", theta=theta, rounds=60))
    try:
        verify_binding.verify(cert)
        reason = ""
    except Refused as why:
        cert, reason = None, str(why)
    row = dict(name=name, least_capability=least, degree=degree, floating_transport_ratio=f"{loss:.3f}", accepted=not reason, reason=reason)
    print(row, round(time.time() - began), "s", flush=True)
    return cert, row


def main():
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(attempt, CASES))
    with open(ROOT / "certificates/binding_wide.json.gz", "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as f:
        f.write(json.dumps(dict(certificates=[c for c, _ in found if c]), separators=(",", ":")).encode())
    with (OUT / "search_log_wide.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, found[0][1], lineterminator="\n")
        w.writeheader()
        w.writerows(r for _, r in found)


if __name__ == "__main__":
    main()
