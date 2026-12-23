# Supervisor handoff: third iteration, December 22 and 23, 2026

- Start: `e18b50cb90f0b911227d773bb37133fab133f2ac`. Main is unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367`.
- Results commit: `9d97487de65b0746388b94fa215550cab8533f98` on `claude/blissful-cray-x6rdin`. This handoff is a later commit. Links are pinned to the results commit.
- Nothing was merged or force-pushed. No row status changed in the original audit or the revised gates.
- Second iteration: [archived handoff](docs/handoffs/2026-12-22-claude-e18b50c.md)

## Conclusions

1. **The registered peer rule returns `asml_specific_decline`.** Three of four peers grew in the first half of 2026, Tokyo Electron fell about 5% and ASML fell 27% to 35%. The wording flips for two other periods. In every 2026 comparison ASML fell more than any factor shared with a peer can explain.
2. **Equilibria with a binding action limit exist and are certified** in a nontrivial region. The registered complementarity scenario is certified too, and its limits do not bind. **The second iteration's explanation for that refusal was wrong.**
3. **The 139 cells carry one connected analytic branch.** Global uniqueness is still open.
4. **Most leverage loss in the model is not adaptation.** It is catch-up that would have happened anyway and the actor's own withdrawal.
5. **The late-2025 fall in China's magnet share is not established.** It vanishes if 62 of 194 t recorded as Japanese were Chinese-made. The fall in Chinese *tonnage* from early 2024 to early 2026 is robust.
6. **National forecasts: 0 of 12 cells estimated.** Publication readiness stays blocked.

## Outcome by stage

| Stage | Completion criterion | Outcome |
|---|---|---|
| 1. Peers | Registered classifier on four peers, rounding propagated | **Met.** KLA checked against originals. Two peers rest on your transcription |
| 2A. Binding | Certificate for a nontrivial binding case, or a satisfied general theorem | **Met.** Both, for upper limits |
| 2B. Connection | All cells joined or the gaps named | **Met.** Uniqueness tested numerically, not proved |
| 2C. Contribution | Compact theorem, counterexample, observation design | **Met** |
| 3. Japan | Definitions, bounds, sensitivities, target countries | **Partly met.** China annual only. No 2025 record for Vietnam or Taiwan |
| 4. Bridge | Identification map, calibration, locked predictions kept | **Met.** 2023 workbook still unavailable |
| 5. Reproducibility | Host run, offline container, pinned fonts | **Met on one machine.** 546 of 546 outputs identical. One known missing file |

## Stage 1. Equipment peers

[Review](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/equipment_peer_panel_review.md) · [contrasts](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/empirical/equipment_peer_panel/contrasts.csv) · [rule fixed earlier](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/configs/claude_iteration2.yaml) · [KLA filings](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/metadata/kla_sources.json) · [your values](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/data/processed/equipment_peers/supervisor_transcription.csv)

| Change in China sales, % | ASML | Applied | Lam | KLA | Tokyo Electron | Rule |
|---|---:|---:|---:|---:|---:|---|
| **2026H1 on 2025H1 (registered primary)** | −34.6 to −26.7 | 6.22 to 6.32 | 12.56 | 1.97 | −5.4 to −5.2 | ASML-specific |
| 2026H1 on 2025H2 (registered) | −60.2 to −55.9 | missing | −10.2 | −21.0 | −3.8 to −3.7 | multi-firm |
| 2026Q2 on 2024Q2 (registered) | −62.5 to −58.2 | missing | missing | −16.5 | −19.6 to −19.5 | undetermined |
| 2025Q4 on 2024Q3 (registered) | −4.4 to 0.5 | missing | missing | −17.0 | −25.0 to −24.9 | undetermined |
| 2026Q1 on 2025Q1 (exploratory) | −26.8 to −18.6 | 17.6 to 17.7 | 36.1 | 4.6 | −15.2 to −15.0 | ASML-specific |
| 2026Q2 on 2025Q2 (exploratory) | −42.5 to −35.0 | −1.7 to −1.6 | −6.3 | −0.2 | 5.0 to 5.2 | multi-firm |

- **Rounding.** Each printed total carries half a unit. Annual less nine months carries both errors, ±$1 thousand. Full-unit rounding changes no wording.
- **Provenance.** KLA's site served ten filings from March 2024 to June 2026, now hashed and kept outside Git. Regions sum exactly to totals, and your six KLA figures match. Applied Materials, Lam and the SEC refused (HTTP 403), so those values are labelled `supervisor_transcription, transcribed_without_original_bytes`, with no hash.
- **Common factor.** If sales kept equal a shared factor times an own factor, ASML's own factor is .58 to .77 relative to the four peers. It is below 1 in all 2026 comparisons. This does not isolate licensing.
- **Growth elsewhere.** KLA's sales outside China rose 18% in the primary contrast and 90% over two years. A falling China *share* therefore overstates contraction.
- **Magnets.** Chinese magnet mass kept 104% in the same half-year. ASML, Tokyo Electron and KLA kept less, and Applied and Lam kept more. "Equipment" has no single retention rate.
- **Missing.** Applied Materials for 2025H2. Applied and Lam single quarters for 2024 and late 2025, and their non-China revenue.

## Stage 2. Mathematics

Setting: ṙᵢ = gᵢ(1−rᵢ)exp(βᵢsᵢ) − δᵢrᵢ and ṡᵢ = κᵢ(uᵢ−sᵢ), actions in [0,1]. All parameters are hypothetical.

### 2A. Binding limits

[Theorem and proof](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/binding_action_theorem.md) · [binding verifier](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/certificates/verify_binding.py) · [weighted verifier](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/certificates/verify_weighted.py) · [certified cases](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/scenario/binding_actions/binding_certificates.csv) · [refusals](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/scenario/binding_actions/search_log.csv)

**Constrained system.** uᵢ = Π[0,1](Dᵢ + qᵢuⱼ), Dᵢ = aᵢ(1−rᵢ) + κᵢ∂Vᵢ/∂sᵢ, with multipliers for both limits. The two projections have one fixed point because 0 ≤ q₀q₁ < 1.

**Theorem (upper limits).** Take an analytic solution without limits near an invariant box. Its core D is where both actions are at most one. Suppose:

1. Actions are positive, and fall along the flow where they equal one.
2. r₀ + r₁ rises outside D under all admissible actions.
3. Each multiplier falls along the constructed flow.
4. The derivatives in use have finite backward-invariant bounds.

Then values built backward along characteristics are C¹, policies are Lipschitz, and the policies are a Nash equilibrium against every measurable unilateral deviation from every start in the box.

- **Why this method.** Where both actions are interior the linearized system has complex directions, so smooth-function estimates fail and analyticity is needed. Where one is at its limit, the coupling becomes triangular and ordinary characteristics suffice.
- **Certified.** Complementarity .4, every response pair in [−.2, .2]², (0, 0) and (.3, .3), on capabilities [0, .9]² and pipelines [0, 1]². An action sits at its limit on an open low-capability region.
- **Registered complementarity scenario** (q = .4, β = .7, its registered box): certified as interior with a weighted norm bound of .99 and actions at least .078 inside the limits. The plain norm gives 1.29.
- **Refused:** (−.3, −.3), (.3, −.3), (−.3, .3) and (.4, .4). (.7, .7) from capability zero is open. The bounds are too wide. This is a failure of the method, not evidence against existence.

### 2B. One branch, and uniqueness

[Review](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/equilibrium_branch_review.md) · [link verifier](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/certificates/verify_connection.py) · [links](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/scenario/feedback_certificates/connection.json) · [tie brackets](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/scenario/feedback_certificates/tie_brackets.csv)

- **Link lemma.** On a common polydisc at most one solution V satisfies ‖𝓛(V−P)‖ < 1/(2qG²). Of 432 touching pairs, 431 pass directly. The last (corner −.7, .7: 7.82e−5 against 7.16e−5) follows through a third cell.
- **Local only.** Uniqueness holds in each ball and along the branch. The binding cases are not joined to it.
- **Candidates.** 1,200 Newton starts in each of seven cases found 4 to 15 algebraic rest points. One per case is stable, and in the five baseline cases it lies inside the certified interval. Kinked, boundary and history-dependent equilibria are outside this search.
- **Ranking reversal.** Exact signs bracket the tie at 13 levels of China's response. At zero the U.S. response lies in [.067, .207]. The bracket is always above China's own response. China leads at (.7, .7). Not shown: only one tie per level, and the sign inside a bracket.

### 2C. What erodes leverage

[Theorem](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/leverage_erosion_theorem.md) · [split](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/scenario/erosion_theorem/decomposition.csv) · [design](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/scenario/erosion_theorem/odds_design.csv)

ln(L∞/L₀) = ln[(1−r_free)/(1−r₀)] + ln[(g+δ)/(g·e^{βu∞}+δ)] + ln(u∞/u₀): catch-up, adaptation, withdrawal.

| Log points × 100, both responses equal | U.S., −.7 | U.S., 0 | U.S., .7 | China, .7 |
|---|---:|---:|---:|---:|
| Catch-up | −62.9 | −62.9 | −62.9 | −60.0 |
| Adaptation | +18.8 | 0 | −13.7 | −13.8 |
| Withdrawal | −45.6 | −62.5 | −74.7 | −72.6 |

- **Counterexample.** Raising both responses from 0 to .7 lowers the retained share (U.S. .286 to .220, China .300 to .231) and raises each side's own value. Less leverage is not less welfare.
- **Costs.** At zero response with interior actions and no complementarity, benefits and costs cancel from retention.
- **Backfire.** A tougher constant restriction lowers long-run leverage only if βu exceeds 1.20 to 1.21. The studied range stops at .7.
- **Observation design.** β = Δ(log odds of capability)/Δu between two settled intensities. The sign is identified exactly when the gap exceeds other drift plus reading error. For β = .7 and a restriction lifted from .66 to 0, readings must be within .052, or .029 with drift of .2. One intensity never works, and an index of unknown scale is nearly useless.

**Adversarial checks.** Tampered certificates are refused. Disturbed parameters and the plain norm fail where they should. 32 numerical deviations from the binding equilibrium gain nothing. This was my own review of my own proofs. **It does not replace a specialist.**

## Stage 3. Japan

[Bounds](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/japan_attribution_review.md) · [thresholds](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/empirical/japan_attribution/thresholds.csv) · [China's exports](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/china_exports_review.md) · [data](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/empirical/china_exports/mirror.csv)

**Definitions.** The U.S. line counts origin, sintered magnets only. Japan's heading covers all metal magnets and counts *final destination*, so declared re-routing does not remove a U.S.-bound shipment from it.

| Chinese-made part that cancels the share decline | Jan–Jul, 2024 to 2026 | Aug–Dec, 2024 to 2025 |
|---|---:|---:|
| Of the added flow | 71% | 64% (62 t) |
| Of all later recorded flow | 55% | 32% |
| Of both years' flow at one rate | 69% | 77% |

- **Needs only complete Japanese reporting and matching months:** at least 36, 18 or 12 t are missing from Japan's record at lags of 0, 1 and 2 months. Too little to cancel the decline.
- **Also needs an unchanged product mix (47–48% sintered):** at least 118, 110 or 108 t. Then 52–57% of it would cancel the decline.
- **Turning point:** the decline can vanish only if under 84%, 75% or 73% of Japan's direct shipments were sintered. Japan does not publish this.
- **Robust to any treatment of Japan:** Chinese tonnage fell 457 t between January–July 2024 and 2026. Against that, it *rose* 328 t in August–December 2025.
- **New: China's annual exports for 2025,** released September 22, 2026. They exceeded U.S.-recorded Chinese origin by $47.3m in 2024 and $15.5m in 2025. More direct Chinese shipments labelled Japanese would have widened that. Third-country arrivals, timing or valuation could mask it.
- **New: destinations.** Of eleven Asian and North American partners, only Japan (+395 t) and Vietnam (+231 t) received more Chinese magnets. That leaves room for displacement and shows none.
- **Vietnam** sent $162m to Japan and $49 thousand to the U.S. in 2023, its latest file. **Taiwan** sent 249 t to the U.S. in 2024.
- **Unidentified:** place of dispatch, manufacturer and alloy origin. No misdeclaration is shown. The August window was chosen after seeing the step, and the partner list after seeing the 2025 file.

## Stage 4. Bridge and Australia

[Identification map](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/identification_map_review.md) · [table](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/empirical/identification_map/identification_map.csv) · [calibration](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/australian_calibration_review.md) · [locked predictions](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/empirical/australian_locked_forecast/predictions.csv)

- **No measured margin identifies the sign of the response.** Capability levels and restriction intensity are not observed in either channel. The map lists what would close each gap.
- **Schedules.** Of 54 projects due by 2025, 14 were reported completed (26% to 33% allowing for missing outcomes).
- **Calibration across held-out states.** Dates alone expect 18.6 completions against 19 observed, slope 1.22 (.78 to 1.96). This is not an out-of-time test.
- **Locked predictions unchanged:** 411 projects, SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a`.
- **2023 workbook.** data.gov.au was the one new official route. It links only to the 2025 edition on the department's site. I did not open it.

