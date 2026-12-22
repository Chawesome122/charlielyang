"""Pin the 15 first-iteration polynomials in the standalone certificate format.

They are regenerated once by the original code, scaled to unit radii and rounded to
2^-50. Rounding changes the candidate polynomial slightly and is harmless, because
the verifier computes the residual of the rounded polynomial.
"""

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from build_feedback_certificates import registered  # noqa: E402
from run_response_continuation import parameters  # noqa: E402
from weaponized.game.feedback_existence import certify  # noqa: E402
from weaponized.game.feedback_series import ResponseSeries  # noqa: E402
from weaponized.game.joint_feedback_correction import JointCorrection  # noqa: E402


def convert(case):
    series = ResponseSeries(JointCorrection(parameters()), order=case["order"])
    cert = certify(series, float(case["beta"]), case["order"], radii=case.get("radii"))
    beta = Fraction(str(case["beta"]))
    exponents = sorted({e for v in cert.value for e in v} | {(0, 0, 0, 0)})
    rows = []
    for v in cert.value:
        row = []
        for e in exponents:
            x = v.get(e, Fraction(0))
            for r, n in zip(cert.radii, e):
                x *= Fraction(r)**n
            row.append(str(round(x * 2**50)))
        rows.append(row)
    box = [[str(Fraction(lo)), str(Fraction(hi))] for lo, hi in cert.box]
    return dict(format="feedback-equilibrium-certificate/1", name=f"iteration 1, common {float(beta):+.2f}",
                parameters=registered() | dict(beta=[str(beta)] * 2), moves=[], box=box, center=[str(Fraction(x)) for x in cert.center],
                radii=[str(Fraction(x)) for x in cert.radii], denominator_bits=50, exponents=[list(e) for e in exponents], value=rows)


if __name__ == "__main__":
    cases = [c for c in yaml.safe_load((ROOT / "configs/claude_iteration1.yaml").read_text())["response_continuation"]["existence"]["equal_responses"]
             if c["beta"] != -.7]
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(convert, cases))
    data = json.dumps({"certificates": found}, separators=(",", ":")) + "\n"
    with open(ROOT / "certificates/first_iteration.json.gz", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
        g.write(data.encode())
    print(len(found), "certificates")
