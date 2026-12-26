"""Split certified leverage loss into catch-up, adaptation and withdrawal, and price an observation design.

All parameters are hypothetical. Certified equilibrium intervals come from the standalone verifier's output.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src")]

from weaponized.game import erosion  # noqa: E402

OUT = ROOT / "outputs/scenario/erosion_theorem"
GROWTH, DELTA, START = dict(us=.12, china=.10), dict(us=.08, china=.07), .25      # indexed by the restricting side
OWN = dict(us="beta_target_china", china="beta_target_us")
REST = {k: GROWTH[k] / (GROWTH[k] + DELTA[k]) for k in GROWTH}


def rows(path):
    with (ROOT / path).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, table):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: directed(v, k.endswith("_high")) if isinstance(v, float) and k.endswith(("_low", "_high")) and name == "decomposition"
                     else f"{float(v):.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in table)


def directed(x, up, digits=6):
    """Decimal text at or beyond x in the stated direction."""
    d = Decimal(x).quantize(Decimal(1).scaleb(-digits), ROUND_CEILING if up else ROUND_FLOOR)
    return f"{d:f}"


def split(point, side):
    """Outward bounds of each part from the certified intervals. Every part is monotone in the action bounds.

    The 1e-9 margin covers double-precision logarithms. Printing then rounds outward."""
    get = lambda name: [float(point[f"{name}_{side}_{e}"]) for e in ("low", "high")]
    u0, u1, r1, beta = get("action"), get("steady_action"), get("steady_target_capability"), float(point[OWN[side]])
    parts = [erosion.decomposition(START, r, a, b, GROWTH[side], DELTA[side], beta) for r in r1 for a in u0 for b in u1]
    out = dict(name=point["name"], side=side, response_of_target=beta, response_of_rival_target=float(point[OWN["china" if side == "us" else "us"]]))
    for k in ("catch_up", "adaptation", "withdrawal", "total", "direct"):
        out[f"{k}_low"], out[f"{k}_high"] = min(p[k] for p in parts) - 1e-9, max(p[k] for p in parts) + 1e-9
    assert out["total_low"] <= out["direct_high"] and out["direct_low"] <= out["total_high"]
    return out


def designs():
    """Known restriction paths. The equilibrium path is the registered zero- or signed-response path."""
    path = {}
    for r in rows("outputs/scenario/feedback_certificates/numerical_paths.csv"):
        if not r["name"].startswith("common"):
            continue
        path.setdefault(r["name"], []).append((float(r["years"]), float(r["action_us"])))
    near = {b: min(path, key=lambda n: abs(float(n.split()[-1].split(",")[0]) - b)) for b in (-.7, 0., .7)}
    return {
        "constant, settled pipeline": (lambda b: lambda t: .66, .66),
        "constant from a standing start": (lambda b: lambda t: .66, 0.),
        "equilibrium path": (lambda b: (lambda p: lambda t: float(np.interp(t, *zip(*p))))(path[near[b]]), 0.),
        "half way down to half": (lambda b: lambda t: .66 if t < HALF[0] else .33, .66),
        "half way down to zero": (lambda b: lambda t: .66 if t < HALF[0] else 0., .66),
    }


HALF = [10.]


def price(job):
    label, beta, years, per_year, scale = job
    HALF[0] = years / 2
    path, s0 = designs()[label]
    when = np.arange(0, years * per_year + 1) / per_year
    unit = erosion.precision(beta, .12, .08, .5, path(beta), when, .25, s0, scale=scale)
    return dict(design=label, response=beta, years=years, readings=len(when), unknown_index_scale=scale, sd_of_response_per_unit_noise=unit,
                largest_noise_for_sign=0. if beta == 0 or not np.isfinite(unit) else abs(beta) / (1.96 * unit))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    points = [r for r in rows("outputs/scenario/feedback_certificates/equilibrium_points.csv") if r.get("steady_action_us_low")]
    parts = [split(p, side) for p in points if p["name"].startswith(("common", "unequal")) for side in ("us", "china")]
    write("decomposition", parts)

    # Retention ties: with settled equal intensities and equal starts, beta_US - beta_China = ln(odds ratio)/u
    gap = np.log((GROWTH["us"] / DELTA["us"]) / (GROWTH["china"] / DELTA["china"]))
    zero = next(p for p in points if float(p[OWN["us"]]) == 0 == float(p[OWN["china"]]))
    level = np.mean([float(zero[f"steady_action_{s}_{e}"]) for s in ("us", "china") for e in ("low", "high")])
    ties = [dict(response_of_china=float(r["response_of_china"]), equilibrium_tie=float(r["us_response_at_tie"]), equilibrium_gap=float(r["us_response_at_tie"]) - float(r["response_of_china"]),
                 constant_intensity_gap=float(gap / level)) for r in rows("outputs/scenario/feedback_certificates/retention_ties.csv") if r["us_response_at_tie"]]
    write("tie_formula", ties)

    # Lower retained share, higher value: certified intervals of one player at two responses
    by = {(float(p[OWN["us"]]), float(p[OWN["china"]])): p for p in points if p["name"].startswith(("common", "unequal"))}
    low, high = by[0., 0.], by[.7, .7]
    counter = {s: dict(value_rises=float(high[f"value_{s}_low"]) > float(low[f"value_{s}_high"]), share_falls=float(high[f"long_run_share_{s}_high"]) < float(low[f"long_run_share_{s}_low"]))
               for s in ("us", "china")}

    jobs = [(d, b, y, 1, scale) for d in designs() for b in (-.7, 0., .7) for y in (10, 20) for scale in (False, True)]
    with ProcessPoolExecutor(4) as pool:
        priced = list(pool.map(price, jobs, chunksize=4))
    write("observation_design", priced)
    odds_rows = [dict(response=b, intensity_high=.66, intensity_low=low_, trend_in_growth_odds=drift, largest_reading_error_for_sign=float(erosion.largest_error(b, .66, low_, .12, .08, drift)))
                 for b in (-.7, -.2, .2, .7) for low_ in (0., .33) for drift in (0., .05, .1, .2)]
    write("odds_design", odds_rows)

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True, constrained_layout=True)
    names = [(-.7, "Response −.7"), (0., "No response"), (.7, "Response .7")]
    colors = dict(catch_up="#257de0", adaptation="#f47230", withdrawal="#00b894")
    labels = dict(catch_up="Catch-up without any response", adaptation="Adaptation", withdrawal="Withdrawal over time")
    hatches = dict(catch_up="", adaptation="....", withdrawal="////")      # readable without colour
    for ax, side, title in zip(axes, ("us", "china"), ("United States", "China")):
        for k, (b, _) in enumerate(names):
            p = next(x for x in parts if x["side"] == side and x["response_of_target"] == b == x["response_of_rival_target"])
            down, up = 0., 0.
            for part in colors:
                v = (p[f"{part}_low"] + p[f"{part}_high"]) / 2
                ax.bar(k, v, bottom=down if v < 0 else up, width=.5, color=colors[part], edgecolor="white", hatch=hatches[part], lw=1.5, label=labels[part] if k == 0 else None)
                if v < 0:
                    down += v
                else:
                    up += v
            total = (p["total_low"] + p["total_high"]) / 2
            ax.plot([k - .32, k + .32], [total] * 2, color="#191919", lw=1.6, label="Total" if k == 0 else None)
            ax.text(k + .36, total, f"{total:.2f}".replace("-0.", "−.").replace("-", "−"), fontsize=7.5, va="center", color="#191919")
        ax.set_title(title, fontsize=9, loc="left", color="#191919")
        ax.axhline(0, color="#666666", lw=.8)
        ax.set_xticks(range(3), [n for _, n in names], fontsize=8)
        ax.grid(axis="y", color="#e6e6e6", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
        ax.tick_params(colors="#666666", labelsize=8, length=0)
    axes[0].set_ylabel("Change in log leverage", fontsize=8, color="#666666")
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, fontsize=8, loc="outside lower center", ncols=4)
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"decomposition.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)

    result = dict(classification="hypothetical_scenario", passed=all(all(c.values()) for c in counter.values()), parameters_empirical=False, response_identified_from_data=False,
                  decomposition_exact=True, backfire_threshold_beta_times_u=dict(us=float(erosion.backfire_threshold(.12, .08)), china=float(erosion.backfire_threshold(.10, .07))),
                  retention_tie_constant_intensity=dict(log_odds_gap=float(gap), at_zero_response_steady_action=float(gap / level)),
                  lower_share_with_higher_value=counter, certified_points=len(parts) // 2)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
