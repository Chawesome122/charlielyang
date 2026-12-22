"""Benchmark administrative stage against the printed target date."""

import csv
import json
from pathlib import Path

import numpy as np
from scipy.special import expit, logit
import yaml

from weaponized.forecast.australian_benchmarks import (
    cluster_interval, composition_split, held_out, loss_gap_bounds, losses, mantel_haenszel, rank_accuracy,
    sponsor_partitions, stratified_exact, target_group,
)
from weaponized.forecast.australian_progression import fit_logit, grouped_folds, identified_bounds

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/australian_stage_challenge"
PANEL = ROOT / "outputs/empirical/australian_progression/baseline_panel.csv"
GROUPS = ("due", "later", "inexact")
STAGE = ("baseline_feasibility", "baseline_committed")
TARGET = ("baseline_target_centered", "unknown_baseline_target")
TARGET_GROUPS = ("target_due", "unknown_baseline_target")
OTHER = ("critical_mineral", "western_australia", "extension_or_restart", "log2_capex_to_aud500m", "unknown_capex")
MODELS = {
    "pooled": (), "stage_only": STAGE, "target_only": TARGET, "target_groups_only": TARGET_GROUPS,
    "target_plus_stage": TARGET + STAGE, "target_groups_plus_stage": TARGET_GROUPS + STAGE,
    "extended_original": STAGE + OTHER + TARGET, "extended_without_stage": OTHER + TARGET, "extended_without_target": STAGE + OTHER,
}
# (richer, simpler). Positive gain means the richer model has lower loss.
CONTRASTS = (("target_only", "pooled"), ("target_groups_only", "pooled"), ("stage_only", "pooled"),
             ("target_plus_stage", "target_only"), ("target_groups_plus_stage", "target_groups_only"),
             ("target_plus_stage", "stage_only"), ("target_groups_plus_stage", "stage_only"),
             ("extended_original", "extended_without_stage"), ("extended_original", "extended_without_target"),
             ("extended_original", "target_only"), ("extended_original", "target_plus_stage"))


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.9g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()} for r in rows)


def load():
    with PANEL.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    for r in rows:
        r["linked"] = r["linked"] == "True"
        r["group"] = target_group(r["baseline_target_printed"])
        r["target_due"] = float(r["group"] == "due")
        for k in STAGE + TARGET + OTHER:
            r[k] = float(r[k])
        for k in ("outcome_completed", "outcome_higher"):
            r[k] = (r[k] == "True") if r["linked"] else None
        if (r["group"] == "inexact") != bool(r["unknown_baseline_target"]):
            raise ValueError("Target grouping disagrees with the original missing-year indicator")
    if len(rows) != 386 or sum(r["linked"] for r in rows) != 347:
        raise ArithmeticError("Fixed roster changed")
    return rows


def design(rows, terms):
    return np.array([[1.] + [r[t] for t in terms] for r in rows]).reshape(len(rows), len(terms) + 1)


