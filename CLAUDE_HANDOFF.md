# Supervisor handoff: overnight work, iterations 3 to 5, December 23, 2026

- Start: `78773f82166dc0014a7d6a04828b15a09fddcb2f`. Main is unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367`.
- Results commit: `cba99e52892ae13cb2f34994eef6474daee775d0` on `claude/blissful-cray-x6rdin`. This handoff is a later commit. Links are pinned to the results commit.
- **State: complete.** Every stage was worked through. Cases that stay open are listed.** Nothing was merged, force-pushed, submitted or sent to anyone.
- Codex's review of `78773f8` has not been received.

| Iteration | Results commit | State | Handoff |
|---|---|---|---|
| 3 · Peers, binding limits, one branch | `9d97487` | Complete. Container matched 546 of 546 outputs | [Archive](docs/handoffs/2026-12-23-claude-9d97487.md) |
| 4 · Theory and identification | `a3785ed` | Complete, with open cases listed below | [Archive](docs/handoffs/2026-12-23-claude-a3785ed.md) |
| 5 · Evidence, feasibility, paper | `f7e19d1` | Complete, with blocked sources listed below | [Checkpoint](docs/handoffs/2026-12-23-claude-f7e19d1.md) |

## Conclusions

1. **The original full-scope paper cannot be finished with public evidence.** Its central quantities sit in private records. More desk research will not change that.
2. **A narrower paper can be finished, and is drafted.** [14 pages with proofs](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/manuscript/revised_paper.pdf). It asks when a restriction erodes its own leverage, and what data could show it.
3. **Main result.** In every certified interior equilibrium, a stronger response by the target lowers long-run leverage against it. To first order, more than half of that loss is the restrictor's own withdrawal.
4. **Main identification result.** If policy reacts to capability, observed data are biased against finding adaptation. A naive slope is about −5 when the true response is zero.
5. **Main empirical result.** In both channels, visible diversification rests on one origin label. About three fifths of its rise would undo the shift. Public records do not show who controls the maker.
6. **The binding proof had four weak steps.** All are repaired. It still needs an outside reader more than anything else here.

**Decision for you:** one paper or two. I recommend two, theory first. [Reasons and trade-off](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/publication_path_assessment.md)

## Iteration 4: theory

### Binding limits, [theorem and proof](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/binding_action_theorem.md)

**Setting.** ṙᵢ = gᵢ(1−rᵢ)exp(βᵢsᵢ) − δᵢrᵢ, ṡᵢ = κᵢ(uᵢ−sᵢ), actions in [0, 1]. Parameters are hypothetical.

**Theorem.** Start from an analytic solution without limits near an invariant box. Its core is where both actions are at most one. Assume actions are positive and fall where they reach one, r₀ + r₁ rises outside the core, multipliers fall along the constructed flow, and the derivatives in use stay bounded backward in time. Then the constructed policies are Lipschitz, values are C¹, and the policies are an equilibrium against every measurable deviation from every start in the box.

| Weak step found | Repair |
|---|---|
| "Discounting dominates because bounds are finite", which does not follow | Time outside the core is bounded, so each value is a finite integral plus the known core value |
| r₀ + r₁ was assumed to rise inside the core, and re-entry was not excluded | Levels are built on the core plus the region outside it, and re-entry is excluded |
| Mixed derivatives were assumed symmetric | A linear equation for their difference |
| The program could have missed a corner | It covers the region by sub-boxes |

- **Certified at complementarity .4:** every response pair in [−.2, .2]², (±.3, ±.3), (.4, .4) and (.4, −.4) from capability zero, and (.5, .5) from .1. [24 cases](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/outputs/scenario/binding_actions/binding_certificates.csv)
- **Refused:** (.6, .6), (.7, 0), (0, .7), (.7, .7). **The registered .7 with a binding limit stays open.** The norm loses 23% to transport there. This says nothing about existence. [Log](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/outputs/scenario/binding_actions/search_log_wide.csv)
- **Lower limits:** none certified.
- **A failure on the way.** The revised program first refused two older cells, because an optional bound divided by a rate that can be zero. The bound is now dropped there, and all 24 pass.

### Comparative statics, [formula](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/weak_response_theorem.md) and [signs](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square)

- **One rest state.** On all 139 cells the certified policy has one rest state in its box and every path from the box reaches it. This is not uniqueness of equilibrium.
- **Signs on the whole square.** Per unit of response, long-run leverage falls by .28 to .76 log points for the U.S. and .29 to .75 for China. The share kept falls too.
- **The tie is one increasing curve.** At most one U.S. response gives equal shares for each Chinese response.

| First-order effect, log points per unit | U.S. | China |
|---|---:|---:|
| Direct | −.227 | −.227 |
| Reaction to a stronger target | −.196 | −.198 |
| Restraint in advance | −.066 | −.061 |
| **Total** | **−.489** | **−.486** |

- **Counterexample.** Restraint in advance turns positive (+.014) at complementarity .4, harm 5 and cost 1.5. Total leverage still falls.
- **Backfire.** At response .7 adaptation undoes at most 53% of a marginal rise in long-run leverage and 32% in discounted leverage. A reversal needs βu above 1.20 and 1.51.
- **Other primitives.** All seven registered claims held in [52 numerical cases](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/outputs/scenario/parameter_directions/cases.csv).
- **Open:** global uniqueness, and the effect of a side's own response on its own long-run leverage on 40% of the square.

### Identification, [theorems and design](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/response_design_theorem.md)

| What is observed | What is identified |
|---|---|
| Known intensity, growth drifting within a band η | An exact interval. The sign exactly when the capability index moves by more than η |
| Intensity known up to an interval | The sign, from the order of intensities |
| An index without units | The sign if nothing drifts. Never the size |
| Policy that reacts to capability | Nothing. The data trace the restrictor's own rule |
| Trade or sales only | Nothing |

- **Correction to iteration 3.** Ending a restriction is the best test only without drift. With drift an untouched comparison target is needed. Tolerable noise then rises from .002 to .015.

## Iteration 5: evidence and paper

- **[Machines to China](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/equipment_trade_review.md), HS 8486.20.** The rule was written before the files were requested, but it is committed together with the results.

| China's recorded imports | 2024 | 2025 | Change |
|---|---:|---:|---:|
| All origins | $33.5bn | $34.7bn | +3% |
| U.S. origin | $3.2bn | $2.1bn | −35% (−48% in U.S. records) |
| Malaysian origin | $1.6bn | $3.4bn | +113% |

- **What it means.** The rule gives `origin_specific`. If 61% of the Malaysian rise came from U.S.-controlled producers, U.S.-controlled supply did not fall. That part is exploratory.
- **Four-peer contrast checked again.** It stands. "ASML fell most" is robust. "Only ASML fell" is not.
- **Magnets.** Robust to any treatment of Japan: Chinese tonnage fell 457 t between early 2024 and early 2026. Not robust: the late-2025 fall in share, which 62 t would cancel.
- **[Schedule risk](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/schedule_risk_review.md).** 26% to 33% of due Australian projects were reported complete. A plan needing two average projects both complete holds with probability at most 33%, whatever their dependence. These are administrative labels.
- **[Closure table](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/evidence_closure_table.md)** for AR-03, 04, 05, 08, 09 and 11, ranked by what each unlocks.
- **[Literature](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/literature_comparison.md).** Based on abstracts and search summaries, except R02. No priority is claimed. Two close papers are unread.
- **Not attempted again:** Applied Materials, Lam, SEC, NBER, the 2023 Australian workbook, and Chinese, Vietnamese and Taiwanese customs. No new official route was found.
- **Paper package.** [One record per claim](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/evidence_to_claims.md) and a [review packet](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/docs/independent_review_packet.md). The [98-page manuscript](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/manuscript/main.pdf) stays as the full record.

## Validation

[Record](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/outputs/diagnostics/claude_iteration5_validation.json) · [container report](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/outputs/diagnostics/claude_iteration5_container_replay.json) · [host logs](https://github.com/Chawesome122/charlielyang/blob/cba99e52892ae13cb2f34994eef6474daee775d0/outputs/diagnostics/replication_logs)

| Code commit `f7e19d1` | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 123 | 123 |
| Tests passed / failed | 797 / 0 | 797 / 0 |
| Validation checks | 15,958 | 15,958 |
| Failed checks | 1 | 1 |

- **The one failure is known.** The original NBER PDF (R02) is absent, so neither run is a full pass. It was not retried.
- **Outputs:** all 571 registered files are byte-identical and all 159 claims match. In a wider comparison of 677 files, 10 differ, only in run times or the Python version.
- **Both papers** have identical text on the two systems and different PDF bytes.
- **Nothing was lost.** Every file tracked at `4abbae7`, `e18b50c` and `78773f8` is still tracked. `configs/game.yaml` and the locked Australian predictions have their pinned hashes.
- **Not run:** the large grid games were re-audited and not solved again. No second machine and no specialist review.

## Audits

- **Original:** 22 verified, 58 partial, 4 blocked, 1 not attempted. Unchanged. **National forecasts: 0 of 12.**
- **Revised gates:** R1 to R7 verified within scope, R0 and R8 partial, R9 external. Unchanged. Only evidence text was added.

| Gate | Still needed |
|---|---|
| R0 | R02 original, two suppliers' originals, some historical file versions |
| R8 | Four papers read in full, an author's decision on scope and venue, a final edit |
| R9 | Two specialists and a run on a second machine |

## Only you can do these, most valuable first

1. **Find a differential-games reader** for the binding theorem, Steps 4 to 7 (AR-07).
2. **Decide: one paper or two.**
3. **Get entry records** with manufacturer for Japanese-origin magnets and Malaysian-origin machines (AR-11).
4. **Allow `arxiv.org` and `conference.nber.org`,** or have someone read the four papers (AR-12).
5. **Save the 2023 Australian workbook** from a browser (AR-08), then the supplier filings (AR-09) and the NBER file (AR-10).

Private and unavailable to an individual: matched magnet lots, licence outcomes, qualified chip output. [Details](ACTION_REQUIRED.md)

## For the next cycle

> 1. Send the review packet to one differential-games specialist. Do no further certificate work until they report.
> 2. Read the four papers and rewrite the related-work section.
> 3. Decide on two papers. If yes, cut the evidence section of the theory paper to one page and start the measurement paper only if entry records arrive.
> 4. Add Codex's findings on `78773f8`, starting with the proof of Theorem 1.
> 5. Leave the original full-scope plan paused until an industry or agency partner exists.
