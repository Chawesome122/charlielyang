# Supervisor handoff: first substantive iteration

- Start: `4abbae741353a96d5055bae2136a0baa5d8e6367`, verified as `origin/main` before work and again before commit. Main had not advanced.
- Results commit: `60f8af084149fed51cbeabb76077aba785449ea3` on `claude/blissful-cray-x6rdin`. This handoff is the next commit on the same branch. Links below are pinned to the results commit.
- Nothing was merged, and main was not touched. No raw source was changed. No row status changed in either audit.

## Conclusions

1. **Magnets.** With every origin retained, China's share fell from 2024 to 2026 by mass and value. The mass fall depends on Japan. The two odd German months do not decide the 2024 to 2026 result, but they do decide the sign for 2024 to 2025. Qualified independent supply is not identified.
2. **ASML.** Total system sales shipped to China fell EUR 1,345 to 1,473 million from 2024Q2 to 2026Q2, but 2025Q4 was near the peak. The ordering against magnet retention holds in 7 of 8 same-quarter comparisons and reverses in one.
3. **Australia.** The printed target date carries most of the completion model's skill. Stage adds a gain that the sample cannot separate from zero.
4. **Mathematics.** Exact interior feedback equilibria exist at 15 of 16 registered common responses, including the default .7. The non-hyperbolicity lead was correct but does not block existence.

**Correction to my first handoff.** It stressed figures without Germany. With all origins the mass fall is about half as large (5.5 points against 10.7), and it depends jointly on Germany and Japan. The earlier handoff also presented non-hyperbolicity as an obstruction. It obstructs one proof method only.

## 1. Magnet trade

[Review](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/docs/magnet_diversification_review.md) · [code](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/src/weaponized/rare_earths/magnet_diversification.py) · [levels](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/magnet_diversification/january_july_levels.csv) · [windows](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/magnet_diversification/window_summary.csv) · [origins](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/magnet_diversification/origin_decomposition.csv) · [figure](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/magnet_diversification/origin_change.pdf)

| January to July | China kg | Other kg | Mass share | Value share | HHI |
|---|---:|---:|---:|---:|---:|
| 2024 | 3,476,467 | 499,844 | 87.43% | 84.92% | .770 |
| 2025 | 2,935,923 | 277,507 | 91.36% | 80.78% | .837 |
| 2026 | 3,019,826 | 664,048 | 81.97% | 72.78% | .682 |

| 2024 to 2026 sensitivity | China mass share, points | Windows falling, of 28 |
|---|---:|---:|
| All origins (primary) | −5.46 | 26 |
| Germany excluded | −10.69 | 28 |
| Two German cells removed | −11.28 | 28 |
| Japan excluded | +1.74 | 8 |
| Both excluded | −3.51 | 27 |

- The value share falls in 28 of 28 windows and in all 91 pairs of rolling years sharing at most five months, under every sensitivity.
- Japan gained 284,045 kg, 173% of the net increase, on a flat piece count. Mean weight per piece rose from 12.8 to 58.5 g. By value Japan is 41% of the increase.
- German April and June 2024: USD 2.46 and 4.99/kg against a median of 125. Value per piece is ordinary. This points to the kilogram field and is **not** an established error.
- Any true mass from zero to the record for those cells gives −11.28 to −5.46 points for 2024 to 2026, and −1.89 to +3.93 for 2024 to 2025.
- New corroboration: in six months previously set aside, summed UN lines match 116 of 128 origin-month weights. UN weight is zero for the two odd months, so it cannot settle them.

## 2. ASML sales and relative retention

[Review](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/docs/china_system_sales_review.md) · [code](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/src/weaponized/semiconductors/china_sales.py) · [quarters](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/china_system_sales/quarterly_intervals.csv) · [retention tests](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/china_system_sales/relative_retention_summary.csv) · [break-even errors](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/china_system_sales/breakeven_errors.csv) · [figure](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/china_system_sales/china_sales_and_retention.pdf)

- EUR million: 2024Q2 2,309–2,357. 2024Q3 2,755–2,815. 2025Q4 2,692–2,768. 2026Q2 884–964. Rounding leaves the peak undetermined.
- Of 105 quarter pairs the total resolves 100 (55 up, 45 down). The ArFi and EUV intersection resolves 44.
- Ending 2025Q4, sales are up from 11 of 12 baselines. Ending 2026Q2, they are down from 12 of 14.
- Retention against Chinese magnet mass, eight same-quarter pairs (equipment lower / magnets lower / unresolved): total 7/1/0 on own calendars and with daily caps up to 4×, 4/1/3 at 8×, and 1/0/7 with no cap. Intersection 2/0/6 on own calendars and 0/0/8 with no cap.
- For 2024Q2 to 2026Q2 the total's ordering survives any dates and up to 3.47 points of error per share. The intersection's fails under unrestricted dates even with exact shares.
- The reversal is 2024Q4 to 2025Q4.
- Broad sales include older tools. They measure neither controlled tools, access, capability, adaptation nor policy effects.

## 3. Australian challenge

[Review](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/docs/australian_stage_challenge_review.md) · [code](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/src/weaponized/forecast/australian_benchmarks.py) · [scores](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/australian_stage_challenge/model_scores.csv) · [gains](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/australian_stage_challenge/paired_gains.csv) · [missing outcomes](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/australian_stage_challenge/missing_outcome_gain_bounds.csv) · [figure](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/empirical/australian_stage_challenge/stage_and_target.pdf)

Specification: 386 baseline projects, 347 linked, ridge logit with penalty 4, five sponsor-grouped folds, 200 further random sponsor partitions, sponsor bootstrap.

