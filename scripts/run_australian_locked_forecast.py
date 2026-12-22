"""Cross-state check of the target-date result, and predictions locked for the next Australian roster.

The predictions are for a list first published after the information cutoff. That list has
not been opened. They are not among the study's registered national forecast cells.
"""

import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import expit

from weaponized.forecast.australian_benchmarks import cluster_interval, losses
from weaponized.forecast.australian_progression import fit_logit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/empirical/australian_locked_forecast"
MODELS = ("pooled", "stage_only", "target_only", "target_plus_stage")
PENALTY, SEED, DRAWS = 4., 20261011, 4000


def write(name, rows):
    with (OUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: f"{v:.6g}" if isinstance(v, (float, np.floating)) else v for k, v in r.items()} for r in rows)


def roster(edition):
    """Projects below Completed in one edition, with target year relative to that edition."""
    side, year = {"2024": ("baseline", 2024), "2025": ("followup", 2025)}[edition]
    rows = []
    with (ROOT / "data/processed/australian_cohort/coverage_links.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            stage = r[f"{side}_stage"]
            if not stage or stage == "completed":
                continue
            printed = r[f"{side}_estimated_start_printed"].strip()
            exact = printed.isdigit() and 2000 <= int(printed) <= 2099
            rows.append(dict(project=r["project"], state=r["state"], sponsor=" ".join(r[f"{side}_company"].lower().split()), stage=stage,
                             printed_target=printed, lead=int(printed) - year if exact else None,
                             completed=(r["followup_stage"] == "completed") if edition == "2024" and r["followup_stage"] else None))
    return rows


def design(rows, model):
    lead = [[0. if r["lead"] is None else r["lead"] - 3., float(r["lead"] is None)] for r in rows]
    stage = [[float(r["stage"] == "feasibility"), float(r["stage"] == "committed")] for r in rows]
    parts = {"pooled": [], "stage_only": [stage], "target_only": [lead], "target_plus_stage": [lead, stage]}[model]
    return np.hstack([np.ones((len(rows), 1))] + [np.array(p) for p in parts])


def predict(train, test, model, weights=None):
    y = np.array([r["completed"] for r in train], float)
    x = design(train, model)
    if weights is not None:
        pick = np.repeat(np.arange(len(train)), weights)
        x, y = x[pick], y[pick]
    if model == "pooled":
        return np.full(len(test), y.mean())
    return expit(design(test, model) @ fit_logit(x, y, PENALTY).coefficients)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    old, new = roster("2024"), roster("2025")
    known = [r for r in old if r["completed"] is not None]
    if (len(old), len(known)) != (386, 347):
        raise ArithmeticError("Fixed roster changed")
    y = np.array([r["completed"] for r in known], float)

    # Every state is predicted from the other states only
    states = sorted({r["state"] for r in known})
    held = {m: np.empty(len(known)) for m in MODELS}
    for s in states:
        test = np.array([r["state"] == s for r in known])
        for m in MODELS:
            held[m][test] = predict([r for r in known if r["state"] != s], [r for r in known if r["state"] == s], m)
    scores = []
    for region, mask in [("all", np.ones(len(known), bool))] + [(s, np.array([r["state"] == s for r in known])) for s in states]:
        for m in MODELS:
            b, l = losses(y[mask], held[m][mask])
            scores.append(dict(held_out_state=region, model=m, n=int(mask.sum()), completed=int(y[mask].sum()), expected=held[m][mask].sum(), brier=b.mean(), log_loss=l.mean()))
    write("state_scores", scores)
    groups = [r["sponsor"] for r in known]
    gains = []
    for rich, simple in (("target_only", "pooled"), ("stage_only", "pooled"), ("target_plus_stage", "target_only"), ("target_plus_stage", "stage_only")):
        for j, metric in enumerate(("brier", "log_loss")):
            gain = losses(y, held[simple])[j] - losses(y, held[rich])[j]
            low, high = cluster_interval(gain, groups, DRAWS, SEED)
            gains.append(dict(richer=rich, simpler=simple, metric=metric, mean_gain=gain.mean(), sponsor_p025=low, sponsor_p975=high,
                              states_improved=sum(gain[[r["state"] == s for r in known]].mean() > 0 for s in states), states=len(states)))
    write("state_gains", gains)

    # Predictions for the next edition
    p = {m: predict(known, new, m) for m in MODELS}
    write("predictions", [dict(project=r["project"], state=r["state"], stage_2025=r["stage"], target_2025=r["printed_target"], **{m: p[m][i] for m in MODELS})
                          for i, r in enumerate(new)])
    rng = np.random.default_rng(SEED)
    names, index = np.unique(groups, return_inverse=True)
    draws = {m: [] for m in MODELS}
    for _ in range(1000):
        w = rng.multinomial(len(names), np.full(len(names), 1 / len(names)))[index]
        for m in MODELS:
            q = predict(known, new, m, w)
            draws[m].append(rng.binomial(1, q).sum())
    counts = [dict(model=m, projects=len(new), expected_completed=p[m].sum(), predictive_p05=np.quantile(draws[m], .05), predictive_p95=np.quantile(draws[m], .95)) for m in MODELS]
    write("expected_counts", counts)
    cells = []
    for name, use in (("due by 2026", lambda r: r["lead"] is not None and r["lead"] <= 1), ("due later", lambda r: r["lead"] is not None and r["lead"] > 1), ("no exact year", lambda r: r["lead"] is None)):
        for stage in ("announced", "feasibility", "committed"):
            i = [k for k, r in enumerate(new) if use(r) and r["stage"] == stage]
            cells.append(dict(target=name, stage=stage, projects=len(i), **{f"expected_{m}": p[m][i].sum() for m in MODELS}))
    write("expected_by_cell", cells)

    # How often would the next edition favour the richer model if each model were true?
    power = []
    for truth in ("target_only", "target_plus_stage"):
        sim = rng.binomial(1, p[truth], size=(20000, len(new)))
        diff = np.where(sim, np.log(p["target_plus_stage"] / p["target_only"]), np.log((1 - p["target_plus_stage"]) / (1 - p["target_only"])))
        total = diff.sum(1)
        gain = np.where(truth == "target_only", -1, 1) * total.mean() / len(new)
        power.append(dict(assumed_true=truth, projects_for_80_percent_power=int(np.ceil((2.8 * total.std() / np.sqrt(len(new)) / gain)**2)), expected_log_loss_gain_of_stage=total.mean() / len(new), probability_stage_model_scores_better=(total > 0).mean(),
                          probability_gain_exceeds_1_96_standard_errors=(total > 1.96 * diff.std(1) * np.sqrt(len(new))).mean()))
    write("next_edition_power", power)
    digest = hashlib.sha256((OUT / "predictions.csv").read_bytes()).hexdigest()
    summary = dict(passed=True, information_cutoff="2026-10-11", training="2024 roster to 2025 roster", target="reported Completed in the next annual roster",
                   linkage_rule="same normalized title and state rule as the 2024 to 2025 match", penalty=PENALTY, projects=len(new), predictions_sha256=digest,
                   next_roster_opened=False, counts_as_registered_national_forecast=False, physical_commissioning_verified=False, model_choice_blind_to_training_outcomes=False)
    (OUT / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n")

    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#e6e6e6", "text.color": "#191919", "axes.labelcolor": "#666666", "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, ax = plt.subplots(figsize=(6.6, 3))
    label = {"pooled": "Same rate for all", "stage_only": "Stage only", "target_only": "Target date only", "target_plus_stage": "Date and stage"}
    for i, c in enumerate(counts):
        ax.plot([c["predictive_p05"], c["predictive_p95"]], [i, i], color="#257de0", lw=2)
        ax.plot(c["expected_completed"], i, "o", color="#257de0", ms=8, mec="white", mew=2)
        ax.text(c["expected_completed"], i - .16, f"{c["expected_completed"]:.1f}", ha="center", va="bottom")
    ax.set_yticks(range(4), [label[c["model"]] for c in counts])
    ax.set_ylim(3.5, -.5)
    ax.set_xlim(0)
    ax.set_xlabel(f"Completed labels expected among {len(new)} projects in the next roster (90% range)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#e6e6e6", lw=.7)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(OUT / "next_roster.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig("/tmp/next_roster.png", dpi=130)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
