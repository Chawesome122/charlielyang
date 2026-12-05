#!/usr/bin/env python3
"""Common quarter, release-safe point and distribution forecasts for reported NdPr."""

from datetime import timedelta
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/weaponized-matplotlib")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp/weaponized-cache")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from weaponized.forecast.ndpr_output import (
    LEVELS, calibration_blocks, distribution_scores, interval_score, point_predictions, rank_interval,
    select_training,
)

ROOT = Path(__file__).resolve().parents[1]
FREEZE = "2026-10-11"
WARMUP = 4
ISSUERS = ("MP", "Lynas")
OUT = ROOT / "data/processed/ndpr_output_replay"
DIAGNOSTICS = ROOT / "outputs/diagnostics/ndpr_output_replay_validation.json"
FIGURE = ROOT / "outputs/empirical/rare_earths/ndpr_output_replay"


def quarter_index(day):
    return pd.Period(day, freq="Q").ordinal


def normalized_source(path, issuer, claim_id, selected, required_scope):
    source = pd.read_csv(ROOT / path)
    frame = source.loc[selected(source) & source.value.notna(), [
        "period_end", "info_public_date", claim_id, "value", "comparative", "source_id", "source_sha256",
        "native_unit",
    ]].rename(columns={"info_public_date": "public_date", claim_id: "claim_id"})
    if (not frame.native_unit.eq(required_scope).all() or frame.claim_id.duplicated().any()
            or not frame.period_end.le(frame.public_date).all() or not frame.public_date.le(FREEZE).all()
            or not frame.period_end.map(lambda day: pd.Period(day, freq="Q").end_time.date().isoformat() == day).all()
            or not frame.source_sha256.str.fullmatch("[0-9a-f]{64}").all()):
        raise ValueError(f"Invalid source-vintage or scope for {issuer}")
    return frame.assign(issuer=issuer).to_dict("records")


def panels():
    mp = normalized_source("data/processed/mp_separation_ramp/archived_quarters.csv", "MP", "claim_id",
                           lambda d: d.period_kind.eq("quarter") & d.scope.eq("finished_packaged_NdPr_oxide_at_Mountain_Pass"),
                           "issuer_metric_tonnes")
    lynas = normalized_source("data/processed/rare_earths_additional/lynas_quarterly_production_versions.csv",
                              "Lynas", "observation_id",
                              lambda d: d.product_basis.eq("NdPr_oxide_product_family") & d.issuer.eq("Lynas Rare Earths Ltd"),
                              "reported oxide/product-family tonnes")
    return {"MP": mp, "Lynas": lynas}


def replay(panel):
    forecasts = []
    eligibility = []
    for quarter in pd.period_range("2024Q3", "2026Q2", freq="Q"):
        target = str(quarter.end_time.date())
        origin = str(quarter.start_time.date() - timedelta(days=1))
        by_issuer = {}
        for issuer, observations in panel.items():
            originals = [r for r in observations if r["period_end"] == target and not r["comparative"]]
            training = select_training(observations, origin, target, quarter_index)
            eligible = len(training) >= WARMUP and len(originals) == 1 and originals[0]["public_date"] > origin
            by_issuer[issuer] = training, originals, eligible
        common = all(eligible for _, _, eligible in by_issuer.values())
        for issuer, (training, originals, eligible) in by_issuer.items():
            eligibility.append(dict(issuer=issuer, origin=origin, target_end=target, n_train=len(training),
                                    contemporary_outcomes=len(originals), issuer_eligible=eligible,
                                    common_target_scored=common))
            if not common:
                continue
            actual = originals[0]
            last = training[max(training)]
            for method, center in point_predictions(training, quarter.ordinal).items():
                scale = last["value"]
                forecasts.append(dict(
                    issuer=issuer, origin=origin, target_end=target, target_public_date=actual["public_date"],
                    actual=actual["value"], actual_claim_id=actual["claim_id"], actual_source_id=actual["source_id"],
                    actual_source_sha256=actual["source_sha256"], unit=actual["native_unit"], method=method,
                    point_prediction=center, scale=scale, last_training_period=last["period_end"],
                    max_training_public_date=max(row["public_date"] for row in training.values()),
                    training_claim_ids=";".join(row["claim_id"] for row in training.values()),
                    quarters_since_last_reported_period=quarter.ordinal - max(training), n_train=len(training),
                    error=center - actual["value"], scaled_error=(actual["value"] - center) / scale,
                ))
    return forecasts, eligibility