def score_models(sample, outcome, spec):
    y = np.array([r[outcome] for r in sample], float)
    groups = [r["sponsor_group"] for r in sample]
    balanced = grouped_folds(groups, y, spec["folds"])
    random = sponsor_partitions(groups, spec["folds"], spec["random_partitions"], spec["seed"])
    x = {m: design(sample, t) for m, t in MODELS.items()}
    fitted, rows, repeated = {}, [], {}
    for m in MODELS:
        fitted[m] = held_out(x[m], y, balanced, spec["ridge_penalty"])
        full = np.full(len(y), y.mean()) if m == "pooled" else None
        gradient = 0.
        if full is None:
            fit = fit_logit(x[m], y, spec["ridge_penalty"])
            full, gradient = expit(x[m] @ fit.coefficients), fit.max_gradient
        stack = np.array([[l.mean() for l in losses(y, held_out(x[m], y, f, spec["ridge_penalty"]))] for f in random])
        repeated[m] = stack
        b, l = losses(y, fitted[m])
        rows.append(dict(outcome=outcome, model=m, terms=len(MODELS[m]), n=len(y), events=int(y.sum()), sponsors=len(set(groups)),
                         in_sample_brier=losses(y, full)[0].mean(), held_out_brier=b.mean(), held_out_log_loss=l.mean(),
                         held_out_rank_accuracy=rank_accuracy(y, fitted[m]) if m != "pooled" else .5,
                         random_partition_median_brier=np.median(stack[:, 0]), random_partition_median_log_loss=np.median(stack[:, 1]),
                         max_gradient_below_1e_minus_8=bool(gradient < 1e-8), minimum_events_per_fold=int(np.bincount(balanced, weights=y).min())))
    contrasts = []
    for rich, simple in CONTRASTS:
        for j, metric in enumerate(("brier", "log_loss")):
            gain = losses(y, fitted[simple])[j] - losses(y, fitted[rich])[j]
            lo, hi = cluster_interval(gain, groups, spec["bootstrap_draws"], spec["seed"])
            r = repeated[simple][:, j] - repeated[rich][:, j]
            contrasts.append(dict(outcome=outcome, richer=rich, simpler=simple, metric=metric, mean_gain=gain.mean(),
                                  sponsor_bootstrap_p025=lo, sponsor_bootstrap_p975=hi, excludes_zero=bool(lo > 0 or hi < 0),
                                  random_partition_median_gain=np.median(r), random_partition_p05=np.quantile(r, .05),
                                  random_partition_p95=np.quantile(r, .95), partitions_richer_better=int(sum(r > 0)), partitions=len(r),
                                  fitted_folds_held_fixed=True))
    return rows, contrasts, fitted, y


def attribution(rows):
    """Order-free split of the pooled-to-combined improvement between two blocks."""
    out = []
    for outcome in ("outcome_completed", "outcome_higher"):
        r = {x["model"]: x for x in rows if x["outcome"] == outcome}
        for label, target, both in (("linear_target_year", "target_only", "target_plus_stage"),
                                    ("three_target_groups", "target_groups_only", "target_groups_plus_stage")):
            for metric in ("random_partition_median_brier", "random_partition_median_log_loss", "held_out_brier", "held_out_log_loss"):
                base, t, s, b = (r[m][metric] for m in ("pooled", target, "stage_only", both))
                total = base - b
                stage = ((base - s) + (t - b)) / 2
                out.append(dict(outcome=outcome, target_form=label, metric=metric, total_gain=total, target_alone_gain=base - t,
                                stage_alone_gain=base - s, stage_after_target_gain=t - b, target_after_stage_gain=s - b,
                                average_order_target_share=(total - stage) / total if total > 0 else None,
                                average_order_stage_share=stage / total if total > 0 else None))
    return out


def cells(panel):
    out = []
    for g in GROUPS:
        for stage in ("announced", "feasibility", "committed"):
            s = [r for r in panel if r["group"] == g and r["baseline_stage"] == stage]
            known = [r for r in s if r["linked"]]
            for outcome in ("outcome_completed", "outcome_higher"):
                k = sum(r[outcome] for r in known)
                lo, hi = identified_bounds(len(s), k, len(s) - len(known))
                out.append(dict(target_group=g, baseline_stage=stage, outcome=outcome, fixed_n=len(s), linked_n=len(known), events=k,
                                share_among_linked=k / len(known), sharp_lower=lo, sharp_upper=hi))
    return out


def tables(rows, outcome, comparison, groups, treat=None):
    out = []
    for g in groups:
        a = [r for r in rows if r["group"] == g and r["baseline_stage"] == "committed"]
        b = [r for r in rows if r["group"] == g and (r["baseline_stage"] == "announced" if comparison == "announced" else r["baseline_stage"] != "committed")]
        val = lambda r: r[outcome] if r[outcome] is not None else treat(r)
        out.append((sum(val(r) for r in a), len(a), sum(val(r) for r in b), len(b)))
    return out


