"""What reveals the sign of the response: identified sets, bias under endogenous policy, and designs with drift."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from weaponized.game import response_design as rd  # noqa: E402

OUT = ROOT / "outputs/scenario/response_design"
DESIGNS = {"Constant from a standing start": [(0, .66)], "Ended after 10 years": [(0, .66), (10, 0.)], "Imposed after 10 years": [(0, 0.), (10, .66)],
           "Off for years 7 to 14": [(0, .66), (7, 0.), (14, .66)], "Halved after 10 years": [(0, .66), (10, .33)]}


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def design(job):
    name, control, drift = job
    return dict(design=name, comparison_target=control, drift_order=drift,
                **{f"noise_{label}": float(rd.largest_noise(b, DESIGNS[name], 20, drift, control=control)) for label, b in (("positive", .7), ("negative", -.7))})


def drift_sets():
    """Exact capability, known depreciation: the interval of responses compatible with a drift bound."""
    t = np.linspace(0, 20, 401)
    rows = []
    for name, schedule in DESIGNS.items():
        s = rd.pipeline(t, schedule)
        settled = t >= (0 if name != "Constant from a standing start" else 8)
        for eta in (0., .1, .2, .3, .5):
            lo, hi = rd.identified_set(np.log(.12) + .3 * s[settled], s[settled], eta)
            rows.append(dict(design=name + (", years 8 to 20" if settled[0] == 0 else ""), drift_allowed=eta, true_response=.3, lowest=float(lo), highest=float(hi), sign_revealed=bool(lo > 0), pipeline_range=float(np.ptp(s[settled]))))
    return rows


def endogenous_bias():
    """Naive settled-episode estimate when growth differs between episodes and the actor plays the equilibrium.

    Zero-response policies are exact. The true response is zero, so the estimate is pure bias.
    """
    from weaponized.game.weak_response import Weak, baseline
    rows = []
    for factor in ("1/2", "3/4", "9/10", "11/10", "4/3", "2"):
        a, b = Weak(baseline()), Weak(baseline(growth=(Q("3/25") * Q(factor), Q("1/10"))))
        x = [float(np.log(float(w.rest[0] / (1 - w.rest[0])))) for w in (a, b)]
        u = [float(w.rest[2]) for w in (a, b)]
        rows.append(dict(source="capability growth changes, policy reacts", factor=factor, restriction_before=u[0], restriction_after=u[1], naive_response=(x[1] - x[0]) / (u[1] - u[0]), true_response=0.))
    for factor in ("1/2", "3/4", "5/4"):
        a, b = Weak(baseline()), Weak(baseline(a=(Q("4/5") * Q(factor), Q("4/5"))))
        u, r = [float(w.rest[2]) for w in (a, b)], [w.rest[0] for w in (a, b)]
        rows.append(dict(source="the actor's own motive changes", factor=factor, restriction_before=u[0], restriction_after=u[1], naive_response=0. if r[0] == r[1] else None, true_response=0.))
    rng = np.random.default_rng(7)                        # both shocks, independent, over many targets
    for true in (0., .3):
        x, u = [], []
        for _ in range(4000):
            g, a = np.log(.12) + .3 * rng.standard_normal(), .8 * np.exp(.2 * rng.standard_normal())
            v = .4
            for _ in range(60):
                r = 1 / (1 + .08 * np.exp(-g - true * v))
                v = min(1., a * (1 - r) + .06)
            x.append(np.log(r / (1 - r)))
            u.append(v)
        rows.append(dict(source="both kinds of shock, regression across 4,000 simulated targets", factor="", restriction_before="", restriction_after="", naive_response=float(np.polyfit(u, x, 1)[0]), true_response=true))
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(n, c, k) for n in DESIGNS for c in (False, True) for k in (0, 1, 2)]
    with ProcessPoolExecutor(4) as pool:
        table = list(pool.map(design, jobs))
    sets, bias = drift_sets(), endogenous_bias()
    write("designs", table)
    write("drift_sets", sets)
    write("endogenous_bias", bias)
    # settled episodes with imprecise intensities and an ordinal index
    intervals = []
    for gap, a, b, eta in (((.18, .22), (.6, .7), (0., 0.), 0.), ((.18, .22), (.6, .7), (0., 0.), .1), ((.18, .22), (.5, .9), (.1, .4), .1), ((.18, .22), (.5, .9), (.1, .6), .1), ((.18, .22), (.6, .7), (0., 0.), .25)):
        lo, hi = rd.settled_set(gap, a, b, eta)
        intervals.append(dict(log_odds_gap=f"{gap[0]} to {gap[1]}", stronger_restriction=f"{a[0]} to {a[1]}", weaker_restriction=f"{b[0]} to {b[1]}", other_change_allowed=eta, lowest=float(lo), highest=float(hi), sign_revealed=bool(lo > 0 or hi < 0)))
    write("interval_intensity", intervals)

    worst = lambda r: min(r["noise_positive"], r["noise_negative"])
    fig, ax = plt.subplots(figsize=(6.6, 2.9), constrained_layout=True)
    names, colors = list(DESIGNS), ("#257de0", "#f47230")
    for k, control in enumerate((False, True)):
        y = [worst(next(r for r in table if r["design"] == n and r["comparison_target"] == control and r["drift_order"] == 2)) for n in names]
        ax.barh(np.arange(len(names)) + (.19 if k else -.19), y, height=.34, color=colors[k], label="With an unrestricted comparison target" if k else "Restricted target only")
        for i, v in enumerate(y):
            ax.text(v + .0002, i + (.19 if k else -.19), f"{v:.3f}", va="center", fontsize=7.5, color="#444444")
    ax.set_yticks(range(len(names)), names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Largest noise in a yearly 0–1 capability reading that still reveals the sign", fontsize=8, color="#444444")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(colors="#444444", labelsize=8, length=0)
    ax.legend(frameon=False, fontsize=8, loc="lower center", bbox_to_anchor=(.4, 1.), ncol=2)
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"designs.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)
    result = dict(classification="synthetic_and_scenario", passed=all(r["naive_response"] < 0 for r in bias if r["source"].startswith("capability")) and all(r["naive_response"] < r["true_response"] for r in bias if r["source"].startswith("both")),
                  empirical_response_estimated=False, designs=len(DESIGNS), best_without_comparison=max((worst(r), r["design"]) for r in table if r["drift_order"] == 2 and not r["comparison_target"]),
                  best_with_comparison=max((worst(r), r["design"]) for r in table if r["drift_order"] == 2 and r["comparison_target"]))
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
    for r in table + bias + intervals + sets:
        print([round(v, 4) if isinstance(v, float) else v for v in r.values()])


if __name__ == "__main__":
    main()