def evaluate_distributions(forecasts):
    distributions = []
    intervals = []
    for forecast in forecasts:
        base = {name: forecast[name] for name in ("issuer", "origin", "target_end", "method")}
        center, scale, actual = (forecast[name] for name in ("point_prediction", "scale", "actual"))
        for kind, issuers in (("own_issuer", (forecast["issuer"],)), ("paired_calendar", ISSUERS)):
            blocks = calibration_blocks(forecast, forecasts, issuers)
            errors = [max(abs(row["scaled_error"]) for row in block) for block in blocks.values()]
            detail = base | dict(calibration=kind, n_calendar_blocks=len(blocks),
                                 calibration_target_ends=";".join(blocks),
                                 max_calibration_public_date=max(
                                     (row["target_public_date"] for block in blocks.values() for row in block), default=""),
                                 actual=actual, last_published_scale=scale)
            crps, draws = distribution_scores(center, scale, actual, blocks)
            distributions.append(detail | dict(draws=draws, crps=crps, point_mass_crps=abs(actual - center)))
            for level in LEVELS:
                low, high, rank = rank_interval(center, scale, errors, level)
                intervals.append(detail | dict(
                    nominal_level=level, rank=rank, lower=low, upper=high, finite=high is not None,
                    covered=(low <= actual <= high) if high is not None else None,
                    interval_score=interval_score(low, high, actual, level) if high is not None else None,
                ))
    return pd.DataFrame(distributions), pd.DataFrame(intervals)


def summaries(points, distributions, intervals):
    points = pd.DataFrame(points)
    point_scores = points.groupby(["issuer", "method"]).error.agg(
        n_targets="size", mae=lambda x: x.abs().mean(), rmse=lambda x: ((x**2).mean())**.5).reset_index()
    comparison_keys = ["issuer", "origin", "target_end", "method"]
    same = distributions.groupby(comparison_keys).crps.transform("count").eq(2)
    probability_scores = distributions.loc[same].groupby(["issuer", "method", "calibration"]).agg(
        n_matched_targets=("crps", "size"), mean_crps=("crps", "mean"),
        mean_point_mass_crps=("point_mass_crps", "mean")).reset_index()
    intervals["width"] = intervals.upper - intervals.lower
    interval_scores = intervals.groupby(["issuer", "method", "calibration", "nominal_level"]).agg(
        n_targets=("finite", "size"), finite_intervals=("finite", "sum"), covered_finite=("covered", "sum"),
        mean_width_finite=("width", "mean"), mean_interval_score_finite=("interval_score", "mean"),
    ).reset_index()
    joint = intervals.loc[intervals.calibration.eq("paired_calendar")].groupby(
        ["method", "nominal_level", "target_end"]).agg(
        n_issuers=("issuer", "size"), finite=("finite", "all"), n_covered=("covered", "sum")).reset_index()
    joint["both_covered"] = joint["finite"] & joint["n_covered"].eq(len(ISSUERS))
    if not joint["n_issuers"].eq(len(ISSUERS)).all():
        raise ValueError("Calendar diagnostic requires all registered issuer targets")
    return point_scores, probability_scores, interval_scores, joint