def stratified(panel):
    """Conditional stage contrasts, first on links and then at extreme assignments."""
    out = []
    linked = [r for r in panel if r["linked"]]
    committed = lambda r: r["baseline_stage"] == "committed"
    for outcome in ("outcome_completed", "outcome_higher"):
        for comparison in ("announced", "all_other_stages"):
            for scope, groups in (("due_only", ("due",)), ("all_target_groups", GROUPS)):
                for case, rows, treat in (("linked_only", linked, None),
                                          ("missing_least_favourable_to_committed", panel, lambda r: not committed(r)),
                                          ("missing_most_favourable_to_committed", panel, committed),
                                          ("missing_all_nonevents", panel, lambda r: False)):
                    t = tables(rows, outcome, comparison, groups, treat)
                    upper, two = stratified_exact(t)
                    ratio, difference = mantel_haenszel(t)
                    out.append(dict(outcome=outcome, comparison=comparison, scope=scope, missing_outcomes=case,
                                    tables=";".join(f"{a}/{n} v {b}/{m}" for a, n, b, m in t), mantel_haenszel_odds_ratio=ratio,
                                    mantel_haenszel_risk_difference=difference, exact_one_sided_p=upper, exact_two_sided_p=two,
                                    assumes_independent_projects=True, causal_stage_effect=False))
    return out


def decomposition(panel):
    linked = [r for r in panel if r["linked"]]
    out = []
    for outcome in ("outcome_completed", "outcome_higher"):
        for other in ("announced", "feasibility"):
            rate, share, n = {}, {}, {}
            for s in ("committed", other):
                part = [r for r in linked if r["baseline_stage"] == s]
                n[s] = {g: [r for r in part if r["group"] == g] for g in GROUPS}
                rate[s] = {g: np.mean([r[outcome] for r in v]) for g, v in n[s].items()}
                share[s] = {g: len(v) / len(part) for g, v in n[s].items()}
            c, w = composition_split(rate["committed"], share["committed"], rate[other], share[other])
            gap = sum(rate["committed"][g] * share["committed"][g] - rate[other][g] * share[other][g] for g in GROUPS)
            if abs(c + w - gap) > 1e-12:
                raise ArithmeticError("Composition split does not close")
            out.append(dict(outcome=outcome, first="committed", second=other, raw_gap=gap, target_composition_part=c, within_target_part=w,
                            composition_share_of_gap=c / gap, committed_due_share=share["committed"]["due"], other_due_share=share[other]["due"],
                            within_due_gap=rate["committed"]["due"] - rate[other]["due"], linked_only=True, causal=False))
    return out


def missing_scores(panel, fitted, outcome, spec):
    """Refit only on links; assign unresolved outcomes adversarially or by tilt."""
    known, missing = ([r for r in panel if r["linked"] is flag] for flag in (True, False))
    y = np.array([r[outcome] for r in known], float)
    out = []
    pred = {m: np.full(len(missing), y.mean()) if m == "pooled" else
            expit(design(missing, t) @ fit_logit(design(known, t), y, spec["ridge_penalty"]).coefficients) for m, t in MODELS.items()}
    for rich, simple in CONTRASTS[:7]:
        lo, hi = loss_gap_bounds(y, fitted[simple], fitted[rich], pred[simple], pred[rich])
        out.append(dict(outcome=outcome, richer=rich, simpler=simple, metric="brier", observed_n=len(y), missing_n=len(missing),
                        observed_gain=np.mean(losses(y, fitted[simple])[0] - losses(y, fitted[rich])[0]),
                        gain_lower_any_assignment=lo, gain_upper_any_assignment=hi, sign_identified=bool(lo > 0 or hi < 0),
                        observed_predictions_out_of_fold=True, missing_predictions_from_link_fit=True))
    tilts = []
    for committed_factor in (.25, 1., 4.):
        for other_factor in (.25, 1., 4.):
            p = pred["target_groups_plus_stage"]
            f = np.array([committed_factor if r["baseline_stage"] == "committed" else other_factor for r in missing])
            tilted = expit(logit(p) + np.log(f))
            all_rows = known + missing
            weight_y = np.r_[y, tilted]
            means = {}
            for s in ("committed", "announced"):
                for g in GROUPS:
                    idx = [i for i, r in enumerate(all_rows) if r["baseline_stage"] == s and r["group"] == g]
                    means[s, g] = weight_y[idx].mean()
            tilts.append(dict(outcome=outcome, committed_odds_factor=committed_factor, other_odds_factor=other_factor,
                              due_gap_committed_minus_announced=means["committed", "due"] - means["announced", "due"],
                              later_gap_committed_minus_announced=means["committed", "later"] - means["announced", "later"],
                              inexact_gap_committed_minus_announced=means["committed", "inexact"] - means["announced", "inexact"]))
    return out, tilts


