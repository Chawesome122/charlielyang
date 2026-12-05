# Published quarterly NdPr output with release-lagged forecast evaluation

Four fixed point methods and two empirical error distributions are evaluated for Mountain Pass and Lynas on the same seven quarterly targets, 2024Q4 through 2026Q2. This is a test of whether a short reported-output history supports extrapolation and useful error envelopes after publication delays. Mountain Pass reports finished packaged NdPr oxide in issuer metric tonnes. Lynas reports its NdPr oxide product-family quantity in native tonnes. The analysis preserves both definitions and never adds the two quantities. Stable qualified throughput, product grade, output available to a specific bloc, and commercial commissioning dates remain unidentified. [Mountain Pass evidence](mp_separation_ramp_review.md) · [Lynas source and data notes](lynas_data_dictionary.md)

## Estimation and publication rules

The origin is the calendar day before the target quarter. Training uses completed quarters and the latest selected releases already public on that day. Earlier comparative cells can enter a training sample only on their source-public dates. The scored target is the selected contemporary quarter release, due by October 11, 2026. A common comparison requires four training quarters per issuer. The candidate 2024Q3 is excluded because Mountain Pass had only three visible training quarters. All 14 scored issuer-targets have a two-quarter gap between the target and the latest visible production period.

The fixed point methods are last published output, mean of available vintages, calendar-quarter linear trend clipped at zero, and their equal-weight average. The trend is refit at each origin. The four methods share the original holdout sample. Quantities are reported in each issuer's units. No contract capacity or process coefficient is inferred from the fitted trend.

Each historical forecast error is computed from that forecast's own origin and divided by the last output available at that origin. Calibration uses the error only after its target release. The own-issuer distribution uses previously disclosed signed errors for that issuer. The paired-calendar distribution uses both issuers' errors only when both outcomes for that historical target quarter are available. Each acquired calendar block therefore contributes the same number of standardized errors. Empirical draws scale each error by the current issuer's last published output, add it to the point forecast, and clip at zero. CRPS compares distributions and point masses on the same five target quarters per issuer, 2025Q2 through 2026Q2. These empirical error distributions represent the recorded forecast errors and assume their scales are useful at later origins. The small sample leaves that assumption uncertain. [Gneiting and Raftery, 2007](https://doi.org/10.1198/016214506000001437)

For a point forecast \(m\), last released output \(z\), and level \(c\), the absolute-error radius is \(z\) times the \(\lceil(n+1)c\rceil\)-th ordered standardized error. The paired interval uses the maximum of the two standardized absolute errors for each complete calendar block. The maximum defines one error per calendar quarter and the envelope can be assessed against both issuers together. A rank exceeding the available \(n\) has no finite upper endpoint under this rule. The 50%, 80%, and 95% ranks require at least 1, 4, and 19 earlier blocks, respectively. Dependence across calendar quarters, changing operating conditions, and repeated refitting preclude a distribution-free coverage guarantee here. The publication registry verifies the bibliographic identity and publisher-deposited abstract of the methodology citation. [Barber et al., 2023](https://doi.org/10.1214/23-AOS2276)

## Executed forecasts and uncertainty

| Issuer | Point method | MAE | RMSE |
| --- | --- | ---: | ---: |
| Mountain Pass | Last published | 143.86 | 148.26 |
| Mountain Pass | History mean | 391.88 | 400.19 |
| Mountain Pass | Linear trend | 44.08 | 50.70 |
| Mountain Pass | Equal weight | 171.01 | 175.75 |
| Lynas | Last published | 399.71 | 478.15 |
| Lynas | History mean | 306.24 | 348.06 |
| Lynas | Linear trend | 287.15 | 378.12 |
| Lynas | Equal weight | 328.59 | 384.58 |

The largest error reductions relative to persistence occur at Mountain Pass. The shared Lynas test distinguishes the two loss functions. Linear has the lowest MAE, while the history mean has the lowest RMSE. Equal weighting improves on persistence for Lynas and increases MAE for Mountain Pass. This outcome supports a restricted reported-output comparison, with seven paired calendar dates and no test of statistical dominance.

| Issuer, linear trend | Mean CRPS, point mass | Mean CRPS, own issuer | Mean CRPS, paired calendar | Mean width, finite own 80% | Mean width, finite paired 80% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mountain Pass | 45.67 | 44.10 | 38.35 | 189.40 | 789.05 |
| Lynas | 384.36 | 413.66 | 316.63 | 1,868.17 | 1,868.17 |

Each CRPS uses the five common distribution-scoring targets. Both own and paired 80% intervals become finite only in 2026Q1 and 2026Q2, and both issuers' observations fall inside each of those two linear paired envelopes. The mean paired 80% width for Mountain Pass is 4.17 times the own-issuer width. Zero 95% intervals are finite on this archive. Conditional coverage among scored finite intervals and the fraction of finite intervals are reported separately. A five-target reduction in mean CRPS does not certify calibration, sharpness over future regimes, or advantages in a third issuer. The 50% paired linear envelope contains both output realizations in three of five finite blocks.

## Project-risk implication and reproducibility

The 42 adjacent archive snapshot pairs, including 26 same-state reobservations and 25 pairs with a missing event window, still admit zero physical first-exit spells. DOE selections are an observed administrative selection frame. Bear Lodge, Upton and North Dakota give dated administrative milestones. These procedures cover different stages and institutions and provide no common physical-state exposure denominator. Transforming their durations or carrying a last reported project state forward would assume the missing event-observation and dropout process. An observable risk cohort still needs a dated inclusion roster, matched stage entry, documented continued exposure and exits, and an explicit censoring rule for entities that leave the public record. [Project observation audit](project_history_review.md) · [Permit-surveillance review](permit_surveillance_review.md)

Run `uv run python scripts/build_ndpr_output_replay.py` after the existing Mountain Pass, Lynas and project-observation builds. Predictions and calibration dates, point and CRPS summaries, finite interval widths and calendar coverage are under `data/processed/ndpr_output_replay/`. The corresponding admissibility summary is `outputs/diagnostics/ndpr_output_replay_validation.json`. The figure shows observed production and linear forecasts, with finite 80% intervals in the last two quarters. The first local execution stopped on an incorrect DOI separator in the identity check; its error log is retained. Correcting the DOI against the archived metadata enabled the verified run.

This exercise advances the stage-output component of C10 and the empirical uncertainty evidence for 14-08 and C34. The cutoff-safe training and independently timed residual checks strengthen 14-21. All four original audit statuses remain unchanged. T14 concerns system forecasts, which do not become scoreable from this panel. No empirical service probability, physical project hazard, or strategic-adaptation coefficient is produced.
