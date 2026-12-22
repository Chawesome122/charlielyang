"""Estimate retrospective changes in the two supplied Australian project rosters."""

import csv
import json
from pathlib import Path
import re

import numpy as np
from scipy.special import expit

from weaponized.forecast.australian_progression import (
    bootstrap_coefficients, cross_validate, fit_logit, identified_bounds,
    grouped_folds, nested_probabilities, odds_shift_sensitivity, score_binary,
)


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/processed/australian_cohort"
OUT = ROOT / "outputs/empirical/australian_progression"
STAGES = {"announced", "feasibility", "committed"}
PENALTY = 4.0
PROBABILITY = ("intercept",)
STAGE = PROBABILITY + ("baseline_feasibility", "baseline_committed")
DETAILED = STAGE + ("critical_mineral", "western_australia", "extension_or_restart",
                    "log2_capex_to_aud500m", "unknown_capex", "baseline_target_centered", "unknown_baseline_target")
SCHEDULE = STAGE + ("critical_mineral", "baseline_target_centered")
MOVED = SCHEDULE + ("followup_stage_higher",)
INTERMEDIATE = ("intercept", "baseline_feasibility", "critical_mineral", "baseline_target_centered",
                "unknown_baseline_target")


def read(name):
    with (SOURCE / f"{name}.csv").open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def output(name, rows):
    with (OUT / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows({key: f"{val:.9g}" if isinstance(val, (np.floating, float)) else val
                          for key, val in row.items()} for row in rows)


def exact_year(value):
    return int(value) if re.fullmatch(r"20\d{2}", value) else None


def cost_log2(value):
    try:
        amount = float(value)
    except ValueError:
        return None
    return float(np.log2(amount / 500)) if np.isfinite(amount) and amount > 0 else None


def cohort_panel():
    native = {(r["edition"], r["source_row"]): r for r in read("native_project_rows")}
    result = []
    for row in read("coverage_links"):
        if row["baseline_stage"] not in STAGES:
            continue
        original = native["2024", row["baseline_row"]]
        key = row["project"], row["state"]
        if key != (original["project"], original["state"]):
            raise AssertionError("Baseline linkage lost native source record")
        sponsor = re.sub(r"\s+", " ", original["company"].strip().casefold())
        if not sponsor or sponsor in {"unknown", "n/a", "na"}:
            sponsor = f"unknown:{row['baseline_row']}"
        capex = cost_log2(original["cost_aud_million_printed"])
        baseline_year = exact_year(row["baseline_estimated_start_printed"])
        followup_year = exact_year(row["followup_estimated_start_printed"])
        linked = bool(row["followup_row"])
        ongoing = row["followup_stage"] in STAGES
        if linked:
            follow = native["2025", row["followup_row"]]
            if follow["source_id"] != row["followup_source_id"]:
                raise AssertionError("Follow-up linkage lost original custody")
        critical = original["critical_mineral_printed"] == "Yes"
        rare = row["baseline_lexical_rare_earth"] == "True"
        both_years = ongoing and baseline_year is not None and followup_year is not None
        result.append(dict(
            project=row["project"], state=row["state"], baseline_row=row["baseline_row"],
            baseline_sha256=original["source_sha256"], followup_row=row["followup_row"],
            followup_sha256=follow["source_sha256"] if linked else "",
            sponsor_group=sponsor, commodity_group=original["commodity_group"], project_type=original["project_type"],
            baseline_stage=row["baseline_stage"], followup_stage=row["followup_stage"],
            baseline_project_cost_printed=original["cost_aud_million_printed"],
            baseline_target_printed=row["baseline_estimated_start_printed"],
            followup_target_printed=row["followup_estimated_start_printed"],
            rare_earth=rare, mineral_group=("rare_earth" if rare else "other_critical_mineral" if critical else "other"),
            linked=linked, continuing_below_completed=ongoing, two_exact_targets=both_years,
            outcome_higher=row["relation"] == "advanced" if linked else None,
            outcome_receded=row["relation"] == "receded" if linked else None,
            outcome_completed=row["followup_stage"] == "completed" if linked else None,
            outcome_target_later=followup_year > baseline_year if both_years else None,
            target_change=followup_year-baseline_year if both_years else None,
            intercept=1, baseline_feasibility=int(row["baseline_stage"] == "feasibility"),
            baseline_committed=int(row["baseline_stage"] == "committed"),
            critical_mineral=int(critical), western_australia=int(row["state"] == "WA"),
            extension_or_restart=int(original["project_type"] in {"Expansion", "Reactivation"}),
            log2_capex_to_aud500m=capex or 0, unknown_capex=int(capex is None),
            baseline_target_centered=baseline_year-2027 if baseline_year is not None else 0,
            unknown_baseline_target=int(baseline_year is None), followup_stage_higher=int(row["relation"] == "advanced") if linked else None,
            physical_risk_interval_admitted=False, historical_forecast_origin_eligible=False,
        ))
    key = {(r["project"], r["state"]): r for r in result}
    if len(key) != len(result):
        raise AssertionError("Fixed roster contains conflicting baseline records")
    supplied_pairs = {(r["project"], r["state"]): int(r["target_change_calendar_years"]) for r in
                      read("start_target_revisions") if r["both_exact_year_targets"] == "True"}
    if supplied_pairs != {k: r["target_change"] for k, r in key.items() if r["two_exact_targets"]}:
        raise AssertionError("Target-year definitions disagree with archived cohort outcomes")
    return result


def strata(panel, fields):
    yield "all", "all", panel
    for field in fields:
        values = {}
        for row in panel:
            values.setdefault(row[field], []).append(row)
        for group, rows in sorted(values.items(), key=lambda item: (item[0] is None, item[0])):
            yield field, group if group is not None else "unresolved", rows


def fixed_endpoint_bounds(panel):
    rows = []
    for field, level, group in strata(panel, ("baseline_stage", "commodity_group", "mineral_group",
                                             "state", "project_type", "unknown_capex",
                                             "unknown_baseline_target")):
        n = len(group)
        linked = [r for r in group if r["linked"]]
        for endpoint in ("higher", "receded", "completed"):
            positives = sum(r[f"outcome_{endpoint}"] for r in linked)
            missing = sum(not r["linked"] and (r["baseline_stage"] != "announced" or endpoint != "receded")
                          for r in group)
            lo, hi = identified_bounds(n, positives, missing)
            rows.append(dict(stratum=field, group=level, endpoint=endpoint, fixed_baseline_n=n, linked_n=len(linked),
                             unresolved_n=n-len(linked), observed_positive_n=positives,
                             eligible_unresolved_n=missing, positive_among_linked=positives/len(linked) if linked else None,
                             sharp_lower=lo, sharp_upper=hi, interval_is_sampling_uncertainty=False))
    return rows


def schedule_summaries(panel):
    selection, schedule = [], []
    for field, level, group in strata(panel, ("baseline_stage", "commodity_group", "mineral_group",
                                             "state", "project_type", "followup_stage_higher",
                                             "unknown_capex", "baseline_target_printed")):
        ongoing = [r for r in group if r["continuing_below_completed"]]
        exact_baseline = [r for r in ongoing if not r["unknown_baseline_target"]]
        pair = [r for r in ongoing if r["two_exact_targets"]]
        later = sum(r["outcome_target_later"] for r in pair)
        n = len(exact_baseline)
        lo, hi = identified_bounds(n, later, n-len(pair)) if n else (None, None)
        # An optional interpretation of Y+ as no earlier than Y. Never recode it as a point year.
        additional = sum(bool(re.fullmatch(r"20[0-9]{2}\+", r["followup_target_printed"]))
                         and int(r["followup_target_printed"][:4]) > int(r["baseline_target_printed"])
                         for r in exact_baseline)
        selection.append(dict(stratum=field, group=level, fixed_baseline_n=len(group),
                              absent_followup_n=sum(not r["linked"] for r in group),
                              administrative_completed_n=sum(r["outcome_completed"] is True for r in group),
                              ongoing_at_both_n=len(ongoing), ongoing_baseline_exact_year_n=n,
                              ongoing_baseline_exact_but_followup_not_n=n-len(pair),
                              ongoing_both_exact_year_n=len(pair),
                              exact_pair_share_ongoing=len(pair)/len(ongoing) if ongoing else None,
                              later_among_exact_pairs_n=later,
                              additional_later_if_plus_is_year_floor=additional,
                              lower_if_plus_is_year_floor=(later+additional)/n if n else None,
                              latent_exact_target_later_lower=lo, latent_exact_target_later_upper=hi))
        if pair:
            changes = np.array([r["target_change"] for r in pair])
            delays = changes[changes > 0]
            schedule.append(dict(stratum=field, group=level, exact_ongoing_pairs=len(pair),
                                 earlier_n=sum(changes < 0), later_n=later, unchanged_n=sum(changes == 0),
                                 later_share=later/len(pair), mean_calendar_revision_years=np.mean(changes),
                                 median_calendar_revision_years=np.median(changes),
                                 mean_among_later_years=np.mean(delays) if len(delays) else None,
                                 median_among_later_years=np.median(delays) if len(delays) else None))
    return selection, schedule


def fit_models(panel, linked, ongoing, exact_pairs):
    models = [
        ("presence_at_followup", panel, "linked", (STAGE, DETAILED)),
        ("higher_stage_among_links", linked, "outcome_higher", (STAGE, DETAILED)),
        ("completed_among_links", linked, "outcome_completed", (STAGE, DETAILED)),
        ("exact_pair_among_ongoing", ongoing, "two_exact_targets",
         (STAGE, DETAILED[:-2])),
        ("postponement_among_exact_pairs", exact_pairs, "outcome_target_later",
         (STAGE, SCHEDULE, MOVED)),
        ("postponement_excluding_2024_targets",
         [r for r in exact_pairs if r["baseline_target_printed"] != "2024"], "outcome_target_later",
         (SCHEDULE,)),
        ("postponement_baseline_target_beyond_both_snapshot_years",
         [r for r in exact_pairs if int(r["baseline_target_printed"]) > 2025], "outcome_target_later",
         (SCHEDULE,)),
    ]
    coefficient_rows, validation_rows, sensitivity_rows = [], [], []
    selected = {}
    for name, sample, endpoint, models_for_outcome in models:
        y = np.array([r[endpoint] for r in sample], dtype=float)
        groups = [r["sponsor_group"] for r in sample]
        for terms in (PROBABILITY, *models_for_outcome):
            label = "pooled" if terms == PROBABILITY else "stage_only" if terms == STAGE else (
                "extended_with_postbaseline_stage" if terms == MOVED else "extended")
            x = np.array([[r[t] for t in terms] for r in sample])
            fit = fit_logit(x, y, PENALTY)
            held_in = score_binary(y, expit(x@fit.coefficients))
            held_out = cross_validate(x, y, groups, PENALTY)
            splits = random_fold_sensitivity(sample, endpoint, terms)
            validation_rows.append(dict(outcome=name, spec=label, penalty=PENALTY, n=len(y), events=int(sum(y)),
                                        fitted_probability_average=np.mean(expit(x@fit.coefficients)),
                                        sponsor_groups=len(set(groups)),
                                        in_sample_brier=held_in["brier"], grouped_5_fold_brier=held_out["brier"],
                                        in_sample_log_loss=held_in["log_score"], grouped_5_fold_log_loss=held_out["log_score"],
                                        min_validation_fold_size=held_out["min_fold_size"],
                                        max_validation_fold_size=held_out["max_fold_size"],
                                        min_validation_fold_events=held_out["min_fold_events"],
                                        max_validation_fold_events=held_out["max_fold_events"],
                                        objective_gradient_below_1e_minus_8=fit.max_gradient < 1e-8,
                                        fit_domain="retrospective_conditional_model",
                                        observed_followup_regressor_used=terms == MOVED, **splits))
            if label != "pooled":
                intervals, boot, group_count = bootstrap_coefficients(x, y, groups, PENALTY)
                for term, b, lower, upper in zip(terms, fit.coefficients, *intervals):
                    coefficient_rows.append(dict(outcome=name, spec=label, term=term, n=len(y), events=int(sum(y)),
                                                 coefficient_log_odds=b, odds_ratio=np.exp(b),
                                                 sponsor_bootstrap_p025=lower, sponsor_bootstrap_p975=upper,
                                                 sponsor_labels_resampled=group_count, bootstrap_draws_used=boot,
                                                 ridge_penalty=PENALTY))
            if label == "extended":
                selected[name] = terms, fit
                for penalty in (1., 16.):
                    pfit = fit_logit(x, y, penalty)
                    for term, base, varied in zip(terms, fit.coefficients, pfit.coefficients):
                        sensitivity_rows.append(dict(outcome=name, varied_penalty=penalty, term=term,
                                                     standard_penalty=PENALTY, standard_coefficient=base,
                                                     varied_coefficient=varied))
    return coefficient_rows, validation_rows, sensitivity_rows, selected


def missing_sensitivity(panel, ongoing, selected):
    active_exact = [r for r in ongoing if not r["unknown_baseline_target"]]
    specifications = [
        ("higher_stage_among_links", panel, "outcome_higher"),
        ("completed_among_links", panel, "outcome_completed"),
        ("postponement_among_exact_pairs", active_exact, "outcome_target_later"),
    ]
    result = []
    for model, fixed, outcome in specifications:
        terms, fit = selected[model]
        for label, subset in (("all", fixed), ("baseline_rare_earth", [r for r in fixed if r["rare_earth"]])):
            unknown = [r for r in subset if r[outcome] is None]
            n = len(subset)
            known = sum(r[outcome] is True for r in subset)
            lo, hi = identified_bounds(n, known, len(unknown))
            x = np.array([[r[t] for t in terms] for r in unknown]).reshape((-1, len(terms)))
            predictions = expit(x@fit.coefficients)
            for factor in (.25, 1., 4.):
                result.append(dict(model=model, scope=label, fixed_n=n, observed_positive_n=known,
                                   missing_n=len(unknown), assumed_unresolved_odds_factor=factor,
                                   adjusted_share=odds_shift_sensitivity(known, n, predictions, factor),
                                   sharp_lower=lo, sharp_upper=hi,
                                   borrowing_pooled_logit_in_rare_earth_sensitivity=label == "baseline_rare_earth"))
    return result


def fixed_group_contrasts(endpoint_rows):
    """Partially identify contrasts across mutually exclusive roster strata."""
    indexed = {(r["stratum"], r["group"], r["endpoint"]): r for r in endpoint_rows}
    comparisons = (
        ("baseline_stage", "committed", "announced"),
        ("baseline_stage", "committed", "feasibility"),
        ("mineral_group", "rare_earth", "other_critical_mineral"),
        ("mineral_group", "other_critical_mineral", "other"),
    )
    result = []
    for field, a, b in comparisons:
        for endpoint in ("higher", "receded", "completed"):
            one, two = indexed[field, a, endpoint], indexed[field, b, endpoint]
            low = one["sharp_lower"] - two["sharp_upper"]
            high = one["sharp_upper"] - two["sharp_lower"]
            result.append(dict(endpoint=endpoint, stratum=field, first_group=a, second_group=b,
                               sharp_difference_lower=low, sharp_difference_upper=high,
                               direction_identified=low > 0 or high < 0))
    return result


def reviewed_panel(panel):
    """Add only adjudicated, continuing rare-earth projects to a sensitivity sample."""
    with (SOURCE.parent / "australian_endpoint_followup/adjudications.csv").open(newline="") as stream:
        pairs = [(r["baseline_source_row"], r["followup_source_row"])
                 for r in csv.DictReader(stream) if r["strict_link"] == "True"]
    if sorted(pairs) != [("410", "356"), ("474", "431")]:
        raise ValueError("Review the two corroborated Australian project matches")
    native = {r["source_row"]: r for r in read("native_project_rows") if r["edition"] == "2025"}
    result = [r.copy() for r in panel]
    by_row = {r["baseline_row"]: r for r in result}
    for old, new in pairs:
        before, after = by_row[old], native[new]
        if (before["linked"] or not before["rare_earth"] or before["state"] != after["state"]
                or before["baseline_stage"] != after["stage"]
                or any(r["followup_row"] == new for r in result)):
            raise ValueError("Reviewed link no longer identifies a distinct unchanged administrative stage")
        delta = exact_year(after["estimated_start_printed"]) - exact_year(before["baseline_target_printed"])
        before.update(linked=True, continuing_below_completed=True, two_exact_targets=True,
                      followup_row=new, followup_sha256=after["source_sha256"], followup_stage=after["stage"],
                      followup_target_printed=after["estimated_start_printed"], target_change=delta,
                      outcome_higher=False, outcome_receded=False, outcome_completed=False,
                      outcome_target_later=delta > 0, followup_stage_higher=0)
    return result


def design(rows, terms):
    return np.asarray([[r[t] for t in terms] for r in rows], dtype=float)


def labels(rows, field):
    return np.array([r[field] for r in rows], dtype=float)


def reviewed_fits(panel):
    linked = [r for r in panel if r["linked"]]
    exact = [r for r in panel if r["two_exact_targets"]]
    result = []
    for endpoint, sample, terms in (("outcome_completed", linked, DETAILED),
                                    ("outcome_higher", linked, DETAILED),
                                    ("outcome_target_later", exact, SCHEDULE)):
        x, y = design(sample, terms), labels(sample, endpoint)
        groups = [r["sponsor_group"] for r in sample]
        fit = fit_logit(x, y, PENALTY)
        intervals, boot, n_groups = bootstrap_coefficients(x, y, groups, PENALTY)
        validation = cross_validate(x, y, groups, PENALTY)
        for term, b, lo, hi in zip(terms, fit.coefficients, *intervals):
            result.append(dict(link_rule="exact_plus_eneabba_and_yangibana_stage_1", outcome=endpoint,
                               n=len(sample), events=int(sum(y)), term=term, coefficient_log_odds=b,
                               sponsor_bootstrap_p025=lo, sponsor_bootstrap_p975=hi, bootstrap_draws_used=boot,
                               sponsor_labels_resampled=n_groups, penalty=PENALTY,
                               grouped_5_fold_brier=validation["brier"], grouped_5_fold_log_loss=validation["log_score"]))
    return result


def nested_predictions(train, evaluate, intermediate_terms):
    # Stage membership determines feasible endpoints, including structural zeros.
    intermediate = [r for r in train if not r["outcome_completed"] and not r["baseline_committed"]]
    completion = fit_logit(design(train, DETAILED), labels(train, "outcome_completed"), PENALTY)
    partial = fit_logit(design(intermediate, intermediate_terms), labels(intermediate, "outcome_higher"), PENALTY)
    down = {}
    for stage in ("feasibility", "committed"):
        same_or_down = [r for r in train if not r["outcome_higher"] and r["baseline_stage"] == stage]
        down[stage] = np.mean(labels(same_or_down, "outcome_receded"))
    return dict(completed=expit(design(evaluate, DETAILED) @ completion.coefficients),
                partial_given_incomplete=expit(design(evaluate, intermediate_terms) @ partial.coefficients),
                lower_given_no_advance=[down.get(r["baseline_stage"], 0) for r in evaluate],
                committed=[r["baseline_stage"] == "committed" for r in evaluate],
                announced=[r["baseline_stage"] == "announced" for r in evaluate])


def nested_fits(panel, rule):
    """Use common held-out groups for the marginal and nested models of any advance."""
    linked = [r for r in panel if r["linked"]]
    missing = [r for r in panel if not r["linked"]]
    y = labels(linked, "outcome_higher")
    folds = grouped_folds([r["sponsor_group"] for r in linked], y)
    observed = np.array([[r["outcome_completed"], r["outcome_higher"] and not r["outcome_completed"],
                          not r["outcome_higher"] and not r["outcome_receded"], r["outcome_receded"]]
                         for r in linked], dtype=float)
    result = []
    intermediate = [r for r in linked if not r["outcome_completed"] and not r["baseline_committed"]]
    for variant, terms in (("pooled_partial", PROBABILITY), ("compact_partial", INTERMEDIATE)):
        x, z = design(intermediate, terms), labels(intermediate, "outcome_higher")
        fit = fit_logit(x, z, PENALTY)
        (lower, upper), draws, _ = bootstrap_coefficients(x, z, [r["sponsor_group"] for r in intermediate], PENALTY)
        slopes = {"partial_draws": draws}
        for j, feature in enumerate(INTERMEDIATE):
            for statistic, estimates in (("log_odds", fit.coefficients), ("p025", lower), ("p975", upper)):
                slopes[f"partial_{feature}_{statistic}"] = estimates[j] if feature in terms else None
        heldout = np.empty_like(observed)
        for f in np.unique(folds):
            train = [r for r, fold in zip(linked, folds) if fold != f]
            test = [r for r, fold in zip(linked, folds) if fold == f]
            heldout[folds == f] = nested_probabilities(**nested_predictions(train, test, terms))
        if not np.allclose(heldout.sum(axis=1), 1.) or heldout.min() < 0:
            raise AssertionError("Incoherent administrative probabilities")
        higher_scores = score_binary(y, heldout[:, :2].sum(axis=1))
        inputs = nested_predictions(linked, missing, terms)
        splits = random_fold_sensitivity(linked, "outcome_higher", terms, nested=True)
        for factor in (.25, 1., 4.):
            adjusted = nested_probabilities(**inputs, odds_factor=factor)
            c, a, s, d = (observed.sum(axis=0) + adjusted.sum(axis=0)) / len(panel)
            result.append(dict(link_rule=rule, partial_advance_variant=variant, baseline_n=len(panel),
                               linked_n=len(linked), unresolved_n=len(missing), partial_advance_n=int(observed[:, 1].sum()),
                               partial_advance_eligible_n=len(intermediate),
                               grouped_5_fold_higher_brier=higher_scores["brier"],
                               grouped_5_fold_higher_log_loss=higher_scores["log_score"],
                               grouped_5_fold_four_category_brier=np.mean(np.sum((heldout-observed)**2, axis=1)),
                               assumed_odds_factor_for_both_advance_logits=factor,
                               adjusted_completed_share=c, adjusted_partial_advance_share=a,
                               adjusted_higher_share=c+a, adjusted_unchanged_share=s, adjusted_lower_share=d, **slopes, **splits))
    return result


def random_fold_sensitivity(sample, target, terms, *, nested=False, repeats=50):
    """Sensitivity to sponsor folds drawn without using the response."""
    rng = np.random.default_rng(241025)
    groups = np.array([r["sponsor_group"] for r in sample])
    unique, index = np.unique(groups, return_inverse=True)
    x, y = design(sample, terms), labels(sample, target)
    losses = []
    for _ in range(repeats):
        folds = (rng.permutation(len(unique)) % 5)[index]
        p = np.empty(len(sample))
        b = np.empty(len(sample))
        for f in range(5):
            train = folds != f
            b[~train] = np.mean(y[train])
            if nested:
                training = [r for r, include in zip(sample, train) if include]
                test = [r for r, include in zip(sample, train) if not include]
                inputs = nested_predictions(training, test, terms)
                p[~train] = nested_probabilities(**inputs)[:, :2].sum(axis=1)
            elif terms == PROBABILITY:
                p[~train] = b[~train]
            else:
                fit = fit_logit(x[train], y[train], PENALTY)
                p[~train] = expit(x[~train] @ fit.coefficients)
        losses.append(np.mean((y-p)**2 - (y-b)**2))
    return dict(random_sponsor_splits=repeats, wins_against_pooled=sum(np.array(losses) < 0),
                brier_minus_pooled_p05=np.quantile(losses, .05),
                brier_minus_pooled_median=np.median(losses), brier_minus_pooled_p95=np.quantile(losses, .95))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panel = cohort_panel()
    linked = [r for r in panel if r["linked"]]
    ongoing = [r for r in panel if r["continuing_below_completed"]]
    exact = [r for r in panel if r["two_exact_targets"]]
    model_rows, validation, penalty, selected = fit_models(panel, linked, ongoing, exact)
    sensitivity = missing_sensitivity(panel, ongoing, selected)
    endpoint_rows = fixed_endpoint_bounds(panel)
    contrasts = fixed_group_contrasts(endpoint_rows)
    selection, schedule = schedule_summaries(panel)
    reviewed = reviewed_panel(panel)
    nested = nested_fits(panel, "exact") + nested_fits(reviewed, "exact_plus_eneabba_and_yangibana_stage_1")
    reviewed_sensitivity = reviewed_fits(reviewed)
    marginal = np.stack([expit(design(panel, selected[target][0]) @ selected[target][1].coefficients)
                        for target in ("higher_stage_among_links", "completed_among_links")])
    committed = np.array([r["baseline_committed"] for r in panel], dtype=bool)
    for label, rows in (
        ("nested_progression", nested), ("reviewed_link_sensitivity", reviewed_sensitivity),
        ("baseline_panel", panel), ("stratified_endpoint_bounds", endpoint_rows),
        ("stratified_endpoint_contrasts", contrasts),
        ("schedule_selection", selection), ("schedule_revisions", schedule),
        ("model_coefficients", model_rows), ("model_validation", validation),
        ("ridge_penalty_sensitivity", penalty), ("missing_outcome_sensitivity", sensitivity),
    ):
        output(label, rows)

    brief = dict(passed=True, freeze="2026-10-11", administrative_baseline_rows=len(panel),
                 actively_linked_rows=len(linked), unresolved_followup_rows=len(panel)-len(linked),
                 observed_higher_status=sum(r["outcome_higher"] for r in linked),
                 observed_receded_status=sum(r["outcome_receded"] for r in linked),
                 observed_completed_status=sum(r["outcome_completed"] for r in linked),
                 ongoing_below_completed_rows=len(ongoing), observed_both_target_years=len(exact),
                 ongoing_baseline_exact_year_rows=sum(not r["unknown_baseline_target"] for r in ongoing),
                 observed_postponed_targets=sum(r["outcome_target_later"] for r in exact),
                 observed_postponement_mean_years=float(np.mean([r["target_change"] for r in exact
                                                                 if r["outcome_target_later"]])),
                 fitted_retrospective_specs=len(validation), original_empirical_forecast_cells_estimated=0,
                 marginal_completion_above_advance_n=int((marginal[1] > marginal[0]).sum()),
                 marginal_committed_max_disagreement=float(f"{np.max(abs(marginal[1, committed] - marginal[0, committed])):.9g}"),
                 evaluated_nested_profiles=len(nested)//3, reviewed_link_refits=3,
                 reviewed_linked_rows=sum(r["linked"] for r in reviewed),
                 reviewed_target_pairs=sum(r["two_exact_targets"] for r in reviewed),
                 reviewed_postponements=sum(r["outcome_target_later"] is True for r in reviewed),
                 risk_intervals_admitted=0, forecast_origin_rows_admitted=0, causal_effect_estimated=False,
                 physical_commissioning_hazard_estimated=False, out_of_vintage_backtest_claimed=False)
    (OUT / "analysis.json").write_text(json.dumps(brief, indent=2) + "\n")
    print(json.dumps(brief, indent=2))


if __name__ == "__main__":
    main()
