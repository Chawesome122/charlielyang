"""Evaluate the stability criterion against the original coupled ODE."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from weaponized.game.leverage_reversals import zero_adaptation_feedback
from weaponized.game.primitives import GameParameters, dynamics
from weaponized.game.stage_feedback_stability import certify_stage_feedback_stability

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/stage_feedback_stability"


def main():
    base = GameParameters()
    cases = {
        "zero": dict(beta_c=0, beta_u=0),
        "positive": dict(beta_c=.7, beta_u=.7),
        "negative": dict(beta_c=-.7, beta_u=-.7),
        "asymmetric": dict(beta_c=1.5, beta_u=-1.2, kappa_c=.15, kappa_u=.8),
        "substitutes": dict(beta_c=-2, beta_u=2, q_u=-.15, q_c=-.15),
        "complements": dict(beta_c=-2, beta_u=2, q_u=.4, q_c=.4),
        "strong_negative": dict(beta_c=-4, beta_u=-4),
        "outside_certificate": dict(beta_c=-6, beta_u=-6),
    }
    starts = ([0, 0, 0, 0], [1, 1, 1, 1], [1, 0, 0, 1], [.25, .25, 0, 0])
    rows = []
    for name, overrides in cases.items():
        p = base.with_updates(**overrides)
        certificate = certify_stage_feedback_stability(p)
        certified = certificate.stationary_state is not None
        row = dict(scenario=name, beta_c=p.beta_c, beta_u=p.beta_u, kappa_c=p.kappa_c, kappa_u=p.kappa_u,
                   q_u=p.q_u, q_c=p.q_c, stage_map_radius=f"{certificate.radius:.10g}",
                   certified=certified, decay_per_year="", horizon_years="", checked_initials=0,
                   stationary_x="", stationary_y="", stationary_u="", stationary_c="")
        if certified:
            policy = zero_adaptation_feedback(p.with_updates(beta_c=0, beta_u=0))

            def field(_time, state):
                return dynamics(state, *policy(state), p)

            horizon = max(120., 8 / certificate.decay_per_year)
            steady = np.array(certificate.stationary_state)
            if max(abs(field(0, steady))) > 1e-11:
                raise ArithmeticError(f"{name}: stationary point fails original ODE")
            for start in starts:
                sol = solve_ivp(field, (0, horizon), start, method="DOP853", rtol=2e-10, atol=2e-12)
                if not sol.success or max(abs(sol.y[:, -1] - steady)) > 2e-8:
                    raise ArithmeticError(f"{name}: terminal path fails the stated tolerance")
                if np.min(sol.y) < -1e-9 or np.max(sol.y) > 1 + 1e-9:
                    raise ArithmeticError(f"{name}: path left the invariant cube")
            row.update(decay_per_year=f"{certificate.decay_per_year:.10g}", horizon_years=f"{horizon:.10g}",
                       checked_initials=len(starts),
                       **{f"stationary_{key}": f"{value:.10g}" for key, value in zip("xyuc", steady)})
        rows.append(row)

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "certificates.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(passed=True, scenarios=len(rows), certified_scenarios=sum(r["certified"] for r in rows),
                   original_ode_paths=sum(r["checked_initials"] for r in rows),
                   maximum_allowed_terminal_error=2e-8, maximum_allowed_stationary_error=1e-11,
                   exact_nonzero_feedback_MPE_certified=False, empirical_calibration=False)
    (OUT / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
