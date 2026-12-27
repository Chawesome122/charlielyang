# Progress ledger: consolidation, December 27, 2026

Started from `dd1c95affb5b45444f5a990330b94af559ad9a16`. That candidate stays identifiable: results `2cffd8f`, release code `253d8e6`, [its handoff](../handoffs/2026-12-27-claude-2cffd8f.md). One lead agent worked, with one internal AI checker. **None of this is outside review.**

| Phase | Subject | Outcome |
|---|---|---|
| 1 | Theorem 1(a) | Proof rewritten in five steps: set of controls, second variation, bounds in the discounted norm, sum, Lipschitz feedback. Deviations that leave the box and a start with $m=0$ are treated |
| 1 | Theorem 1(b) | The argument was sound but too compressed. It never assumes convergence. The statement is narrower in one way: it speaks of optimal paths against own-target strategies and does not claim one path, or a continuous strategy, outside the box |
| 1 | Theorem 2 | Exact split of the loss inside the limit, at it and across it. The supervisor's counterexample stays, extended across the limit |
| 1 | Theorem 3 | Three separate parts: direction, share, existence and settling |
| 1 | Theorem 4 | Existence written with one norm for both players and the implicit function theorem. One worked example with thresholds 2, 10 and 18 |
| 1 | Theorem 5 | Says that one family and its rest states are certified, not a unique equilibrium |
| 1 | Second equilibrium | The convention that selects a path is stated once, in the model. The example is used for one point only |
| 2 | Retaliation | New Corollary 2: the cost of departing from a proportionate answer. Same replies, same sign rule with one more term. No fit to data |
| 2 | Selection | Theorem S3(a) is now a uniqueness statement. New S3(c): with room for promoting trade ours is the only smooth one that steers inward. **Not robust:** jumps defeat it. Selection stays unresolved |
| 3 | Paper | New abstract and introduction around one economic question, one diagram, each claim with its scope. Two more close papers read in part |
| 4 | For readers | [Proof packet](../../manuscript/proof_packet.pdf), built from the paper by a program, [overview for economists with readiness checklist](../economics_reader_overview.md), [statements with blanks](../submission_statements_template.md), [short list for Codex](../codex_verification_checklist.md) |

## Tried and not used

- A selection by small changes of the model without promotion or a last date. The equilibria with less leverage survive if strategies may jump.
- A foundation of the *strength* of retaliation. None was found that is not itself an assumption.
- The later editions of Bai, Jin and Lu. Each closed route was tried once.

## The internal check

One AI worker read the rewritten proofs, wrote its own programs and tried to break the text. It found **no error in a theorem or proof**. It found three false or unqualified sentences around them. The lead repeated each counterexample before correcting.

| Finding | Correction |
|---|---|
| "The reversal takes a loss many times the gain" is false in general. At one parameter set 3.46 times is enough | The examples are now named as examples. New and sharp: without pipeline damage to the controller the loss must exceed **three** times the gain |
| "With a norm of proportion the reversal comes sooner" is false in general. The rival's term works the other way and can undo it (+.025 becomes −.064 at one parameter set) | Restated, term by term |
| "The second equilibrium does not survive a last date" holds only with decision periods. In continuous time it survives | Restated, with the reason in Appendix A |
| Theorem S3 needs that only one target responds. Three sentences left this out | Added |
| Jumps defeat the selection by promotion at zero response only, as far as shown | Added |

Not checked by it: the certificates of Theorems 5 and S2, the estimates of Theorem S4, and Theorem S3(b) beyond reading.

## Release runs

Both full runs used `ccfe3b171f54ad3f4080d8c2c0fe1b698690801d`: the pipeline on the host and an offline container built from that commit. A first pair, on `fef272f`, was stopped after ten minutes to correct two unclear sentences. No step had failed.

- Host: 1,062 tests passed. Container: 1,058 passed and 4 that need Git history were skipped.
- 606 of 606 compared outputs and 186 of 186 claims are identical.
- **Validation did not fully pass.** Its one failure in both runs is the missing R02 original.

Records: [validation](../../outputs/diagnostics/claude_consolidation_validation.json) and [container report](../../outputs/diagnostics/claude_consolidation_container_replay.json).
