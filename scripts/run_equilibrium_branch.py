"""One connected equilibrium branch: certified brackets for the retention tie, and a search for other equilibria.

connection.json comes from certificates/verify_connection.py. The tie brackets use exact
rationals. The search is numerical: it lists candidates and cannot prove that none is missing.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from copy import copy
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_certificate as exact  # noqa: E402

from weaponized.game import feedback_comparatives as fc  # noqa: E402
from weaponized.game import rest_jets  # noqa: E402

OUT = ROOT / "outputs/scenario/feedback_certificates"
STARTS, SEEDS = 600, (1, 2)
CASES = [("0", "0", "3/20"), ("7/10", "7/10", "3/20"), ("-7/10", "-7/10", "3/20"), ("7/10", "-7/10", "3/20"), ("-7/10", "7/10", "3/20"), ("7/10", "7/10", "2/5"), ("0", "0", "2/5")]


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


def candidates(job):
    (b_china, b_us, q), seed = job
    base = json.loads((ROOT / "certificates/points.json").read_text())["certificates"][0]["parameters"]
    c = {k: np.array([float(Q(x)) for x in v]) for k, v in base.items()} | dict(growth=np.array([.12, .10]), beta=np.array([float(Q(b_china)), float(Q(b_us))]), q=np.array([float(Q(q))] * 2))
    return [(b_china, b_us, q, seed, r) for r in rest_jets.search(c, STARTS, seed)]


def main():
    link = json.loads((OUT / "connection.json").read_text())["summary"]
    cells = exact.load(ROOT / "certificates/response_square.json.gz")["certificates"]
    errors = {r["name"]: (r["action_error_us"], r["action_error_china"]) for r in rows("certificates.csv") if r["file"] == "response_square.json.gz" and r["verified"] == "True"}
    ties = [(Q(r["response_of_china"]), Q(r["us_response_at_tie"])) for r in rows("retention_ties.csv") if r["us_response_at_tie"]]
    with ProcessPoolExecutor(4) as pool:
        brackets = list(pool.map(bracket, [(x, y, cells, errors) for x, y in ties]))
        corner = locate(cells, (Q(7, 10), Q(7, 10)))
        ahead = gap(corner, (Q(7, 10), Q(7, 10)), errors[corner["name"]])
        found = [x for part in pool.map(candidates, [(c, s) for c in CASES for s in SEEDS]) for x in part]
    write("tie_brackets", brackets)
    known = {(Q(r["beta_target_china"]), Q(r["beta_target_us"])): r for r in rows("equilibrium_points.csv") if r["name"].startswith(("common", "unequal")) and r["steady_action_us_low"]}
    table, counts = [], []
    for case in CASES:
        roots = []
        for *key, seed, r in found:
            if tuple(key) == case and not any(np.abs(r["y"] - o["y"]).max() < 1e-5 * (1 + np.abs(o["y"]).max()) for o in roots):
                roots.append(r)
        roots.sort(key=lambda r: r["eigenvalues"].real.max())
        stable = [r for r in roots if r["stable"] and r["inside"]]
        per_seed = [sum(tuple(k) == case and s == seed and r["stable"] and r["inside"] for *k, s, r in found) for seed in SEEDS]
        match = ""
        cert = known.get((Q(case[0]), Q(case[1]))) if case[2] == "3/20" else None
        if cert and stable:
            match = all(float(cert[f"steady_action_{a}_low"]) - 1e-8 <= stable[0]["actions"][i] <= float(cert[f"steady_action_{a}_high"]) + 1e-8 for i, a in enumerate(("us", "china")))
        counts.append(dict(beta_target_china=case[0], beta_target_us=case[1], complementarity=case[2], starts=STARTS * len(SEEDS), roots=len(roots), inside_limits=sum(r["inside"] for r in roots),
                           stable_inside=len(stable), stable_found_by_each_seed=min(per_seed) > 0, stable_root_matches_certificate=match))
        for r in roots:
            table.append(dict(beta_target_china=case[0], beta_target_us=case[1], complementarity=case[2], stable=r["stable"], inside=r["inside"], target_capability_us=f"{r['y'][0]:.6f}",
                              target_capability_china=f"{r['y'][1]:.6f}", action_us=f"{r['actions'][0]:.6f}", action_china=f"{r['actions'][1]:.6f}", largest_growth_rate=f"{r['eigenvalues'].real.max():.6f}"))
    write("rest_candidates", table)
    write("rest_candidate_counts", counts)
    result = dict(classification="hypothetical_scenario", passed=link["linked_pairs"] == link["touching_pairs"] and link["connected_components"] == 1 and all(b["half_width"] for b in brackets) and all(c["stable_inside"] == 1 for c in counts),
                  connection=link, branch_covers=[-.7, .7], ties_bracketed=len(brackets), largest_half_width=max((float(Q(b["half_width"])) for b in brackets if b["half_width"]), default=None),
                  china_ahead_at_upper_corner=ahead is not None and ahead[1] < 0, global_uniqueness_claimed=False, candidate_search_exhaustive=False)
    (OUT / "branch.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result))
    for r in brackets + counts:
        print(list(r.values()))


if __name__ == "__main__":
    main()
