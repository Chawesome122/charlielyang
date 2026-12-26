"""Results added in the publication candidate, and the supplement's numbers against the saved outputs."""

import csv
import gzip
import json
import random
import re
import subprocess
from fractions import Fraction as Q
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from weaponized.game import functional_forms as forms
from weaponized.game.weak_response import Weak, at, baseline, diff

ROOT = Path(__file__).resolve().parents[1]
PAPER, SUPPLEMENT = ((ROOT / f"manuscript/{name}.tex").read_text().replace("U.S.\\ ", "U.S. ") for name in ("revised_paper", "revised_supplement"))


def rows(path):
    return list(csv.DictReader((ROOT / path).open()))


# --- Theorem 3: other growth, gain and cost functions -------------------------------------------------------------

def draws(count, seed):
    pick = random.Random(seed)
    for _ in range(count):
        yield pick, dict(a=mp.mpf(pick.uniform(.05, 6)), k=mp.mpf(1), g=mp.mpf(10 ** pick.uniform(-2, .5)), delta=mp.mpf(10 ** pick.uniform(-2, .5)), kappa=mp.mpf(10 ** pick.uniform(-1, 1)),
                         rho=mp.mpf(10 ** pick.uniform(-2, .5)), theta=mp.mpf(10 ** pick.uniform(-.7, .4)), eps=mp.mpf(10 ** pick.uniform(-.3, .7)))


@pytest.mark.parametrize("form", ["exponential", "linear", "quadratic"])
def test_leverage_falls_and_the_lower_restriction_carries_its_part(form):
    inside = 0
    for pick, p in draws(100, 11):
        low = pick.choice([0, pick.uniform(0, 4)])
        with mp.workdps(40):                                                         # very small restrictions move by less than double precision shows
            c = forms.compare(p, form, mp.mpf(low), mp.mpf(low + pick.uniform(.1, 6)))
        assert c["log_fall"] > 0 and c["action_high_response"] <= c["action_low_response"]
        if c["action_low_response"] < 1:
            inside += 1
            assert c["withdrawal_share"] >= p["theta"] / (p["theta"] + p["eps"]) - mp.mpf(10) ** -9
    assert inside > 40


def test_foresight_never_falls_for_the_three_growth_functions_and_does_for_the_fourth():
    """The condition of the theorem, on a grid."""
    p = dict(g=.3, delta=.3, kappa=.5, rho=.2)
    for form in ("exponential", "linear", "quadratic"):
        for g in (.01, .3, 5):
            values = [forms.foresight(p | dict(g=g), form, mp.mpf(x) / 20) for x in range(200)]
            assert all(b >= a for a, b in zip(values, values[1:]))
    values = [forms.foresight(p, "runs out", mp.mpf(x) / 20) for x in range(200)]
    assert min(b - a for a, b in zip(values, values[1:])) < 0


def test_powers_with_exponent_at_least_two_or_one_satisfy_the_condition_and_the_gap_between_does_not_always():
    """x Phi'/(c + Phi) for Phi = 1 + x^p is p x^p/(c + 1 + x^p): it rises for every p. Phi must also be twice differentiable at zero, hence p = 1 or p >= 2."""
    for p in (1, 2, 2.5, 7):
        for c in (.1, 1, 30):
            value = [p * x ** p / (c + 1 + x ** p) for x in (k / 10 for k in range(100))]
            assert value == sorted(value)
    assert "for $1+x^p$ with $p=1$ or $p\\ge2$" in PAPER


def test_the_response_that_runs_out_breaks_the_result_and_is_printed():
    r = next(x for x in rows("outputs/scenario/uncoupled/functional_forms.csv") if x["growth"] == "runs out")
    assert float(r["log_fall"]) < 0 and (r["response_from"], r["response_to"]) == ("8", "25")
    assert f"{float(r['action_low_response']):.2f} to {float(r['action_high_response']):.2f}".replace("0.", ".") == ".17 to .20" and "restriction rises from .17 to .20, and leverage by 3\\%" in PAPER
    assert round(100 * (mp.exp(-float(r["log_fall"])) - 1)) == 3
    steep = next(x for x in rows("outputs/scenario/uncoupled/functional_forms.csv") if (x["growth"], x["gain_power"], x["marginal_cost_power"]) == ("exponential", "1", "2"))
    plain = next(x for x in rows("outputs/scenario/uncoupled/functional_forms.csv") if (x["growth"], x["gain_power"], x["marginal_cost_power"]) == ("exponential", "1", "1"))
    assert [round(100 * float(x["withdrawal_share"])) for x in (steep, plain)] == [42, 58] and "42\\% of the difference between responses 0 and .7, against 58\\%" in PAPER


