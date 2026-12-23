import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_certificate as base  # noqa: E402
import verify_connection as vc  # noqa: E402

from weaponized.game import rest_jets  # noqa: E402

OUT = ROOT / "outputs/scenario/feedback_certificates"
GAME = dict(growth=[.12, .10], delta=[.08, .07], kappa=[.5, .5], discount=[.2, .2], a=[.8, .8], damage=[.5, .5], cost=[1., 1.], h=[.05, .05], b=[.2, .2], q=[.15, .15])


def rows(name):
    return list(csv.DictReader((OUT / name).open(encoding="utf-8")))


@pytest.fixture(scope="module")
def cells():
    found = base.load(ROOT / "certificates/response_square.json.gz")["certificates"]
    saved = {b["certificate_sha256"]: b for b in json.loads((OUT / "cell_bounds.json").read_text())}
    for c in found:
        c["_bounds"] = saved[vc.fingerprint(c)]        # every bound belongs to the archived cell
    return found


def test_a_pair_links_and_a_displaced_neighbour_does_not(cells):
    i, j = vc.touching(cells)[200]
    assert vc.link((cells[i], cells[j]))["linked"]
    bad = json.loads(json.dumps(cells[j]))
    k = next(n for n, e in enumerate(bad["exponents"]) if e == [1, 0, 0, 0, 0, 0])
    bad["value"][0][k] = int(bad["value"][0][k]) + 2**42
    assert not vc.link((cells[i], bad))["linked"]
    apart = next(n for n in range(len(cells)) if (min(i, n), max(i, n)) not in set(vc.touching(cells)) and n != i)
    assert not vc.link((cells[i], cells[apart]))["linked"]


def test_every_touching_pair_is_reported_and_the_cover_is_connected(cells):
    pairs, report = vc.touching(cells), json.loads((OUT / "connection.json").read_text())
    assert [r["cells"] for r in report["links"]] == [[cells[i]["name"], cells[j]["name"]] for i, j in pairs]
    assert all(r["linked"] for r in report["links"])
    assert vc.components(len(cells), pairs) == 1 == report["summary"]["connected_components"]
    assert all(Q(r["distance"]) < Q(r["uniqueness_radius"]) for r in report["links"] if "via" not in r)


def test_the_third_cell_rule_needs_both_links(cells):
    report = json.loads((OUT / "connection.json").read_text())
    pairs = vc.touching(cells)
    n = next(k for k, r in enumerate(report["links"]) if "via" in r)
    third = next(k for k, c in enumerate(cells) if c["name"] == report["links"][n]["via"])
    i, j = pairs[n]
    triple = [(i, j), tuple(sorted((i, third))), tuple(sorted((j, third)))]
    fresh = lambda a, b: vc.bridge(cells, triple, [dict(linked=False), dict(linked=a), dict(linked=b)])[0]["linked"]
    assert fresh(True, True) and not fresh(True, False) and not fresh(False, True)


def test_tie_brackets_contain_the_numerical_tie_and_carry_opposite_signs():
    ties = {Q(r["response_of_china"]): Q(r["us_response_at_tie"]) for r in rows("retention_ties.csv") if r["us_response_at_tie"]}
    found = rows("tie_brackets.csv")
    assert len(found) == len(ties) == 13
    for r in found:
        lo, hi, x = Q(r["us_response_low"]), Q(r["us_response_high"]), Q(r["response_of_china"])
        assert lo < ties[x] < hi and lo > x and float(r["gap_at_low_most"]) < 0 < float(r["gap_at_high_least"])


