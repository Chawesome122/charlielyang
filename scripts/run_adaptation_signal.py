"""Compare the adaptation signal in exact equilibria with documented measurement ambiguity.

The game side is hypothetical. The measured side comes from archived customs and issuer
records. Only the size of a retained share is compared, never kilograms with euros.
"""

import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_certificate as exact  # noqa: E402

from weaponized.game import adaptation_identification as ident  # noqa: E402
from weaponized.game import feedback_comparatives as fc  # noqa: E402

OUT = ROOT / "outputs/scenario/adaptation_signal"
YEARS = (0, 1, 2, 5, 10, 20, 40)
STARTS = {"registered": (.25, .25, 0, 0), "unrestricted_rest": (.6, 10 / 17, 0, 0)}
RESPONSES = ("-7/10", "-2/5", "0", "2/5", "7/10")


def read(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.7g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    policy = {}
    base = None
    for c in exact.load(ROOT / "certificates/points.json")["certificates"]:
        b = c["parameters"]["beta"]
        if c["name"].startswith("common") and b[0] in RESPONSES:
            base = base or {k: v for k, v in c["parameters"].items() if k != "beta"}
            assert base == {k: v for k, v in c["parameters"].items() if k != "beta"}
            policy[b[0]] = fc.Policy(exact.verify(c)["evaluate"])
    if set(policy) != set(RESPONSES):
        raise SystemExit("A needed certificate is missing")
    kept = {(s, b): fc.retention(policy[b], YEARS, z)[2] for s, z in STARTS.items() for b in RESPONSES}
    rows = []
    for (s, b), r in kept.items():
        for k, t in enumerate(YEARS[1:], 1):
            for i, actor in enumerate(("us", "china")):
                zero = kept[s, "0"][k, i]
                rows.append(dict(start=s, common_response=float(exact.Q(b)), years=t, actor=actor, retained_share=float(r[k, i]), difference_from_zero_response=float(r[k, i] - zero),
                                 adaptation_share_of_erosion=float(ident.adaptation_part(zero, r[k, i])) if b != "0" and r[k, i] < 1 - 1e-9 else ""))
    write("equilibrium_signal", rows)

    share = {(r["year"], r["variant"]): float(r["china_share"]) for r in read("outputs/empirical/magnet_diversification/january_july_levels.csv")
             if r["measure"] == "mass_kg" and r["window"] == "January-July"}
    measured = [dict(series="China share of recorded magnet mass", treatment=v, period="Jan-Jul 2024 to Jan-Jul 2026", retained_low=share["2026", v] / share["2024", v],
                     retained_high=share["2026", v] / share["2024", v]) for y, v in share if y == "2024"]
    q = {r["quarter"]: r for r in read("outputs/empirical/china_system_sales/quarterly_intervals.csv")}
    low, high = "china_total_lower_r0.5", "china_total_upper_r0.5"
    a, b = q["2024Q2"], q["2026Q2"]
    measured.append(dict(series="ASML system sales shipped to China", treatment="display rounding only", period="2024Q2 to 2026Q2",
                         retained_low=float(b[low]) / float(a[high]), retained_high=float(b[high]) / float(a[low])))
    write("measured_retention", measured)
    mag = [m for m in measured if m["series"].startswith("China")]
    spread = max(m["retained_high"] for m in mag) - min(m["retained_low"] for m in mag)
    sales = measured[-1]["retained_high"] - measured[-1]["retained_low"]

    # One action level: a different baseline growth rate reproduces the whole path
    g, delta, action = .12, .08, .66
    twin = [dict(true_response=.7, other_response=o, matching_growth=ident.equivalent_growth(g, .7, action, o),
                 largest_path_gap=max(abs(ident.fixed_action_path(g, delta, .7, action, .25, t) - ident.fixed_action_path(ident.equivalent_growth(g, .7, action, o), delta, o, action, .25, t)) for t in np.linspace(0, 40, 401)))
            for o in (-.7, 0., .4)]
    write("observational_twins", twin)
    pick = lambda s, b, t, who: next(r for r in rows if (r["start"], r["common_response"], r["years"], r["actor"]) == (s, b, t, who))
    summary = dict(passed=max(t["largest_path_gap"] for t in twin) < 1e-12, classification="hypothetical_equilibrium_signal_against_measured_ambiguity",
                   two_year_signal_us={str(b): pick("registered", b, 2, "us")["difference_from_zero_response"] for b in (-.7, .7)},
                   two_year_adaptation_share_of_erosion_us=pick("registered", .7, 2, "us")["adaptation_share_of_erosion"],
                   largest_signal_any_horizon={str(b): max((abs(r["difference_from_zero_response"]) for r in rows if r["start"] == "registered" and r["common_response"] == b)) for b in (-.7, .7)},
                   magnet_retention_spread_across_treatments=spread, asml_retention_width=sales,
                   response_estimated_from_data=False, common_unit_claimed=False)
    (OUT / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n")

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#e6e6e6", "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.4), sharey=True)
    grid = np.linspace(0, 20, 81)
    for ax, (s, z), title in zip(axes, STARTS.items(), ("Capability starts low (registered start)", "Capability starts at rest")):
        for b, color, label in (("-7/10", "#00b894", "response −.7"), ("0", "#666666", "response 0"), ("7/10", "#257de0", "response +.7")):
            r = fc.retention(policy[b], grid, z)[2][:, 0]
            ax.plot(grid, r, color=color, lw=2)
            ax.text(20.3, r[-1], label, va="center", fontsize=8)
        ax.set_xlim(0, 25)
        ax.set_xticks(range(0, 21, 5))
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_xlabel("Years")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e6e6e6", lw=.7)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("U.S. leverage retained")
    axes[0].set_ylim(0)
    fig.tight_layout()
    fig.savefig(OUT / "adaptation_signal.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig("/tmp/adaptation_signal.png", dpi=130)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