# --- Corollary 1: when the sign can turn --------------------------------------------------------------------------

def games(count, seed, no_pipeline_damage=False):
    pick, kept = random.Random(seed), 0
    some = lambda low, high: Q(pick.randint(low, high), 40)
    while kept < count:
        change = dict(a=(some(4, 40), some(4, 40)), damage=(some(0, 800), some(0, 80)), q=(some(0, 38), some(0, 38)), growth=(some(1, 20), some(1, 20)), delta=(some(1, 20), some(1, 20)),
                      kappa=(some(4, 60), some(4, 60)), discount=(some(1, 20), some(1, 20)), h=(Q(0) if no_pipeline_damage else some(0, 60), some(0, 60)))
        if change["q"][0] * change["q"][1] >= Q(4, 5):
            continue
        w = Weak(baseline(**change))
        if w.existence_gap() <= 0 or not w.rest[2] < 1:
            continue
        kept += 1
        yield w


def parts(w):
    p, (r, r2, u, u2), det = w.p, w.rest, w.det
    m, m2 = 1 - r, 1 - r2
    slope = -(det * u + p["q"][1] * w.constants(0)[0]) * p["cost"][1] * p["a"][0] / det / (p["discount"][0] + p["growth"][0] + p["delta"][0]) * Q(1)
    loss, gain = p["damage"][0] * u2 * m2 + p["h"][0] * u2 ** 2, p["a"][0] * u * m
    return slope, loss, gain


def value_slope(w):
    """The controller's value in its target's capability at rest, straight from the zero-response value function."""
    from weaponized.game.weak_response import at, diff
    return at(diff(w.V[0], 0), w.rest)


def test_a_controller_wants_a_stronger_target_exactly_under_the_printed_condition():
    wanted = 0
    for w in games(250, 5):
        p, det, u = w.p, w.det, w.rest[2]
        condition = -p["q"][1] * w.constants(0)[0] > det * u
        assert (value_slope(w) > 0) == condition
        if condition:
            wanted += 1
            _, loss, gain = parts(w)
            assert loss > gain                                                       # the necessary part of (a)
    assert wanted > 20


def test_where_leverage_rises_the_restriction_rises_and_the_rival_answers():
    turned = 0
    for w in games(250, 6, no_pipeline_damage=True):
        if w.long_run(0, 0) <= 0:
            continue
        turned += 1
        r, r2, u, u2 = w.rest
        own = w.action_slope(0, 0, w.rest) - w.p["cost"][1] * w.p["a"][0] / w.det * r * (1 - r) * u
        rival = w.action_slope(1, 0, w.rest) - w.p["q"][1] * w.p["a"][0] / w.det * r * (1 - r) * u
        assert own > 0 and rival > 0 and value_slope(w) > 0
    assert turned > 10


def test_leverage_falls_in_the_safe_range():
    inside = 0
    for w in games(250, 7):
        _, loss, gain = parts(w)
        if w.p["q"][1] == 0 or w.constants(0)[1] <= 0 and loss <= Q(9, 4) * gain:
            inside += 1
            assert w.long_run(0, 0) < 0
    assert inside > 25


def test_leverage_can_rise_although_the_loss_without_pipeline_damage_is_small():
    """A reviewer's counterexample to an earlier sentence. The corollary counts pipeline damage and is not contradicted."""
    w = Weak(baseline(a=("3/5", "1/20"), damage=("1/20", "3"), cost=("1", "1"), h=("6/5", "1/20"), q=("1/100", "8/5"), growth=("1/2", "1/2"), delta=("1/2", "1/2"), kappa=("1", "1"), discount=("1/100", "1/20")))
    _, loss, gain = parts(w)
    plain = w.p["damage"][0] * w.rest[3] * (1 - w.rest[1])
    assert w.existence_gap() > 0 and max(w.rest[2:]) < 1 and w.constants(0)[1] < 0
    assert w.long_run(0, 0) > Q(48, 1000) and plain < gain / 7 and loss > Q(9, 4) * gain
    assert "more than twice" not in PAPER


