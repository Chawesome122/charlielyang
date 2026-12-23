# Were the Australian predictions calibrated, and did schedules hold?

**Finding.** Predictions made for each state from the other states get the total right: 19 completions against 18.6 expected from the target date. Their spread is consistent with good calibration but loosely pinned down. Of 54 projects due by 2025, 14 were reported Completed by October 2025, or 26% to 33% allowing for unlinked projects.

[Run](../scripts/run_australian_calibration.py) · [Calibration](../outputs/empirical/australian_calibration/calibration.csv) · [Schedules](../outputs/empirical/australian_calibration/schedule_outcomes.csv) · [Locked predictions](australian_locked_forecast_review.md)

| Model, held-out states | Observed over expected | Sponsor 95% range | Calibration slope | Sponsor 95% range |
|---|---:|---:|---:|---:|
| Stage only | 1.05 | .62 to 1.49 | 1.95 | .96 to 3.02 |
| Target date only | 1.02 | .63 to 1.42 | 1.22 | .78 to 1.96 |
| Date and stage | 1.03 | .63 to 1.43 | 1.18 | .77 to 1.86 |

A zero intercept *and* a unit slope together would mean weak calibration. A unit slope alone is not enough. The intercepts are 2.62, .53 and .44. A slope above one means the forecasts are too cautious, as expected from penalized fits. Stage alone is the most compressed, and its range only just includes one. Ranges resample 279 sponsor labels and hold the fitted coefficients fixed, so they leave out refitting and model choice.

**What this adds.** The target-date model needs no correction that these data can establish. With 19 events, a true excess or shortfall of a third could not be ruled out.

**What it is not.** It is not an out-of-time test. The states share one transition year and the model forms were chosen after seeing these outcomes. The 2023 workbook remains unavailable. The government's open-data portal, data.gov.au, was checked on 23 December 2026. It holds no copy of its own and links only to the 2025 edition on the department's site, which had closed the connection before. That link was not opened.

The locked file for 411 projects is unchanged, SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a`. The next roster has not been opened.
