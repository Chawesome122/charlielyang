"""Binding-limit and weighted-norm certificates: acceptance, tampering, and an independent floating-point check."""

import copy
import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "certificates"))

import verify_binding as vb  # noqa: E402
import verify_certificate as base  # noqa: E402
import verify_weighted as vw  # noqa: E402

from weaponized.game.binding_paths import Binding  # noqa: E402

OUT = ROOT / "outputs/scenario/binding_actions"
WEIGHTED = base.load(ROOT / "certificates/complementarity.json")
CERTS = {c["name"]: c for c in base.load(ROOT / "certificates/binding.json.gz")["certificates"]}

WIDE = {c["name"]: c for c in base.load(ROOT / "certificates/binding_wide.json.gz")["certificates"]}


def test_weighted_norm_is_needed_and_refuses_an_overstated_bound():
    """The full weighted check takes minutes and runs in scripts/run_binding_actions.py."""
    o = base.operator(WEIGHTED, 3)
    c, plan = o["c"], WEIGHTED["weight"]
    one, two, _, _ = base.column_bounds(c["discount"], o["mu"], o["transport"], o["strategic"], o["s"].np, Q(4))
    assert one > 1 and two > 1                   # the plain norm is not enough here
    weights = [Q(x) for x in plan["C"]]
    with pytest.raises(base.Refused):
        vw.weighted_bound(c["discount"], o["mu"], o["transport"], o["strategic"], weights, Q(plan["R"]), Q(1, 2), 0)


def test_zero_response_certificate_passes_and_reproduces_the_clipped_stage_game():
    r = vb.report(vb.verify(CERTS["binding[0,0]"]))
    assert r["verified"] and min(map(float, r["multiplier_fall_one_limit"] + r["multiplier_fall_both_limits"])) > 0
    game = Binding(CERTS["binding[0,0]"])
    for z in ([.02, .02, 0, 0], [.1, .6, .4, .2], [.6, .1, 0, .9], [.5, .5, .5, .5]):
        u = np.zeros(2)
        for _ in range(200):
            u = np.clip(.8 * (1 - np.array(z[:2])) + .4 * u[::-1], 0, 1)
        assert game.policy(z)[0] == pytest.approx(u, abs=2e-5)


@pytest.mark.parametrize("change", ["value", "box", "interior"])
def test_tampered_binding_certificates_are_refused(change):
    cert = copy.deepcopy(CERTS["binding[0,0]"])
    if change == "value":
        k = cert["exponents"].index([1, 0, 0, 0])
        cert["value"][0][k] = int(cert["value"][0][k]) + 2**46
    elif change == "box":
        cert["box"][0][1] = "1/2"                # play leaves this box
    else:
        cert["parameters"]["q"] = ["3/20", "3/20"]     # another game: the polynomial no longer solves it
    with pytest.raises(base.Refused):
        vb.verify(cert)


def test_policy_solves_the_constrained_equation_where_one_limit_binds():
    """Finite differences of realized payoffs, with the registered flow and drift, against the maximized Hamiltonian."""
    game, z = Binding(CERTS["binding[3/10,3/10]"]), np.array([.05, .5, .2, .2])
    u, region = game.policy(z)
    assert region.startswith("limit") and u.max() == 1 and 0 < u.min() < 1
    run = lambda x: game.path(x, years=30, step=.1)[1]
    grad = np.array([(run(z + d) - run(z - d)) / 2e-3 for d in 1e-3 * np.eye(4)]).T
    value = run(z)
    for i in range(2):
        def hamiltonian(v):
            act = u.copy()
            act[i] = v
            return game.flow(z, act)[i] + grad[i] @ game.drift(z, act)
        assert .2 * value[i] == pytest.approx(hamiltonian(u[i]), abs=2e-4)
        assert max(hamiltonian(v) for v in np.linspace(0, 1, 101)) <= hamiltonian(u[i]) + 2e-5


def test_saved_results_cover_the_square_and_no_deviation_gains():
    rows = list(csv.DictReader((OUT / "binding_certificates.csv").open()))
    assert len(rows) == len(CERTS) + len(WIDE) and len(CERTS) == 18 and all(r["verified"] == "True" and float(r["least_multiplier_fall"]) > 0 for r in rows)
    lost = list(csv.DictReader((OUT / "numerical_deviations.csv").open()))
    assert max(float(r["payoff_change"]) for r in lost) < 1e-6 and {r["player"] for r in lost} == {"us", "china"}
    a = json.loads((OUT / "analysis.json").read_text())
    assert a["passed"] and a["binding_square_covered"] and not a["complementarity_limits_bind"] and not a["global_uniqueness_established"] and not a["specialist_review"]
    refused = [r for r in csv.DictReader((OUT / "search_log.csv").open()) if r["accepted"] == "False"]
    assert len(refused) == 4 and all(r["reason"] for r in refused)
    wide = list(csv.DictReader((OUT / "search_log_wide.csv").open()))
    assert len(wide) == 10 and {r["name"] for r in wide if r["accepted"] == "True"} == set(WIDE) and all(r["reason"] for r in wide if r["accepted"] == "False")
    assert all(float(r["longest_years_outside_core"]) > 0 for r in rows)


def test_wide_certificates_reach_the_limit_and_refuse_a_smaller_restriction_cost():
    cert = copy.deepcopy(WIDE["wide[-3/10,-3/10]"])
    game = Binding(cert)
    assert game.policy(np.array([.02, .02, 0., 0.]))[1] == "both"
    cert["parameters"]["cost"] = ["9/10", "9/10"]      # the polynomial no longer solves the game
    with pytest.raises(base.Refused):
        vb.verify(cert)
