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
import verify_connection as connection  # noqa: E402
import verify_difference as second  # noqa: E402
import verify_ray as ray  # noqa: E402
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


def bump(cert, by=1.2):
    row = cert["value"][0]
    k = max(range(len(row)), key=lambda n: abs(int(row[n])))
    row[k] = str(int(int(row[k]) * by)) if isinstance(row[k], str) else int(row[k] * by)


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
    assert MANIFEST["passed"] and [c["name"] for c in MANIFEST["checks"]] == ["benchmark", "reversal", "reversal along a range", "second verifier of the square", "region of primitives", "attribution"]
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


# --- leverage that rises along a range of responses ---------------------------------------------------------------

RAYS = ray.exact.load(ROOT / "certificates/stronger_response.json.gz")["certificates"]


def test_first_cell_of_a_ray_passes_both_programs_and_gives_the_closed_form():
    found = ray.study(copy.deepcopy(RAYS[0]))
    assert found["ok"] and all(v.lo > 0 for r in found["routes"] for k in ("du", "dl") for v in r[k])
    assert found["routes"][0]["dl"][0].hi < .15 and found["routes"][0]["dl"][0].hi > .141                    # .142 at zero by Theorem 4, smaller later
    from weaponized.game.weak_response import Weak, baseline
    game = {k: v for k, v in RAYS[0]["parameters"].items() if k != "beta"}
    w = Weak(baseline(**{k: tuple(v) for k, v in game.items()}))
    assert ray.without_response(game) == [w.rest[2 + i] * (1 - w.rest[i]) for i in (0, 1)]


@pytest.mark.parametrize("change,word", [
    (lambda c: bump(c), ""), (lambda c: c["parameters"].update(damage=["11/10", "1/2"]), ""), (lambda c: c["parameters"].update(q=["1/20", "1/20"]), ""), (lambda c: c["box"].__setitem__(0, ["41/50", "42/50"]), ""),
    (lambda c: c.update(tile=["1/40", "1/10", "1/40"]), "ray"), (lambda c: c.update(tile=["1/40", "0", "1/10"]), "")], ids=["altered polynomial", "other harm", "no strong retaliation", "box that paths can leave", "off the ray", "wider than its proof"])
def test_ray_verifier_refuses_an_altered_cell(change, word):
    cell = copy.deepcopy(RAYS[0])
    change(cell)
    found = ray.study(cell)
    assert not found["ok"] and word in found["reason"]


def test_ray_verifier_refuses_gaps_and_mixed_games():
    interval = [ray.Q(x) for x in ("0", "1/20", "1/10")]
    cells = copy.deepcopy(RAYS[:2])
    end = [ray.other.I(1.05 * float(v), 1.06 * float(v)) for v in ray.without_response({k: v for k, v in RAYS[0]["parameters"].items() if k != "beta"})]
    route = dict(contraction=.1, action_margin=.1, rate=.1, du=[ray.other.I(1., 1.)] * 2, dl=[ray.other.I(1., 1.)] * 2, end=end)
    found = [dict(interval=(interval[n], interval[n + 1]), routes=[route, route]) for n in (0, 1)]
    linked = [dict(linked=True, cells=["a", "b"])]
    assert ray.join(cells, found, linked, {})["largest_response"] == "1/10"
    with pytest.raises(ray.exact.Refused, match="fill"):
        ray.join(cells, [found[0], found[1] | dict(interval=(ray.Q(3, 50), interval[2]))], linked, {})
    with pytest.raises(ray.exact.Refused, match="fill"):
        ray.join(cells[1:], found[1:], [], {})
    with pytest.raises(ray.exact.Refused, match="a"):
        ray.join(cells, found, [dict(linked=False, cells=["a", "b"], reason="not shown")], {})
    with pytest.raises(ray.exact.Refused, match="different games"):
        ray.join([cells[0], copy.deepcopy(RAYS[-1])], found, linked, {})
    with pytest.raises(ray.exact.Refused, match="exceed"):
        ray.log_ratio_low(ray.Q(9, 10), ray.Q(1))
    with pytest.raises(ray.exact.Refused, match="no cell"):
        ray.check([])


def test_static_values_are_those_of_the_closed_form_module():
    from weaponized.game.weak_response import Weak, baseline
    for n in (0, 8, 14):
        game = {k: v for k, v in RAYS[n]["parameters"].items() if k != "beta"}
        w = Weak(baseline(**{k: tuple(v) for k, v in game.items()}))
        assert ray.static_values(game) == [{tuple(e): v for e, v in x.items() if v} for x in w.V]


