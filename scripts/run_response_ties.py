"""Which actor keeps more long-run leverage at each response pair, and where they tie.

Uses the polynomials of the certified square, which run_feedback_certificates.py verifies.
Long-run shares here are ordinary numerical values with a stated error from the certificates.
"""

import csv
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "certificates")]

import verify_certificate as exact  # noqa: E402

from weaponized.game.feedback_comparatives import Policy  # noqa: E402

OUT = ROOT / "outputs/scenario/feedback_certificates"
START = np.array([.25, .25, 0, 0])


class Atlas:
    """Look up the policy polynomial that serves a response pair."""

    def __init__(self):
        self.cells = []
        for c in exact.load(ROOT / "certificates/response_square.json.gz")["certificates"]:
            x, y, half = (float(Q(v)) for v in c["tile"])
            p = {k: [Q(v) for v in pair] for k, pair in c["parameters"].items()}
            det = p["cost"][0] * p["cost"][1] - p["q"][0] * p["q"][1]
            K = [[p["cost"][1] / det, p["q"][0] / det], [p["q"][1] / det, p["cost"][0] / det]]
            moves = [{k: [Q(v) for v in pair] for k, pair in m.items()} for m in c["moves"]]
            e = exact.Evaluator(c, p, moves, [Q(v) for v in c["center"]], [Q(v) for v in c["radii"]], None, [tuple(v) for v in c["exponents"]], K, None, None)
            self.cells.append((x, y, half, e))

    def policy(self, x, y):
        for a, b, half, e in self.cells:
            if abs(x - a) <= half + 1e-12 and abs(y - b) <= half + 1e-12:
                wide = half * 4 / 3
                return Policy(e, ((x - a) / wide, (y - b) / wide))
        raise ValueError("Response pair outside the certified square")

    def shares(self, x, y):
        p = self.policy(x, y)
        r, s = p.long_run()
        return s * (1 - r) / (p(START) * .75)


def main():
    atlas = Atlas()
    known = {(float(r["beta_target_china"]), float(r["beta_target_us"])): (float(r["long_run_share_us_low"]), float(r["long_run_share_china_low"]))
             for r in csv.DictReader((OUT / "equilibrium_points.csv").open()) if r["name"].startswith(("common", "unequal")) and r["long_run_share_us_low"]}
    gap = max(np.abs(atlas.shares(*k) - v).max() for k, v in known.items())
    if gap > 2e-3:
        raise ArithmeticError(f"Square and point certificates disagree by {gap}")
    grid = np.linspace(-.7, .7, 29)
    field = np.array([[np.subtract(*atlas.shares(x, y)) for x in grid] for y in grid])
    rows = []
    for x in np.linspace(-.7, .7, 15):
        f = lambda y: np.subtract(*atlas.shares(x, y))
        tie = brentq(f, -.7, .7, xtol=1e-5) if f(-.7) * f(.7) < 0 else None
        rows.append(dict(response_of_china=round(float(x), 3), us_response_at_tie="" if tie is None else round(tie, 4),
                         gap_at_equal_responses=round(float(f(x)), 5), gap_at_low_us_response=round(float(f(-.7)), 5), gap_at_high_us_response=round(float(f(.7)), 5)))
    with (OUT / "retention_ties.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)
    print("largest difference from point certificates", gap, "| share of grid where U.S. keeps more", (field > 0).mean())

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#e6e6e6", "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, ax = plt.subplots(figsize=(5.4, 4.3))
    top = np.abs(field).max()
    image = ax.pcolormesh(grid, grid, 100 * field, cmap=LinearSegmentedColormap.from_list("d", ["#f47230", "#f2f2f2", "#257de0"]), vmin=-100 * top, vmax=100 * top, shading="gouraud", rasterized=True)
    ax.contour(grid, grid, field, levels=[0], colors="#191919", linewidths=2)
    ax.plot([-.7, .7], [-.7, .7], color="#666666", lw=1, ls=(0, (4, 3)))
    ax.text(-.62, .5, "U.S. keeps more", fontsize=9)
    ax.text(.12, -.55, "China keeps more", fontsize=9)
    ax.set_xlabel("China's response to U.S. restriction")
    ax.set_ylabel("U.S. response to Chinese restriction")
    ax.set_xticks([-.7, -.35, 0, .35, .7])
    ax.set_yticks([-.7, -.35, 0, .35, .7])
    bar = fig.colorbar(image, ax=ax)
    bar.outline.set_visible(False)
    bar.set_label("Long-run retained share, U.S. minus China, points")
    fig.tight_layout()
    fig.savefig(OUT / "retention_ranking.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig("/tmp/retention_ranking.png", dpi=130)


if __name__ == "__main__":
    main()
