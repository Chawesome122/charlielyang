"""Regressions for the outside AI review of December 28, 2026. Each keeps a refuted statement refuted and checks its repair."""

import csv
import json
import math
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "certificates")]

from run_many_equilibria import games  # noqa: E402
from run_review_corrections import BASE, HAND  # noqa: E402
from weaponized.game.backward_step import Step  # noqa: E402
from weaponized.game.mutual_restraint import Restraint, boundary_state  # noqa: E402
from weaponized.game.small_jumps import Jump, Resonance, affine  # noqa: E402
from weaponized.game.weak_response import Weak, baseline  # noqa: E402

PAPER = (ROOT / "manuscript/revised_paper.tex").read_text()
SUPPLEMENT = (ROOT / "manuscript/revised_supplement.tex").read_text()
OUT = ROOT / "outputs/scenario/review_corrections"


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


# --- the second equilibrium ---------------------------------------------------------------------------------------

def test_the_refuted_rule_fails_at_the_reviewers_state():
    game = Restraint()
    low, high = boundary_state(game)
    assert abs(float(1 - low) - .947148395429387) < 1e-14 and game.damage(0, (low, Q(0))) == Q(679, 260739)
    m = float(low), 0.
    assert not game.in_set((high, Q(0)), "original") and game.in_set(game.later(m, .1), "original")
    gains = [game.best_gain(0, m, "original", t) for t in (.1, .025)]
    assert 0 < 679 / 260739 - gains[1] < 1.5e-4 < 679 / 260739 - gains[0] < 6e-4
    assert game.best_gain(0, m, "corrected", .1) == game.best_gain(0, m, "corrected", .025) == 0


def test_the_deviation_from_the_primitives():
    """No shortcut: simulate both plays on a fine grid from the reviewer's state with the refuted rule. One side refrains for one period."""
    a, d, h, rho, kappa, b = .8, .5, .05, .2, .5, .2
    g, delta = np.array([.12, .10]), np.array([.08, .07])
    game = Restraint()

    def play(wait, tau=.05, inner=10, years=70):
        r, s, total = np.array([.94714839, 1.]), np.zeros(2), 0.
        dt, used = tau / inner, False
        for n in range(round(years / tau)):
            used = used or s.max() > 0
            restraint = not used and (n > 2 or game.in_set(tuple(1 - r), "original"))
            u = np.zeros(2) if restraint else a * (1 - r)
            if n == 0 and wait:
                u[0] = 0.
            for l in range(inner):
                flow = lambda r, s: a * u[0] * (1 - r[0]) - d * u[1] * (1 - r[1]) - u[0] ** 2 / 2 - h * s[1] ** 2 / 2 + b * r[1]
                mid = r + dt / 2 * (g * (1 - r) - delta * r), s + dt / 2 * kappa * (u - s)
                total += np.exp(-rho * (n * tau + (l + .5) * dt)) * flow(*mid) * dt
                r, s = r + dt * (g * (1 - mid[0]) - delta * mid[0]), s + dt * kappa * (u - mid[1])
        return total, used
    (follow, restricted), (deviate, never) = play(False), play(True)
    assert restricted and not never and .0021 < deviate - follow < .0027


@pytest.mark.parametrize("tau", (.1, .03))
def test_the_corrected_rule_holds_from_every_state(tau):
    game, rng = Restraint(), np.random.default_rng(3)
    states = [tuple(x) for x in rng.uniform(size=(60, 2))] + [(x, 0.) for x in rng.uniform(size=20)] + [(0., x) for x in rng.uniform(size=20)] + [(0., 0.), (1., 1.), (1., 0.), (0., 1.)]
    inside = [m for m in states if game.in_set(m, "corrected")]
    assert 5 < len(inside) < len(states) - 5
    assert max(game.best_gain(i, m, "corrected", tau) for m in states for i in (0, 1)) < .5 * tau
    assert all(game.gap(i, (Q(0), Q(0))) == x for i, x in ((0, Q(500909, 32592375)), (1, Q(16264, 524475))))


def test_changing_the_inequality_alone_is_not_enough_at_a_given_period():
    game = Restraint()
    low, _ = boundary_state(game)
    for tau, beyond in ((.1, 1e-5), (.01, 1e-6)):
        m = float(low) + beyond, 0.
        assert not game.in_set(m, "inclusive") and game.best_gain(0, m, "inclusive", tau) > .002 and game.best_gain(0, m, "corrected", tau) == 0


def test_the_paper_prints_the_corrected_rule():
    for text in (r"\frac{679}{260739}", r"\frac{500909}{32592375}", r"\frac{16264}{524475}", r"\mathcal G_1\ge0$ and $\mathcal G_2\ge0$ now and at every later date", "We do not claim an equilibrium there"):
        assert text in PAPER
    assert "it also exists at responses of .7" not in PAPER