def figure(point_rows, intervals):
    points = pd.DataFrame(point_rows)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.45), sharex=True)
    titles = {"MP": ("Mountain Pass", "Finished NdPr oxide (metric tonnes)"),
              "Lynas": ("Lynas", "Reported NdPr family (native tonnes)")}
    for axis, issuer in zip(axes, ISSUERS):
        trend = points.loc[points.issuer.eq(issuer) & points.method.eq("linear_trend")].sort_values("target_end")
        quarter_labels = [str(pd.Period(day, freq="Q")) for day in trend.target_end]
        locations = {day: index for index, day in enumerate(trend.target_end)}
        x = list(locations.values())
        axis.plot(x, trend.actual, "o-", color="#171a1e", label="Reported output", ms=3)
        axis.plot(x, trend.point_prediction, ".--", color="#34638c", label="Linear forecast")
        bounds = intervals.loc[intervals.issuer.eq(issuer) & intervals.method.eq("linear_trend")
                               & intervals.nominal_level.eq(.80) & intervals.finite]
        for scope, shift, color, label in (
            ("own_issuer", -.12, "#237454", "Own 80% rank interval"),
            ("paired_calendar", .12, "#aa5830", "Paired 80% rank interval"),
        ):
            part = bounds.loc[bounds.calibration.eq(scope)]
            xpos = part.target_end.map(locations) + shift
            middle = (part.lower + part.upper) / 2
            axis.errorbar(xpos, middle, yerr=np.vstack([middle - part.lower, part.upper - middle]),
                          fmt="none", capsize=3, color=color, label=label)
        title, ylabel = titles[issuer]
        axis.set(title=title, ylabel=ylabel, xticks=x, xticklabels=quarter_labels)
        axis.tick_params(axis="x", labelrotation=35)
        axis.grid(alpha=.22, axis="y")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, .11, 1, 1))
    FIGURE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE.with_suffix(".pdf"), metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(FIGURE.with_suffix(".png"), dpi=160)
    plt.close(fig)


def validate_literature():
    row, = json.loads((ROOT / "metadata/ndpr_output_replay_literature.json").read_text())
    raw = (ROOT / row["archive_path"]).read_bytes()
    body = json.loads(raw)["message"]
    publication = "-".join(f"{field:02d}" for field in body["published"]["date-parts"][0])
    if (hashlib.sha256(raw).hexdigest() != row["sha256"] or body["DOI"] != "10.1214/23-aos2276"
            or body["title"] != ["Conformal prediction beyond exchangeability"]
            or publication != row["info_public_date"] or publication > FREEZE):
        raise ValueError("Literature-source identity or clock mismatch")


def main():
    validate_literature()
    forecast_rows, eligibility = replay(panels())
    distributions, intervals = evaluate_distributions(forecast_rows)
    point_scores, probability_scores, interval_scores, joint = summaries(forecast_rows, distributions, intervals)
    if not (distributions.max_calibration_public_date.le(distributions.origin)).all():
        raise ValueError("Calibration labels used before source release")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, frame in (
        ("origin_eligibility", pd.DataFrame(eligibility)), ("point_predictions", pd.DataFrame(forecast_rows)),
        ("distributions", distributions), ("intervals", intervals), ("point_scores", point_scores),
        ("distribution_scores", probability_scores), ("interval_scores", interval_scores), ("calendar_coverage", joint),
    ):
        frame.to_csv(OUT / f"{name}.csv", index=False, float_format="%.9f")
    figure(forecast_rows, intervals)
    physical = json.loads((ROOT / "outputs/diagnostics/project_observation_audit.json").read_text())
    report = dict(
        passed=True, information_cutoff=FREEZE, evidence_class="empirical_descriptive_issuer_output_replay",
        shared_calendar_targets=len({row["target_end"] for row in forecast_rows}),
        forecast_issuers=len(ISSUERS), point_predictions=len(forecast_rows),
        scored_probability_rows=int(distributions.crps.notna().sum()),
        scored_distribution_target_quarters=int(distributions.loc[distributions.crps.notna(), "target_end"].nunique()),
        finite_80_intervals=int((intervals.nominal_level.eq(.80) & intervals.finite).sum()),
        finite_95_intervals=int((intervals.nominal_level.eq(.95) & intervals.finite).sum()),
        first_exit_spells_admitted=physical["first_exit_spells_admissible"],
        distribution_free_coverage_claimed=False, empirical_service_forecasts=False,
        pooled_value_definition="last-released-scale signed errors from complete common quarter blocks",
        paired_interval_definition="rank on maximum absolute scaled error of the two issuers in each complete quarter block",
    )
    DIAGNOSTICS.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
