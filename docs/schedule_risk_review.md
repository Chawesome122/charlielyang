# What do printed start years imply for a supply plan?

**Finding.** Of 54 Australian projects due by 2025, between 26% and 33% were reported Completed by October 2025. If a plan needs two projects of that average record, the chance that both are reported complete by that date is at most 33%. That holds however their delays are related.

[Run](../scripts/run_schedule_risk.py) · [Completion bounds](../outputs/empirical/schedule_risk/completion_bounds.csv) · [Joint plans](../outputs/empirical/schedule_risk/joint_plans.csv) · [Calibration of the forecasts](australian_calibration_review.md)

| Projects due by 2025 | Number | Completed | Not linked | Share, any outcome for unlinked | 95% range |
|---|---:|---:|---:|---:|---:|
| **All** | **54** | **14** | **4** | **26% to 33%** | 15% to 48% |
| Critical minerals | 14 | 2 | 1 | 14% to 21% | 2% to 51% |
| Rare earths | 2 | 0 | 0 | 0% | 0% to 84% |
| Committed in 2024 | 31 | 10 | 2 | 32% to 39% | 17% to 58% |
| Not committed in 2024 | 23 | 4 | 2 | 17% to 26% | 5% to 48% |

The 95% ranges use exact binomial limits at both ends of the bound. They treat projects as independent. Shared owners and shared shocks make the true uncertainty wider.

## From one project to a plan

Let each needed project have a completion chance between .26 and .33. Nothing is assumed about how their delays are related.

| Projects needed | All complete | At least one completes |
|---:|---:|---:|
| 1 | 26% to 33% | 26% to 33% |
| 2 | 0% to 33% | 26% to 67% |
| 3 | 0% to 33% | 26% to 100% |

Every range is the best possible with this information. A magnet route needs several stages to be ready together, so the "all complete" column is the relevant one. Adding stages cannot raise it above the weakest stage.

## How to use it

- The [conditional service paths](rare_earth_service_envelopes_review.md) assume that named capacity arrives when stated. Those ceilings stay correct as ceilings. This result says how optimistic their timing is.
- It is **not** a probability for any named rare-earth project. Only two rare-earth projects were due, and neither was reported complete.

## Limits

- "Completed" is an administrative label. It does not show commissioning, output or qualification.
- The roster is dated October 31, 2025, so projects due in the last two months of 2025 still had time.
- One country and one year. Transfer to other countries or years is untested.
- The groups were chosen after the outcomes were known.
- The 411 locked predictions are unchanged, and the next roster has not been opened. None of the 12 national forecast cells is filled.
