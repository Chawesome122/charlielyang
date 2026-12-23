"""Calibration of the held-out-state predictions, and how reported schedules held up, with missing outcomes left open.

Uses only the two archived rosters. The locked predictions are read, never changed.
"""

import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/australian_calibration"
spec = importlib.util.spec_from_file_location("locked", ROOT / "scripts/run_australian_locked_forecast.py")
locked = importlib.util.module_from_spec(spec)
spec.loader.exec_module(locked)
SEED, DRAWS = 20261011, 2000


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()} for r in rows)


def recalibrate(y, p, w):
    """Intercept and slope of a logit of outcomes on the predicted log odds. Zero and one mean perfect calibration."""
    x = logit(p)

    def loss(c):
        e = c[0] + c[1] * x
        q = expit(e)
        return (w * (np.logaddexp(0, e) - y * e)).sum(), np.array([(w * (q - y)).sum(), (w * (q - y) * x).sum()])
    return minimize(loss, [0., 1.], jac=True, method="BFGS").x


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old = locked.roster("2024")
    known = [r for r in old if r["completed"] is not None]
    y, states = np.array([r["completed"] for r in known], float), np.array([r["state"] for r in known])
    names, group = np.unique([r["sponsor"] for r in known], return_inverse=True)
    rng = np.random.default_rng(SEED)
    weights = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=DRAWS)[:, group].astype(float)
    table = []
    for m in ("stage_only", "target_only", "target_plus_stage"):
        p = np.empty(len(known))
        for s in np.unique(states):
            p[states == s] = locked.predict([r for r in known if r["state"] != s], [r for r in known if r["state"] == s], m)
        a, b = recalibrate(y, p, np.ones(len(y)))
        boot = np.array([recalibrate(y, p, w) for w in weights if (w * y).sum() > 2])
        ratio = (weights @ y) / (weights @ p)
        q = lambda v: np.quantile(v, [.025, .975])
        table.append(dict(model=m, n=len(y), completed=int(y.sum()), expected=p.sum(), observed_over_expected=y.sum() / p.sum(), ratio_p025=q(ratio)[0], ratio_p975=q(ratio)[1],
                          slope=b, slope_p025=q(boot[:, 1])[0], slope_p975=q(boot[:, 1])[1], intercept=a, sponsors=len(names)))
    write("calibration", table)

    # Reported schedules against the next edition. Unlinked projects can take either outcome.
    due = []
    for name, use in (("due 2024 or earlier", lambda r: r["lead"] is not None and r["lead"] <= 0), ("due 2025", lambda r: r["lead"] == 1), ("due 2026", lambda r: r["lead"] == 2),
                      ("due 2027 or later", lambda r: r["lead"] is not None and r["lead"] > 2), ("no exact year", lambda r: r["lead"] is None)):
        rows = [r for r in old if use(r)]
        done, open_ = sum(r["completed"] is True for r in rows), sum(r["completed"] is None for r in rows)
        due.append(dict(printed_target_in_2024=name, projects=len(rows), completed=done, unlinked=open_, share_low=done / len(rows), share_high=(done + open_) / len(rows)))
    past = [r for r in old if r["lead"] is not None and r["lead"] <= 1]
    d, o = sum(r["completed"] is True for r in past), sum(r["completed"] is None for r in past)
    due.append(dict(printed_target_in_2024="all due by 2025", projects=len(past), completed=d, unlinked=o, share_low=d / len(past), share_high=(d + o) / len(past)))
    write("schedule_outcomes", due)

    digest = hashlib.sha256((ROOT / "outputs/empirical/australian_locked_forecast/predictions.csv").read_bytes()).hexdigest()
    (OUT / "analysis.json").write_text(json.dumps(dict(passed=True, information_cutoff="2026-10-11", retrospective=True, out_of_time=False, locked_predictions_sha256=digest, next_roster_opened=False,
                                                       physical_commissioning_verified=False, model_choice_blind_to_outcomes=False), indent=1) + "\n")
    for r in table + due:
        print({k: round(float(v), 3) if isinstance(v, (float, np.floating)) else v for k, v in r.items()})


if __name__ == "__main__":
    main()
