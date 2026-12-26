"""Numerical continuation of the four examples in which a stronger response raises leverage, up to a response of .7.

Collocation on a box around the rest states. These are approximations and no equilibrium is proved here. The certified
ranges are in certificates/stronger_response.json.gz and certificates/reversal.json. The sweep shows where the reversal
lasts beyond them and where it ends.
"""

import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import numpy as np  # noqa: E402

import run_parameter_directions as directions  # noqa: E402
from run_weak_response import TURNS  # noqa: E402
from weaponized.game.analytic_feedback import Cell  # noqa: E402

OUT = ROOT / "outputs/scenario/weak_response"
RESPONSES = (0., .05, .1, .2, .3, .4, .5, .6, .7)
EXAMPLES = {"harm twice the gain": "Example 1", "baseline pipeline speeds": "Example 2", "baseline with complementarity .4 and harm 30": "Example 3", "little gain and strong retaliation": "Example 4"}
WIDTH, DEGREE, ACCEPT = .01, 7, 1e-6          # capabilities within WIDTH of the range of rest states


class Near(directions.Solved):
    """Collocation solution on a small box around the rest states between a zero and a full pipeline."""

    def __init__(self, c):
        g, d, b = (np.array(c[x]) for x in ("growth", "delta", "beta"))
        fast = g * np.exp(np.maximum(b, 0))
        box = [(max(g[i] / (g[i] + d[i]) - WIDTH, 0), min(fast[i] / (fast[i] + d[i]) + WIDTH, 1)) for i in range(2)] + [(0., 1.)] * 2
        center = np.array([(x + y) / 2 for x, y in box])
        self.c, self.cell = c, Cell(c, center, 1.02 * np.array([(y - x) / 2 for x, y in box]), (), DEGREE)
        self.v = self.cell.newton(steps=20)
        self.u, self.value, self.e = np.array(self.cell.actions(self.cell.gradient(self.v))), np.array(self.v), self.cell.alg.exponents[:, :4]
        z = np.array([a + (b - a) * np.random.default_rng(4).random(400) for a, b in box]).T
        self.corners = np.array(np.meshgrid(*box, indexing="ij")).reshape(4, -1).T
        self.residual = max(float(np.abs(self.gap(z, i)).max()) for i in range(2))
        acts = self.poly(self.u, np.vstack([z, self.corners]))
        self.action_range = float(acts.min()), float(acts.max())
        ends, _ = self.walk(np.vstack([center, self.corners]), 400., .2)
        self.rest, self.spread = ends[0], float(np.abs(ends - ends[0]).max())
        self.ur = self.poly(self.u, self.rest)[0]
        self.L = np.log(self.ur * (1 - self.rest[:2]))


def example(name):
    change = dict(TURNS)[name]
    base = directions.BASE | {k: tuple(float(Q(x)) for x in v) for k, v in change.items()}
    rows, start = [], None
    for b in RESPONSES:
        row = dict(example=EXAMPLES[name], response=b, solved=False, change_in_log_leverage="", change_in_rival_log_leverage="", restriction="", rival_restriction="", target_capability="", largest_residual="")
        try:
            s = Near(base | dict(beta=(b, 0.)))
        except (ValueError, np.linalg.LinAlgError, FloatingPointError):
            s = None
        if s and np.isfinite(s.residual) and s.residual < ACCEPT and 0 < s.action_range[0] and s.action_range[1] < 1 and s.spread < 1e-6:
            start = start or s
            size = 10.0 ** np.ceil(np.log10(max(s.residual, 1e-12)))
            row.update(solved=True, change_in_log_leverage=f"{s.L[0] - start.L[0]:.4f}", change_in_rival_log_leverage=f"{s.L[1] - start.L[1]:.4f}", restriction=f"{s.ur[0]:.4f}", rival_restriction=f"{s.ur[1]:.4f}",
                       target_capability=f"{s.rest[0]:.4f}", largest_residual=f"below {size:.0e}")
        rows.append(row)
    return rows


def main():
    with ProcessPoolExecutor(4) as pool:
        rows = [r for part in pool.map(example, EXAMPLES) for r in part]
    with (OUT / "larger_responses.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for name in EXAMPLES.values():
        found = [r for r in rows if r["example"] == name and r["solved"]]
        change = [float(r["change_in_log_leverage"]) for r in found]
        summary[name] = dict(solved_up_to=found[-1]["response"], leverage_rises_throughout=all(a < b for a, b in zip(change, change[1:])), highest_at=found[int(np.argmax(change))]["response"],
                             first_response_below_the_start=next((r["response"] for r, c in zip(found, change) if c < 0), None),
                             both_restrict_more_throughout=all(float(a[k]) < float(b[k]) for k in ("restriction", "rival_restriction") for a, b in zip(found, found[1:])))
    (OUT / "larger_responses.json").write_text(json.dumps(dict(classification="hypothetical_scenario", method="numerical approximation, no equilibrium proved", parameters_empirical=False, examples=summary), indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