def test_a_controller_can_want_a_stronger_target_under_another_form_of_retaliation():
    """Retaliation q u_i u_j/(1+u_j) in place of q u_i u_j. The envelope formula against a direct change of the stage game."""
    a, d, k, q, m = (.5, .5), (1., .5), (1., 1.), (.05, 1.2), (.17, .75)

    def stage(m):
        u = [.3, .5]
        for _ in range(500):
            u = [(a[i] * m[i] + q[i] * u[1 - i] / (1 + u[1 - i])) / k[i] for i in (0, 1)]
        return u

    def payoff(m):
        u = stage(m)
        return a[0] * u[0] * m[0] - d[0] * u[1] * m[1] - k[0] * u[0] ** 2 / 2 + q[0] * u[0] * u[1] / (1 + u[1])

    e, u = 1e-6, stage(m)
    up, down = (m[0] + e, m[1]), (m[0] - e, m[1])
    reply = (stage(up)[1] - stage(down)[1]) / (2 * e)
    harm = -d[0] * m[1] + q[0] * u[0] / (1 + u[1]) ** 2
    assert 0 < min(u) and max(u) < 1 and reply > 0
    assert (payoff(up) - payoff(down)) / (2 * e) == pytest.approx(a[0] * u[0] + harm * reply, rel=1e-6)
    assert -harm * reply > a[0] * u[0]                                  # the controller gains from a more capable target


def test_turning_table_prints_every_saved_column():
    saved = {r["case"]: r for r in rows("outputs/scenario/weak_response/turning.csv")}
    sign = lambda v, d: (f"${v:+.{d}f}$" if abs(v) >= 1 else f"${v:+.{d}f}$".replace("0.", "."))
    for printed, case, digits in (("Baseline", "baseline", 2), ("Example 1", "harm twice the gain", 2), ("Example 2", "baseline pipeline speeds", 2), ("Example 3", "baseline with complementarity .4 and harm 30", 1), ("Example 4", "little gain and strong retaliation", 2)):
        r = {k: float(v) for k, v in saved[case].items() if k != "case" and v}
        ratio = f"{r['loss_over_gain']:.0f}" if r["loss_over_gain"] > 1 else f"{r['loss_over_gain']:.2f}"[1:]
        cells = [f"{ratio} ({r['loss_over_gain_where_the_sign_turns']:.0f})", *(sign(r[k], 3) for k in ("effect_on_own_leverage", "effect_on_own_restriction", "effect_on_rival_restriction")), sign(r["own_value_slope_in_target_capability"], digits)]
        assert f"{printed} & " + " & ".join(cells) in PAPER, cells


# --- the supplement -----------------------------------------------------------------------------------------------

def test_every_supplement_section_the_paper_names_exists():
    named = {int(x) for x in re.findall(r"\bS(\d)\b", PAPER)}
    titles = re.findall(r"\\section\{([^}]+)\}", SUPPLEMENT)
    assert named == set(range(1, 8)) and len(titles) == 7
    for number, word in ((1, "Exact equilibria on the square"), (2, "One rest state and signs"), (3, "Equilibria at an upper limit"), (4, "Cases in which leverage rises"), (5, "How precise readings"), (6, "The evidence in detail"), (7, "Who checked what")):
        assert titles[number - 1].startswith(word)


