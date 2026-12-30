"""Run every standalone check of a new theorem claim or empirical correction and write one manifest.

Each program below was written apart from the code whose result it checks and does not import it, except verify_ray.py,
which runs two such programs on new certificates. All were written by AI
agents inside this project. That is independence of code, not outside review.
"""

import csv
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/independent_checks"
SQUARE = "certificates/response_square.json.gz"
WORKERS = 4

CHECKS = [
    dict(name="benchmark", program="certificates/verify_benchmark.py", inputs=[], arithmetic="rational, standard library",
         claims="Theorem 1(a), (b): the two constants in the proofs. Theorem 2(c): shares at, across and below the limit. Theorem 3: linear growth, and a response that runs out, where leverage rises. The second equilibrium: restraint from capability .25 pays at every later date, a side whose target lacks nothing prefers it, and the gain 679/260739 that refutes the earlier rule. That these numbers give an equilibrium from every start is a written proof.",
         assumptions="q = 0. The written proof turns the constants into the theorem.", expected="both constants below one; shares 0, below .05 and above .5; the lower action is the larger part under linear growth and leverage rises where the response runs out; both margins positive",
         negative_tests="tests/test_standalone_theory_checks.py: larger responses, less harm"),
    dict(name="reversal", program="certificates/verify_reversal.py", inputs=["certificates/reversal.json"], arithmetic="rational, standard library",
         claims="Theorem 4 and Corollary 1, Table 4: exact equilibria in which a stronger response raises long-run leverage.",
         assumptions="The argument in the program's header. One response varies, the other is zero.", expected="three cases certified with a positive slope",
         negative_tests="tests/test_standalone_theory_checks.py: seven altered cases are refused"),
    dict(name="reversal along a range", program="certificates/verify_ray.py", inputs=["certificates/stronger_response.json.gz"], arithmetic="each cell twice: exact integers, and double precision with outward rounding. The join of cells and the implicit differentiation once",
         claims="Theorem S2, Table 4: in Examples 1, 2 and 4 exact equilibria for every response from 0 to .4, .3 and .7, one attracting rest state each, and both restrictions and both leverages rise there with the response.",
         assumptions="One response varies, the other is zero. Written argument in Appendix B and Supplement S1 and S2. The two cell programs share no code, this one imports both.", expected="all 28 cells accepted by both programs, 25 pairs joined, every slope positive",
         negative_tests="tests/test_second_verifier.py: altered cells, missing cells and an example without a reversal are refused"),
    dict(name="second verifier of the square", program="certificates/verify_difference.py", inputs=[SQUARE], arithmetic="double precision with rounding bounds added to every error term, NumPy",
         claims="Theorem 5(a) to (d) on all 139 cells, with the ordinary difference of the two retained shares, which the project's own program leaves undecided on four cells.",
         assumptions="Baseline values (Table 3). The candidate polynomials come from the certificate file; everything else is recomputed. Written argument in Appendix B and Supplement S1 and S2.", expected="all cells accepted without subdivision",
         negative_tests="tests/test_second_verifier.py: altered polynomials and parameters are refused"),
    dict(name="region of primitives", program="certificates/verify_region.py", inputs=["certificates/verify_difference.py"], arithmetic="double precision with rounding bounds added to every error term, NumPy",
         claims="Near zero response exact equilibria, one attracting rest state each and erosion for both sides hold on a box of primitives around the baseline of Table 3, not only at it.",
         assumptions="Responses up to .1125 in size. The proof of Theorem 5(a) with primitives as extra variables. One program, no second one.", expected="all twenty primitives by 2.5 percent, and ten of them by 5 percent",
         negative_tests="tests/test_second_verifier.py: a box that is too wide is refused"),
    dict(name="attribution", program="certificates/verify_attribution.py", inputs=["data/processed/monthly_magnet_trade/country_month.csv", "outputs/empirical/japan_exports/monthly.csv", "outputs/empirical/equipment_trade/concentration.csv", "outputs/empirical/equipment_trade/china_imports_by_origin.csv"], arithmetic="rational, standard library",
         claims="Proposition 10 in every printed window, the largest sintered part of Japan's direct exports, and the least part of arrivals that did not come directly.",
         assumptions="The tables are right. Labels are read as printed.", expected="every saved number reproduced to six digits",
         negative_tests="tests/test_second_verifier.py: a changed table is refused"),
]
SIGNS = {"dlnL_0_0": "U.S. long-run leverage, China's response", "dlnL_1_1": "Chinese long-run leverage, U.S. response", "dlnL_0_1": "U.S. long-run leverage, U.S. response", "dlnL_1_0": "Chinese long-run leverage, China's response", "dlnK_0_0": "U.S. share kept (log), China's response", "dlnK_1_1": "Chinese share kept (log), U.S. response",
         "dDiff_0": "Difference of shares kept, China's response", "dDiff_1": "Difference of shares kept, U.S. response", "dV_0_0": "U.S. value at the start, China's response", "dV_1_1": "Chinese value at the start, U.S. response",
         "dV_0_1": "U.S. value at the start, U.S. response", "dV_1_0": "Chinese value at the start, China's response", "dVboth_0": "U.S. value at the start, both responses", "dVboth_1": "Chinese value at the start, both responses"}


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def outward(x, way, digits=3):
    """Round away from the claim at three significant digits."""
    if x == 0:
        return 0.0
    unit = 10.0 ** (math.floor(math.log10(abs(x))) + 1 - digits)
    return float(f"{(math.floor if way < 0 else math.ceil)(x / unit) * unit:.{digits}g}")


