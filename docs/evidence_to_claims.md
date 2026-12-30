# What supports each central conclusion

One record per conclusion of the [integrated paper](../manuscript/revised_paper.pdf) and its [supplement](../manuscript/revised_supplement.pdf). Game parameters are hypothetical throughout. No proof in its present form has had outside review. "Workers" are AI agents inside the project. What depends on what is in the [theorem map](theorem_map.md).

| Status | Meaning |
|---|---|
| **Established** | Proved in the stated model, or read directly from archived records |
| **Conditional** | True if the stated assumptions hold, and they cannot be checked here |
| **Bounded** | The records limit the quantity without fixing it |
| **Unidentified** | No available evidence informs it |

## The question

**When can use of a chokepoint create incentives that erode the controller's future leverage?** If the two restrictions do not interact: whenever the target's capability responds to restriction and play settles. If they interact: near zero response it depends on what the controller gains from its own restriction and what it loses at the margin to its rival's, pipeline damage included. Suppose the rival is hurt in turn. Then erosion is safe while the loss is at most 2.25 times the gain. A controller that loses much more can want a stronger target, and leverage can then rise in the response.

| Type of claim | Where | Not to be confused with |
|---|---|---|
| Written proof for all positive parameters | A, B and B2 | A result about the baseline, which has complementarity |
| Certified interior policies | 1 | Uniqueness of equilibrium. In general it is **false**: see A |
| Binding limits, by a proof repaired twice | 2 | A confirmed theorem. **Nobody outside the project has checked it** |
| One attracting rest state per certified policy | 5 | One rest state for the game |
| Comparative statics at the baseline or near zero response | 3, 4 and 4b | A law for all parameters |
| Measured or bounded records | 10 to 15 | A test or a calibration of the theory |

**What would identify the response:** capability in physical units, a restriction that changed for reasons unrelated to it, an untouched comparison target, and yearly readings good to about one point in a hundred. No record in hand meets any of the four in full.

**Withdrawn and unused:** the search for rest states through 32 equations. It left out the curvature of policies.

## Theory

