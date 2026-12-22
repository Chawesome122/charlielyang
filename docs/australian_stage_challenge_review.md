# How much of the Australian completion model is the target date?

**Finding.** Most of it. The start year printed at baseline accounts for about three quarters of the held-out gain, and a model using only that date predicts slightly better than the published nine-term model. Stage adds a small gain beyond the date that is positive in nearly every random split but cannot be distinguished from zero across sponsors. For the broader "moved to a higher stage" outcome, stage adds nothing beyond the date.

[Code](../src/weaponized/forecast/australian_benchmarks.py) · [Run](../scripts/run_australian_stage_challenge.py) · [Outputs](../outputs/empirical/australian_stage_challenge) · [Tests](../tests/test_iteration_measurements.py)

## Data and models

The sample is the fixed 386-project baseline below Completed, with 347 exact follow-ups and 39 unlinked outcomes. All models are ridge logits (penalty 4, intercept free) scored on held-out sponsor groups in five folds, with 200 further random sponsor partitions. "Date" uses either centered target year plus a missing indicator, or three groups: 2025 or earlier, 2026 or later, and no exact year.

| Completion model | Brier | Log loss | Rank accuracy |
|---|---:|---:|---:|
| Pooled rate | .05177 | .2125 | .500 |
| Stage only | .04922 | .1925 | .692 |
| Date groups only | .04651 | .1766 | .746 |
| Date only | .04484 | .1663 | .791 |
| Date groups and stage | .04539 | .1694 | .834 |
| Date and stage | .04457 | .1633 | .848 |
| Published nine-term model | .04575 | .1652 | .863 |

## Incremental log-loss gain, sponsor bootstrap 95% range

| Step | Gain | Range |
|---|---:|---:|
| Date over pooled | .0462 | .0141 to .0793 |
| Stage over pooled | .0199 | .0050 to .0361 |
| Date added to stage | .0292 | .0016 to .0558 |
| **Stage added to date** | **.0030** | **−.0038 to .0095** |
| **Stage added to date groups** | **.0073** | **−.0027 to .0170** |

Averaged over the order of entry, the date takes 77% of the joint log-loss gain with the linear year and 68% with groups. The penalized committed coefficient falls from 1.19 alone to .53 (−.04 to 1.08) beside the year. The published model has a worse Brier score than the date-only model in 196 of 200 random partitions.

## The imminent cohort

| Completed / linked | Committed | Feasibility | Announced |
|---|---:|---:|---:|
| Target 2025 or earlier | 10 / 29 | 1 / 9 | 3 / 12 |
| Target 2026 or later | 0 / 18 | 0 / 26 | 1 / 68 |
| No exact target year | 2 / 10 | 0 / 24 | 2 / 151 |

Among projects due by 2025, committed projects completed at 34% and announced projects at 25%. The exact one-sided p-value is .42. With 29 and 12 projects this neither shows a stage difference nor rules out a large one. Against all other stages the figures are 10/29 and 4/21 (p = .19). About 46% of the raw 18.5-point gap between committed and announced projects comes from committed projects having nearer dates.

Pooling the three date groups gives an odds ratio of 3.0 against all other stages (one-sided p = .036, two-sided .071). That test treats projects as independent although sponsors repeat.

## Missing outcomes

Let the 39 unlinked outcomes take any values. The date's Brier gain over the pooled rate stays positive (.0007 to .0100). Stage's gain beyond the date does not (−.0010 to .0009 with the year, −.0007 to .0022 with groups). In the least favorable assignment the pooled odds ratio for stage falls to .94. In the most favorable it is 5.3.

The earlier 6.56-point worst-case gap in raw completion remains correct arithmetic. It compares stages without holding the date fixed, so it cannot be read as an advantage of stage at a given date.

## Scope

"Completed" is a roster label and not observed commissioning. There is one follow-up interval, no out-of-time test and no causal stage effect. Fourteen of 50 due projects with links completed.

The 2023 workbook remains blocked by the network policy and was not retried. It would add a second transition interval, give a genuine out-of-time test of the date-only model, and show whether passed target dates are routinely rewritten. Those are the main gaps here.
