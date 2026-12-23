"""One connected equilibrium branch, certified brackets for the retention tie, and the rival-curvature term at rest.

connection.json comes from certificates/verify_connection.py. The tie brackets use exact rationals.
An earlier version also searched for roots of 32 closed equations at a rest state. Those equations
leave out the rival's policy curvature, so the search was withdrawn. certificates/verify_curvature.py
bounds the omitted term. The old files stay in place, listed in superseded.json, and nothing reads them.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_certificate as exact  # noqa: E402
import verify_curvature  # noqa: E402

from weaponized.game import feedback_comparatives as fc  # noqa: E402

OUT = ROOT / "outputs/scenario/feedback_certificates"
BASELINE = ("common +0.70", "common -0.70", "common +0.00", "unequal +0.70,-0.70", "unequal -0.70,+0.70")


def rows(name):
    return list(csv.DictReader((OUT / name).open(encoding="utf-8")))


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def pinned(cell, beta, errors):
    """The cell's verified policy at one response pair, as an evaluator without free parameters.

    `errors` are the certified action errors. Rounding of the collapsed coefficients is added to them.
    """
    p = {k: [Q(v) for v in pair] for k, pair in cell["parameters"].items()}
    tau = [(b - m) / Q(cell["moves"][j]["beta"][j]) for j, (b, m) in enumerate(zip(beta, p["beta"]))]
    assert max(map(abs, tau)) < 1
    det = p["cost"][0] * p["cost"][1] - p["q"][0] * p["q"][1]
    K = [[p["cost"][1] / det, p["q"][0] / det], [p["q"][1] / det, p["cost"][0] / det]]
    index, value = {}, []
    for e in cell["exponents"]:
        index.setdefault(tuple(e[:4]), len(index))
    for row in cell["value"]:
        total = [Q(0)] * len(index)
        for e, a in zip(cell["exponents"], row):
            total[index[tuple(e[:4])]] += int(a) * tau[0]**e[4] * tau[1]**e[5]
        value.append([round(x) for x in total])
    radii = [Q(x) for x in cell["radii"]]
    top = max(max(e) for e in index)
    lost = [sum(abs(K[i][k]) * p["kappa"][k] / radii[2 + k] for k in range(2)) * len(index) * top * Q(1, 2**50) for i in range(2)]
    c = dict(p, beta=list(beta))
    e = exact.Evaluator(dict(value=value), c, [], [Q(x) for x in cell["center"]], radii, [tuple(map(Q, b)) for b in cell["box"]], list(index), K,
                        [Q(x) + y for x, y in zip(errors, lost)], [Q(0)] * 2)
    return copy(e)


def gap(cell, beta, errors):
    """Interval for the U.S. less the Chinese long-run share of leverage kept."""
    f = pinned(cell, beta, errors)
    s, start = fc.steady_state(f, exact.exp_bounds), f(fc.START)[1]
    if s is None:
        return None
    kept = [fc.quotient(s["leverage"][i], [x * Q(3, 4) for x in start[i]]) for i in range(2)]
    return kept[0][0] - kept[1][1], kept[0][1] - kept[1][0]


def locate(cells, beta):
    for c in cells:
        x, y, half = map(Q, c["tile"])
        if abs(beta[0] - x) <= half and abs(beta[1] - y) <= half:
            return c
    raise ValueError("outside the square")


def bracket(job):
    """Smallest registered half-width at which certified signs on both sides of the numerical tie differ."""
    china, tie, cells, errors = job
    for h in (Q(1, 500), Q(1, 200), Q(1, 100), Q(1, 50), Q(3, 100), Q(1, 25), Q(1, 20), Q(3, 50), Q(7, 100), Q(2, 25), Q(1, 10)):
        ends = []
        for y in (tie - h, tie + h):
            c = locate(cells, (china, y))
            ends.append(gap(c, (china, y), errors[c["name"]]))
        if None not in ends and ends[0][1] < 0 < ends[1][0]:
            return dict(response_of_china=str(china), us_response_low=str(tie - h), us_response_high=str(tie + h), half_width=str(h),
                        gap_at_low_most=exact.outward(*ends[0], 7)[1], gap_at_high_least=exact.outward(*ends[1], 7)[0])
    return dict(response_of_china=str(china), us_response_low="", us_response_high="", half_width="", gap_at_low_most="", gap_at_high_least="")


def omitted(cert):
    """Certified size of the rival-curvature term in the 20 second-order equations at one rest state."""
    name, _, terms = verify_curvature.study(cert)
    states = ("target_capability_us", "target_capability_china", "pipeline_us", "pipeline_china")
    return [dict(case=name, player=("us", "china")[r["player"]], state_a=states[r["a"]], state_b=states[r["b"]],
                 omitted_low=exact.outward(r["omitted"].lo, 0, 9)[0], omitted_high=exact.outward(0, r["omitted"].hi, 9)[1],
                 certified_nonzero=r["omitted"].lo > 0 or r["omitted"].hi < 0) for r in terms]


def main():
    link = json.loads((OUT / "connection.json").read_text())["summary"]
    cells = exact.load(ROOT / "certificates/response_square.json.gz")["certificates"]
    errors = {r["name"]: (r["action_error_us"], r["action_error_china"]) for r in rows("certificates.csv") if r["file"] == "response_square.json.gz" and r["verified"] == "True"}
    ties = [(Q(r["response_of_china"]), Q(r["us_response_at_tie"])) for r in rows("retention_ties.csv") if r["us_response_at_tie"]]
    with ProcessPoolExecutor(4) as pool:
        brackets = list(pool.map(bracket, [(x, y, cells, errors) for x, y in ties]))
        corner = locate(cells, (Q(7, 10), Q(7, 10)))
        ahead = gap(corner, (Q(7, 10), Q(7, 10)), errors[corner["name"]])
        points = {c["name"]: c for c in exact.load(ROOT / "certificates/points.json")["certificates"]}
        terms = [r for part in pool.map(omitted, [points[n] for n in BASELINE]) for r in part]
    write("tie_brackets", brackets)
    write("omitted_curvature", terms)
    changed = {n: sum(r["certified_nonzero"] for r in terms if r["case"] == n) for n in BASELINE}
    old = ["rest_candidates.csv", "rest_candidate_counts.csv"]
    (OUT / "superseded.json").write_text(json.dumps(dict(
        files=old, status="withdrawn", evidence_for_any_current_claim=False,
        reason="The 32 equations omit C_i d_ab u_j, the rival's policy curvature, which contains third derivatives of the values. Their roots solve a quadratic truncation and are not equilibrium candidates.",
        found_by="independent AI referee, review of commit 78773f8", shown_by="certificates/verify_curvature.py, omitted_curvature.csv", search_code="src/weaponized/game/rest_jets.py"), indent=1) + "\n")
    result = dict(classification="hypothetical_scenario", passed=link["linked_pairs"] == link["touching_pairs"] and link["connected_components"] == 1 and all(b["half_width"] for b in brackets) and changed["common +0.70"] > 0,
                  connection=link, branch_covers=[-.7, .7], ties_bracketed=len(brackets), largest_half_width=max((float(Q(b["half_width"])) for b in brackets if b["half_width"]), default=None),
                  china_ahead_at_upper_corner=ahead is not None and ahead[1] < 0, global_uniqueness_claimed=False, closed_rest_state_system_valid=False,
                  second_order_equations_changed_by_the_omitted_term=changed)
    (OUT / "branch.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result))
    for r in brackets:
        print(list(r.values()))


if __name__ == "__main__":
    main()
