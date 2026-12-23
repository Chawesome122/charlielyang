# What supports each central conclusion

One record per conclusion of the [integrated paper](../manuscript/revised_paper.pdf). Game parameters are hypothetical throughout. No proof has had outside review.

| Status | Meaning |
|---|---|
| **Established** | Proved in the stated model, or read directly from archived records |
| **Conditional** | True if the stated assumptions hold, and they cannot be checked here |
| **Bounded** | The records limit the quantity without fixing it |
| **Unidentified** | No available evidence informs it |

## Theory

### 1. Exact feedback equilibria exist for every response pair up to .7 in size
- **Status:** established, by computer-assisted proof.
- **Statement:** Theorem 1. Interior policies, on printed boxes, forming one analytic family.
- **Assumptions:** the registered law of motion and payoffs. States in the printed box.
- **Support:** [proof](feedback_certificates_review.md), [program](../certificates/verify_certificate.py), [139 cells](../certificates/response_square.json.gz), [connection](equilibrium_branch_review.md).
- **Against it:** an error in the written argument would not be caught by the program. An earlier version of the proof had a gap, now repaired.
- **Not claimed:** uniqueness, or equilibrium outside the boxes.

### 2. Equilibria exist in which a restriction sits at its upper limit
- **Status:** established, by computer-assisted proof.
- **Statement:** Theorem 3, at complementarity .4 and responses up to .4 from capability zero, .5 from .1.
- **Assumptions:** the printed box, equilibrium policies kept in their certified ranges, and the inequalities that the program checks on every subbox.
- **Support:** [theorem and proof](binding_action_theorem.md), [program](../certificates/verify_binding.py), [24 cases](../outputs/scenario/binding_actions/binding_certificates.csv).
- **Against it:** an independent AI referee found that the earlier proof assumed the global field it was meant to build. The proof was rebuilt from a closed system of equations on December 23, 2026. The referee has not seen the new version. **This proof most needs an outside reader.**
- **Open:** (.7, .7) from low capability, and lower limits.

### 3. A stronger response by the target lowers long-run leverage against it
- **Status:** established on the response square at the registered baseline. Numerical in 52 other cases.
- **Size:** .27 to .76 log points per unit of response for the U.S., .28 to .76 for China.
- **Support:** [signs](../outputs/scenario/rest_state/signs.csv), [program](../certificates/verify_rest.py), [other primitives](../outputs/scenario/parameter_directions/cases.csv).
- **Against it:** no general proof. An effect of the opposite sign at other primitives is not excluded.

### 4. More than half of that loss is the restrictor's own withdrawal
- **Status:** established to first order at zero response. 54% for the U.S. and 53% for China at the baseline.
- **Assumptions:** interior actions near zero response.
- **Support:** [formula and proof](weak_response_theorem.md), [parts](../outputs/scenario/weak_response/decomposition.csv).
- **Counterexample to a stronger claim:** restraint in advance can turn positive, at complementarity .4, harm 5 and cost 1.5.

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
- **Size:** a raw slope of −4.9 to −5.6 when the true response is zero.
- **Support:** [theorem](response_design_theorem.md), [simulation](../outputs/scenario/response_design/endogenous_bias.csv).
- **Against it:** an actor in a technology race may restrict more as its target grows. The bias could then go the other way.

### 8. Under bounded drift the possible responses form an exact interval
- **Status:** established.
- **Statement:** Theorem 7. The sign is identified exactly when the capability index moves by more than the drift bound.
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
- **Source:** U.S. import records by month, Japanese export records. Released before the cutoff.
- **Support:** [bounds](japan_attribution_review.md), [thresholds](../outputs/empirical/japan_attribution/thresholds.csv).
- **Alternatives:** Japanese plants, a third country of dispatch, or coding. With shipping times of one and two months mixed, Japan's direct exports could cover the [whole flow](japan_exports_review.md#mixed-shipping-times). The records show no misdeclaration.
- **Corrected:** an earlier version used the least that came another way as if it were the most.
- **What does hold:** Chinese tonnage fell by 457 t between early 2024 and early 2026.

### 11. The recorded value of China's imports of chip-making machines rose through 2025
- **Status:** established for recorded value of the whole heading. Access to restricted tools, control and capability are unidentified.
- **Size:** total +3%. U.S. origin −35% in China's records and −48% in U.S. records.
- **Source:** UN Comtrade, HS 8486.20, editions released by the cutoff.
- **Support:** [review](equipment_trade_review.md), [changes](../outputs/empirical/equipment_trade/changes.csv).
- **Alternatives to a reading as intact access:** higher prices, stockpiling, older and used machines.

### 12. The fall in U.S. origin need not be a fall in U.S.-controlled supply
- **Status:** bounded, exploratory.
- **Size:** 61% of the added Malaysian value would cancel it.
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