## Stage 5. Validation

[Record](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/diagnostics/claude_iteration3_validation.json) · [container report](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/outputs/diagnostics/claude_iteration3_container_replay.json)

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 115 | 115 |
| Tests passed / failed | 751 / 0 | 751 / 0 |
| Validation checks | 15,940 | 15,940 |
| Failed checks | 1 | 1 |

- **The one failure is known.** The original NBER PDF is absent, so neither run counts as a full pass. Its address answers 403 and was not retried.
- **Outputs:** all 546 compared files are byte-identical. All 149 claims match. The two manuscripts have 96 pages and identical text but different PDF bytes.
- **The font fix worked.** The nine figures that differed in the second iteration are identical now. The host had used a font the container lacks. One font is now pinned.
- **What the container ran:** an archive of `ca941e6`. Its 127 scripts equal those in `78773f8`, which only restores 20 log files.
- **A failure along the way.** The first host pass failed the new font test because four figures drawn by the last step were stale. They were redrawn and the run resumed.
- **A mistake of mine.** Commit `5b829cf` deleted 705 historical step logs. `ca941e6` and `78773f8` restored them. No file tracked at the start of this iteration is missing.
- **Not done:** a second machine and any specialist review.

**Known since.** While this replay ran I re-read the binding proof line by line and found four weak steps. The most serious claimed that discounting dominates "because the bounds are finite", which does not follow. None changes a certificate, and all have a repair. The repaired proof belongs to iteration 4. Until then read [the version linked here](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/docs/binding_action_theorem.md) with that caution.

