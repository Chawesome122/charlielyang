# A cross-state check and a locked prediction for the next Australian roster

**Finding.** The printed target date still predicts reported completion when every state is forecast from the other states. Adding stage gains almost nothing. More rosters would not soon settle the difference. If the fitted model with stage were true, about 9,200 project-years would be needed to show its advantage with 80% power, and one roster has about 400.

[Run](../scripts/run_australian_locked_forecast.py) · [Predictions](../outputs/empirical/australian_locked_forecast/predictions.csv) · [Scores](../outputs/empirical/australian_locked_forecast) · [Earlier comparison](australian_stage_challenge_review.md)

## Why this design

The out-of-time test needs the 2023 workbook. The first request was refused by the network policy, and access through the page reader was denied. After the user allowed the host, the site itself closed the connection on two requests. It was not tried again. Two substitutes use only archived rosters: transport across states, and predictions fixed before the next roster is opened.

## Predicting each state from the others

The sample is 347 linked projects and 19 completions, 2024 to 2025. Models have a fixed form and penalty 4.

| Model | Brier | Log loss | Expected completions (observed 19) |
|---|---:|---:|---:|
| Pooled rate | .0519 | .2138 | 18.3 |
| Stage only | .0497 | .1955 | 18.2 |
| Date only | .0453 | .1675 | 18.6 |
| Date and stage | .0450 | .1661 | 18.5 |

| Log-loss gain | Mean | Sponsor 95% range | States improved |
|---|---:|---:|---:|
| Date over pooled | .0463 | .0169 to .0789 | 5 of 7 |
| Stage over pooled | .0183 | .0054 to .0322 | 7 of 7 |
| Stage added to date | .0014 | −.0034 to .0060 | 4 of 7 |

Three states have no completions, so per-state counts are weak evidence. The ranges hold the fitted coefficients fixed.

## Locked predictions

The 2025 roster has 411 projects below Completed. The models were fitted on 2024 to 2025 and applied once. The file hash is in `analysis.json`.

| Model | Expected Completed in the next roster | 90% range |
|---|---:|---:|
| Pooled rate | 22.5 | 11 to 33 |
| Stage only | 22.1 | 12 to 33 |
| Date only | 25.3 | 15 to 36 |
| Date and stage | 24.9 | 14 to 36 |

The totals barely differ. The models disagree about where completions occur. Among the 63 projects due by 2026, the date-only model expects 15.9 and the stage-only model 5.6. That cell is the informative test when the next roster is read. The interval includes sponsor resampling and binomial variation. It leaves out year-to-year shocks and unlinked projects.

## What another roster can show

If the date-and-stage model were true, it would score better than date-only in one roster 73% of the time and clear a 1.96 standard-error margin 10% of the time. The 2023 workbook would still be valuable for checking whether the date effect holds over time. It would very likely leave the stage question open.

## Limits

The model forms were chosen after studying these same outcomes. Reported Completed is an administrative label, and commissioning is not observed. The next roster falls after the information cutoff and has not been opened. These predictions are **not** any of the study's twelve registered national forecast cells, which remain unestimated.
