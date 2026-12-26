"""The second verifier of the response square, the standalone attribution program and the manifest of independent checks."""

import ast
import copy
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_attribution as trade  # noqa: E402
import verify_difference as second  # noqa: E402
import verify_region as wide  # noqa: E402

CELLS = second.load(str(ROOT / "certificates/response_square.json.gz"))["certificates"]
MANIFEST = json.loads((ROOT / "outputs/scenario/independent_checks/analysis.json").read_text())
SIGNS = list(csv.DictReader((ROOT / "outputs/scenario/independent_checks/second_verifier.csv").open()))


def imports(name):
    tree = ast.parse((ROOT / "certificates" / name).read_text())
    return {n.name.split(".")[0] for x in ast.walk(tree) if isinstance(x, ast.Import) for n in x.names} | {x.module.split(".")[0] for x in ast.walk(tree) if isinstance(x, ast.ImportFrom)}


def test_programs_share_no_code_with_the_project():
    assert imports("verify_difference.py") <= sys.stdlib_module_names | {"numpy"} and imports("verify_region.py") <= sys.stdlib_module_names | {"numpy", "verify_difference"} and imports("verify_attribution.py") <= sys.stdlib_module_names


def test_one_cell_that_the_first_program_leaves_undecided():
    found = second.study(CELLS[72], 0)                           # its saved bounds do not settle the ordinary difference
    assert found["contraction"] < .3 and len(found["parts"]) == 1
    part = found["parts"][0]
    assert set(part["undecided"]) <= {"dlnK_0_1", "dlnK_1_0"}     # effects of the own response on the share kept: open here and not claimed anywhere
    assert part["dDiff_0"][1] < 0 < part["dDiff_1"][0] and part["dV_0_0"][1] < 0 < part["dV_0_1"][0]


def test_enclosures_contain_direct_values():
    """Exponential bounds and polynomial products against plain evaluation."""
    for x in (-3.7, -.5, 0., .3, 1.9, 4.):
        assert second.exp1(x, -1) <= np.exp(x) * (1 + 1e-15) and second.exp1(x, 1) >= np.exp(x) * (1 - 1e-15) and second.exp1(x, 1) - second.exp1(x, -1) < 1e-10 * np.exp(x)
    p = second.coord(0, second.Q(1, 3), second.Q(1, 7), 2) * second.param(second.Q(1, 5), second.Q(1, 11), 1, 2)
    assert p.n() >= (1 / 3 + 1 / 7) * (1 / 5 + 1 / 11) and p.n() < 1.0001 * (1 / 3 + 1 / 7) * (1 / 5 + 1 / 11)


def spoiled(change):
    cert = copy.deepcopy(CELLS[72])
    change(cert)
    return cert


def bump(cert):
    row = cert["value"][0]
    k = max(range(len(row)), key=lambda n: abs(int(row[n])))
    row[k] = str(int(int(row[k]) * 1.2)) if isinstance(row[k], str) else int(row[k] * 1.2)


def damage(cert):
    cert["parameters"]["damage"] = ["9/10", "1/2"]


def narrow(cert):
    cert["box"][0] = ["1/2", "51/100"]


@pytest.mark.parametrize("change", [bump, damage, narrow], ids=["altered polynomial", "altered parameter", "box that paths can leave"])
def test_second_verifier_refuses(change):
    with pytest.raises(AssertionError):
        second.existence(second.cell_from(spoiled(change)))


def test_cell_list_must_cover_the_square_at_table_1():
    second.check_inputs(CELLS)
    with pytest.raises(AssertionError):
        second.check_inputs(CELLS[1:])
    with pytest.raises(AssertionError):
        second.check_inputs([spoiled(damage)])


def test_region_of_primitives_is_refused_when_too_wide():
    with pytest.raises(wide.Refused):
        wide.region("too wide", **{k: v for k, v in wide.REGIONS[0].items() if k != "name"} | dict(eps=second.Q(1, 15)))
    found = next(c for c in MANIFEST["checks"] if c["name"] == "region of primitives")["found"]["regions"]
    assert [(r["primitives"], r["relative_move"], r["largest_response"]) for r in found] == [(20, .025, .1125), (10, .05, .1125)] and all(hi < 0 for r in found for _, hi in r["erosion"].values())


def test_manifest_names_the_files_it_checked():
    assert MANIFEST["passed"] and [c["name"] for c in MANIFEST["checks"]] == ["benchmark", "reversal", "second verifier of the square", "region of primitives", "attribution"]
    assert not MANIFEST["external_specialist_review"] and not MANIFEST["reviewed_outside_the_project"]
    for check in MANIFEST["checks"]:
        assert hashlib.sha256((ROOT / check["program"]).read_bytes()).hexdigest() == check["program_sha256"]
        assert all(hashlib.sha256((ROOT / x["path"]).read_bytes()).hexdigest() == x["sha256"] for x in check["inputs"])
        assert check["assumptions"] and check["expected"] and check["negative_tests"].split(":")[0] in {"tests/test_standalone_theory_checks.py", "tests/test_second_verifier.py"}


def test_second_verifier_agrees_with_the_first_on_the_long_run_signs():
    first = {r["quantity"]: r for r in csv.DictReader((ROOT / "outputs/scenario/rest_state/signs.csv").open())}
    named = {r["derivative_of"]: r for r in SIGNS}
    for key, name in (("dL_0_0", "U.S. long-run leverage, China's response"), ("dL_1_1", "Chinese long-run leverage, U.S. response")):
        a, b = first[key], named[name]
        assert b["sign"] == "falls" and float(a["lowest"]) <= float(b["highest"]) and float(b["lowest"]) <= float(a["highest"])      # both enclose the same range
    assert all(r["cells"] == "139" and r["sign"] != "undecided" for r in SIGNS)


def copy_tables(folder):
    for path in ("data/processed/monthly_magnet_trade/country_month.csv", "outputs/empirical/japan_exports/monthly.csv", "outputs/empirical/equipment_trade/concentration.csv", "outputs/empirical/equipment_trade/china_imports_by_origin.csv",
                 *(f"outputs/empirical/attribution_windows/{n}.csv" for n in ("windows", "sintered_ceiling", "direct_shipments"))):
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / path, folder / path)


def edit(path, match, column, new):
    rows = list(csv.DictReader(path.open()))
    row = next(r for r in rows if match(r))
    row[column] = new(row[column])
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def test_attribution_program_passes_and_refuses_changed_tables(tmp_path):
    copy_tables(tmp_path)
    assert len(trade.windows(tmp_path)) >= 20 and len(trade.shipping(tmp_path)) == 6
    results = tmp_path / "outputs/empirical/attribution_windows/windows.csv"
    edit(results, lambda r: r["channel"].startswith("magnets"), "part_of_the_labels_rise", lambda v: "0.7")
    with pytest.raises(trade.Refused):
        trade.windows(tmp_path)
    edit(tmp_path / "data/processed/monthly_magnet_trade/country_month.csv", lambda r: r["country"] == "Japan" and r["month"] == "2025-10", "mass_kg", lambda v: str(2 * float(v)))
    with pytest.raises(trade.Refused):
        trade.shipping(tmp_path)


def test_flow_rule_on_a_small_case():
    Q = trade.Q
    assert trade.flow({"202501": Q(5), "202502": Q(4)}, {"202502": Q(3), "202503": Q(3), "202504": Q(9)}, 1, 2) == 9
    assert trade.flow({"202501": Q(5)}, {"202504": Q(9)}, 1, 2) == 0
