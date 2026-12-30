# Response to the independent AI referee

> **Superseded on December 30, 2026.** The present response covers the review of December 28, 2026. Kept as it was, with links adjusted.

Dated December 23, 2026. The report covers commit `78773f8`. **It does not cover this version.** The referee has not seen any change below. "Codex" in this project is an AI system, so none of this is a specialist review.

*Added December 26, 2026.* The paper was rewritten since. Its Appendix C is now Supplement S3, its Section 3 on the literature is Section 2, and the binding theorem is Theorem S1. Two texts listed below as unread have since been read. The current record is the [response to the later reviews](../internal_review_response.md) and the [literature comparison](../literature_comparison.md).

| Severity | Finding | Status now |
|---|---|---|
| Critical | 1. The binding-limit proof assumed the global field it was building | **Corrected by a new proof.** Needs outside review |
| Major | 2. Step 6 of that proof used a wrong bound | Fixed before this pass, and again in the new proof |
| Minor | 3. Symbol of the interior system stated for zero complementarity only | Corrected |
| Major | 4. The 32-equation rest-state system leaves out policy curvature | **Withdrawn** |
| Suggestion | 5. A contraction proof for the rest state | A separate proof was already in place. Both now reported |
| Major | 6. "Only when" and one-intensity statements too broad | Narrowed |
| Minor | 7. Inward rounding in two tables | Corrected and tested |
| Major | 8. Equipment: sales or share | Both reported. Rule not refitted |
| Major | 9. Equipment: "common shock" claim | **Withdrawn** |
| Major | 10. Equipment provenance flags | Corrected |
| Minor | 11. Peer rounding, contrast count, nearest gap | Corrected |
| Major | 12. Magnets: a bound used in the wrong direction | **Corrected** |
| Major | 13. Magnets: mixed shipping times | **Corrected.** Earlier exclusion withdrawn |
| Major | 14. Lynas feed screen | **Corrected** quarter by quarter |
| Minor | 15. Routes, clocks and labels | Corrected |
| Minor | 16. Australian calibration wording and forecast lock | Corrected |
| Major | 17. Release scope and resumed runs | Obsolete for this release. Resume check tightened |
| Audit | 18. Items 14-17 and T15 | **Lowered to partial** |
| Supervisor | 19. Position in the literature | Rewritten after reading three of the papers. Two texts still open |

## Theory

### 1. Critical: global construction for binding limits

- **Finding accepted.** Regions were defined by hitting times of a field whose existence was the thing to prove. "The angle does not matter" was no argument for simultaneous switches.
- **Change.** Outside the core the policies now solve a closed system that contains no derivative of the rival's policy, equation (C). Its solution is built first, as one Lipschitz function. Which limits bind is read off afterwards. [Theorem and proof](../binding_action_theorem.md#theorem), and Appendix C of the [paper](../../manuscript/revised_paper.pdf).

| What was asked for | Where |
|---|---|
| Local construction and uniqueness | Step 3: contraction for one step down in $r_1+r_2$ |
| Coverage, no gaps or overlaps | Step 3: the field is one function from the start |
| Single and simultaneous switches, tangent surfaces, corners | Steps 2 and 4: entry times are Lipschitz without any assumption on the two normals. The entry point alone decides the order |
| Faces of the box | Steps 1 to 3 on convex slices, with invariance from (H1) |
| Projection invertible | Step 5: from the Lipschitz solution, not assumed |
| Gradient continuity and jumps | Step 5: rank-one Hessian jump, derived from (C) alone |
| Global field before hitting times | Steps 1 to 3 and 8 |
| Horizon per case | 11 to 149 model years. The referee also found 149 |
| All measurable deviations | Step 9 |

- **Evidence.** [Verifier](../../certificates/verify_binding.py): all 24 certificates pass, with one added check that the limited player's index is covered. [Backward-field cross-check](../../outputs/scenario/binding_actions/field_crosscheck.csv) on six cases found no violation. Tests: `tests/test_binding_actions.py`.
- **Not verified by any program:** Steps 0 to 9. **This needs a specialist more than anything else here.** No parameter range was added.

### 2. Major: derivative under an infinite horizon

Fixed in commit `a3785ed` by our own review, after the reviewed version and before this pass. Values are now an integral over one fixed finite horizon plus the core value. No infinite-horizon integral and no switching time is differentiated (Step 6).

