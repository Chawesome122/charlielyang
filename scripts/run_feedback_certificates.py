"""Re-verify every pinned certificate and derive the comparative statics they support."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_certificate as exact  # noqa: E402
import verify_connection as connection  # noqa: E402

from weaponized.game import feedback_comparatives as fc  # noqa: E402

OUT = ROOT / "outputs/scenario/feedback_certificates"
CERTS = ROOT / "certificates"
ACTORS = ("us", "china")
FREE = (Q(3, 5), Q(10, 17), Q(0), Q(0))        # capabilities with no restriction ever applied


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def bounds(row, name, interval, digits=9):
    row[f"{name}_low"], row[f"{name}_high"] = exact.outward(*interval, digits)


def check(job):
    source, cert = job
    row = dict(file=source, name=cert["name"])
    row |= {f"beta_target_{a}": float(Q(b)) for a, b in zip(("china", "us"), cert["parameters"]["beta"])}
    row["half_width"] = float(max((abs(Q(m["beta"][i])) for i in range(2) for m in cert["moves"] if "beta" in m), default=0))
    try:
        result = exact.verify(cert, extra=2 if len(cert["moves"]) > 2 else 3)
    except exact.Refused as why:
        return dict(row=row | dict(verified=False, reason=str(why)))
    r = exact.report(result) if all(Q(lo) <= x <= Q(hi) for x, (lo, hi) in zip(fc.START, cert["box"])) else None
    row |= dict(verified=True, reason="", **{k: r[k] for k in ("one_step", "two_step", "inverse_bound", "residual_norm", "quadratic_constant",
                                                            "contraction", "action_margin")})
    row |= {f"action_error_{a}": x for a, x in zip(ACTORS, r["action_error"])} | {f"value_error_{a}": x for a, x in zip(ACTORS, r["value_error"])}
    f, out = result["evaluate"], dict(row=row)
    if not cert["moves"]:
        start = dict(name=cert["name"], **{k: row[k] for k in ("beta_target_china", "beta_target_us")})
        values, actions = f(fc.START)
        for i, a in enumerate(ACTORS):
            bounds(start, f"value_{a}", values[i])
            bounds(start, f"action_{a}", actions[i])
        s = fc.steady_state(f, exact.exp_bounds)
        if s:
            for i, a in enumerate(ACTORS):
                bounds(start, f"steady_target_capability_{a}", s["capabilities"][i])
                bounds(start, f"steady_action_{a}", s["pipelines"][i])
                bounds(start, f"long_run_share_{a}", fc.quotient(s["leverage"][i], [x * Q(3, 4) for x in actions[i]]))
            if all(Q(lo) <= x <= Q(hi) for x, (lo, hi) in zip(FREE, cert["box"])) and cert["parameters"]["growth"] == ["3/25", "1/10"]:
                free = f(FREE)[1]
                for i, a in enumerate(ACTORS):
                    bounds(start, f"share_from_unrestricted_state_{a}", fc.quotient(s["leverage"][i], [x * (1 - FREE[i]) for x in free[i]]))
        out["start"] = start
        z, u, kept = fc.retention(fc.Policy(f), (0, 1, 2, 5, 10, 20, 40, 100))
        out["path"] = [dict(name=cert["name"], years=t, target_capability_us_policy=z[k, 0], target_capability_china_policy=z[k, 1],
                            pipeline_us=z[k, 2], pipeline_china=z[k, 3], action_us=u[k, 0], action_china=u[k, 1],
                            leverage_share_us=kept[k, 0], leverage_share_china=kept[k, 1]) for k, t in enumerate((0, 1, 2, 5, 10, 20, 40, 100))]
    if "tile" in cert:
        out["cell"] = dict(name=cert["name"], **connection.bounds(cert, result))
        x, y, half = map(Q, cert["tile"])
        widths = [Q(cert["moves"][0]["beta"][0]), Q(cert["moves"][1]["beta"][1])]
        tile = dict(tile_target_china=float(x), tile_target_us=float(y), half_width=float(half))
        slopes = fc.response_slopes(f, widths) if half / min(widths) <= Q(3, 4) else {}
        rows = []
        for (quantity, direction), (lo, hi) in slopes.items():
            row_ = tile | dict(quantity=quantity, direction=direction)
            bounds(row_, "slope", (lo, hi), 7)
            row_["sign"] = "positive" if lo > 0 else "negative" if hi < 0 else "open"
            rows.append(row_)
        out["slopes"] = rows
    return out


def rational(x):
    return Q(round(float(x) * 10**6), 10**6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for name in ("points.json", "first_iteration.json.gz", "response_square.json.gz", "parameter_regions.json.gz"):
        jobs += [(name, c) for c in exact.load(CERTS / name)["certificates"]]
    jobs.sort(key=lambda j: -len(j[1]["exponents"]))
    with ProcessPoolExecutor(4) as pool:
        found = list(pool.map(check, jobs, chunksize=1))
    order = {"points.json": 0, "first_iteration.json.gz": 1, "response_square.json.gz": 2, "parameter_regions.json.gz": 3}
    found.sort(key=lambda r: (order[r["row"]["file"]], r["row"]["beta_target_china"], r["row"]["beta_target_us"], r["row"]["name"]))
    write("certificates", [r["row"] for r in found])
    starts = [r["start"] for r in found if "start" in r and r["row"]["file"] == "points.json"]
    columns = max(starts, key=len)
    write("equilibrium_points", [{k: s.get(k, "") for k in columns} for s in starts])
    write("numerical_paths", [{k: (f"{v:.8f}" if isinstance(v, float) else v) for k, v in p.items()}
                              for r in found if r["row"]["file"] == "points.json" for p in r.get("path", [])])
    slopes = [s for r in found for s in r.get("slopes", [])]
    write("response_slopes", slopes)
    (OUT / "cell_bounds.json").write_text(json.dumps([r["cell"] for r in found if r.get("cell")], indent=1) + "\n")
    area, total = {}, {}
    for s in slopes:
        key, size = (s["quantity"], s["direction"], s["sign"]), Q(rational(2 * s["half_width"]))**2
        area[key] = area.get(key, 0) + size
        total[key[:2]] = total.get(key[:2], 0) + size
    square = [r["row"] for r in found if r["row"]["file"] == "response_square.json.gz"]
    summary = dict(
        classification="hypothetical_scenario_exact_equilibrium_certificates",
        certificates={name: dict(total=sum(r["row"]["file"] == name for r in found),
                                 verified=sum(r["row"]["file"] == name and r["row"]["verified"] for r in found)) for name in order},
        response_square=dict(low=-.7, high=.7, cells=len(square), all_verified=all(r["verified"] for r in square),
                             largest_contraction=max(float(r["contraction"]) for r in square), smallest_action_margin=min(float(r["action_margin"]) for r in square)),
        slope_signs=[dict(quantity=q, direction=d, sign=s, share_of_square=round(float(a / Q(49, 25)), 6)) for (q, d, s), a in sorted(area.items())],
        slope_coverage={f"{q}|{d}": round(float(a / Q(49, 25)), 6) for (q, d), a in sorted(total.items())},
        uniqueness="local only, inside each certificate's ball of analytic value functions",
        global_uniqueness_claimed=False, empirical_calibration=False, binding_actions_covered=False, external_specialist_review=False)
    summary["passed"] = all(r["row"]["verified"] for r in found) and sum(Q(rational(2 * r["half_width"] * .75))**2 for r in square) == Q(49, 25)
    (OUT / "analysis.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary["certificates"]), summary["response_square"])
    for s in summary["slope_signs"]:
        print(s)


if __name__ == "__main__":
    main()
