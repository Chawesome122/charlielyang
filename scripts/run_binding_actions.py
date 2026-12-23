"""Verify the complementarity and binding-limit certificates and draw one path that starts at the limits."""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_binding  # noqa: E402
import verify_certificate as base  # noqa: E402
import verify_weighted  # noqa: E402

from weaponized.game.binding_paths import Binding, crosscheck  # noqa: E402

OUT = ROOT / "outputs/scenario/binding_actions"


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{float(v):.8g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def check(cert):
    module = verify_weighted if "weight" in cert and "grid" not in cert else verify_binding
    return module.report(module.verify(cert))


def deviations(game, start, i):
    """Payoff lost by player i from holding a fixed action for a while and then returning to the policy."""
    _, best = game.path(start, years=25, step=.1)
    rows = []
    for years in (1., 5.):
        for action in (0., .5, .9, 1.):
            _, value = game.path(start, years=25, step=.1, fixed=lambda t: (i, action) if t < years - 1e-9 else None)
            rows.append(dict(player=("us", "china")[i], start=" ".join(map(str, start)), held_years=years, held_action=action, payoff_change=float(value[i] - best[i])))
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    weighted = base.load(ROOT / "certificates/complementarity.json")
    cells = [c for f in ("binding", "binding_wide") for c in base.load(ROOT / f"certificates/{f}.json.gz")["certificates"]]
    with ProcessPoolExecutor(4) as pool:
        reports = list(pool.map(check, [weighted, *cells]))
        table = []
        for cert, r in zip(cells, reports[1:]):
            half = max((abs(Fraction(m["beta"][i])) for m in cert["moves"] for i in range(2)), default=Fraction(0))
            table.append(dict(name=r["name"], beta_target_china=float(Fraction(cert["parameters"]["beta"][0])), beta_target_us=float(Fraction(cert["parameters"]["beta"][1])),
                              half_width=float(half), least_capability=float(Fraction(cert["box"][0][0])), verified=r["verified"], least_multiplier_fall=min(map(float, r["multiplier_fall_one_limit"] + r["multiplier_fall_both_limits"])),
                              least_free_action_fall_at_limit=min(map(float, r["free_action_fall_at_limit"])), least_switching_speed=float(r["least_switching_speed"]),
                              least_action=min(float(r["least_unlimited_action"]), *map(float, r["free_action_least"])), least_capability_climb=float(r["least_capability_climb_outside_core"]), longest_years_outside_core=float(r["longest_time_outside_core"]), horizon_years=r["horizon_years"], subboxes=r["cells"],
                              subboxes_with_a_limit_binding_throughout=r["cells_entirely_binding"], value_error=max(map(float, r["value_error"]))))
        write("binding_certificates", table)
        square = [c for c in cells if c["name"].startswith("binding_square")]
        half, tiles = Fraction(1, 20), {tuple(Fraction(x) for x in c["parameters"]["beta"]) for c in square}
        covered = tiles == {(Fraction(x, 20), Fraction(y, 20)) for x in (-3, -1, 1, 3) for y in (-3, -1, 1, 3)} and all(
            c["moves"] == [{"beta": [str(half), "0"]}, {"beta": ["0", str(half)]}] for c in square)

        game = Binding(next(c for c in cells if c["name"] == "binding[3/10,3/10]"))
        start = (.05, .05, 0., 0.)
        rows, _ = game.path(start, years=20, step=.1)
        write("path_from_low_capability", [dict(zip(("years", "target_capability_us_policy", "target_capability_china_policy", "pipeline_us", "pipeline_china", "action_us", "action_china"), map(float, r))) for r in rows])
        jobs = [pool.submit(deviations, game, s, i) for s in (start, (.05, .5, .2, .2)) for i in range(2)]
        lost = [row for j in jobs for row in j.result()]
        swept = list(pool.map(crosscheck, [c for c in cells if not c["moves"]][:6]))
    write("field_crosscheck", swept)
    write("numerical_deviations", lost)
    limit_until = float(rows[np.argmax((rows[:, 5:] < 1).any(1)), 0])

    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.7), constrained_layout=True)
    colors = ("#257de0", "#f47230")
    for i, name in enumerate(("United States", "China")):
        axes[0].plot(rows[:, 0], rows[:, 5 + i], color=colors[i], lw=2, ls=("-", (0, (4, 2)))[i], label=name)
        axes[1].plot(rows[:, 0], rows[:, 5 + i] * (1 - rows[:, 1 + i]), color=colors[i], lw=2, ls=("-", (0, (4, 2)))[i])
    axes[0].axhline(1, color="#666666", lw=.8)
    axes[0].text(20, 1.01, "upper limit", ha="right", va="bottom", fontsize=7.5, color="#666666")
    for ax, title in zip(axes, ("Restriction", "Leverage: restriction times missing capability")):
        ax.set_title(title, fontsize=9, loc="left", color="#191919")
        ax.set_ylim(0, 1.12)
        ax.set_xlim(0, 20)
        ax.set_xlabel("Years", fontsize=8, color="#666666")
        ax.grid(axis="y", color="#e6e6e6", lw=.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#666666")
        ax.tick_params(colors="#666666", labelsize=8, length=0)
    axes[0].legend(frameon=False, fontsize=8, loc="lower left")
    for suffix, meta in (("pdf", {"CreationDate": None, "ModDate": None}), ("png", {"Software": None})):
        fig.savefig(OUT / f"binding_path.{suffix}", dpi=200, metadata=meta)
    plt.close(fig)

    result = dict(
        classification="hypothetical_scenario", passed=all(r["verified"] for r in reports) and covered and max(r["payoff_change"] for r in lost) < 1e-6 and all(
            r["agrees_with_forward_shooting_to_1e_8"] and not r["order_violations"] for r in swept),
        complementarity=reports[0], complementarity_limits_bind=False, binding_certificates=len(cells), binding_square_covered=covered, binding_square_half_side=.2,
        state_box="capabilities from the listed least value up to an invariant bound, pipelines [0, 1]", existence_certified=True, global_uniqueness_established=False, lower_limit_binding_certified=False,
        largest_horizon_years=max(r["horizon_years"] for r in table), smallest_horizon_years=min(r["horizon_years"] for r in table),
        global_construction="one closed Lipschitz system; regions are read off its solution", referee_saw_this_construction=False,
        parameters_empirical=False, specialist_review=False, numerical_path=dict(responses=[.3, .3], start=list(start), first_action_leaves_limit_by_year=limit_until),
        largest_numerical_deviation_gain=max(r["payoff_change"] for r in lost))
    (OUT / "analysis.json").write_text(json.dumps(result, indent=1) + "\n")
    print({k: v for k, v in result.items() if k != "complementarity"})


if __name__ == "__main__":
    main()