def permutation(sample, outcome, spec, draws=500):
    """Reassign stage among projects within each target group, then refit.

    The reference set treats projects as exchangeable. It ignores sponsor
    dependence, so its tail share is descriptive rather than a cluster test.
    """
    y = np.array([r[outcome] for r in sample], float)
    folds = grouped_folds([r["sponsor_group"] for r in sample], y, spec["folds"])
    base = losses(y, held_out(design(sample, TARGET_GROUPS), y, folds, spec["ridge_penalty"]))[1].mean()
    x = design(sample, TARGET_GROUPS + STAGE)

    def gain(matrix):
        return base - losses(y, held_out(matrix, y, folds, spec["ridge_penalty"]))[1].mean()

    observed = gain(x)
    rng = np.random.default_rng(spec["seed"])
    index = {g: np.array([i for i, r in enumerate(sample) if r["group"] == g]) for g in GROUPS}
    null = []
    for _ in range(draws):
        z = x.copy()
        for idx in index.values():
            z[idx, -2:] = x[rng.permutation(idx), -2:]
        null.append(gain(z))
    return dict(outcome=outcome, metric="log_loss", observed_stage_after_target_gain=observed, permutation_draws=draws,
                permutation_median=np.median(null), permutation_p95=np.quantile(null, .95),
                tail_share=(1 + sum(v >= observed for v in null)) / (draws + 1), sponsor_dependence_ignored=True)


def coefficients(sample, outcome, spec):
    y = np.array([r[outcome] for r in sample], float)
    groups = np.array([r["sponsor_group"] for r in sample])
    unique = np.unique(groups)
    where = [np.flatnonzero(groups == g) for g in unique]
    out = []
    for m in ("stage_only", "target_groups_only", "target_groups_plus_stage", "target_plus_stage"):
        x = design(sample, MODELS[m])
        rng = np.random.default_rng(spec["seed"])
        boot = []
        for _ in range(500):
            idx = np.concatenate([where[i] for i in rng.integers(len(unique), size=len(unique))])
            if 0 < y[idx].sum() < len(idx):
                boot.append(fit_logit(x[idx], y[idx], spec["ridge_penalty"]).coefficients)
        lo, hi = np.quantile(boot, [.025, .975], axis=0)
        for penalty in (1., spec["ridge_penalty"], 16.):
            b = fit_logit(x, y, penalty).coefficients
            for j, term in enumerate(("intercept",) + MODELS[m]):
                main = penalty == spec["ridge_penalty"]
                out.append(dict(outcome=outcome, model=m, term=term, penalty=penalty, log_odds=b[j],
                                sponsor_bootstrap_p025=lo[j] if main else "", sponsor_bootstrap_p975=hi[j] if main else ""))
    return out