@pytest.mark.parametrize("name", ["revised_paper", "revised_supplement"])
def test_no_reference_is_open_in_the_built_files(name):
    text = subprocess.run(["pdftotext", str(ROOT / f"manuscript/{name}.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    assert "??" not in text and "(?)" not in text and "[?]" not in text


def test_examples_are_the_certified_ones():
    cases = json.loads((ROOT / "certificates/reversal.json").read_text())["cases"]
    with gzip.open(ROOT / "certificates/stronger_response.json.gz", "rt") as f:
        rays = {c["ray"]: c["parameters"] for c in json.load(f)["certificates"]}
    names = dict(a="a", d="damage", k="cost", q="q", h="h", b="b", g="growth", delta="delta", kappa="kappa", rho="discount")
    along = {ray: {short: p[long] for short, long in names.items()} for ray, p in rays.items()}
    assert all(along[f"example {n}"] == {k: cases[n - 1]["primitives"][k] for k in names} for n in (1, 2))          # one game under both certificates
    cases = cases + [dict(name="example 4", primitives=along["example 4"])]
    show = lambda v: f"{float(Q(v)):.2f}".rstrip("0").rstrip(".").removeprefix("0") or "0"
    lines = [x for x in SUPPLEMENT.splitlines() if re.match(r"Example \d &", x)]
    lines = [x for x in lines if x.count("&") == 7]
    assert len(lines) == len(cases) == 4
    for line, case in zip(lines, cases):
        cells = [c.strip().removesuffix("\\\\\\bottomrule").removesuffix("\\\\") for c in line.split("&")[1:]]
        assert cells == [", ".join(show(v) for v in case["primitives"][k]) for k in ("a", "d", "q", "g", "delta", "kappa", "rho")], case["name"]
        assert case["primitives"]["k"] == ["1", "1"] and case["primitives"]["h"] == ["1/20", "1/20"] and case["primitives"]["b"] == ["1/5", "1/5"]


def test_every_run_of_months_is_counted_in_the_supplement():
    runs, count = rows("outputs/empirical/attribution_windows/month_runs.csv"), 0
    for line, unit, dropped in (("Mass", "mass_kg", "False"), ("Mass, without the German records", "mass_kg", "True"), ("Customs value", "customs_value_usd", "False")):
        group = [r for r in runs if r["unit"] == unit and r["without_two_german_records"] == dropped]
        fell = [r for r in group if r["recorded_share_fell"] == "True"]
        part = [float(r["part_of_the_labels_rise"]) for r in fell if r["part_of_the_labels_rise"]]
        middle, beyond = sum(.5 <= x <= .75 for x in part), sum(x > 1 for x in part) + len(fell) - len(part)
        text = next(x for x in SUPPLEMENT.splitlines() if x.startswith(f"{line} &"))
        assert f"{len(fell)} of {len(group)} &" in text and text.replace("\\\\\\bottomrule", "").replace("\\\\", "").rstrip().endswith(f"& {middle} & {beyond}"), text
        assert f"{100 * min(part):.0f}\\%" in text and (unit != "mass_kg" or f"to {100 * max(part):.0f}\\%" in text)
        count += len(group)
    assert count == 3 * 78 and "China's share by weight fell in 30 of them, and there the part runs from 5\\% to 202\\%" in PAPER


def test_rows_without_the_german_records_are_the_saved_ones():
    windows = rows("outputs/empirical/attribution_windows/windows.csv")
    for months, printed in (("January to July", "93.3 to 82.0, 146\\% and 63\\%"), ("January to December", "92.5 to 90.3, 98\\% and 22\\%")):
        r = next(x for x in windows if (x["months"], x["before"], x["unit"], x["labels"], x["without_two_german_records"]) == (months, "2024", "mass_kg", "Japan", "True"))
        text = f"{float(r['share_before_percent']):.1f} to {float(r['share_after_percent']):.1f}, {100 * float(r['part_of_the_labels_rise']):.0f}\\% and {100 * float(r['part_of_all_other_labels']):.0f}\\%"
        assert text == printed and printed in PAPER


def test_noise_that_still_shows_the_sign():
    worst = {(r["design"], r["comparison_target"], r["drift_order"]): min(float(r["noise_positive"]), float(r["noise_negative"])) for r in rows("outputs/scenario/response_design/designs.csv")}
    ended = [worst["Ended after 10 years", c, d] for c, d in (("False", "0"), ("False", "2"), ("True", "2"))]
    assert [f"{v:.3f}"[1:] for v in ended] == [".041", ".002", ".015"]
    for value in (".041", ".002", ".015"):
        assert value in SUPPLEMENT[SUPPLEMENT.index("sec:Sdesign}\n"):SUPPLEMENT.index("sec:Sevidence}\n")]


def test_machine_numbers_and_partner_records():
    mirror = {(r["year"], r["origin"]): r for r in rows("outputs/empirical/equipment_trade/mirror.csv")}
    malaysia, singapore = mirror["2024", "Malaysia"], mirror["2024", "Singapore"]
    assert f"Malaysia recorded \\usd{{}}{float(malaysia['exporter_records_usd_million']):.0f} million" in SUPPLEMENT and f"China recorded \\usd{{}}{float(malaysia['china_records_usd_million']) / 1e3:.1f} billion" in SUPPLEMENT
    assert f"Singapore recorded \\usd{{}}{(float(singapore['exporter_records_usd_million']) - float(singapore['china_records_usd_million'])) / 1e3:.1f} billion \\emph{{more}}" in SUPPLEMENT
    change = {r["origin"]: float(r["china_records_percent"]) for r in rows("outputs/empirical/equipment_trade/changes.csv") if (r["from_year"], r["to_year"]) == ("2024", "2025")}
    assert sorted(o for o in ("United States", "Japan", "Netherlands") if change[o] < -10) == ["Japan", "United States"]
    assert f"the United States by {-change['United States']:.0f}\\% and Japan by {-change['Japan']:.1f}\\%" in SUPPLEMENT


def test_projects_due_and_the_hydrogen_rows_left_out():
    native = [r for r in rows("data/processed/australian_cohort/native_project_rows.csv") if r["edition"] == "2024" and r["stage"] != "completed"]
    exact = lambda text: re.fullmatch(r"20\d\d(\.0)?", text.strip()) and float(text) <= 2025
    panel = [r for r in rows("outputs/empirical/australian_progression/baseline_panel.csv") if exact(r["baseline_target_printed"])]
    due = [r for r in native if exact(r["estimated_start_printed"])]
    assert (len(due), len(panel)) == (59, 54) and sum(r["outcome_completed"] == "True" for r in panel) == 14 and sum(r["linked"] != "True" for r in panel) == 4
    critical = [r for r in panel if r["critical_mineral"] == "1"]
    assert (len(critical), sum(r["outcome_completed"] == "True" for r in critical)) == (14, 2)
    assert "59 resource and energy projects" in SUPPLEMENT and "26--33\\%" in SUPPLEMENT and round(100 * 14 / 54) == 26 and round(100 * 18 / 54) == 33


def test_the_ratio_bounds_are_named_where_the_program_uses_them():
    program = (ROOT / "certificates/verify_binding.py").read_text()
    assert "w_pi" in program                                                          # bounds on p / [(1-r) exp(beta s)]
    for text in (SUPPLEMENT, (ROOT / "docs/binding_action_theorem.md").read_text()):
        assert re.search(r"ratios? of", text) and re.search(r"\(-\.3,-\.3\)|\(−\.3, −\.3\)", text)


def test_thresholds_of_the_supplement_and_the_two_failures_of_corollary_1d():
    saved = {r["case"]: r for r in rows("outputs/scenario/weak_response/turning.csv")}
    for name, case in (("Baseline", "baseline"), ("Example 1", "harm twice the gain"), ("Example 2", "baseline pipeline speeds"), ("Example 3", "baseline with complementarity .4 and harm 30"), ("Example 4", "little gain and strong retaliation")):
        r = saved[case]
        assert f"{name} & " + " & ".join(f"{float(r[k]):.1f}" for k in ("loss_over_gain_where_a_stronger_target_is_wanted", "loss_over_gain_where_own_restriction_rises", "loss_over_gain_where_the_sign_turns")) in SUPPLEMENT
    first = saved["harm twice the gain"]
    assert [round(float(first[k])) for k in ("loss_over_gain_where_a_stronger_target_is_wanted", "loss_over_gain_where_own_restriction_rises", "loss_over_gain_where_the_sign_turns")] == [7, 15, 25] and "exceeds 7 times its gain, restricts more once it exceeds 15 times, and has more leverage once it exceeds 25 times" in PAPER
    half, one = ("1/2", "1/2"), ("1", "1")
    less = Weak(baseline(a=half, damage=("1", "20"), q=("0", "1/2"), growth=("3/10", "1/10"), delta=("3/50", "1/10"), kappa=("1", "1/2"), discount=("1/20", "1/5"), cost=one, h=("1", "1/20")))
    calm = Weak(baseline(a=("1/20", "1/10"), damage=("1/40", "1/200"), q=("1/5", "4"), growth=("1", "1/2"), delta=one, kappa=("5", "1/2"), discount=("1/50", "1/50"), cost=one, h=("3/100", "1/1000")))
    move = lambda w, i: w.action_slope(i, 0, w.rest) + at(diff(w.u[i], 0), w.rest) * w.rest[0] * (1 - w.rest[0]) * w.rest[2]
    assert min(less.existence_gap(), calm.existence_gap()) > 0 and max(less.rest[2:] + calm.rest[2:]) < 1
    assert [round(float(v), 3) for v in (less.long_run(0, 0), move(less, 0), move(less, 1))] == [.07, .012, -.004] and at(less.G[1], less.rest) < 0
    assert round(float(calm.long_run(0, 0)), 3) == .016 and round(float(at(diff(calm.V[0], 0), calm.rest)), 4) == -.0036 and at(calm.G[1], calm.rest) > 0
    assert "changes by $+.070$, $u_1$ by $+.012$ and $u_2$ by $-.004$" in SUPPLEMENT and "is $-.0036$" in SUPPLEMENT


def test_wider_corollary_1d_on_random_games_with_pipeline_damage():
    rng, seen = random.Random(26), [0, 0]
    pick = lambda *v: (rng.choice(v), rng.choice(v))
    while min(seen) < 12:
        w = Weak(baseline(a=pick("1/20", "1/5", "1/2"), damage=pick("1/10", "1", "5", "20"), q=pick("1/20", "2/5", "4/5"), growth=pick("1/20", "3/10", "1"), delta=pick("1/20", "1/5"), kappa=pick("1/2", "1", "5"), discount=pick("1/50", "1/5"), h=pick("1/20", "1/2", "1")))
        if not (w.p["cost"][0] * w.p["cost"][1] > w.p["q"][0] * w.p["q"][1] and w.existence_gap() > 0 and 0 < min(w.rest[2:]) and w.rest[2] < 1) or w.long_run(0, 0) <= 0:
            continue
        move = [w.action_slope(i, 0, w.rest) + at(diff(w.u[i], 0), w.rest) * w.rest[0] * (1 - w.rest[0]) * w.rest[2] for i in (0, 1)]
        side = at(w.G[1], w.rest)
        assert move[0] > 0 and (side < 0 or move[1] > 0) and (side > 0 or at(diff(w.V[0], 0), w.rest) > 0)
        seen[side < 0] += 1


def test_the_reversal_beyond_the_certified_ranges_is_reported_as_numerical():
    found = json.loads((ROOT / "outputs/scenario/weak_response/larger_responses.json").read_text())["examples"]
    assert all(found[f"Example {n}"]["leverage_rises_throughout"] and found[f"Example {n}"]["solved_up_to"] == .7 for n in (1, 2, 4))
    third = {float(r["response"]): r for r in rows("outputs/scenario/weak_response/larger_responses.csv") if r["example"] == "Example 3"}
    change = {b: float(r["change_in_log_leverage"]) for b, r in third.items() if r["solved"] == "True"}
    assert found["Example 3"]["highest_at"] == .1 and found["Example 3"]["first_response_below_the_start"] == .3 and third[.7]["solved"] == "False"
    assert [round(change[b], 3) for b in (.1, .3, .6)] == [.013, -.015, -.123]
    family = {float(r["response"]): float(r["change_in_log_leverage"]) for r in rows("outputs/scenario/weak_response/one_controller.csv") if r["example"] == "Example 3"}
    assert max(family, key=family.get) == .1 and max(v for b, v in family.items() if .3 <= b <= .7) < 0 and max(family) == .7
    assert "it peaks near a response of .1, and at every computed response from .3 to .7 it is below" in PAPER


def test_a_response_that_fades_without_running_out_can_still_fail_the_condition():
    """Phi = 1 + 2x^4/(1+x^4) + x^2/500 is unbounded and strictly increasing, and leverage rises between two responses."""
    g = d = .3
    grow = lambda x: 1 + 2 * x ** 4 / (1 + x ** 4) + .002 * x ** 2
    slope = lambda x: 8 * x ** 3 / (1 + x ** 4) ** 2 + .004 * x

    def rest(beta):
        low, high = 0., 1.
        for _ in range(200):
            u = (low + high) / 2
            x = beta * u
            m = d / (d + g * grow(x))
            n = .5 / .7 * g * x * slope(x) / (.2 + d + g * grow(x))
            low, high = (u, high) if .8 * m * (1 - n) > u else (low, u)
        return u * m
    assert rest(12.9) > rest(8.) * 1.015 and rest(12.9) < rest(0.) / 3


def test_wanting_a_stronger_target_is_not_enough():
    """Example 1 with less harm: the controller gains from a stronger target, both restrict less and leverage falls."""
    w = Weak(baseline(a=("1/2", "1/2"), damage=("3/10", "1/2"), q=("1/20", "4/5"), growth=("3/10", "1/20"), delta=("3/50", "3/20"), kappa=("1", "1"), discount=("1/20", "1/5"), cost=("1", "1"), h=("1/20", "1/20")))
    move = [w.action_slope(i, 0, w.rest) + at(diff(w.u[i], 0), w.rest) * w.rest[0] * (1 - w.rest[0]) * w.rest[2] for i in (0, 1)]
    assert at(diff(w.V[0], 0), w.rest) > .11 and [round(float(v), 4) for v in move] == [-.0019, -.0015] and round(float(w.long_run(0, 0)), 3) == -.107


def rest_curve(growth, slope, p, n=4000, top=40.0):
    """Rest states along x = beta u for a growth function: N, u, m on a grid, with the response each belongs to."""
    x = np.linspace(1e-6, top, n)
    foresight = p["kappa"] / (p["rho"] + p["kappa"]) * p["g"] * x * slope(x) / (p["rho"] + p["delta"] + p["g"] * growth(x))
    lacks = p["delta"] / (p["delta"] + p["g"] * growth(x))
    action = np.minimum(1, np.maximum(0, p["a"] * lacks ** p["gamma"] * (1 - p["gamma"] * foresight)) ** (1 / p["eps"]))
    return x, foresight, action, lacks


def draw(pick):
    return dict(g=pick.uniform(.01, 1), delta=pick.uniform(.01, 1), rho=pick.uniform(.01, .5), kappa=pick.uniform(.1, 3), a=pick.uniform(.2, 3), gamma=pick.uniform(.3, 2), eps=pick.uniform(.5, 3))


def test_a_marginal_response_that_declines_can_meet_the_condition_of_theorem_three():
    pick = random.Random(41)
    for _ in range(200):
        power, p = pick.uniform(.05, .95), draw(pick)
        _, n, action, lacks = rest_curve(lambda x: (1 + x) ** power, lambda x: power * (1 + x) ** (power - 1), p)
        assert (np.diff(n) > 0).all() and (np.diff(action * lacks)[action[:-1] > 0] < 0).all()
    assert "does not fade" not in PAPER and "dies away" not in PAPER


def test_convex_growth_with_one_rest_state_per_response_erodes_leverage_even_where_foresight_falls():
    """The argument in Appendix A. Growth is linear with a soft kink, so foresight can fall behind the kink."""
    pick, used, falling = random.Random(43), 0, 0
    for _ in range(3000):
        p, height, sharp, kink = draw(pick), pick.uniform(.1, 20), pick.uniform(.5, 8), pick.uniform(0, 6)
        growth = lambda x: 1 + .05 * x + height * np.logaddexp(0, sharp * (x - kink)) / sharp
        slope = lambda x: .05 + height / (1 + np.exp(-sharp * (x - kink)))
        x, n, action, lacks = rest_curve(growth, slope, p)
        positive = action > 0
        response = x[positive] / action[positive]
        if positive[np.argmin(positive):].any() and not positive.all() or not (np.diff(response) > 0).all():
            continue                                                                     # more than one rest state for some response
        used += 1
        falling += bool((np.diff(n)[:positive.sum() - 1] < 0).any())
        assert (np.diff((action * lacks)[positive]) < 0).all()
    assert used > 1000 and falling > 200, (used, falling)