# --- small jumps --------------------------------------------------------------------------------------------------

def test_the_affine_function_needs_its_condition():
    with pytest.raises(Resonance, match=r"0 \* c_1 = -1"):
        affine(HAND)
    S, b, c = affine(BASE)
    for l in range(2):
        rate = BASE["g"][l] + BASE["delta"][l]
        assert (BASE["kappa"][0] - rate) * c[l] == BASE["kappa"][0] * b[l]
    assert r"\kappa_1\ne g_l+\delta_l" in SUPPLEMENT and r"0\cdot c_1=-1" in SUPPLEMENT


def test_no_deviation_pays_across_a_jump():
    jump = Jump(BASE, 1e-3)
    above = [jump.one_period(tau)[0] / tau ** 2 for tau in (.1, .05)]
    assert max(above) < .01                       # of the order of the period squared, so of the order of the period in all


# --- Theorem S4(b) ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name,radius", (("Baseline", 2.), ("Example 2", 4.)))
def test_one_step_back_shrinks_differences(name, radius):
    game = {**dict(games())[name]}
    game["h"] = (0., game["h"][1])
    s, rng = Step(game, .002, .1, radius=(.02, radius)), np.random.default_rng(1)
    zero = np.zeros(s.shape)

    def draw():
        f = np.zeros(s.shape)
        f[:4, :8] = rng.normal(size=(4, 8)) / s.weight[:4, :8]
        return f * .01 / s.norm(s.dy(f))
    for _ in range(3):
        w, D = draw(), draw()
        assert s.norm(s.back(w, zero) - s.back(D, zero)) <= (1 - s.rho * s.tau) * s.norm(w - D)
        line = s.linear(w, D)
        quotient = (s.back(w + 1e-4 * D, zero) - s.back(w - 1e-4 * D, zero)) / 2e-4
        assert s.norm(quotient - line) < 1e-7 * s.norm(line)
        room = s.room(w)
        assert room["pipeline_room"] > room["needed"]


# --- smaller findings ---------------------------------------------------------------------------------------------

def test_the_rivals_reply_changes_the_sign():
    p = baseline(a=("3/10", "1/5"), damage=("8", "3"), cost=("1", "3/4"), q=("1/2", "2/5"), h=("1", "1/20"), kappa=("3/2", "1/4"), discount=("1/20", "1/20"), growth=("1/4", "1/4"), delta=("1/5", "1/25"))
    w = Weak(p)
    reply = w.formula(0) - w.superseded_formula(0)
    whole = sum(w.parts(0))
    assert abs(float(whole - reply) - .04323751214236) < 1e-13 and abs(float(reply) + .07803408952977) < 1e-13 and abs(float(whole) + .03479657738742) < 1e-13


def test_caps_versions_and_the_index():
    assert PAPER.count(r"u\le\min\{1,am/k\}\le\hat u") == 2 and r"u\le am/k\le" not in PAPER
    assert "determined up to a set of dates of measure zero" in PAPER and "need not equal the gradient of $V_i$" in SUPPLEMENT
    a, k, xi = Q(3), Q(1), Q(1, 2)                # the old bound: a m / k = 3/2 is not below min(1, a xi / k) = 1
    assert a * xi / k > min(Q(1), a * xi / k) == 1


def test_hand_bound_on_the_bracket_in_theorem_1b():
    """The outside AI's shorter bound: with A = (e^D - 1)/D in [1, e - 1] the integral in Step 3 is 3 + (3t - 2) A."""
    for t, D in ((.2, .1), (.7, .65), (1., .9)):
        y = (np.arange(4000) + .5) / 4000
        assert np.mean(np.exp(D * y) * (1 + 3 * t - 3 * D * (1 - y))) == pytest.approx(3 + (3 * t - 2) * np.expm1(D) / D, abs=1e-6)
    low = max(Q(1, 4) + t * (1 - t) * (1 + 3 * t) for t in (Q(n, 1000) for n in range(668)))
    high = max(Q(1, 4) + t * (1 - t) * (Q(516, 100) * t - Q(44, 100)) for t in (Q(n, 1000) for n in range(666, 1001)))
    assert low + Q(2, 1000) < Q(93, 100) and high + Q(1, 1000) < Q(92, 100)      # the first has slope below 2, the second is concave there
    assert sum(Q(1, math.factorial(n)) for n in range(1, 12)) + Q(1, 10 ** 6) < Q(172, 100)


