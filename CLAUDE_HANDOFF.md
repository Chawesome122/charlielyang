# Supervisor handoff: corrections after the referee report, December 23, 2026

| | |
|---|---|
| Branch | `claude/blissful-cray-x6rdin` |
| Started from | `ff8ed27cf7733b246ac4cc5f591ae36253464144` (integrated results `d97f47985c44c071b68013c2b520012281f807c4`) |
| Results commit | `23490a9e6fa43af4dacba3821b93bb922d38955e`. This handoff is a later commit |
| Main | Unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367` |
| Report answered | The AI referee's review of `78773f82166dc0014a7d6a04828b15a09fddcb2f`. **It has not seen this version** |

Nothing was merged, submitted or sent to anyone. Item-by-item answers: [response to the referee](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/RESPONSE_TO_REFEREE.md). Next review: [checklist](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/docs/codex_verification_checklist.md). Previous handoff: [integrated paper](docs/handoffs/2026-12-23-claude-d97f479.md).

## Conclusions on the proofs

- **Binding limits: rebuilt, not withdrawn.** The policy field is now one Lipschitz solution of a closed system, built downward level by level. Which limits bind is read off afterwards. So simultaneous switches, tangent surfaces, corners and box faces need no separate gluing. [Full proof](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/docs/binding_action_theorem.md#proof), also Appendix C of the paper.
- **Its conditions are checked exactly for all 24 cases.** The horizon is recomputed for each: 11 to 149 model years. The proof steps themselves are a written argument that **only the author has checked**.
- **Interior result: unchanged.** All 139 cells stand, and so does the example with lower retained leverage and a higher payoff.
- **Rest states: the 32-equation search is withdrawn,** with its 4 to 15 roots and every claim on stability or multiplicity. The omitted term lies in [.0101908, .0102791] in our own calculation.
- **The separate verifier stands after rederivation.** Each certified policy has one attracting rest state. This says nothing about other equilibria. Printed ranges are now rounded outward.

## Corrected empirical results

**Magnets**

- The bound was reversed. The fall in China's share is secure only if **more than 132 t** match direct shipments that were not Chinese-made. The 61.7 t (64%) and 201 t (71%) thresholds stand.
- Mixed lags of one and two months cover the whole late-2025 line. "Timing cannot explain it" is withdrawn. Feasible allocations show no actual route.
- At grade UH, 2026 Q1 needs **8.1 t** of dysprosium oxide. Lynas's combined Dy and Tb output was 8 t, and 6 t if 75% is available in proportion.

**Equipment**

| China's share of revenue | ASML | Applied | Lam | KLA | Tokyo Electron |
|---|---:|---:|---:|---:|---:|
| 2025 H1 | 26.5–27.5% | 30.0% | 33.4% | 28.1% | 36.2–36.3% |
| 2026 H1 | 15.9–17.0% | 27.0% | 29.6% | 25.3% | 28.6–28.7% |

- The registered rule on sales gives the same label and was not refitted.
- Comparing suppliers shows relative performance only: ASML kept .58 to .77 as much as each peer. All of its fall could be common to the industry.
- Withdrawn: that foreign access did not shrink, and any reading as a licensing effect. The 61% (dollars) and 67% (share) stay separate.

## What the paper now claims

[Integrated paper](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/manuscript/revised_paper.pdf), 21 pages. Theory stays central, and the cases show relevance and limits.

1. Interior equilibria exist for every response pair in [−.7, .7]², at hypothetical parameters.
2. Equilibria with an upper limit binding exist in the certified cases. This rests on the new proof.
3. A stronger response lowers long-run leverage against that target on the whole square.
4. When policy reacts to capability, a naive slope is biased against finding adaptation. This is a result inside the model and no measured bias.
5. Origin records cannot tell whether controlled supply fell, for either chokepoint.

**Literature.** We read Bai, Jin and Lu (2023 version), Bressan and Priuli, and Bressan and Nguyen. Policy that shapes foreign technology is credited to the first. Our zero-response game is linear-quadratic, so the last is the closest precedent. **Not read:** the 2024 and journal versions of Bai, Jin and Lu (the sites refuse access), and Zou, Poncin and Bertinelli with the dissertation (the site's certificate could not be verified). [Comparison](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/docs/literature_comparison.md)

## Audits

| | Before | Now |
|---|---|---|
| Original audit: verified / partial / blocked / not attempted | 22 / 58 / 4 / 1 | **20 / 60 / 4 / 1** |
| 14-17, honest labelling of existence and multiplicity | Verified | **Partial** |
| T15, every exhibit from a clean container | Verified | **Partial**, true in full of an earlier release only |
| Revised gates verified within scope | 7 of 10 | 7 of 10. R5 no longer counts the binding proof |
| National magnet forecast cells | 0 of 12 | 0 of 12 |

## Tests and replay

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 125 | 125 |
| Tests passed / failed | 862 / 0 | 862 / 0 |
| Validation checks / failed | 15,972 / 1 | 15,972 / 1 |

- **Neither run is a full pass.** The original NBER PDF (R02) is still absent.
- **Outputs:** all 586 compared files are byte-identical. In a wider comparison of 695 files, 10 differ, only in run times or the Python version.
- **Claims:** all 164 match between the two runs. The container's own check against the committed claims file did not pass, because that file held one outdated digest. Both runs regenerated it.
- **Both runs used commit `a8442c449e4913ab5e70f5763372902a28db9353`.** Later commits add only their outputs, records and this handoff.
- **What tests show:** code, printed numbers and the listed assumptions. They do not check the written proof.
- **Not run:** the large grid games were audited again and not solved again. No second machine.
- Records: [validation](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/outputs/diagnostics/claude_referee_validation.json) · [container report](https://github.com/Chawesome122/charlielyang/blob/23490a9e6fa43af4dacba3821b93bb922d38955e/outputs/diagnostics/claude_referee_container_replay.json)

## Limits

- All game parameters are hypothetical. Nothing here tests or calibrates the theory.
- The changed proofs, the added lag certificates and the corrected tables have had no independent review.
- Applied Materials and Lam figures were transcribed without original bytes.
- The Australian forecast is still locked and unevaluated.

## Questions for a specialist, in order

1. **Differential games:** is the level-by-level construction in Steps 2, 3 and 8 sound at corners and box faces? Does Step 5 prove that the characteristics project invertibly?
2. **Differential games:** can other equilibria exist near or far from the certified ones? One-state games can have infinitely many.
3. **Economics:** how would the restraint result change under commitment, or with prices and welfare as in Bai, Jin and Lu?
4. **Trade data:** which entry records could name the manufacturer behind the Japanese and Malaysian labels?
