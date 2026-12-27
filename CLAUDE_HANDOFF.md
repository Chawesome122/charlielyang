# Supervisor handoff: consolidation, December 27, 2026

| | |
|---|---|
| Branch | `claude/blissful-cray-x6rdin` |
| Started from | `dd1c95affb5b45444f5a990330b94af559ad9a16` |
| Release code | `ccfe3b171f54ad3f4080d8c2c0fe1b698690801d`. Both full runs used this commit |
| Results, **and the commit to review** | `094d6b214c8efc47345bbc5d5f467285cb3bd09c`. This handoff is a later commit |
| Main | Unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367` |

Nothing was merged, submitted or sent to anyone. **To our knowledge no human has checked the proofs, the programs or the certificates.** One lead agent worked, with one AI checker inside the project. That is self-review. The previous candidate stays identifiable: [its handoff](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/handoffs/2026-12-27-claude-2cffd8f.md), results `2cffd8f5d9181a62d8a0394bcd4100466ba0b44e`, release code `253d8e652fa1a1a791dd6af0fb843d9b5c1449bb`.

## What to read

| For | File |
|---|---|
| Everyone | [Paper](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/manuscript/revised_paper.pdf), 31 pages, and [supplement](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/manuscript/revised_supplement.pdf), 20 pages |
| **A mathematician** | [**Proof packet**](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/manuscript/proof_packet.pdf), 18 pages, copied from the paper by a program. [Where to start](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/independent_review_packet.md) |
| An economist | [Overview and journal readiness](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/economics_reader_overview.md) |
| Codex | [Short checklist](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/codex_verification_checklist.md) |
| The author | [Candidate abstract and statements with blanks](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/submission_statements_template.md) |
| The supervisor | [Ledger](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/checkpoints/2026-12-27_consolidation.md), [theorem map](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/theorem_map.md), [answers to internal reviews](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/internal_review_response.md) |

## What became stronger

- **Theorems 1 to 5 can be followed step by step.** The proof of 1(b) was sound but compressed. It compares upper and lower limits and never assumes that a path converges. The existence proof of Theorem 4 now shows one norm for both players.
- **Theorem 2** splits the loss exactly when the restriction leaves its upper limit. The supervisor's counterexample stays: between responses .05 and .10 lower restriction explains none of the loss, and between .05 and 3 it explains 53%.
- **The retaliation term has a reading.** Let a country pay for departing from an answer in proportion to its rival's. This gives the term $q_iu_iu_j$ and one more that only the rival moves. No reply changes, and the sign rule keeps its form (Corollary 2, new).
- **A sharp bound on how demanding a reversal is.** Without lasting damage to the controller, the loss from the rival must exceed three times the gain from its own restriction. No larger number holds in general.
- **A hand-checkable example.** The controller wants a stronger target above a harm of 2, restricts more above 10 and gains leverage above 18.
- **Theorem S3** now says when at most one smooth equilibrium steers inward, and that room for promoting trade would select ours among smooth ones.
- **Two close papers** were opened and read in part: Bai, Jin and Lu (December 2023) and Cardoso, Salant and Daubanes (August 2025).

## What was corrected or narrowed

- Theorem 1(b) speaks of optimal paths against own-target strategies. It does not claim one path, or a continuous strategy, for starts below the box.
- Theorem 3 is split. The direction is general, the share needs the stated powers, and existence with settling is for small responses only.
- Theorem 5 certifies one family and its rest states. It does not say how many equilibria there are.
- The second equilibrium needs a rule that jumps and a convention on the path. It shows only that the results are about own-target strategies.
- The checker found three false sentences in this session's drafts, and all are corrected: a reversal does not always need "many times" the gain, a norm of proportion does not always bring it sooner, and the second equilibrium fails under a last date only if time is cut into periods.

## What did not work

- **Robust selection among equilibria.** The new argument fails if strategies may jump, and in Example 3 it would need promotion on five times the scale of a full restriction. The older one, a distant last date, fails in continuous time. **Selection is unresolved.** Every statement that leverage rises is about one family.
- **A foundation for the strength of retaliation.** The norm of proportion is assumed. Forms that are not quadratic were not examined.
- Later editions of Bai, Jin and Lu. Each closed route was tried once.

## What each result rests on

| Result | Conditional on | Support |
|---|---|---|
| Theorems 1, 2 | No interaction, own-target strategies. Settling proved for responses up to cost over gain | Hand proof. Two constants by program |
| Theorem 3 | The same, and a printed condition on growth | Hand proof |
| Theorem 4, Corollaries 1 and 2 | Small responses, one family of equilibria | Hand proof. Formula also solved directly in exact arithmetic |
| Theorem 5 | One hypothetical parameter table, responses up to .7, one family | Written argument and two programs |
| Theorem S2 | Three hypothetical games, one family | Written argument and two programs |
| Theorem S3 | Small responses, one responding target, no pipeline damage to its controller. (a) and (c) among smooth equilibria only | Hand proof |
| Theorem S4 | Decision periods, a distant end with nothing left | Hand proof |
| Leverage beyond the certified ranges, sizes of other equilibria, last date at ordinary responses | | **Numerical** |
| Trade shares, attribution and flow bounds | Current editions of public files | **Empirical**, unchanged. They neither calibrate nor test the model |

**Independently unchecked: all of it.** The external AI review was interrupted, and only summaries of its interim findings reached us. The [checklist](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/docs/codex_verification_checklist.md) asks for its derivation of the missing term, its switching counterexample and the earlier-period comparison that it called wrong. We do not assume that these are resolved.

## Validation

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 134 | 134 |
| Tests passed / failed / skipped | 1,062 / 0 / 0 | 1,058 / 0 / 4 |
| Validation checks / failed | 15,991 / 1 | 15,991 / 1 |

In both the only failure is the missing R02 original, so `validate.py` and the pipeline exit with 1. **This is not a fully passing validation.**

- **Before any rebuild,** the committed claim register was checked against the committed evidence: 186 claims, no problems.
- **Host against container:** 606 of 606 compared outputs are identical, and so are all 186 claims. In a wider comparison of 728 result files, 718 are identical. The other 10 differ only in run times or the Python version.
- **Papers:** built with every citation resolved, with the same text in both runs. The packet's numbers agree with the paper's.
- **Skipped in the container:** 4 tests that need Git history. They pass on the host.
- **One restart.** I stopped a first pair of runs on `fef272f` after ten minutes to correct two unclear sentences, and started both again from the first step. No step had failed.

Everything was run again, because a theorem, a result folder and the pipeline changed. Records: [validation](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/outputs/diagnostics/claude_consolidation_validation.json), [container report](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/outputs/diagnostics/claude_consolidation_container_replay.json). The large saved games were re-audited and not solved again. Both runs used one machine. No second machine was used.

Tests check code, printed numbers and stated assumptions. They do not check a written proof.


The previous release's figures stay on record and are not replaced: 1,041 host tests, 1,037 in the container with 4 skipped, 602 of 602 outputs, 184 of 184 claims, and the same single failure.

## Audits

| | Before | Now |
|---|---|---|
| Original audit, verified | 20 of 85 | 20 of 85 |
| Revised gates verified within scope | 7 of 10 | 7 of 10 |
| National magnet forecast cells | 0 of 12 | 0 of 12, all unestimated |

No grade was changed. The locked Australian forecast and the pinned configuration are untouched.

## Only you can clear these

1. **A human specialist** for Theorems 1, 2 and 4.
2. **Author statements** ([AR-14](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/ACTION_REQUIRED.md)). All blanks are yours.
3. **The R02 original** with its fixed digest ([AR-10](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/ACTION_REQUIRED.md)). It affects no result.
4. **Two sets of filings** saved in a browser ([AR-09](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/ACTION_REQUIRED.md)).
5. **The later editions of Bai, Jin and Lu**, which sites withhold from automated access ([AR-12](https://github.com/Chawesome122/charlielyang/blob/094d6b214c8efc47345bbc5d5f467285cb3bd09c/ACTION_REQUIRED.md)).

## Steps that remain before a defensible submission, in order

1. The Codex review of parts 0 to 2 of the checklist, with the missing derivations.
2. A human specialist reads the proof packet: 1(b), the norm in Theorem 4, and the selection question first.
3. An economist judges the payoff, the comparison with the literature, and whether the reversal is of interest although it is conditional.
4. You read the paper, decide what you can vouch for, and complete the statements.
5. A replay on a computer outside this project.
6. Venue, format and length.

More theory is not on this list. The core is ready to be read by someone else.