def test_the_weak_inequality_works_start_by_start_and_not_uniformly():
    """The outside AI's own repair meets the paper's definition. The state (r_1, r_2) = (1, .9) still gains at period .05 and no longer at .01."""
    game = Restraint()
    state = (0., .1)
    assert not game.in_set(state, "inclusive") and game.margin(1, (Q(0), Q(1, 10))) < 0
    assert game.best_gain(1, state, "inclusive", .05) > .002
    assert game.best_gain(1, state, "inclusive", .01, dates=8000) < 1e-9
    assert game.best_gain(1, state, "corrected", .05) < 1e-9


def test_a_feasible_allocation_attains_the_bound_on_sintered_magnets():
    """June to November 2024, one or two months at sea. Attained by an allocation, and cut off by the arrivals (a cut)."""
    sent = {r["month"]: int(float(r["japan_exports_to_us_kg"])) for r in rows(ROOT / "outputs/empirical/japan_exports/monthly.csv")}
    line = {r["month"].replace("-", ""): int(float(r["mass_kg"])) for r in rows(ROOT / "data/processed/monthly_magnet_trade/country_month.csv") if r["country"] == "Japan"}
    out = ["202406", "202407", "202408", "202409", "202410", "202411"]
    come = ["202407", "202408", "202409", "202410", "202411", "202412", "202501"]
    left, used = {m: line[m] for m in come}, {}
    for n, m in enumerate(out):
        rest = sent[m]
        for l in (0, 1):
            x = min(rest, left[come[n + l]])
            used[m, come[n + l]], rest, left[come[n + l]] = x, rest - x, left[come[n + l]] - x
    assert sum(used.values()) == 124934 and sum(sent[m] for m in out) == 244328
    cut = min(sum(line[m] for m in come if m in keep) + sum(sent[m] for n, m in enumerate(out) if come[n] not in keep or come[n + 1] not in keep)
              for keep in ([c for k, c in enumerate(come) if bits >> k & 1] for bits in range(128)))
    assert cut == 124934
    assert .48 < 124934 / 244328 < .512
    for name in ("magnet_assumption_ladder", "japan_attribution_review", "japan_exports_review", "attribution_windows_review"):
        text = (ROOT / f"docs/{name}.md").read_text()
        assert "at most 51%" not in text and "51.2%" in text


@pytest.mark.parametrize("command", (["verify_benchmark.py"], ["verify_binding.py", "--help"], ["verify_ray.py", "--help"], ["verify_rest.py", "--help"], ["verify_connection.py", "--help"], ["verify_weighted.py", "--help"], ["verify_curvature.py", "--help"], ["verify_difference.py", "--help"]))
def test_checkers_start_in_isolated_mode(command):
    """The registered command for binding limits failed at once with `python3 -I`, because that hides the folder of the program."""
    done = subprocess.run([sys.executable, "-I", str(ROOT / "certificates" / command[0]), *command[1:]], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_bound_beyond_the_table_needs_a_long_enough_table():
    """The bound for all exponents beyond the table divides by rho + reach - mu. No program checked that this is positive until December 30, 2026."""
    import verify_certificate as checker
    unit = ({(1, 0, 0, 0): Q(1, 10)}, Q(0))
    none = ({}, Q(0))
    data = lambda speed: ((Q(1, 20), Q(1, 20)), (Q(1), Q(1), Q(1), Q(speed)), [unit] * 4, [[none, none], [none, none]])
    one, two, _, _ = checker.column_bounds(*data(1))
    assert one == Q(1, 10) and Q(1, 100) <= two < one            # the true norm of the square is 1/100
    with pytest.raises(checker.Refused):
        checker.column_bounds(*data(5))
    for name in ("verify_difference.py", "verify_region.py"):
        assert "the table of exponents is too short" in (ROOT / "certificates" / name).read_text()


def test_sampled_enclosures():
    a = json.loads((OUT / "enclosure_samples.json").read_text())
    assert a["passed"] and not a["proof"] and not a["failed"] and a["cells"] == {"Theorem 5": 24, "Theorem S2": 28}
    assert len(rows(OUT / "enclosure_samples.csv")) == 52 and max(a["largest_ratio_to_bound"].values()) <= 1


def test_saved_results():
    a = json.loads((OUT / "analysis.json").read_text())
    assert a["passed"] and a["limiting_gain_under_the_refuted_rule"] == "679/260739" and not a["computer_assisted_proof"] and not a["specialist_review"] and not a["general_selection_among_equilibria_resolved"]
    steps = rows(OUT / "backward_step.csv")
    assert len(steps) == 8 and all(float(r["largest_ratio_of_differences"]) < float(r["one_minus_discounting"]) for r in steps)
    grid = rows(OUT / "restraint_states.csv")
    assert max(float(r["largest_gain_where_both_refrain"]) / float(r["period"]) for r in grid if r["rule"] == "corrected") < .5
