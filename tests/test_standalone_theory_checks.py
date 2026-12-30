"""The standalone programs for the benchmark and for the reversal: they must pass, refuse false claims and import nothing from here."""

import ast
import copy
import csv
import json
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_benchmark as bench  # noqa: E402
import verify_reversal as reversal  # noqa: E402

CASES = json.loads((ROOT / "certificates/reversal.json").read_text())["cases"]


@pytest.mark.parametrize("name", ["verify_benchmark.py", "verify_reversal.py"])
def test_programs_use_the_standard_library_only(name):
    tree = ast.parse((ROOT / "certificates" / name).read_text())
    used = {n.name.split(".")[0] for x in ast.walk(tree) if isinstance(x, ast.Import) for n in x.names} | {x.module.split(".")[0] for x in ast.walk(tree) if isinstance(x, ast.ImportFrom)}
    assert used <= sys.stdlib_module_names


def test_programs_run_alone(tmp_path):
    for command in (["verify_benchmark.py"], ["verify_reversal.py", str(ROOT / "certificates/reversal.json")]):
        done = subprocess.run([sys.executable, "-I", str(ROOT / "certificates" / command[0]), *command[1:]], capture_output=True, text=True, cwd=tmp_path)
        assert done.returncode == 0 and json.loads(done.stdout)["passed"]


def test_reversal_certificates_cover_the_printed_cases():
    found = [reversal.certify(c) for c in CASES]
    assert [f["harm_over_gain"] for f in found] == [2, pytest.approx(10 / 3), 37.5] and all(f["slope_at_least"] > 0 and 0 < f["least_action"] and f["largest_action"] < 1 for f in found)


def changed(**new):
    case = copy.deepcopy(CASES[0])
    case.update(new)
    return case


@pytest.mark.parametrize("case", [changed(claimed_slope="1/10"), changed(top_response="1/10"), changed(primitives=CASES[0]["primitives"] | dict(d=["1/5", "1/2"])), changed(radii=["23/200", "3/200", "1/2", "1753/200"]),
                                  changed(half_widths=["1/2", "1/100"]), changed(primitives=CASES[0]["primitives"] | dict(q=["0", "0"])), changed(primitives=CASES[0]["primitives"] | dict(h=["40", "40"]))],
                         ids=["slope too steep", "response too large", "harm below the turning point", "pipelines leave the disc", "box too wide", "no interaction", "interaction too strong"])
def test_reversal_verifier_refuses(case):
    with pytest.raises(reversal.Refused):
        reversal.certify(case)


def test_first_order_slope_of_the_verifier_equals_the_project_formula():
    from weaponized.game.weak_response import Weak, baseline
    names = dict(d="damage", k="cost", g="growth", rho="discount")
    for case in CASES:
        p = {names.get(k, k): tuple(v) for k, v in case["primitives"].items()}
        assert reversal.first_order_slope(reversal.Game(case["primitives"])) == sum(Weak(baseline(**p)).parts(0))


def test_benchmark_bounds_fail_where_they_should():
    assert bench.concavity() < Q(97, 100) and bench.convergence() < Q(95, 100)
    for f in (bench.concavity, bench.convergence):
        with pytest.raises(bench.Refused):
            f(Q(6, 5))                                           # a method that never refuses would prove nothing
    with pytest.raises(bench.Refused):
        bench.restraint(harm=Q(2, 5))                            # less harm: restraint no longer pays for China


def test_the_old_half_claim_is_false_at_the_limit():
    three = tuple(Q(x) for x in (3, 1, 1, 1, 1, 1))
    assert bench.share(three, Q(1, 20), Q(1, 10))["share"] == (0, 0) and bench.share(three, Q(1, 10), Q(13, 25))["share"][1] < Q(1, 2)


def test_second_equilibrium_numbers_match_the_rational_check():
    rows = {(float(r["response"]), r["actor"]): float(r["least_gain_from_mutual_restraint"]) for r in csv.DictReader((ROOT / "outputs/scenario/uncoupled/second_equilibrium.csv").open())}
    exact = [float(v) for v in bench.restraint()]                # leaves out pipeline damage, so it is lower
    assert rows[0., "us"] > exact[0] > .083 and rows[0., "china"] > exact[1] > .041 and rows[.7, "china"] > 0 > rows[1., "china"]
    tex = (ROOT / "manuscript/revised_paper.tex").read_text()
    assert "both values are there at least .083 for the United States and .041 for China at every later date" in tex
    assert "it also exists at responses of .7" not in tex        # withdrawn on December 30, 2026: only one path was compared