def figure(cell_rows, contrasts):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted = "#191919", "#666666"
    color = {"committed": "#257de0", "feasibility": "#00b894", "announced": "#f47230"}
    plt.rcParams.update({"font.size": 9, "text.color": ink, "axes.labelcolor": muted, "xtick.color": muted, "ytick.color": muted})
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 3.7), gridspec_kw={"width_ratios": [1.15, 1]})
    names = {"due": "Target 2025\nor earlier", "later": "Target 2026\nor later", "inexact": "No exact\ntarget year"}
    for j, stage in enumerate(("committed", "feasibility", "announced")):
        for i, g in enumerate(GROUPS):
            r = next(c for c in cell_rows if (c["target_group"], c["baseline_stage"], c["outcome"]) == (g, stage, "outcome_completed"))
            x = i + .24 * (j - 1)
            a.plot([x, x], [100 * r["sharp_lower"], 100 * r["sharp_upper"]], color=color[stage], lw=4, solid_capstyle="butt", alpha=.45)
            a.plot([x], [100 * r["share_among_linked"]], "o", color=color[stage], ms=8, mec="white", mew=1.4, label=stage.capitalize() if not i else None)
            a.annotate(f"{r['events']}/{r['linked_n']}", (x, 100 * max(r["sharp_upper"], r["share_among_linked"])), xytext=(0, 6),
                       textcoords="offset points", ha="center", fontsize=8)
    a.set_xticks(range(3), [names[g] for g in GROUPS])
    a.set(ylabel="Reported Completed one year later, %", ylim=(-2, 60))
    a.legend(frameon=False, fontsize=8.3, loc="upper right")
    a.set_title("A   Completion by target date and stage", loc="left", fontsize=10, weight="bold", color=ink)
    order = (("target_groups_only", "pooled", "Target date alone"), ("stage_only", "pooled", "Stage alone"),
             ("target_groups_plus_stage", "stage_only", "Target added to stage"), ("target_groups_plus_stage", "target_groups_only", "Stage added to target"))
    for i, (rich, simple, text) in enumerate(order):
        r = next(c for c in contrasts if (c["outcome"], c["richer"], c["simpler"], c["metric"]) == ("outcome_completed", rich, simple, "log_loss"))
        b.plot([r["sponsor_bootstrap_p025"], r["sponsor_bootstrap_p975"]], [-i, -i], color="#6a4ce2", lw=2)
        b.plot([r["mean_gain"]], [-i], "o", color="#6a4ce2", ms=8, mec="white", mew=1.4)
        b.text(-.052, -i, text, ha="right", va="center", fontsize=8.6)
    b.axvline(0, color=muted, lw=.8)
    b.set(yticks=[], xlabel="Reduction in held-out log loss", ylim=(-3.6, .6), xlim=(-.05, .105))
    b.set_title("B   Predictive gain", loc="left", fontsize=10, weight="bold", color=ink)
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
    a.grid(axis="y", color="#e6e6e6", lw=.7)
    b.grid(axis="x", color="#e6e6e6", lw=.7)
    fig.subplots_adjust(left=.07, right=.985, bottom=.16, top=.9, wspace=.62)
    fig.savefig(OUT / "stage_and_target.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    spec = yaml.safe_load((ROOT / "configs/claude_iteration1.yaml").read_text())["australian_stage_challenge"]
    panel = load()
    linked = [r for r in panel if r["linked"]]
    models, contrasts, bounds, tilts, perms, coefs = [], [], [], [], [], []
    for outcome in ("outcome_completed", "outcome_higher"):
        m, c, fitted, _ = score_models(linked, outcome, spec)
        models += m
        contrasts += c
        b, t = missing_scores(panel, fitted, outcome, spec)
        bounds += b
        tilts += t
        perms.append(permutation(linked, outcome, spec))
        coefs += coefficients(linked, outcome, spec)
    cell_rows = cells(panel)
    for name, rows in (("target_stage_cells", cell_rows), ("model_scores", models), ("paired_gains", contrasts), ("gain_attribution", attribution(models)),
                       ("stratified_stage_tests", stratified(panel)), ("composition_split", decomposition(panel)), ("missing_outcome_gain_bounds", bounds),
                       ("missing_outcome_tilts", tilts), ("within_target_permutation", perms), ("coefficients", coefs)):
        write(name, rows)
    figure(cell_rows, contrasts)
    # The original extended completion result must be reproduced, not assumed.
    original = next(r for r in models if r["outcome"] == "outcome_completed" and r["model"] == "extended_original")
    with (PANEL.parent / "model_validation.csv").open() as stream:
        published = next(float(r["grouped_5_fold_brier"]) for r in csv.DictReader(stream) if r["outcome"] == "completed_among_links" and r["spec"] == "extended")
    if abs(original["held_out_brier"] - published) > 1e-8:
        raise ArithmeticError("Did not reproduce the published extended completion score")
    result = dict(passed=True, reproduced_published_extended_brier=published, causal_stage_effect=False, physical_hazard_identified=False,
                  out_of_time_validation=False, roster_intervals=1, completed_events=19, target_groups=list(GROUPS),
                  workbook_2023_available=False)
    (OUT / "analysis.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
