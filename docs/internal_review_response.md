# Response to the interim objections and to the internal reviews

Dated December 26, 2026. Three kinds of reader are kept apart here. Result numbers are those of the present paper. [Old and new names](theorem_map.md#numbers-in-this-version)

| Reader | What it is | Weight |
|---|---|---|
| **Supervisor**, who works through another AI system | Sent one counterexample against the headline of Theorem 2 (then B). Not counted as a human check | Outside the project's code |
| **"Codex"** | An AI referee outside this project. Its second review, of `23490a9`, stopped before a final report. We know its interim points from the supervisor only. Its third, of `094d6b2`, is [answered separately](../RESPONSE_TO_REFEREE.md) | Outside, incomplete, not a specialist |
| **Workers** | AI agents started by the lead. They worked in separate folders from the same commit | **Self-review.** Independent code and derivations, same project |

**No human specialist has checked anything.** The earlier [response](superseded/RESPONSE_TO_REFEREE_before_20261230.md) covers the first review, and the [present one](../RESPONSE_TO_REFEREE.md) the outside AI review of December 28, 2026.

## 1. The supervisor's counterexample

Accepted. With $q=0$, $a/k=3$, all rates 1 and the response raised from .05 to .10, both best actions stay at one and withdrawal explains none of the loss. Theorem 2(c) now covers every case. A [program](../certificates/verify_benchmark.py) reproduces the example in rational arithmetic, and also one in which the share is 3.9% although the action does leave the limit.

## 2. Interim objections of the AI referee

| Objection | Answer | Checked by |
|---|---|---|
| **Theorem 4 lacks a rival-policy term** | **Correct.** The rival's policy change depends on the controller's own pipeline when $q_jh_i>0$. The corrected formula is in the paper. The baseline moves in the sixth decimal. At other parameters the sign can change | Two workers derived it separately, the lead a third time. All agree with a direct solution of the linearized equations in 1,500 random rational cases |
| **Reversal thresholds of 53 and 27** | Kept as numbers for the baseline. The reading "only extreme harm" is **withdrawn**. In one certified case the sign turns where the coefficient of harm is 1.2 times that of gain. As a loss over a gain that is 25 times | Same, and a [standalone program](../certificates/verify_reversal.py) |
| **Is the reversal real, or only on a hypothetical branch?** | Real. The paper now proves that equilibria exist near zero response. Three families with a reversed sign are certified | One worker, lead |
| **Binding theorem (now S1): an auxiliary variable was taken for a payoff derivative** | **Correct.** One sentence called the limited player's index a gradient behind a switch. It is not. The proof no longer uses it that way | Two workers |
| **Binding theorem as a whole** | Both workers also found that the regions were used before their order was proved. Both arrived at the same new order. No certificate changed. Nothing else in the paper depends on this theorem | Two workers. **Not by anyone outside** |
| **Four cells need tighter bounds for the ordinary difference of retained shares** | Confirmed: cells 72, 87, 88 and 119. A [second program](../certificates/verify_difference.py) settles all 139 cells without subdivision | One worker, rerun by the lead |
| **An error in an earlier-period comparison** | We could not tell which one was meant. Four errors of that kind were found, see section 3 | One worker, lead |
| **A stale digest in the input snapshot** | Reproduced. The register is now checked against the committed files before anything is rebuilt | One worker on a clean clone |
| **164 container claims not confirmed** | Correct for that release: the container's check against the committed claims file failed there. For this version see the [release record](../outputs/diagnostics/claude_publication_validation.json) | This project's own container run, same machine |

## 3. What the first wave of workers found

| Area | Finding | Action |
|---|---|---|
| Theorem 1 | A second equilibrium in discontinuous strategies | Stated in the paper. "Uniqueness is open" is withdrawn |
| Theorem 1 | The bound $\Lambda<1$ is not needed for responses from 0 to $k/a$ | New proof, constants checked by a program |
| Theorem 1 | For very large responses no optimal path settles | Proved in Appendix A |
| Theorem 2 | Ranges of response with three more cases. A sharp range $c\le3$ for negative responses | Restated |
| Theorem 5(c) | Both signs of a country's own response were open on 40% of the square | Now certified on all of it |
| Magnets | "At most 48% sintered" compared a year without shipping time to one with it | Corrected to 51.2% and 62% on one rule (51% until December 30, 2026, rounded the wrong way for a bound) |
| Magnets | The January to July threshold depends on two odd German records: 71% with them, 146% without | Both printed |
| Both cases | "About two thirds" describes two windows only. Others give 17% to 236% | Every window printed. The likeness of the two cases is withdrawn |
| Machines | Since 2021 the Malaysian label alone cannot undo the fall | Added |
| Literature | Two papers were described beyond what had been read | Reading levels stated |

## 4. The three reviewers of commit `8a2fd64`

All three are AI workers inside this project. **This is self-review.** Each read a fixed commit and wrote their own programs. None found a fatal error in the mathematics or a printed table number that failed to reproduce.

### The publication referee: major revision

| Objection | Answer | Status |
|---|---|---|
| The paper does not say plainly that no human has checked it. Table 1 lists "Author" as a checker | Said in the status paragraph, in Table 1 and in the supplement. The column is gone. The supplement says which AI system checked what | Done. **A named, responsible human author is still missing** |
| "Leverage" is pressure in use, and two headline findings depend on that | Defined as such in the abstract and the first paragraph. Potential leverage, the dependence alone, is reported beside it. It always falls to first order | Done |
| The threshold of "twice" is illustrated by cases with 30 to 40 times | Table 4 prints the loss over the gain, where the sign turns, and the certified range for each example. The text says that the bound is far from the turning point and does not apply to three of the examples | Done |
| The strategic insight is buried and half explained | Own section, new Corollary 1(a) and (d), and the point that both sides end up restricting more | Done, proved |
| "More than half" is a property of quadratic cost | New Theorem 3 gives the bound for other powers and shows where the direction itself fails | Done, and more general than asked |
| "Withdrawal" has two meanings | *Lower restriction* for two rest states, *withdrawal* for change over time | Done |
| The general result is stated without its restriction to own-target strategies | Added in the abstract, introduction, Theorem 2, limits and conclusion | Done |
| Novelty is attached to the part without strategic interaction | Rewritten. Commitment plays no role there, and the paper says so | Done |
| The interaction term has no motivation | Read as retaliation, with its side effect stated. The motive for wanting a stronger target is shown for general payoffs | Done. **A foundation for the term is still missing** |
| "Two thirds" depends on the window | All windows are in Table 7. All 78 runs of months are in the supplement. The abstract no longer prints the number | Done |
| The cases take more space than the theory | Chip suppliers, material ceilings, projects and the ladder of assumptions moved to the supplement | Done |
| Binding limits do not earn their place | Moved to the supplement as Theorem S1 | Done |
| Missing assumptions in the model and five statements | Added: admissible feedbacks, units of time, start of the box, signs of the parameters, the starting pipeline, independence in Proposition 9 | Done |
| Part of Theorem 5 rested on one floating-point program | It now speaks of the *ratio* of the shares, which the exact program covers. The difference is in the supplement, attributed to the second program | Done |
| 28 minor points on symbols, numbering, tables, figures and the bibliography | One numbering, one name for the controller, separate symbols, a figure that reads without colour, repaired bibliography | Done, except for two sources that should be read in full |

### The evidence reviewer

| Objection | Answer |
|---|---|
| "About two thirds" holds in three of seven windows | The paper says that it describes the two periods compared first and is not general |
| "4 to 45%" is contradicted by our own file | **Correct.** It is 4 to 52%, and 63% in one case without two German records |
| One window with thresholds of 140% and 144% was left out | Added to Table 7 |
| "No fall" over calendar 2025 rests on two odd German records | Printed under the tables, with the values without them |
| The magnet months were chosen after the step was seen | Said in the paper. All 78 runs are reported |
| The figures of 94% and 91% were cited to a page that does not contain them | **Correct.** Now cited to the IEA report that does |
| The U.S. magnet file is an export of December 13, 2026 without a release date | **Correct.** Said under Table 2, in the limits and in the supplement. "Released before the cutoff" is withdrawn for that file |
| China's rule covers magnets with listed elements, the U.S. line covers all. A U.S. tariff order came two days earlier | Both are in the section on the two cases |
| Two controlling origins fell by more than 10%, not one | In the supplement, with the joint share of the three |
| A shortfall of 3 tonnes depends on the assumed time at sea | Said. It is zero with other ranges |
| 440 tonnes is an assumed cap, and 1,810 counts oxide as metal | Both explained, with 577 and 1,580 beside them |
| Mixed currencies, fiscal quarters, five excluded hydrogen projects, a mirror gap in the other direction for Singapore | All in the supplement |

### The mathematical reviewer

| Finding | Answer |
|---|---|
| **A sentence around Corollary 1 is false:** that the controller must lose more than twice what it gains. With large pipeline damage leverage can rise although the plain loss is .14 of the gain | **Correct.** The lead reproduced the example (slope +.0487). The rewritten text does not contain the claim. The corollary counts pipeline damage, and the example is now a test |
| **The printed condition (H4) is not what the program checks.** It also bounds a ratio, and four listed certificates fail without it | **Correct.** (H4) and the argument about boxes now name the ratios. No certificate changed |
| "The target is already nearly independent" is false for one certified case | Now said of Example 1 only |
| The way outcomes are chosen for discontinuous strategies was only in an appendix. Restraint fails at response 1 only at later dates | Both in the main text |
| Four short omissions in the proof of Theorem S1 | Added |
| Proposition 7: with no drift and constant data the response zero is identified | Restated |

This reviewer rederived Theorems 1, 2 and 4, Corollary 1(b) and (c), and Propositions 6 to 9. They solved the linearized game from scratch at 400 random parameter sets, with differences below 1e−13. They tested Theorem 2 on 4,000 random sets and Corollary 1(b) on 20,000, and ran a separate shooting method for Theorem S1 at 44 points. They did not check the arithmetic of the certificate programs.

### Later checks

**A fourth reviewer** attacked Theorem 3, Corollary 1(a) and (d) and the new text of (H4) and (H5) at commit `7483d80`. The three results stand. Six passages around them did not.

| Finding | Answer |
|---|---|
| **"Wanting a stronger target" does not imply more restriction.** The abstract and four other places said so. In Example 1 with $d_1=.3$ the controller wants a stronger target, both sides restrict less and leverage falls | **Correct.** All five places now say *strongly enough*. The paper prints the three thresholds, and the example is a test |
| **"The rival restricts more too" is false in general if the controller bears pipeline damage** | **Correct.** Corollary 1(d) now states a wider condition under which it holds, with a proof, and the supplement prints a case outside it |
| In rare cases leverage rises although the controller does not want a stronger target | Printed as the second case outside (d) |
| Two certificates do not meet the printed (H4), because the program drops a ratio whose rate is not positive | (H4) says so. No certificate is lost |
| Theorem 3 did not say that an equilibrium exists | Stated and proved for small responses |
| "Unless the response runs out" is narrower than the condition | Reworded twice. The paper now says that growth must not flatten too much, and when that is sure to fail |
| Wording of the formula in Theorem 3, of Corollary 1(a), of Step 3 and of the argument about boxes | Adopted, also in the longer note |

They checked Theorem 3 on random games and by direct optimization, Corollary 1 on 500,000 random parameter sets, and every ratio in the 24 binding certificates.

**A release reviewer** read commit `d031d11` as an outsider would. PDFs and ten scripts reproduced, no historical file had disappeared, and the audit grades hold. They found these faults.

| Finding | Answer |
|---|---|
| Claims were labelled "author checked" | Renamed to *checked by AI only* |
| The run manifest did not list the certificates, and the check on it exempted whole folders | It now lists every tracked file except logs and older manifests, and the check allows no other exception |
| The long record (`main.pdf`) still printed the formula without the rival's reply, with the wrong reason, and called uniqueness open | Corrected there, with a dated box on its first page |
| The README said that only R02 is missing from Git | 41 originals are. Said there and in the [notices](../THIRD_PARTY_NOTICES.md) |
| Two pages said that all claims of the last release matched. The container's check against the *committed* claims file had failed | Added on both pages |
| 17 printed table numbers could be changed at once without a failing test | [Every numeric table](../tests/test_printed_tables.py) is now rebuilt from saved data and compared |
| Stale statements in the status page, the audit, the reviewer packet and the citation file | Updated |

**A second referee** read the paper, its supplement and the companion pages at commit `d1e7f6f`. They traced 78 numbers in the text to saved files, coded Theorem 4 and Corollary 1 anew from the printed formulas and ran them on 234,000 random games without a violation. No theorem fell. Two sentences in the paper were false or misleading.

| Finding | Answer |
|---|---|
| **"The condition fails if the marginal response dies away" is false.** With growth $(1+x)^p$, $0<p<1$, the marginal response goes to zero and Theorem 3 applies | **Correct.** The paper now says when the condition is sure to fail, and gives this example. Five other pages repeated the sentence and are changed |
| **"Both sides gain" at the baseline** contradicts Section 5: a side loses when only its target's response rises | **Correct.** The abstract, introduction, limits and conclusion now say that both gain when both responses rise together |
| For convex growth leverage falls even where the condition of Theorem 3 fails | Adopted with a short proof. The lead checked it and a test runs it on random games |
| "A supervisor has checked one counterexample" reads like a human check | Reworded. It came through another AI system and is not counted |
| Ranges and limits missing in three sentences, 14 stale or conflicting lines in companion pages | Corrected |
| **Reasons for which a journal could still reject the paper:** without interaction the game is two problems with one controller each. A second equilibrium with zero leverage exists that both prefer. The retaliation term has no foundation. The sign turns only where the loss is 18 to 45 times the gain. The cases do not test the theory. No human has checked the proofs | **Not answered by editing.** The paper states each of them. They are in the [assessment](publication_path_assessment.md) |

**A second mathematical reviewer** attacked the proofs that were new at commit `d1e7f6f`. No theorem fell. One finding changes what the paper may say.

| Finding | Answer |
|---|---|
| **Where the sign turns, equilibrium is not determined.** In all four examples infinitely many smooth equilibria surround ours, with long-run leverage above and below it. They occur exactly where the controller wants a stronger target | **Correct, and the most important finding of this round.** The lead reproduced it with separate code, reduced the case without pipeline damage to one controller's equation and proved it for small responses as Theorem S3. The abstract, introduction, Table 1, Section 6, limits and conclusion now say that the sign depends on which equilibria are compared. Theorem 5 is unchanged |
| Beyond the certified ranges a small residual does not show which equilibrium was computed | **Correct.** These numbers now come from a method that follows the analytic family by construction. Example 3 moved by up to .005 |
| No program showed that the certified ranges start at the static equilibrium | Added to [`verify_ray.py`](../certificates/verify_ray.py). It holds in all three |
| Theorem 3: the bound for existence depends on the box | **Correct.** Restated |
| Integers could wrap around in the fast route of `verify_certificate.py`, so that a false certificate passed. Repeated exponents were read in two ways | **Correct.** Both are now refused, with tests. No pinned file is affected |
| Six passages claim slightly more than is shown, for example that two programs without shared code check the *signs* on ranges | Corrected. `verify_ray.py` also refuses an empty file |

They rederived the formulas behind Theorem S2, reproduced its bounds with two solvers of their own, and searched 87,936 random games for a violation of Corollary 1 without finding one.

**A third mathematical reviewer** attacked Theorem S3 and every sentence that uses it, before it was committed. The theorem and the reduction hold. The text around them claimed too much in several places.

| Finding | Answer |
|---|---|
| **"The one analytic family that contains the static equilibrium" is false.** Infinitely many analytic families pass through it, with any slope in the response | **Correct.** The lead reproduced slopes of +.9, +.13 and −.65 in Example 1. The text now says *one* family and states how it differs from the others |
| **"No other equilibrium lies near" is false without smooth values.** At the baseline without pipeline damage, equilibria with small jumps lie next to the static one | **Correct.** Restated for smooth values. The construction is in Supplement S4 with its proof, and a test checks it |
| The theorem needs a controller without pipeline damage. All certified examples have a little | **Correct.** Said in the abstract, introduction, Section 6, limits and conclusion |
| "At a hypothetical baseline neither happens" is not supported | **Correct.** The sentence is gone. The baseline is described as erosion along the certified family |
| A second case, $S_1>1$, also gives a continuum | Added to the theorem, with a test |
| Hypotheses of Theorem 4, continuous restrictions, and three steps of the proof were not spelled out | Added |
| The ranges of leverage are ends of a grid | Said |

They rederived everything from the game, checked the reduction symbolically and solved for members of the continuum with their own program at responses 0 and .4. Of 18 simulated deviations by each country none paid.

**A fourth mathematical reviewer** attacked a first version of Theorem S4, on games with a last date. It held. The text around it claimed too much, and the theorem claimed less than it could.

| Finding | Answer |
|---|---|
| **"With a last date the continuum is gone" is false in continuous time.** The other equilibria survive even if nothing is left at the end | **Correct, and important.** What selects is the last date together with decision periods. Supplement S4 gives the counterexample, and the abstract, Section 6 and the limits say it |
| **The selection is fragile in the examples.** A tiny kink at the end, or pipelines rounded to a fine grid, undoes it | **Correct.** The lead confirmed the kink with an exact recursion: a kink of size $10^{-6}$ suffices in all four examples. Every statement of the selection now calls it fragile. The grid result is the reviewer's own |
| The bound on the response need not shrink as the horizon grows. They sketched why | **Correct.** The lead wrote the proof, and the theorem now covers every small response and not only the slope at zero |
| **"The computation breaks down in Example 3" was a fault of our program.** Its polynomials did not reach far enough and magnified rounding errors | **Correct.** Fixed, with a test. Example 3 now agrees with our family at every response up to .7 |
| "The end also matters" was misleading with periods of fixed length | Replaced |
| Hypotheses and the order in which bounds are chosen were not spelled out | Added |

They derived both recursions again, computed exact power series in the response without fitting, and found the same long-run leverage as our family in four examples and at the baseline. So the agreement does not come from smoothing by polynomials.

**A fifth** attacked the new proof of Theorem S4 line by line. The theorem holds.

| Finding | Answer |
|---|---|
| One inequality is false in the order in which the constants are chosen | **Correct.** Repaired by one factor, as they proposed |
| "Forgotten if the power series converges beyond $\lvert S_1-u_1\rvert$" is false. The series must also cover all pipelines | **Correct.** Restated |
| **The kink does not separate the examples from the baseline.** It dies out at the baseline because it is wide against $\lvert S_1-u_1\rvert$. A sharper one does not | **Correct.** The lead reproduced it: rounded over .002, a kink of $10^{-6}$ breaks the baseline after 14 periods. The text now says that the distance matters and not the sign |
| "Smooth" is the wrong word, because the rounded kink is analytic. "Certified" was used for numerical solutions. The gap of .0001 holds after extrapolation only | **Correct.** All three reworded |

They checked the step formula symbolically, both derivative bounds term by term, the limits, the construction in continuous time and the kink recursion.

### December 27: consolidation

**One more internal worker** read the rewritten proofs of Theorems 1 and 4, the second equilibrium, the new Corollary 2 and the stronger Theorem S3, and wrote its own programs. No theorem or proof failed. Three sentences did, and the lead repeated each counterexample. The [ledger](checkpoints/2026-12-27_consolidation.md#the-internal-check) lists them. The most important: "a reversal takes a loss many times the gain" is true of our examples and false in general. Without pipeline damage the bound is three, and it is sharp.

This is self-review. It does not replace the external AI review that was interrupted, or a human one.

### The outside AI review of December 28

An AI referee outside this project reviewed commit `094d6b2`. It confirmed Theorems 1 to 5 within their stated scope, Corollaries 1 and 2 and Theorem S3(a) and (c). It refuted the rule of the second equilibrium and the general form of the small jumps, and it found the end of the proof of Theorem S4(b) incomplete. Workers inside this project had read all three without seeing this. The [response](../RESPONSE_TO_REFEREE.md) goes point by point. **Its corrections were checked by the lead only.**

## 5. What failed

- The first full runs of the candidate. Four references had been added by hand to a file that the pipeline regenerates, so the rebuilt papers lacked them. [Record](../outputs/diagnostics/release_attempts/2026-12-26_04e05f3_failed.json). Fixed, with a test, and both runs were repeated.
- A general sign rule for the interaction case at larger responses. None was found.
- A certified equilibrium with a binding limit at responses of .7 from low capability. The method cannot reach it.
- A box of primitives that covers the whole response square. The certified box is small and near zero response.
- Monthly weights by air and sea from the U.S. Census. The host was closed to this environment. It is open since December 27, and the series was not collected, because that session added no evidence.
- The effect of a side's own response on the share it keeps. Open on part of the square.
- A proof that play settles for other functions at responses of a stated size. Theorem 3 gives small responses only.
- A certificate for Example 3 beyond a response of 1/4000. The method that covers ranges in the other three examples did not work there.
- A robust selection among the equilibria of Theorem S3. Backward induction from a distant end selects ours (Theorem S4), but small irregularities can undo it and it fails in continuous time. Room for promoting trade selects ours among smooth equilibria (Theorem S3(c)), but not among strategies that jump.
- A foundation for the retaliation term. The wish for a stronger target needs only that the rival answers strongly. The reversal itself was worked out for two readings of one quadratic form (Corollary 2). The strength of retaliation is still assumed.
