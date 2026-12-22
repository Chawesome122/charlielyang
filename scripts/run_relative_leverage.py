"""Check scale-free reciprocal leverage comparisons in the original model."""

import csv
from datetime import date, timedelta
from fractions import Fraction
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from weaponized.game.leverage_reversals import zero_adaptation_feedback
from weaponized.game.primitives import GameParameters, dynamics
from weaponized.game.relative_leverage import (
    bounded_month_slice, relative_margin_bounds, delayed_activation_bound, discounted_retention, settled_ranking,
    settled_retention, zero_response_feedback_retention,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/scenario/relative_leverage"
TOL = 1e-8


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def integrate(field, end, initial, start=0):
    sol = solve_ivp(field, (start, end), initial, method="DOP853", dense_output=True, atol=1e-13, rtol=2e-11)
    if not sol.success:
        raise ArithmeticError("Original game trajectory did not integrate")
    return sol.sol


def settled_cases():
    cases = [
        ("advantage_reverses", .65, .36, .45, .16),
        ("speed_and_plateau_agree", .40, .36, .55, .16),
        ("fast_rate_small_total_erosion", .80, .36, .45, .16),
        ("equal_speed", .45, .16, .55, .16),
    ]
    rows = []
    for case, t_c, r_c, t_u, r_u in cases:
        control = .5
        initial_vulnerability = .75
        response = .4
        dc, du = t_c * r_c * initial_vulnerability, t_u * r_u * initial_vulnerability
        p = GameParameters(beta_c=response, beta_u=response, delta_c=dc, delta_u=du,
                           g_c=(r_c - dc) * math.exp(-response * control),
                           g_u=(r_u - du) * math.exp(-response * control))
        time = np.linspace(0., 80., 321)
        sol = integrate(lambda _, z: dynamics(z, control, control, p), time[-1], [.25, .25, control, control])
        exact = np.array([[settled_retention(t_c, r_c, t), settled_retention(t_u, r_u, t)] for t in time]).T
        if np.max(abs((1-sol(time)[:2])/initial_vulnerability - exact)) >= TOL:
            raise ArithmeticError("Settled formula disagreed with original dynamics")
        ranking = settled_ranking(t_c, r_c, t_u, r_u)
        cross_years = ""
        discount_tie = ""
        if ranking == "one_crossing":
            cross_years = f"{brentq(lambda t: settled_retention(t_c, r_c, t)-settled_retention(t_u, r_u, t), .0001, 80):.10g}"
            discount_tie = f"{brentq(lambda discount: discounted_retention(t_c, r_c, discount) - discounted_retention(t_u, r_u, discount), 1e-7, 100):.10g}"
        rows.append(dict(case=case, US_plateau=t_c, China_plateau=t_u, US_decay_rate=r_c, China_decay_rate=r_u,
                         US_initial_loss_slope=(1 - t_c) * r_c, China_initial_loss_slope=(1-t_u)*r_u,
                         ranking=ranking, positive_crossing_years=cross_years,
                         common_horizon_discount_tie_per_year=discount_tie))
    return rows


def timing_cases():
    legal = ROOT / "data/processed/opacity_warning/selected_phase_paths.csv"
    with legal.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    phase = next(r for r in rows if r["phase_id"] == "MOFCOM-2025-56:full")
    days = int(phase["waiting_days_before_suspension"])
    delay = days / 365.25
    initial = [.25, .25, .2, .2]
    time = np.unique(np.r_[np.linspace(0, 20, 481), delay])
    results = []
    for beta in (-.7, 0., .7):
        for adjustment in (.25, 1.):
            p = GameParameters(beta_u=beta, kappa_u=adjustment)
            early = integrate(lambda _, z: dynamics(z, .5, .7, p), 20, initial)
            before = integrate(lambda _, z: dynamics(z, .5, .2, p), delay, initial)
            later = integrate(lambda _, z: dynamics(z, .5, .7, p), 20, before(delay), start=delay)
            later_y = np.array([(before(t) if t <= delay else later(t))[1] for t in time])
            gaps = (later_y - early(time)[1]) / .75
            bound = delayed_activation_bound(p.g_u, p.delta_u, beta, adjustment, .5, delay, .75)
            wrong_sign = (beta > 0 and max(gaps) > TOL) or (beta < 0 and min(gaps) < -TOL)
            if max(abs(gaps)) > bound + TOL or wrong_sign or (beta == 0 and max(abs(gaps)) > TOL):
                raise ArithmeticError("Scheduled exposure failed the sign or envelope check")
            results.append(dict(calendar_phase_id=phase["phase_id"], legal_wait_days=days,
                                beta_u=beta, pipeline_speed_per_year=adjustment, hypothetical_control_change=.5,
                                peak_early_minus_delayed_retention=f"{gaps[np.argmax(abs(gaps))]:.9g}" if beta else "0",
                                analytic_uniform_gap_ceiling=f"{bound:.9g}",
                                actual_adaptation_measured=False))
    return results


def feedback_cases():
    results = []
    for own_cost in (.9, 1.2):
        for interaction in (-.15, 0., .4):
            p = GameParameters(beta_c=0, beta_u=0, k_u=own_cost, q_u=interaction)
            selector = zero_adaptation_feedback(p)
            initial = [.25, .45, .3, .3]
            action = selector(initial)
            sol = integrate(lambda _, z: dynamics(z, *selector(z), p), 15, initial)
            for year in (1, 5, 15):
                state = sol(year)
                policy = selector(state)
                if min(*policy, *action) <= 0 or max(*policy, *action) >= 1:
                    raise ArithmeticError("Registered feedback comparison reached a clipping boundary")
                first = ((1-state[0])*policy[0]) / (.75*action[0])
                second = ((1-state[1])*policy[1]) / (.55*action[1])
                for j, (k, q, result) in enumerate(((p.k_c, p.q_u, first), (p.k_u, p.q_c, second))):
                    init = (.75, .55)
                    exact = zero_response_feedback_retention(
                        1-state[j], 1-state[1-j], init[j], init[1-j], .8, .8, k, q,
                    )
                    if not abs(exact - result) < TOL:
                        raise ArithmeticError("Feedback retention formula disagreed with original dynamics")
                results.append(dict(year=year, US_own_cost=own_cost, US_cross_payoff=interaction,
                                    China_cross_payoff=p.q_c, US_normalized_leverage=f"{first:.9g}",
                                    China_normalized_leverage=f"{second:.9g}",
                                    US_target_normalized_vulnerability=f"{(1-state[0])/.75:.9g}",
                                    China_target_normalized_vulnerability=f"{(1-state[1])/.55:.9g}"))
    return results


def matched_margins():
    """Compare seasonal reports, then bound the effects of mismatched quarter ends."""
    def read(name):
        with (ROOT / "data/processed" / name).open(newline="", encoding="utf-8") as stream:
            return list(csv.DictReader(stream))

    systems = read("semiconductor_longitudinal/quarterly_bounds.csv")
    months = read("monthly_magnet_trade/monthly_rollups.csv")
    calendar = read("monthly_magnet_trade/quarterly_rollups.csv")
    masses = {r["quarter"]: int(r["china_mass_kg"]) for r in calendar if r["quarter_complete"] == "True"}
    intervals = {}
    for last, now in zip(systems, systems[1:]):
        q = now["quarter"]
        if q not in masses:
            continue
        start = date.fromisoformat(last["period_end"]) + timedelta(days=1)
        end = date.fromisoformat(now["period_end"])
        if start > end or q in intervals:
            raise ValueError("Invalid or duplicate system sales quarter")
        intervals[q] = (start, end, (Fraction(now["lower_eur_m"]), Fraction(now["upper_eur_m"])))
    if len(intervals) != 10 or len(masses) != len(intervals):
        raise ArithmeticError("Incomplete seasonal comparison support")

    def align(q, scenario):
        if scenario == "own_reporting_periods":
            return (Fraction(masses[q]),) * 2
        start, end, _ = intervals[q]
        calendar_days = 0
        lo = hi = Fraction(0)
        for record in months:
            a, b = (date.fromisoformat(record[k]) for k in ("month_start", "month_end"))
            days = max(0, (min(end, b) - max(start, a)).days + 1)
            calendar_days += days
            bounds = bounded_month_slice(Fraction(record["china_mass_kg"]), days, (b - a).days + 1, scenario)
            lo, hi = lo + bounds[0], hi + bounds[1]
        if calendar_days != (end - start).days + 1:
            raise ArithmeticError("Unobserved days of an issuer window")
        return lo, hi

    rows = []
    for q0 in sorted(intervals):
        for q1 in sorted(intervals):
            if q0 >= q1 or q0[-2:] != q1[-2:]:
                continue
            for cap in ("own_reporting_periods", None, 1, 2, 4, 8):
                b0, b1 = align(q0, cap), align(q1, cap)
                s0, s1 = intervals[q0], intervals[q1]
                tech, magnet, threshold = relative_margin_bounds(s0[2], s1[2], b0, b1)
                rows.append(dict(baseline=q0, followup=q1, first_issuer_start=s0[0], first_issuer_end=s0[1],
                                 last_issuer_start=s1[0], last_issuer_end=s1[1],
                                 peak_daily_multiple="unrestricted" if cap is None else cap,
                                 magnet_kg_before_min=float(b0[0]), magnet_kg_before_max=float(b0[1]),
                                 magnet_kg_after_min=float(b1[0]), magnet_kg_after_max=float(b1[1]),
                                 system_retention_min=float(tech[0]), system_retention_max=float(tech[1]),
                                 magnet_retention_min=float(magnet[0]), magnet_retention_max=float(magnet[1]),
                                 relative_multiplier_threshold=float(threshold),
                                 system_lower_retention_at_constant_weights=threshold > 1,
                                 magnet_lower_retention_at_constant_weights=magnet[1] < tech[0],
                                 national_game_link_identified=False))
    return rows


def plot_margin_checks(rows):
    """Compare separately normalized margins. No weights or national states are estimated."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.85), gridspec_kw={"width_ratios": [1.15, 1]})
    series = [row for row in rows if row["baseline"] == "2024Q2" and row["followup"] == "2026Q2"]
    for j, (text, key) in enumerate((("ASML sales", None), ("Magnet mass", "own_reporting_periods"),
                                     ("Matched, cap 2×", 2), ("Matched, cap 4×", 4),
                                     ("Matched, cap 8×", 8), ("Matched, no cap", "unrestricted"))):
        color = "#6e408c" if key is None else "#167865"
        row = series[0] if key is None else next(r for r in series if r["peak_daily_multiple"] == key)
        field = "system" if key is None else "magnet"
        ends = [100 * row[f"{field}_retention_{suffix}"] for suffix in ("min", "max")]
        a.plot(ends, [-j, -j], lw=3, marker="o", markersize=4, color=color)
        a.text(-3, -j, text, va="center", ha="right", fontsize=9, color=color)
    a.axvline(100 * series[0]["system_retention_max"], color="#6e408c", ls=":", zorder=0)
    a.set(yticks=[], xticks=[0, 25, 50, 75, 100], xlim=(-1, 118), ylim=(-5.65, .65),
          xlabel="2026Q2 as % of 2024Q2")
    a.set_title("A   Reported margins and date sensitivity", loc="right", fontsize=10, weight="bold")
    t = np.linspace(0, 18, 301)
    for plateau, rate, label, color in ((.65, .36, "Faster initial erosion", "#254983"),
                                         (.45, .16, "Slower initial erosion", "#b25b25")):
        b.plot(t, [100 * settled_retention(plateau, rate, z) for z in t], label=label, color=color, lw=2.2)
    tie = brentq(lambda z: settled_retention(.65,.36,z)-settled_retention(.45,.16,z), .1, 15)
    b.axvline(tie, ls=":", color="#474747")
    b.text(tie+.4, 91, f"{tie:.2f} years", fontsize=9)
    b.set(ylim=(40, 103), xlabel="Years after settled exposure", ylabel="% of own initial leverage", xlim=(0,18))
    b.set_title("B   Hypothetical reversal", loc="left", fontsize=10, weight="bold")
    b.legend(loc="upper right", bbox_to_anchor=(1.02,.75), frameon=False, fontsize=8.4)
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="x", alpha=.17)
        ax.tick_params(length=0, pad=6, labelsize=9)
    fig.subplots_adjust(left=.163, bottom=.19, right=.985, top=.88, wspace=.39)
    fig.savefig(OUT / "retention.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    settled, timing, feedback = settled_cases(), timing_cases(), feedback_cases()
    write("settled_comparisons", settled)
    write("advance_notice_sensitivity", timing)
    write("feedback_interaction", feedback)
    margins = matched_margins()
    write("matched_margin_retention", margins)
    plot_margin_checks(margins)
    result = dict(passed=True, matched_margin_checks=len(margins),
                  observed_structural_mapping=False, settled_comparisons=len(settled), delay_comparisons=len(timing),
                  feedback_interaction_rows=len(feedback), observed_legal_timing_only=True,
                  empirical_calibration=False, cross_country_welfare_order_claimed=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
