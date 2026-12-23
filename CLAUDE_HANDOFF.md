# Supervisor handoff: fourth iteration checkpoint, December 23, 2026

- Start: `85e906c0ce37446ff7e26631d6057ca515b9bd20`. Main is unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367`.
- Results commit: `a3785ed006c6aceb8243dfe29207f06ca907e3bf` on `claude/blissful-cray-x6rdin`. This handoff is a later commit.
- **State: checkpoint.** Targeted tests pass. The full host and container runs follow at the final release. Iteration 5 continues on the same branch.
- Third iteration: [archived handoff](docs/handoffs/2026-12-23-claude-9d97487.md). Its container replay matched 546 of 546 outputs.
- Codex's review of `78773f8` has not been received.

## Conclusions

1. **The binding theorem stands after repair.** Four weak proof steps were found and closed. No certificate depended on them.
2. **Binding equilibria now reach responses of .4 from capability zero and .5 from .1**, equal and unequal. The registered .7 with a binding limit remains open.
3. **On the whole response square, a stronger response by the target lowers long-run leverage against it.** Certified on all 139 cells, by .28 to .76 log points per unit.
4. **The retention tie is one increasing curve**, and each certified policy has one rest state that attracts its whole box.
5. **There is now a formula in the primitives.** More than half of what adaptation costs an actor in leverage is its own withdrawal.
6. **If policy reacts to capability, observed data are biased against finding adaptation.** This is the main new result on identification.

## 4A. Binding theorem

[Theorem, proof and review table](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/docs/binding_action_theorem.md) · [verifier](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/certificates/verify_binding.py) · [cases](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/outputs/scenario/binding_actions/binding_certificates.csv) · [refusals](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/outputs/scenario/binding_actions/search_log_wide.csv)

| Weak step | Repair |
|---|---|
| "Discounting dominates because bounds are finite." That does not follow | Time outside the core is bounded, so each value is a finite integral plus the known core value |
| r₀ + r₁ was assumed to rise inside the core. Re-entry was not excluded | Levels are built on the core plus the region outside it. Re-entry is excluded |
| Symmetry of mixed derivatives was used unproved | A linear equation for the difference |
| The verifier could have missed a corner of a region | It now covers the region by sub-boxes |

- **Certified** at complementarity .4: every pair in [−.2, .2]², (±.3, ±.3), (.4, .4), (.4, −.4) from capability 0, and (.5, .5) from .1. All 24 certificates pass the revised verifier.
- **A failure on the way.** The revised verifier first refused two older cells, because a new optional bound divided by a rate that can be zero. The bound is now dropped there.
- **Open:** (.7, .7) from low capability. The coefficient norm loses 23% to transport on that box, and rotating coordinates recovers about half. This is a limit of the method.
- **Lower limits:** none certified. Against a constant rival an actor never withdraws fully at these parameters. With a reacting rival this is not proved.

## 4B. Comparative statics

[Rest state and tie](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/docs/equilibrium_branch_review.md) · [exact verifier](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/certificates/verify_rest.py) · [signs](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/outputs/scenario/rest_state/signs.csv) · [formula](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/docs/weak_response_theorem.md) · [directions, written before the cases were computed](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/configs/claude_iteration4.yaml) · [52 cases](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/outputs/scenario/parameter_directions/cases.csv)

| At zero response, log points per unit | U.S. leverage | Chinese leverage |
|---|---:|---:|
| Direct | −.227 | −.227 |
| Reaction to the stronger target | −.196 | −.198 |
| Restraint in advance | −.066 | −.061 |
| **Total** | **−.489** | **−.486** |

- **What matters.** Benefit and cost enter as their ratio. Without complementarity, harm drops out. Discounting affects only restraint in advance.
- **Counterexample.** With complementarity .4, harm 5 and cost 1.5, restraint in advance is +.014. "Adaptation makes actors cautious" is therefore not a law. Total leverage still falls.
- **Backfire.** At response .7 and full restriction, adaptation undoes at most 53% of a marginal rise in long-run leverage and 32% in discounted leverage. A reversal needs βu above 1.20 and 1.51.
- **Robustness.** Seven registered claims held in all 52 cases. These are numerical and not certified.
- **Not settled:** whether a side's own adaptation lowers its own long-run leverage (certified on 60% of the square). Global uniqueness of the equilibrium.

## 4C. Identification

[Theorems and design](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/docs/response_design_theorem.md) · [outputs](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/outputs/scenario/response_design/designs.csv)

| Regime | What is identified |
|---|---|
| Known intensity, growth drifting within a band η | An exact interval. The sign exactly when the index moves by more than η |
| Interval-valued intensity | The sign from the *order* of intensities. Bounds on the size |
| Capability index without units | The sign, if nothing else drifts. Never the size |
| Policy reacts to capability | Nothing. The data trace the actor's own rule |
| Both sides have independent shocks | A naive slope is biased downward, so a positive one would be informative |
| Trade or sales only | Nothing, unless demand is known to about 12 log points |

- **Size of the bias:** −4.9 to −5.6 in the exact zero-response equilibrium, against a registered range of ±.7.
- **Earlier advice needs a caveat.** Ending a restriction is most informative only without drift. With drift, an unrestricted comparison target is needed.
- **Hidden assumption found in the third iteration's design:** that restriction changes for outside reasons. It is now stated.
- No response has been estimated.

## Audits and manuscript

- Original audit: 22 verified, 58 partial, 4 blocked, 1 not attempted. Unchanged. Revised gates unchanged. **0 of 12** national forecasts estimated.
- The [manuscript](https://github.com/Chawesome122/charlielyang/blob/a3785ed006c6aceb8243dfe29207f06ca907e3bf/manuscript/main.pdf) carries these results. The restructured paper is part of iteration 5.

## Tests

The new and changed tests pass: 8 binding, 48 on erosion, branch and formula, 14 on design, rest state and figures, 24 on reports and documents. The validator makes 15,950 checks. One fails, as before: the absent NBER original (R02). Not run yet for this checkpoint: the full pipeline and the container.

## Next

Iteration 5: evidence sprint, feasibility decision, revised paper and review packet.