def test_a_ray_must_start_at_the_static_equilibrium(monkeypatch):
    cell = copy.deepcopy(RAYS[14])
    cell["_bounds"] = connection.bounds(cell)
    found = ray.starts_static(cell)
    assert float(found["distance"]) < 1e-6 < .1 < float(found["uniqueness_radius"])
    values = ray.static_values
    monkeypatch.setattr(ray, "static_values", lambda p: [{e: x + 10 * (sum(e) == 0) for e, x in v.items()} for v in values(p)])
    with pytest.raises(ray.exact.Refused, match="static"):
        ray.starts_static(cell)
    late = copy.deepcopy(cell)
    late["parameters"]["beta"] = ["1/2", "0"]
    with pytest.raises(ray.exact.Refused, match="zero response"):
        ray.starts_static(late)


@pytest.mark.parametrize("change", [
    lambda c: c["value"][0].__setitem__(slice(0, 16), [str(int(x) + 5 * 2**60) for x in c["value"][0][:16]]),
    lambda c: c["value"][0].__setitem__(0, str(1 << 54)),
    lambda c: (c["exponents"].insert(0, [0] * 6), [row.insert(0, str(1 << 40)) for row in c["value"]]),
    lambda c: c["value"][0].pop()], ids=["sum that would wrap around", "coefficient too large", "repeated exponent", "missing coefficient"])
def test_malformed_polynomials_are_refused_by_every_reader(change):
    """An earlier version of the fast route accepted the first and the third."""
    cell = copy.deepcopy(RAYS[0])
    change(cell)
    for fast in (True, False):
        with pytest.raises(ray.exact.Refused, match="coefficient|exponent"):
            ray.exact.operator(cell, 3, fast)
    if len(cell["exponents"]) != len(RAYS[0]["exponents"]):
        with pytest.raises(ray.exact.Refused, match="exponent"):
            connection.expand(cell, [ray.Q(x) for x in cell["center"]], [ray.Q(x) for x in cell["radii"]], [ray.Q(0)] * 2)
        with pytest.raises(AssertionError, match="exponent"):
            second.cell_from(cell)


def test_integer_sums_cannot_wrap_around():
    space = ray.exact.Space(0, 2, 0, True)
    big = ray.exact.Ball(space, np.full(space.size, 2**62, dtype=np.int64))
    with pytest.raises(ray.exact.Refused, match="range"):
        big.size()
    with pytest.raises(ray.exact.Refused, match="range"):
        big + big


def test_neighbouring_cells_of_a_ray_are_joined_only_with_their_own_solution():
    a, b = copy.deepcopy(RAYS[0]), copy.deepcopy(RAYS[1])
    for c in (a, b):
        c["_bounds"] = connection.bounds(c)
    assert connection.link((a, b))["linked"]
    far = copy.deepcopy(a)
    bump(far, 50)                                               # outside the ball in which the solution is unique
    assert not connection.link((far, b))["linked"]
    with pytest.raises(ray.exact.Refused, match="too large"):
        connection.bounds(far)
    near = copy.deepcopy(a)
    bump(near, 2)
    with pytest.raises(ray.exact.Refused, match="interior|residual"):
        connection.bounds(near)


def test_ray_file_covers_the_printed_ranges():
    rays = next(c for c in MANIFEST["checks"] if c["name"] == "reversal along a range")["found"]["rays"]
    assert [(r["name"], r["largest_response"], r["cells"], r["links"]) for r in rays] == [("example 1", "2/5", 8, 7), ("example 2", "3/10", 6, 5), ("example 4", "7/10", 14, 13)]
    for r in rays:
        for route in r["routes"]:
            assert min(route["least_log_leverage_slope"] + route["least_restriction_slope"] + [route["least_action_margin"], route["least_rate"]]) > 0 and route["largest_contraction"] < 1
    supplement = (ROOT / "manuscript/revised_supplement.tex").read_text()
    slopes = [min(route["least_log_leverage_slope"][0] for route in r["routes"]) for r in rays]
    assert "is $" + "$, $".join(f"{int(v * 1000) / 1000:.3f}"[1:] for v in slopes[:2]) + f"$ and ${int(slopes[2] * 1000) / 1000:.3f}$".replace("0.", ".") in supplement
    corners = ", ".join(f"$({','.join(f'{float(second.Q(x)):.2f}'[1:] for x in r['box_lower_corner'][:2])})$" for r in rays[:2])
    assert corners in supplement and "$(.85,.33)$" in supplement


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
