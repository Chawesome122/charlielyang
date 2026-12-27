# Supervisor handoff: publication candidate, December 27, 2026

| | |
|---|---|
| Branch | `claude/blissful-cray-x6rdin` |
| Started from | `b57db042057efc7c5ea8136c230d07adc0a43a63` |
| Checkpoints | `a351e47` and `9e65a87` (theory and evidence), `8a2fd64` (read by three reviewers), `7483d80` and `d031d11` (rewritten paper, read by two more), `d1e7f6f` (candidate, read by two more), then Theorem S3 (`318fa46`) read by one more, and Theorem S4 (`04e05f3`), read by two more |
| Release code | `253d8e652fa1a1a791dd6af0fb843d9b5c1449bb`. Both full runs used this commit. A first attempt on `04e05f3` failed (see Validation) |
| Results | `2cffd8f5d9181a62d8a0394bcd4100466ba0b44e`. This handoff is a later commit |
| Main | Unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367` |

Nothing was merged, submitted or sent to anyone. **To our knowledge no human has checked the proofs, the programs or the certificates.** All ten reviews in this release are AI workers inside the project. That is self-review. Previous handoff: [December 23](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/handoffs/2026-12-23-claude-23490a9.md).

## What to read

| Deliverable | File |
|---|---|
| Paper, 27 pages | [PDF](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/manuscript/revised_paper.pdf), [source](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/manuscript/revised_paper.tex) |
| Supplement, 18 pages | [PDF](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/manuscript/revised_supplement.pdf), [source](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/manuscript/revised_supplement.tex) |
| Proof packet | [Theorem map](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/theorem_map.md), [packet for a reviewer](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/independent_review_packet.md), [certificates](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/certificates/README.md) |
| Evidence and provenance | [One record per claim](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/evidence_to_claims.md), [all windows and runs of months](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/attribution_windows_review.md) |
| Answers to reviews | [Point by point](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/internal_review_response.md) |
| Gaps to publication | [Checklist](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/publication_path_assessment.md#what-stands-between-the-draft-and-submission) |
| Next AI review | [What to attack](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/codex_verification_checklist.md) |

## Findings

1. **Without interaction, a stronger response lowers long-run leverage.** This holds for all other parameters, where each side conditions only on its own target and play settles. Play settles for responses up to cost over gain.
2. **With quadratic cost, more than half of the loss is the controller restricting less,** if its restriction starts below the limit. At the limit none is. For other functions the direction survives and the half does not. If growth flattens, even the direction can fail.
3. **Retaliation can reverse the sign.** A controller that loses more to its rival than it gains can want a stronger target. If that motive is strong enough it restricts more. In three examples leverage provably rises with *every* response from 0 to .4, .3 and .7, and both sides restrict more. There the controller loses 30 to 145 times what it gains. In a fourth example the reversal does not last, by numerical solution.
   **But the model need not determine the sign there.** Where a controller wants a stronger target, infinitely many other equilibria can lie next to the ones we follow, some with more and some with less leverage. This is proved for small responses if the controller bears no pipeline damage (Theorem S3). The certified examples have a little, and there the evidence is numerical. A reviewer found this after the candidate commit. Theorem 5 stands as printed: it speaks of one certified family.
   **One argument favours ours, and it is fragile.** In a game with short decision periods and a distant last date, backward induction leaves one equilibrium, and it tends to ours. That is proved for small responses without pipeline damage to the controller (Theorem S4). Numerically it holds up to a response of .7 in all four examples and at the baseline, within .0001. But in continuous time a last date does not select, a kink of one millionth at the end can undo it, and a real rivalry may have no end.
4. **At the hypothetical baseline leverage erodes** for every response pair in [−.7, .7]², and both sides' values rise when both responses rise together. A side whose target alone responds more loses.
5. **Data hide adaptation.** A controller that eases as its target catches up leaves the same trace with and without it.
6. **Neither case can settle it.** China's share of U.S. magnet imports and the U.S. share of China's machine imports fell in the periods compared first. How much relabelling would undo that runs from 17% to 236% of one label's gain. Among all 78 runs of months, China's magnet share by weight fell in only 30.

## Scope of each result

| Result | Holds for | Rests on |
|---|---|---|
| Theorem 1 | No interaction, own-target strategies, responses from 0 to k/a, or a printed constant below one | Hand proof, two constants by program |
| Theorem 2 | Same class, wherever play settles, all other parameters | Hand proof |
| Theorem 3 (new) | Other gain and cost functions, and growth functions that meet a printed condition. Existence and settling for small responses | Hand proof |
| Theorem 4, Corollary 1 | Interaction, near zero response | Hand proof. Four examples certified, one of them only up to a response of 1/4000 |
| Theorem S2 (new, supplement) | Three hypothetical games, ranges of the response up to .4, .3 and .7, along one analytic family of equilibria | Written argument, two programs on each of 28 cells |
| Theorem S3 (new, supplement) | Small responses, one responding target, no pipeline damage to its controller. Other smooth equilibria nearby where the controller wants a stronger target. None among smooth ones where $S_1$ lies between 0 and 1 | Hand proof. Sizes numerical |
| Theorem S4 (new, supplement) | Games with short periods and a distant last date, nothing left at the end, small responses, one responding target, no pipeline damage to its controller | Hand proof. Larger responses numerical |
| Theorem 5 | One hypothetical parameter table, responses up to .7 | Written argument and two programs |
| Propositions 6 to 11 | As printed | Short hand proofs, standard methods |
| Theorem S1 (supplement) | Binding limits, listed cases | Long written proof, conditions by program. **Nothing else uses it** |

There is **no** claim of unconditional convergence, of uniqueness among all strategies or of a universal share.

## Corrected or withdrawn

- The first-order formula lacked a term. "More than half" was false at the limit. "Uniqueness is open" was wrong: a second equilibrium exists.
- The proof for binding limits used regions before ordering them, and its printed conditions left out a bound that the program checks. No certificate changed.
- "A controller that wants a stronger target restricts more" and "its rival restricts more too" are false in general. Both now carry their conditions, and the paper prints cases outside them.
- The reversal was presented without saying that other equilibria can lie next to it. Every statement of it now says so. At zero response and without pipeline damage, equilibria with small jumps exist next to the static one even where smooth ones are isolated.
- The fast route of one certificate checker could accept a false certificate through integer overflow. Fixed and tested. No pinned certificate was affected, and all pass again.
- "Both sides gain" at the baseline was printed without its condition. "The result fails if the marginal response dies away" was false. Both are corrected.
- The long record (`main.pdf`) still printed the old first-order formula. Corrected there, with a dated box on page 1.
- "A reversal needs a loss of more than twice the gain" left out pipeline damage and is false. The counterexample is now a test.
- "About two thirds" as a common finding, "4 to 45%" (now 4 to 52%), and "released before the cutoff" for the U.S. magnet file are withdrawn.
- The 32-equation search stays withdrawn.

## Failed attempts and evidence against the claims

- No robust argument selects among the equilibria of Theorem S3. Backward induction from a distant end selects ours but is fragile.
- No sign rule was found for larger responses with interaction. The square covers one baseline and the ranges three examples.
- The range certificate failed for the fourth example, whose reversal is numerical beyond a response of 1/4000 and ends near .1.
- No certificate with a binding limit at responses of .7 from low capability. Earlier searches stay in the log.
- Census weights by air and sea and the Australian workbook could not be reached. Several close papers are known here only from abstracts or earlier versions.
- With zero to two months at sea the 3-tonne shortfall in Japan's direct exports disappears.
- Over calendar 2025 China's recorded magnet share *rose* by weight.
- An internal referee's strongest objections stay open: the general theorem is simple, a second equilibrium exists that both sides prefer, the retaliation term has no foundation, and the reversal needs large losses ([list](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/publication_path_assessment.md)).

## Validation

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 132 | 132 |
| Tests passed / failed / skipped | 1,041 / 0 / 0 | 1,037 / 0 / 4 |
| Validation checks / failed | 15,986 / 1 | 15,986 / 1 |

The two runs worked side by side on one machine from the same commit. In both the only failure is the missing R02 original, so `validate.py` and the pipeline exit with 1. **This is not a fully passing validation.**

- **Before any rebuild,** the committed claim register was checked against the committed evidence: 184 claims, no problems.
- **Host against container:** 602 of 602 compared outputs are identical, and so are all 184 claims. In a wider comparison of 724 result files, 714 are identical. The other 10 differ only in run times or the Python version.
- **Papers:** built with every citation resolved, with the same text in both runs.
- **Skipped in the container:** 4 tests that need Git history. They pass on the host.
- **A first attempt failed.** On `04e05f3` all tests passed and all compared outputs matched, but both papers were built with unresolved citations. I had added four references by hand to a file that the pipeline regenerates. An interrupted run had shown the same change earlier, and I restored the file without asking why. Fixed, with a test ([record](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/outputs/diagnostics/release_attempts/2026-12-26_04e05f3_failed.json)).
- **An interruption:** a restart of the machine stopped a second attempt at step 85. Both runs were started again from the first step.

Records: [validation](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/outputs/diagnostics/claude_publication_validation.json), [container report](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/outputs/diagnostics/claude_publication_container_replay.json). The large saved games were re-audited and not solved again. No second machine was used.

Tests check code, printed numbers and stated assumptions. They do not check a written proof.


## Audits

| | Before | Now |
|---|---|---|
| Original audit: verified / partial / blocked / not attempted | 20 / 60 / 4 / 1 | 20 / 60 / 4 / 1 |
| Revised gates verified within scope | 7 of 10 | 7 of 10 |
| National magnet forecast cells | 0 of 12 | 0 of 12, all unestimated |

No grade was raised. Internal AI review does not count as outside review.

## Only you can clear these

1. **A human specialist in differential games** for Theorems 1 to 4: two to three hours with the packet.
2. **A named author** who takes responsibility for the paper.
3. **The R02 original**, one file with a fixed digest ([AR-10](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/ACTION_REQUIRED.md)). It affects no result.
4. **Two sets of filings** saved in a browser ([AR-09](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/ACTION_REQUIRED.md)).
5. **Reading the close papers that sites withhold from this environment**: [list](https://github.com/Chawesome122/charlielyang/blob/2cffd8f5d9181a62d8a0394bcd4100466ba0b44e/docs/literature_comparison.md#what-could-not-be-read).

## Next

1. Outside reading of Theorems 1 to 4 and Corollary 1. Theorem S1 on binding limits comes last.
2. A selection among the equilibria of Theorem S3 that survives small irregularities, for example with noise in the pipelines.
3. An economic foundation for the retaliation term, or the same analysis for a second one.