def test_archived_jet_arithmetic_and_the_zero_response_root():
    rng = np.random.default_rng(3)
    z = rng.uniform(.1, .9, 4)
    x = lambda p: [rest_jets.Jet(np.array([p[l]]), np.eye(4)[l][None]) for l in range(4)]
    f = lambda p: (lambda v: rest_jets.expj(v[0] * v[2]) * v[1] - v[3] * v[3])(x(p))
    e = 1e-5 * np.eye(4)
    assert f(z).g[0] == pytest.approx([(f(z + d).v - f(z - d).v)[0] / 2e-5 for d in e], abs=1e-8)
    assert f(z).h[0] == pytest.approx(np.array([(f(z + d).g - f(z - d).g)[0] / 2e-5 for d in e]), abs=1e-8)
    game = {k: np.array(v) for k, v in GAME.items()} | dict(beta=np.zeros(2))
    good = [r for r in rest_jets.search(game, 60, 5) if r["stable"]]
    # With no response the pipeline value of the owner is zero and actions solve the stage game
    r = np.array([.6, 10 / 17])
    stage = np.linalg.solve([[1, -.15], [-.15, 1]], .8 * (1 - r))
    assert good and good[0]["y"][:4] == pytest.approx(np.r_[r, stage], abs=1e-8) and good[0]["y"][[6, 11]] == pytest.approx([0, 0], abs=1e-8)


def test_the_truncated_system_is_exact_only_where_policies_are_linear():
    """At zero response the certified policies are linear, so the omitted term vanishes. At .7 it does not."""
    terms = rows("omitted_curvature.csv")
    by = lambda case: [r for r in terms if r["case"] == case]
    assert len(by("common +0.70")) == 20 and not any(r["certified_nonzero"] == "True" for r in by("common +0.00"))
    hit = next(r for r in by("common +0.70") if r["player"] == "us" and r["state_a"] == r["state_b"] == "target_capability_china")
    # the referee's independent enclosure, computed with other code
    assert .0101904 <= float(hit["omitted_low"]) < float(hit["omitted_high"]) <= .0102796
    assert all(sum(r["certified_nonzero"] == "True" for r in by(c)) > 0 for c in ("common -0.70", "unequal +0.70,-0.70", "unequal -0.70,+0.70"))


def test_omitted_term_agrees_with_finite_differences():
    import verify_curvature as curvature
    from weaponized.game.binding_paths import Binding
    cert = next(c for c in base.load(ROOT / "certificates/points.json")["certificates"] if c["name"] == "common +0.70")
    _, rest, terms = curvature.study(cert)
    game, z, h = Binding(cert), np.array([float(sum(v) / 2) for v in rest["capabilities"] + rest["pipelines"]]), 1e-3
    u = lambda x: game.core(x)[2]
    for r in terms:
        i, j, a, b = r["player"], 1 - r["player"], np.eye(4)[r["a"]] * h, np.eye(4)[r["b"]] * h
        bend = ((u(z + a + b) - u(z + a - b) - u(z - a + b) + u(z - a - b)) / (4 * h * h))[j]
        c = game.q[i] * u(z)[i] - game.damage[i] * (1 - z[j]) + game.kappa[j] * game.core(z)[1][i, 2 + j]
        assert float(r["omitted"].lo) - 2e-6 <= c * bend <= float(r["omitted"].hi) + 2e-6


def test_no_current_result_uses_the_withdrawn_search():
    status = json.loads((OUT / "superseded.json").read_text())
    assert status["status"] == "withdrawn" and not status["evidence_for_any_current_claim"]
    for path in [*(ROOT / "scripts").glob("*.py"), *(ROOT / "src").rglob("*.py")]:
        text = path.read_text()
        assert "import rest_jets" not in text and "rest_jets." not in text.replace("rest_jets.py", ""), path
    claims = json.loads((ROOT / "manuscript/claims.json").read_text())
    assert not {c["evidence"].rsplit("/", 1)[-1] for c in claims} & set(status["files"])
    assert all((OUT / f).exists() for f in status["files"])                # kept as history
    a = json.loads((OUT / "branch.json").read_text())
    assert a["passed"] and not a["global_uniqueness_claimed"] and not a["closed_rest_state_system_valid"]
