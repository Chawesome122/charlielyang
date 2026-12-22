# Supervisor handoff: second iteration of December 22, 2026

- Start: `96a0b298adac104b16e2243b344e6e5031cd891e`. Main is unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367`.
- Results commit: `34776e63be6d2193f677d7864079c5c35b1aa4ad` on `claude/blissful-cray-x6rdin`. This handoff is a later commit. Links are pinned to the results commit.
- Nothing was merged or force-pushed. No row status changed in the original audit or the revised gates.
- First iteration: [archived handoff](docs/handoffs/2026-12-22-claude-60f8af0.md)

## Conclusions

1. **The first existence proof had a gap, now closed.** It showed the linear operator was injective and called it invertible. The quantities it already checked give a Neumann series, so all 15 results stand.
2. **Exact equilibria exist for every response pair in [−.7, .7]²**, including −.7 and unequal responses, on printed boxes. A standalone exact verifier checks all 188 certificates.
3. **Erosion of leverage is not universal in the model.** From the unrestricted rest point it falls, stays or grows as the response is positive, zero or negative.
4. **Japan's export records do not show its added magnet flow.** U.S. records of Japanese origin doubled between August–December 2024 and 2025. Japan's reported direct exports to the U.S. fell 22% by mass. The earlier diversification result therefore rests on origin labels that the partner's data do not support.
5. **The 2026 fall in equipment sales to China differs sharply by supplier.** ASML fell 27% to 35% on the year and Tokyo Electron about 5%. Three of four chosen peers could not be read.
6. **National forecasts: 0 of 12 cells estimated.** Publication readiness stays blocked.

## Stage 1. Proof and certificates

[Proof note](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/feedback_certificates_review.md) · [verifier](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/certificates/verify_certificate.py) · [how to check](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/certificates/README.md) · [certified bounds](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/scenario/feedback_certificates/certificates.csv)

**Setting.** ṙᵢ = gᵢ(1−rᵢ)exp(βᵢsᵢ) − δᵢrᵢ and ṡᵢ = κᵢ(uᵢ−sᵢ), with actions in [0,1]. All parameters are hypothetical.

**Correction.** Write 𝓛 = A − B, where A is diagonal (discount plus transport) and a bijection from its weighted ℓ¹ domain. Let T = BA⁻¹. If ‖Tⁿ‖ < 1 for some n, then 𝓛 = (I−T)A is a bijection with ‖A𝓛⁻¹‖ ≤ G = (1+…+‖T‖ⁿ⁻¹)/(1−‖Tⁿ‖).

**Existence theorem.** If a polynomial pair has residual E, 4qG²‖E‖ < 1, actions strictly inside (0,1), and a box invariant under all measurable controls, then an exact stationary interior feedback equilibrium exists on that box. Uniqueness holds only inside a ball of analytic value functions.

**General condition.** With strictly interior zero-response actions on an invariant box, exact equilibria exist for all small responses if max over k of Σᵢ ηᵢ|K⁻¹ⱼₖ| < 1, ηᵢ = κⱼhᵢ/(ρᵢ+2κⱼ). The baseline value is .0245.

**Other checks.** Hamiltonians, linearization and the quadratic remainder were rederived symbolically. Exponentials, residuals, margins, invariance and outward rounding use rational arithmetic. The ill-posedness statement is limited to the frozen linearized terminal-value problem in Sobolev and smooth classes. Prior literature was read only as abstracts and excerpts.

This was my own challenge to my own proof. **It does not replace outside review.**

## Stage 2. Extension

| Certified set | One application | Two applications | Contraction (< 1) |
|---|---:|---:|---:|
| .7, .7 | 1.009 | .878 | .0020 |
| −.7, −.7 | 1.121 | .940 | .0012 |
| .7, −.7 (China, U.S.) | 1.162 | .965 | .011 |
| −.7, .7 | 1.165 | .975 | .024 |
| Whole square, 139 cells, worst | 1.174 | .993 | .693 |
| Responses ±.2 with all four rates ±10% | .757 | .574 | .53 |

- **Why −.7 failed before:** the norm estimate double charged the strategic term. The polynomial was fine and nothing obstructed existence. Bounding two applications settles it.
- **Certified comparative statics.** A target's stronger response lowers its restrictor's action and raises its own value on the whole square. It lowers the restrictor's value on 94% of it and its own action on 59%.
- **Asymmetry can reverse the ranking of leverage kept (numerical paths).** The U.S. response must exceed China's by about .10 to .16, depending on the level. With China's response at .6 or more, no U.S. response in the square reverses it.
- **Counterexample to universal self-erosion.** From the unrestricted rest point the U.S. long-run share is .759 at .7, exactly 1 at zero and 1.450 at −.7.
- **Still open:** action limits that bind (the complementarity scenario binds exactly at the start), global uniqueness, responses beyond .7, and joining cells into one branch.

## Stage 3. Evidence

### A. Japan

[Export match](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/japan_exports_review.md) · [feed and grades](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/japan_mechanism_review.md) · [data](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/empirical/japan_exports/window_levels.csv)

| August to December | 2024 | 2025 |
|---|---:|---:|
| U.S. sintered line, Japanese origin (t) | 96.9 | 193.8 |
| U.S. heading 8505.11, Japanese origin (t / USD m) | 156.2 / 7.61 | 285.1 / 12.69 |
| Japan's exports to U.S., 8505.11 (t / USD m) | 201.7 / 9.91 | 157.5 / 8.60 |

- The narrow U.S. line exceeds all direct shipments by 36, 18 and 12 t at lags of zero, one and two months. By value the excess is only USD 0.02 to 0.46 million.
- Relabelling inside the heading cannot close the gap, and neither can routing through Canada and Mexico.
- **Third countries (added late in the iteration).** The unexplained rise is USD 6.2 to 6.7 million, or 152 to 173 t. Granting that every rise in 42 or 43 other countries' exports was Japanese product gives USD 3.6 to 4.1 million, or 96 to 111 t. A country could still have displaced its own sales. China, Vietnam and Taiwan have no matched monthly record. [Screen](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/empirical/japan_exports/third_country_screen.csv)
- Dispatch from an unread country, displacement, reporting rules and origin errors remain possible. **No misdeclaration is shown.**
- If 71% of the added January–July flow were Chinese-made, the fall in China's share from 87.4% to 82.0% would vanish.
- China supplied 66% of the mass of Japan's imported rare-earth metals in 2025 and 33% of its imported metal magnets.
- The gain is weight per piece, not pieces, at prices near Chinese magnets. Offered Lynas heavy output could cover it up to grade UH and not at EH or AH.
- **Provenance.** The August window was chosen after seeing the U.S. step. Japan's 2026 files were revised after the cutoff, so they are archived and support no claim. All bytes were retrieved on December 22.

### B. Equipment

[Review](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/equipment_peers_review.md) · [contrasts](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/empirical/equipment_peers/contrasts.csv) · [rules fixed first](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/configs/claude_iteration2.yaml)

| Change in China sales, % | ASML | Tokyo Electron |
|---|---:|---:|
| First half 2026 on first half 2025 | −34.6 to −26.7 | −5.4 to −5.2 |
| 2026Q2 on 2024Q2 | −62.5 to −58.2 | −19.6 to −19.5 |
| 2025Q4 on 2024Q3 | −4.4 to 0.5 | −25.0 to −24.9 |

The fixed rule needs three peers, so its outcome is "undetermined". Swapping the supplier changes three of eight equipment and magnet rankings. Tokyo Electron's figures include parts and services, and ASML's cover systems only.

### C. Australia

[Review](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/australian_locked_forecast_review.md) · [predictions](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/empirical/australian_locked_forecast/predictions.csv)

The 2023 workbook stayed inaccessible, so there is no out-of-time test on 2023–24. Two substitutes were run. Forecasting each state from the others, the target date gains .0463 in log loss (.0169 to .0789) over the pooled rate. Stage adds .0014 (−.0034 to .0060). Predictions for 411 projects in the next roster are fixed and hashed: 25.3 completions from dates (15 to 36) and 22.1 from stage (12 to 33). Separating stage from date with 80% power would need about 9,200 project-years.

### D. Integration

[Signal review](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/adaptation_signal_review.md) · [bridge](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/docs/empirical_strategic_bridge.md)

- One constant intensity cannot identify adaptation at any sample length. Two known intensities can.
- The model's two-year adaptation effect is 5.2 points. Treatment of two German records moves China's retained magnet share by 5.9. The choice of ASML or Tokyo Electron moves retained equipment sales by 39 to 43.
- No structural parameter was calibrated.

## Stage 4. Validation

| Check | Result |
|---|---|
| Host pipeline | 107 steps, 1 failed (validation) |
| Container without network, same machine | 107 steps, 1 failed (validation), exit code 1 |
| Tests | 709 passed on each |
| Validation | 15,904 checks. One failure: the NBER original is absent |
| Container against host | 498 of 507 files byte-identical |
| Claims | All 135 scientifically identical |
| Certificates | 188 of 188 verified. ±.7 also checked alone with the standard library only |

- **The nine differences** are figure PDFs with the same words in another font. I then adopted the container's versions and did not run the container again.
- **NBER original.** The registered address answered 403, so complete validation did not pass. The file was not replaced.
- **A mistake I made and fixed.** I had edited `configs/game.yaml`, which saved grid runs pin by hash, and one host run stopped there. The file is restored byte for byte. The updated scope is in [its own file](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/configs/game_certified_scope.yaml).
- Two earlier host runs were cut off by worker restarts. The large grid games were audited again and not solved again.
- **Not done:** a second machine and specialist review.

[Validation record](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/diagnostics/claude_iteration2_validation.json) · [container report](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/outputs/diagnostics/claude_iteration2_container_replay.json)

## Manuscript, claims and audits

[Manuscript](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/manuscript/main.tex) · [PDF](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/manuscript/main.pdf) · [claims](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/manuscript/claims.json) · [revised gates](https://github.com/Chawesome122/charlielyang/blob/34776e63be6d2193f677d7864079c5c35b1aa4ad/audit/revised_scope_progress.csv)

- **Abstract.** The sentence on what could have supplied Japan's gain gives way to the export mismatch. Existence now covers the whole response square. Tokyo Electron is added.
- **Body.** New: corrected proof, comparative statics, export match, third-country screen, attribution bounds, peer comparison and the subsection on observed erosion.
- **Claims:** 135 registered, from 123.
- **Original audit:** 22 verified, 58 partial, 4 blocked, 1 not attempted, unchanged. Evidence text was added only.
- **Revised gates:** no status change. R5 no longer lists −.7 or unequal responses as open.

## Needs you, in order of what it unlocks

1. **Outside review of the existence proof** by a differential-games specialist (AR-07).
2. **Dispatch country and plant for Japan's added magnets** (AR-11). This decides whether diversification is real.
3. **Applied, Lam and KLA releases**, saved from a browser (AR-09). This lets the fixed rule return an answer.
4. **The 2023 Australian workbook**, saved from a browser (AR-08).
5. **The NBER PDF** (AR-10). It clears one integrity check and unlocks no result.

[Details](ACTION_REQUIRED.md)

## Ranked next steps

1. Trace the added Japanese flow by dispatch country. Start with mainland China, Vietnam and Taiwan, whose monthly exports are missing from the UN source.
2. Prove existence with a binding action, starting with the complementarity scenario.
3. Complete the peer comparison once the releases arrive.
4. Join the certified cells into one branch, and test for other equilibria numerically.
5. Run the date-only model out of time if the 2023 roster arrives.