### A. Without complementarity there is one equilibrium in continuous own-target strategies
- **Status:** established for all positive parameters and responses between zero and $k/a$, which is 1.25 at the baseline. For either sign, established where a printed constant is below one, as on $[-.7,.7]$ at the baseline with $q=0$.
- **Statement:** Theorem 1. A best response against all measurable deviations. Every path settles at one rest state.
- **Support:** [proof](uncoupled_theorem.md), [rational check of its constants](../certificates/verify_benchmark.py), [bounds](../outputs/scenario/uncoupled/contraction.csv).
- **Checked by:** the lead, an AI system, and two AI workers. One attacked it.
- **Against it:** the word *continuous* is needed. At the baseline with zero response a [second equilibrium](uncoupled_theorem.md#not-unique-among-all-strategies) exists for short decision periods, in which both refrain while no pipeline is in use and full values favour it. The rule printed until December 30, 2026 was [refuted](../outputs/scenario/review_corrections/restraint_failure.csv) by an outside AI. At positive responses there is a comparison of values along one path and no equilibrium claim.
- **Open:** other continuous strategies, for example ones that react to the rival's block.

### B. Without complementarity erosion is general where play settles
- **Status:** established for all positive parameters and responses of zero or more, in own-target equilibria whose paths settle.
- **Statement:** Theorem 2. A stronger response strictly lowers long-run leverage. If the compared range starts with an action below the limit, more than half of the loss, in logs, is the controller's own withdrawal. This half needs quadratic cost. While the action stays at the limit, that share is **zero**.
- **Support:** [proof](uncoupled_theorem.md), [the four cases](../outputs/scenario/uncoupled/comparisons.csv), [tests at random parameters](../tests/test_uncoupled.py).
- **Corrected:** an earlier version said "more than half" without the condition. That is false at the limit.
- **Against it:** for very large responses play need not settle, and then the comparison says nothing. An [example](../outputs/scenario/uncoupled/unsettled.csv) is printed.

### B2. The direction does not depend on the chosen functions, and the half does
- **Status:** established for gains and costs that are powers and growth functions that meet a printed condition.
- **Statement:** Theorem 3. The part of the loss that is the lower restriction is at least $\gamma/(\gamma+\varepsilon)$, one half in the baseline model and one third if marginal cost rises with the square of the restriction.
- **Support:** [proof and cases](uncoupled_theorem.md#theorem-3-other-growth-gain-and-cost-functions), [numbers](../outputs/scenario/uncoupled/functional_forms.csv), [rational example](../certificates/verify_benchmark.py), [tests at random parameters](../tests/test_publication_candidate.py).
- **Against it:** if growth has a ceiling the condition fails somewhere. In a printed example leverage rises by 3%. For convex growth the direction survives without the condition.
- **Checked by:** see the [response to the reviews](internal_review_response.md#later-checks).

### 1. Exact feedback equilibria exist for every response pair up to .7 in size
- **Status:** established, by computer-assisted proof.
- **Statement:** Theorem 5(a). Interior policies, on printed boxes, forming one analytic family.
- **Assumptions:** the registered law of motion and payoffs. States in the printed box.
- **Support:** [proof](feedback_certificates_review.md), [program](../certificates/verify_certificate.py), [second program](../certificates/verify_difference.py) by a worker, [139 cells](../certificates/response_square.json.gz), [connection](equilibrium_branch_review.md).
- **Against it:** an error in the written argument would not be caught by the program. An earlier version of the proof had a gap, now repaired.
- **Not claimed:** uniqueness, or equilibrium outside the boxes.

### 2. Equilibria exist in which a restriction sits at its upper limit
- **Status:** established, by computer-assisted proof.
- **Statement:** Theorem S1 in the supplement, at complementarity .4, for all pairs up to .2 in size and at listed pairs up to .4 from capability zero, and at .5 from .1.
- **Assumptions:** the printed box, equilibrium policies kept in their certified ranges, and the inequalities that the program checks on every subbox.
- **Support:** [theorem and proof](binding_action_theorem.md), [program](../certificates/verify_binding.py), [24 cases](../outputs/scenario/binding_actions/binding_certificates.csv).
- **Against it:** an AI referee outside the project found that the first proof assumed the global field it was meant to build. The rebuilt proof was then attacked by two workers. Both found the same circular order of steps and the same repair. No certificate changed. A third found that the printed conditions left out bounds on a ratio, which the program uses and four listed cases need. They are now stated. **This proof most needs an outside reader.** Nothing else in the paper uses it.
- **Open:** (.7, .7) from low capability, and lower limits.

### 3. At the baseline a stronger response by the target lowers long-run leverage against it
- **Statement:** Theorem 5(c) and (d).
- **Status:** established on the response square at the registered baseline. Numerical in 52 other cases.
- **Size:** .27 to .76 log points per unit of response for the U.S., .28 to .76 for China.
- **Support:** [signs](../outputs/scenario/rest_state/signs.csv), [program](../certificates/verify_rest.py), [second program](../outputs/scenario/independent_checks/second_verifier.csv), [other primitives](../outputs/scenario/parameter_directions/cases.csv).
- **Not only at the baseline:** near zero response the sign also holds if all twenty primitives move by up to 2.5%, or ten of them by 5%. [One program](../certificates/verify_region.py), not repeated.
- **Own response:** it lowers own long-run leverage too, on the whole square. The effect is small, at most .09.
- **The gap between the shares kept** is monotone in each response. The first program shows this for the ratio, the second for the ordinary difference as well.
- **Against it:** a general proof exists only without complementarity (B). With it the sign can turn (4b).

### 4. Near zero response the loss has a closed form
- **Status:** established. Exact equilibria exist near zero response under a stated bound on the interaction. Total −.489 for the U.S. and −.486 for China at the baseline.
- **Statement:** Theorem 4. Direct, reaction and restraint in advance. The controller's own withdrawal is 54% and 53% of the loss at the baseline.
- **Not a rule:** at complementarity .4 the withdrawal share is 49%.
- **Support:** [existence, formula and proof](weak_response_theorem.md), [parts](../outputs/scenario/weak_response/decomposition.csv).
- **Corrected:** the published formula left out the rival's reply to the controller's pipeline. At the baseline that term is −.000002. At other parameters it can turn the sign.

### 4b. The sign can turn when the restrictions interact
- **Status:** established near zero response by a formula, and on ranges of the response in three examples by computer-assisted proof, each time along one analytic family of equilibria.
- **Not unique (Theorem S3):** where the controller wants a stronger target, infinitely many smooth equilibria lie next to this family. This is proved for small responses, one responding target and no pipeline damage to the controller. With the damage of the certified examples it is shown numerically in one. Some have more long-run leverage and some less, so the model need not determine the sign there. At the baseline no smooth neighbour was found. Small jumps are not excluded, and at zero response they exist if a condition on rates holds.
- **Backward induction selects ours (Theorem S4):** proved for small responses in games with short periods and a distant last date, with one responding target and no pipeline damage to its controller. Numerically also up to .7 in all four examples and at the baseline. The end of the proof was rewritten on December 30, 2026, and only the lead has checked it. **Fragile:** it fails in continuous time, and a minute kink at the end, even a rounded one, can undo it. [Statement and table](weak_response_theorem.md#a-last-date-selects-this-family-theorem-s4), [values](../outputs/scenario/weak_response/last_date.csv).
- **Room for promoting trade also selects ours (Theorem S3(c)):** under the conditions of Theorem S3, and only among smooth equilibria. **Fragile:** strategies that jump defeat it, and in Example 3 promotion on more than five times the scale of a full restriction would be needed. [Values](../outputs/scenario/retaliation_reading/promotion.csv)
- **Another reading of retaliation (Corollary 2):** if it is the cost of departing from an answer in proportion, no reply changes and the sign rule keeps its form. The norm is assumed. The certificates do not cover it. [Statement](weak_response_theorem.md#another-reading-of-retaliation-corollary-2), [values](../outputs/scenario/retaliation_reading/readings.csv)
- **More on Theorem S3:** [statement and sizes](weak_response_theorem.md#other-equilibria-theorem-s3), [values](../outputs/scenario/weak_response/many_equilibria.csv).
- **Statement:** Corollary 1 and Theorem S2. (a) At the margin of the zero-response rest state the controller gains from a stronger target only if it loses more to its rival's restriction than it gains from its own. (b) If more restriction by the controller hurts the rival, erosion is safe while $d_iL_j+h_iu_j^2\le\frac94a_iL_i$. At the baseline the left side is .72 and .65 times $a_iL_i$. (d) Where leverage rises, the controller restricts more in the long run. Its rival does too if the controller bears no pipeline damage or the rival gains at the margin from the controller's restriction.
- **Certified on a range:** leverage *rises* with every response from 0 to .4, .3 and .7 in Examples 1, 2 and 4. In Example 4 it is then at least 10% higher. [28 cells](../certificates/stronger_response.json.gz), [program](../certificates/verify_ray.py).
- **Certified near zero:** three families, among them Example 3. In Example 1 the harm coefficient is only twice the gain. [Certificates](../certificates/reversal.json), [program](../certificates/verify_reversal.py), [table](../outputs/scenario/weak_response/turning.csv).
- **Against it:** the losses in these examples are 30 to 145 times the gains. In Example 3 the reversal does not last: by numerical solution leverage is below its starting level from a response of .3 on. Outside the conditions in (d) the rival can restrict less.
- **Corrected:** an earlier version read the baseline thresholds of 53 and 27 as "only extreme harm reverses the sign". Another said that the controller must lose more than twice what it gains, without counting pipeline damage. That is false: a reviewer found a reversal at .14.
- **Open:** a rule for responses that are not small, and a robust argument that selects one of the equilibria. [Numerical solutions along the family of Theorem 4](../outputs/scenario/weak_response/one_controller.csv) reach .7 in all four examples.

### 5. Each certified policy leads to one long-run state
- **Status:** established for starts in the printed box.
- **Support:** [argument](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square), [results](../outputs/scenario/rest_state/analysis.json).
- **Not claimed:** that other equilibria lead to the same state.

### 6. Eroding is not backfiring
- **Status:** established for a constant restriction.
- **Size:** adaptation undoes at most 53% of a marginal rise in long-run leverage at response .7. A reversal needs response times restriction above 1.20.
- **Support:** [proof](weak_response_theorem.md#when-does-a-restriction-backfire).
- **Against it:** the thresholds depend on the assumed exponential response.

## Identification

### 7. If policy reacts to capability, the raw relation is biased against finding adaptation
- **Status:** established in the model. Conditional for real data.
- **Assumptions:** the actor restricts less when the target is more capable.
- **Statement:** Proposition 9.
- **Size:** a raw slope of −4.9 to −5.6 when the true response is zero.
- **Support:** [proof](response_design_theorem.md), [simulation](../outputs/scenario/response_design/endogenous_bias.csv).
- **Against it:** an actor in a technology race may restrict more as its target grows. The bias could then go the other way.

### 8. Under bounded drift the possible responses form an exact interval
- **Status:** established.
- **Statement:** Proposition 7. A nonzero response, and with it its sign, is identified exactly when the capability index moves by more than the drift bound.
- **Support:** [proof](response_design_theorem.md), [examples](../outputs/scenario/response_design/drift_sets.csv).
- **Assumptions:** known capability, depreciation and restriction history. **None is observed today.**

### 9. Trade or sales alone do not identify the response
- **Status:** established.
- **Assumption:** demand, or another shifter, is unrestricted and not observed separately.
- **Support:** any response fits with a suitable demand path. [Argument](response_design_theorem.md).

## Evidence

### 10. The late-2025 fall in China's magnet share is not established
- **Status:** bounded.
- **Size:** 62 of 194 tonnes recorded as Japanese, 64% of the rise, would cancel it if Chinese-made. The fall is certain only if more than 132 t is matched to direct entries that were not Chinese-made.
- **Source:** Japanese export records and the UN files, released before the cutoff. U.S. import records by month come from an export of December 13, 2026. It carries no release date, so its agreement with the edition of October 11 is **not certified**.
- **Support:** [bounds](japan_attribution_review.md), [thresholds](../outputs/empirical/japan_attribution/thresholds.csv), [recalculation by a separate program](../certificates/verify_attribution.py).
- **Alternatives:** Japanese plants, a third country of dispatch, or coding. With shipping times of one and two months mixed, Japan's direct exports could cover the [whole flow](japan_exports_review.md#mixed-shipping-times). The records show no misdeclaration.
- **Corrected:** an earlier version used the least that came another way as if it were the most.
- **Depends on the window:** the months were chosen after the step was seen. Across [all 78 runs of months](attribution_windows_review.md#every-run-of-months) the share fell in 30 by mass, and the part of the Japanese gain that would undo it runs from 5% to 202%.
- **What does hold:** Chinese tonnage fell by 457 t between early 2024 and early 2026.

### 11. The recorded value of China's imports of chip-making machines rose through 2025
- **Status:** established for recorded value of the whole heading. Access to restricted tools, control and capability are unidentified.
- **Size:** total +3%. U.S. origin −35% in China's records and −48% in U.S. records.
- **Source:** UN Comtrade, HS 8486.20, editions released by the cutoff.
- **Support:** [review](equipment_trade_review.md), [changes](../outputs/empirical/equipment_trade/changes.csv).
- **Alternatives to a reading as intact access:** higher prices, stockpiling, older and used machines.

### 12. The fall in U.S. origin need not be a fall in U.S.-controlled supply
- **Status:** bounded, exploratory.
- **Size:** 61% of the added Malaysian value would cancel the fall in *dollars*. The fall in *share* needs 67%, because total imports grew. From 2021 it needs 130%, so that label alone cannot undo it.
- **Support:** [label check](../outputs/empirical/equipment_trade/label_check.csv).
- **Alternatives:** Malaysian or other foreign producers, or goods in transit. The maker is not observed.

### 13. The two chokepoints show the same gap
- **Status:** bounded, exploratory. The comparison was designed after the records had been read.
- **Statement:** Proposition 10. About two thirds of the rise under one other label, 64% for magnets and 67% for machines, would undo the fall in the restrictor's share.
- **Assumptions:** only that label is wrong, and only for the added flow.
- **Support:** [review](two_channels_review.md), [numbers](../outputs/empirical/two_channels/attribution.csv).
- **Against it:** a mass and a value are compared. The likeness of the two numbers has no known cause and should not be read as a law.

### 14. Both flows fit every response studied
- **Status:** established for the flow equation. The sizes are a scenario.
- **Statement:** Proposition 11. Telling −.7 from +.7 would need demand to within 2–3% for magnets and 12–21% for machines.
- **Assumptions:** hypothetical baseline, treated as known, which favors the data.
- **Support:** [demand paths](../outputs/scenario/flow_equivalence/demand_requirement.csv).
- **Not claimed:** any value of the response.

### 15. ASML kept less of its China sales than its peers in 2026
- **Status:** established for the periods read. Two peers rest on a transcription without originals.
- **Size:** sales −27% to −35%, against +13% to −5% for the four peers. China's share of revenue fell at all five firms.
- **Exception:** if every printed figure were off by a full unit, the ordering against Tokyo Electron in 2026 Q1 would not be certain. Its upper bound is 1.011.
- **Not identified:** how much of the fall is common to the industry, and any effect of licensing.
- **Support:** [contrasts](../outputs/empirical/equipment_peer_panel/contrasts.csv).
- **Against a stronger claim:** the wording "only ASML" fails in two other periods. A common fall with offsetting gains at the peers fits equally well.

## Unidentified

| Quantity | Why |
|---|---|
| The response, its sign and its size | No capability series, no outside change in restriction |
| Restriction intensity | Rules are dated. Applications and denials are not public |
| Capability in either channel | No qualified output over eligible demand |
| The 12 national service forecasts | All of the above |
| Which country has more leverage | No common unit |