### 3. Minor: symbol

The quadratic with the complementarity terms now stands in the [note](../binding_action_theorem.md#the-interior-symbol). Test: `test_symbol_of_the_interior_system`.

### 4. Major: closed rest-state system

- **Reproduced independently.** The missing term lies in [.0101908, .0102791]. The referee had [.0101904, .0102796]. It changes 15 or 16 of the 20 second-order equations at four response pairs and none at zero. [Program](../../certificates/verify_curvature.py) · [Table](../../outputs/scenario/feedback_certificates/omitted_curvature.csv)
- **Withdrawn.** The 32-equation search, its 4 to 15 roots, and every statement on stability or multiplicity drawn from it. The files stay, [listed as superseded](../../outputs/scenario/feedback_certificates/superseded.json). No claim, table or script reads them. Test: `test_no_current_result_uses_the_withdrawn_search`.
- **Kept, because it never used that system.** One attracting rest state per certified policy and the signs on all 139 cells. We reran the verifier and re-derived its argument, including why results on neighbouring cells describe one function. [Argument](../equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square)
- **Not covered by the referee.** The signs on all 139 cells came later, in `a3785ed`.
- **Also kept.** Lower retention can go with higher payoff. The referee confirmed that example.

### 5. Suggestion: second contraction bound

We reran the referee's calculation: row sum .5844, rate at most −.07. It agrees with ours, which uses another set and norm. Both are described in the note.

### 6. Major: overgeneralized economic statements

- "Only when" is gone from the [erosion note](../leverage_erosion_theorem.md). The direction can change away from the free rest point.
- One intensity fails to identify the response only if it is constant, set from outside, with a settled pipeline and unknown growth.
- Withdrawal is the largest part in 25 of 50 cases and catch-up in the other 25. Adaptation is the smallest in all 50.
- The bias under reacting policy is labelled as a model result at hypothetical parameters. Proposition 11 now states that demand is unrestricted and unobserved.

### 7. Minor: outward rounding

The certificate table, the 50 decomposition rows and the long-run ranges are rounded outward by script. The long-run ranges widen slightly, for example to −.76 to −.27. Tests in `tests/test_referee_corrections.py` recompute each one, including $\ln(8/15)$.

## Equipment

### 8. Major: which quantity

The registered text named both a share and sums. We applied the rule to sales and keep its label. China's share of revenue is now printed beside it.

| China's share of revenue | ASML | Applied | Lam | KLA | Tokyo Electron |
|---|---:|---:|---:|---:|---:|
| 2025 H1 | 26.5–27.5% | 30.0% | 33.4% | 28.1% | 36.2–36.3% |
| 2026 H1 | 15.9–17.0% | 27.0% | 29.6% | 25.3% | 28.6–28.7% |

[Shares](../../outputs/empirical/equipment_peer_panel/revenue_shares.csv) · [Note](../equipment_peer_panel_review.md). The six missing contrasts are filled in a [separate extension](../../outputs/empirical/equipment_peer_panel/extension_contrasts.csv) from the referee's readings.

### 9. Major: common factor

Withdrawn: "a common shock cannot explain it" and "own factor". Ratios give relative retention only, .58 to .77. With $G=.70$ all of ASML's fall is common. No licensing effect is identified. [Map](../identification_map_review.md#what-comparing-suppliers-can-and-cannot-show)

The statement that foreign access did not shrink is also withdrawn. Recorded value of the whole heading rose. The 61% (dollars) and 67% (share) are kept apart.

### 10. Major: provenance

First extraction, original bytes in Git, and what one run read again are now three separate records. Applied Materials and Lam stay marked as transcribed without original bytes. The referee's agreement with rendered pages is recorded as that. Filing dates are filled in.

### 11. Minor items

All firms are widened by a full unit. The label survives. One ratio, to Tokyo Electron in 2026 Q1, reaches 1.011. ASML inputs are no longer rounded first. Three registered secondary contrasts, not four.

## Magnets

### 12. Major: reversed bound

The unmatched mass was a least value and had been read as a most. The fall in China's share is secure only if **more than 132.1 t** is matched to direct shipments that were not Chinese-made. The 62 t, 64% and 67% are unchanged. [Note](../japan_attribution_review.md) · [Code](../../src/weaponized/rare_earths/japan_attribution.py)

### 13. Major: mixed shipping times

- Both counterexamples are reproduced by our own exact program: 193,832 kg from June–November exports, and the whole heading in every month of 2025 with at least 92.9 t through Canada or Mexico.
- "Shipping time is ruled out" is withdrawn. Only a single common lag is.
- **Added:** exact certificates for the 10 of 12 mass-and-value cases that are infeasible. The referee's run was numerical.
- A feasible allocation is arithmetic and shows no route. [Section](../japan_exports_review.md#mixed-shipping-times)

### 14. Major: Lynas

At grade UH the first quarter of 2026 needs 8.1 t of dysprosium oxide. Output was 8 t of combined Dy and Tb, and three quarters of it is 6 t. The pooled half year hid this. The 75% covers all heavy oxides together, so applying it to Dy and Tb is an assumption. Needed opening stock is 2.1 to 16.8 t by lead time and loss. [Balance](../japan_mechanism_review.md#feed-requirement-by-grade)

### 15. Minor: routes and clocks

"Other Asia, not elsewhere specified" is named as the proxy for Taiwan. Vietnam's small direct exports in 2023 were already shown. Monthly U.S. weights stay retrospective, with none admitted as historical vintages.

## Australia, release and audits

### 16. Calibration and lock

Weak calibration needs a zero intercept and a unit slope together. The ranges leave out refitting. The locked file is unchanged and its digest is now [pinned in a test](../../tests/test_referee_corrections.py), apart from the script that made it.

### 17. Release scope

- The missing offline replay was completed for later releases. This release has its own [record](../../outputs/diagnostics/claude_referee_validation.json).
- A resumed run now also requires data, metadata and outputs to be untouched since the last finished step.
- **Still open:** the R02 original. Validation therefore reports one failure.

### 18. Audits

| | Before | Now |
|---|---|---|
| 14-17, existence and multiplicity labelled honestly | Verified | **Partial**, until someone else reads the corrected proofs |
| T15, every exhibit from a clean container | Verified | **Partial.** Holds in full for an earlier release only |
| All 85 criteria: verified / partial / blocked / not attempted | 22 / 58 / 4 / 1 | **20 / 60 / 4 / 1** |

Revised gate R5 no longer counts the binding-limit proof. National forecast cells stay at 0 of 12.

### 19. Literature

This was the supervisor's request and not a referee finding.

- **Read:** Bai, Jin and Lu in the September 2023 working paper, Bressan and Priuli in the 2005 preprint, Bressan and Nguyen in the 2016 preprint. Proofs were not checked.
- **Not read:** the July 2024 and journal versions of Bai, Jin and Lu, because both sites answer 403. Zou, Poncin and Bertinelli and the related dissertation, because the repository's certificate could not be verified here.
- **Changed.** That policy can shape foreign technology is credited to Bai, Jin and Lu, as is the comparison of Ramsey and Markov policy. Our game at zero response is linear-quadratic, so Bressan and Nguyen's one-state stability question is the closest precedent. One-state games can have infinitely many equilibria, which is why we claim no count. The heading "What appears to be new" is gone.
- [Comparison](../literature_comparison.md) · [Source record](../../metadata/theory_literature_sources.json) · Section 3 of the [paper](../../manuscript/revised_paper.pdf)

## Tests and replay of this release

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 125 | 125 |
| Tests passed / failed | 862 / 0 | 862 / 0 |
| Validation checks / failed | 15,972 / 1 | 15,972 / 1 |

All 586 compared outputs and all 164 regenerated claims match between the two. *Added December 26, 2026:* the container's own comparison with the **committed** claims file failed in that release, because commit `a8442c4` held an outdated digest for `metadata/empirical_state_bridge.csv`. The referee found it. The record said so and this page did not. The one failure is the absent R02 original, so neither run is a full pass. Tests check code, numbers and the listed assumptions. They do not check the written proof.

## Still needs independent review

1. Steps 0 to 9 of the binding proof.
2. The rederived argument for rest states and the signs on all 139 cells.
3. The lag certificates and the quarterly feed balance.

[Checklist for the next AI review](../codex_verification_checklist.md)