| Model | Brier | Log loss |
|---|---:|---:|
| Pooled | .05177 | .2125 |
| Stage only | .04922 | .1925 |
| Target date only | .04484 | .1663 |
| Date and stage | .04457 | .1633 |
| Published nine-term model | .04575 | .1652 |

- Stage beyond date, log loss: .0030 (−.0038 to .0095) with a linear year, .0073 (−.0027 to .0170) with date groups. For "moved to a higher stage" it is slightly negative.
- Due by 2025: committed 10/29, feasibility 1/9, announced 3/12. Committed against announced has exact one-sided p = .42. This does not exclude a large difference.
- The 39 missing outcomes cannot overturn the date's Brier gain over the pooled rate. They can reverse the sign of stage's further gain.

## 4. Mathematics (separate registration, hypothetical parameters)

[Review and proof](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/docs/response_continuation_review.md) · [existence code](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/src/weaponized/game/feedback_existence.py) · [linearization](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/src/weaponized/game/feedback_linearization.py) · [certificates](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/scenario/response_continuation/existence_certificates.csv) · [regret](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/scenario/response_continuation/regret_continuation.csv) · [tests](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/tests/test_feedback_existence.py)

- **Characteristic equation.** Verified by computer algebra and by finite differences of the original Hamiltonians. An open cone of directions has complex speeds whenever both cross effects are nonzero. The frozen linearized terminal-value problem is ill-posed in Sobolev and smooth classes. Generic ill-posedness is known (Bressan and Shen 2004, abstract read only).
- **Existence.** Power series with a weighted coefficient norm, a polynomial approximation, an exact quadratic remainder and a contraction. All inequalities are checked in exact fractions. The domain is a printed box, forward invariant under all controls, containing the registered start.
- **Certified:** 0, .05, .1 to .7, and −.1 to −.6. At .7 the contraction product is .116 (must be below 1). **Not certified:** −.7.
- **Not claimed:** global uniqueness, responses between grid points, unequal responses, states outside the box, or calibration.
- **Regret.** At the registered start the joint policy strictly improves on the stage policy for both actors from −.35 to .3 on the .05 grid. Beyond that the bounds do not separate.
- **Main review risk.** The proof is new, computer assisted and unreviewed. The two steps to check first are the inverse bound and the verification argument.

## What is new and what was scratch

| Item | Status before this iteration |
|---|---|
| January to July levels, ASML China bounds, target-date counts | Scratch, recomputed by you. Now implemented and tested |
| Characteristic roots, regret separation at some moderate responses | Scratch. Now derived symbolically, extended and tested |
| Window and rolling tests, disputed-mass bounds, unit screens, UN line check, Japan decomposition | New |
| Full ASML series, both-definition retention, break-even errors | New |
| Benchmark models, attribution, missing-outcome bounds | New |
| Exact existence at nonzero response | New |

The specification `configs/claude_iteration1.yaml` marks what had already been seen. It is not a preregistration. The radii for .7 were tuned after a coarse grid failed.

## Manuscript and audits

[Manuscript](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/manuscript/main.tex) · [PDF](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/manuscript/main.pdf) · [claims](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/manuscript/claims.json) · [revised scope](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/audit/revised_scope_progress.csv)

- Abstract: the 2025 second-quarter reversal is replaced by the 2024 to 2026 comparison and its Japan dependence. "Robust advantage" for committed projects is withdrawn in favor of target dates. The EUR 392 million intersection figure gives way to total China system sales. Exact existence is added.
- Body: new passages and figures for all three empirical results, a new existence section and proof appendix, and amended limitations and conclusion. Earlier findings stay in the body. Claims rise from 114 to 123.
- Original audit: still 22 verified, 58 partial, 4 blocked, 1 not attempted. Evidence text was added only. Empirical forecasts identified remain 0 of 12.
- Revised gates: no status change. Evidence was added to R0 to R3 and R5 to R7. R5 no longer lists nonzero existence as wholly open.
- Publication readiness remains blocked.

## Verification

- **Reproduced here:** the prior 663 tests, then 682 with 19 new ones. All 43 new output files are byte-identical on a second run. The published nine-term Brier score and the 2.375-point ASML break-even also reproduce. The manuscript builds without unresolved references.
- **Failed:** `scripts/validate.py` stops because one nonredistributed NBER PDF is absent and its host is blocked (one attempt). With that file marked unverified, the other checks pass. [Record](https://github.com/Chawesome122/charlielyang/blob/60f8af084149fed51cbeabb76077aba785449ea3/outputs/diagnostics/claude_iteration1_validation.json). The older `data_validation.json` was left unchanged and does not cover this iteration.
- **Not run:** full `replicate.py`, the container replay, the large game grids, and the project's count of 420 registered outputs.
- `report.py` redraws eight older figure files with this machine's fonts. The committed versions were kept.
- Existence failed at −.7 after float tuning, and at .65 and .7 with the coarse grid of radii before tuning.

## Needs you

1. A specialist in differential games to review the existence proof.
2. The 2023 Australian workbook (`www.industry.gov.au` is blocked here). It would allow the first out-of-time test of the date-only model.
3. Network access to `www.nber.org`, or the exact PDF, for a complete validation run.
4. An inquiry to the Census Bureau or USITC on the two German records, if you want the anomaly settled. I contacted no one.

## Ranked next steps

1. **Trace Japan's gain.** It carries the diversification result. Match Japanese export records by product and value, then look for evidence on the origin of alloy and oxide inputs.
2. **Out-of-time test of target dates** with the 2023 workbook, fixed before looking at outcomes.
3. **Review and extend the existence proof** to response intervals and unequal responses, then to −.7 and binding actions.
4. **ASML 2026 decline.** Compare with pre-freeze issuer guidance and peer equipment makers' China sales, to separate a firm-specific change from a market-wide one.
5. **Container replay** before any merge.
