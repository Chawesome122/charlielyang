# Response to the interim objections and to the internal reviews

Dated December 26, 2026. Three kinds of reader are kept apart here. Result numbers are those of the present paper. [Old and new names](theorem_map.md#numbers-in-this-version)

| Reader | What it is | Weight |
|---|---|---|
| **Supervisor** | Checked one counterexample against the headline of Theorem 2 (then B) | Outside the project's code |
| **"Codex"** | An AI referee outside this project. Its second review, of `23490a9`, stopped before a final report. We know its interim points from the supervisor only | Outside, incomplete, not a specialist |
| **Workers** | AI agents started by the lead. They worked in separate folders from the same commit | **Self-review.** Independent code and derivations, same project |

**No human specialist has checked anything.** The earlier [response](../RESPONSE_TO_REFEREE.md) covers the first review.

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
| **164 container claims not confirmed** | See the release record of this version | This project's own container run, same machine |

## 3. What the first wave of workers found

| Area | Finding | Action |
|---|---|---|
| Theorem 1 | A second equilibrium in discontinuous strategies | Stated in the paper. "Uniqueness is open" is withdrawn |
| Theorem 1 | The bound $\Lambda<1$ is not needed for responses from 0 to $k/a$ | New proof, constants checked by a program |
| Theorem 1 | For very large responses no optimal path settles | Proved in Appendix A |
| Theorem 2 | Ranges of response with three more cases. A sharp range $c\le3$ for negative responses | Restated |
| Theorem 5(c) | Both signs of a country's own response were open on 40% of the square | Now certified on all of it |
| Magnets | "At most 48% sintered" compared a year without shipping time to one with it | Corrected to 51% and 62% on one rule |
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
| The threshold of "twice" is illustrated by cases with 30 to 40 times | Table 4 prints the loss over the gain, where the sign turns, and the certified range for each example. The text says that the bound is far from the turning point and does not apply to two of the examples | Done |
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
| "Unless the response runs out" is narrower than the condition | Now: unless the marginal response dies away, even over a range only |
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

The certificates of Theorem S2, the wider Corollary 1(d) and the existence part of Theorem 3 came after these two reviews. A fifth reviewer is attacking them.

## 5. What failed

- A general sign rule for the interaction case at larger responses. None was found.
- A certified equilibrium with a binding limit at responses of .7 from low capability. The method cannot reach it.
- A box of primitives that covers the whole response square. The certified box is small and near zero response.
- Monthly weights by air and sea from the U.S. Census. The host is closed to this environment.
- The effect of a side's own response on the share it keeps. Open on part of the square.
- A proof that play settles for other functions at responses of a stated size. Theorem 3 gives small responses only.
- A certificate for Example 3 beyond a response of 1/4000. The method that covers ranges in the other three examples did not work there.
- A foundation for the retaliation term. The wish for a stronger target needs only that the rival answers strongly. The reversal itself was worked out for one term.