## Manuscript and audits

[PDF](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/manuscript/main.pdf) · [source](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/manuscript/main.tex) · [claims](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/manuscript/claims.json) · [revised gates](https://github.com/Chawesome122/charlielyang/blob/9d97487de65b0746388b94fa215550cab8533f98/audit/revised_scope_progress.csv)

**What changed in the paper's conclusions**

- The complementarity statement is corrected. A theorem and appendix on binding limits are new.
- "Self-eroding leverage" now separates adaptation from catch-up and withdrawal.
- The ASML decline is described against four peers, with the period dependence stated.
- The magnet share decline is presented as conditional on attribution.

**Kinds of evidence.** Theorems and certificates are exact at hypothetical parameters. Paths and candidate searches are numerical. Sales and customs figures are observed. Japan and supplier factors are partial identification.

**Audits.** Original: 22 verified, 58 partial, 4 blocked, 1 not attempted, unchanged. Revised gates: R1 to R7 verified within scope, R0 and R8 partial, R9 external, unchanged. Evidence text only was added.

## Needs you, in order of what it unlocks

1. **A differential-games specialist** for the existence, binding and connection proofs (AR-07).
2. **Entry records for the Japanese-origin magnets:** month, country of export, manufacturer, kg and pieces, August to December 2024 and 2025 (AR-11).
3. **The 2023 Australian workbook,** saved from a browser (AR-08).
4. **Applied Materials and Lam originals and missing quarters** (AR-09). The primary contrast does not need them.
5. **The NBER PDF** (AR-10). It clears one integrity check and unlocks no result.

[Details](ACTION_REQUIRED.md)

## Ranked next steps

1. Outside review of the binding theorem, Steps 4 to 6 first: coverage, single values and regularity.
2. Resolve the Japanese flow with entry records. Public totals cannot do it.
3. Look for one case where capability is observed in levels before and after a restriction *ends*. The design result says this is the most informative setting.
4. Extend binding certificates to responses of .4 to .7 with the weighted norm on the larger box, then to lower limits.
5. Prove or refute that only one equilibrium has a stable rest point.