def call(command):
    env = os.environ | dict(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    done = subprocess.run([sys.executable, "-I", *command], cwd=ROOT, env=env, capture_output=True, text=True)
    return done


def square(folder, count=139):
    jobs = [[k for k in range(count) if k % WORKERS == w] for w in range(WORKERS)]
    files = [str(Path(folder) / f"part{w}.json") for w in range(WORKERS)]
    with ThreadPoolExecutor(WORKERS) as pool:
        done = list(pool.map(lambda x: call(["certificates/verify_difference.py", SQUARE, "--json", x[1], "--only", *map(str, x[0])]), zip(jobs, files)))
    if any(d.returncode for d in done):
        return False, dict(error=[(d.stderr or d.stdout)[-300:] for d in done if d.returncode]), []
    cells = sorted((c for f in files for c in json.loads(Path(f).read_text())["cells"]), key=lambda c: c["index"])
    parts = [p for c in cells for p in c["parts"]]
    table = []
    for key, text in SIGNS.items():
        low, high = min(p[key][0] for p in parts), max(p[key][1] for p in parts)
        table.append(dict(derivative_of=text, sign="rises" if low > 0 else "falls" if high < 0 else "undecided", lowest=outward(low, -1), highest=outward(high, 1), cells=len(cells)))
    ok = [c["index"] for c in cells] == list(range(count)) and all(r["sign"] != "undecided" for r in table)
    return ok, dict(cells=len(cells), parts=len(parts), slowest_contraction_rate=outward(min(p["contraction_rate"] for p in parts), -1), largest_existence_number=outward(max(c["contraction"] for c in cells), 1),
                    smallest_action_margin=outward(min(c["action_margin"] for c in cells), -1)), table


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for check in CHECKS:
        if check["program"].endswith("verify_difference.py"):
            with tempfile.TemporaryDirectory() as folder:
                passed, found, table = square(folder)
            if table:
                with (OUT / "second_verifier.csv").open("w", newline="") as f:
                    w = csv.DictWriter(f, table[0], lineterminator="\n")
                    w.writeheader()
                    w.writerows(table)
        else:
            done = call([check["program"], *[x for x in check["inputs"] if x.startswith("certificates/") and ".json" in x]])
            passed = done.returncode == 0
            try:
                found = json.loads(done.stdout)
            except json.JSONDecodeError:
                passed, found = False, dict(error=(done.stderr or done.stdout)[-300:])
            passed = passed and found.pop("passed", False)
            for r in [x for ray in found.get("rays", []) for x in ray["routes"]]:
                r.update({k: [outward(x, -1) for x in v] if isinstance(v, list) else outward(v, 1 if k == "largest_contraction" else -1) for k, v in r.items() if k != "arithmetic"})
            for r in found.get("regions", []):                   # last digits may differ between linear-algebra libraries
                r.update(contraction=outward(r["contraction"], 1), action_margin=outward(r["action_margin"], -1), contraction_rate=outward(r["contraction_rate"], -1), erosion={k: [outward(a, -1), outward(b, 1)] for k, (a, b) in r["erosion"].items()})
        rows.append(check | dict(program_sha256=digest(check["program"]), inputs=[dict(path=p, sha256=digest(p)) for p in check["inputs"]], passed=bool(passed), found=found))
        print(check["name"], "passed" if passed else f"FAILED {found}", flush=True)
    result = dict(classification="independent_recalculation", passed=all(r["passed"] for r in rows), external_specialist_review=False, reviewed_outside_the_project=False, parameters_empirical=False,
                  meaning="separate code by AI agents inside this project; written proofs are not checked by any program", checks=rows)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
