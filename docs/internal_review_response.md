# Response to the interim objections and to the internal reviews

Dated December 26, 2026. Three kinds of reader are kept apart here.

| Reader | What it is | Weight |
|---|---|---|
| **Supervisor** | Checked one counterexample against the headline of Theorem B | Outside the project's code |
| **"Codex"** | An AI referee outside this project. Its second review, of `23490a9`, stopped before a final report. We know its interim points from the supervisor only | Outside, incomplete, not a specialist |
| **Workers** | AI agents started by the lead. They worked in separate folders from the same commit | **Self-review.** Independent code and derivations, same project |

**No human specialist has checked anything.** The earlier [response](../RESPONSE_TO_REFEREE.md) covers the first review.

## 1. The supervisor's counterexample

Accepted. With $q=0$, $a/k=3$, all rates 1 and the response raised from .05 to .10, both best actions stay at one and withdrawal explains none of the loss. Theorem B(c) now has four cases. A [program](../certificates/verify_benchmark.py) reproduces the example in rational arithmetic, and also one in which the share is 3.9% although the action does leave the limit.

## 2. Interim objections of the AI referee

| Objection | Answer | Checked by |
|---|---|---|
| **Theorem 4 lacks a rival-policy term** | **Correct.** The rival's policy change depends on the controller's own pipeline when $q_jh_i>0$. The corrected formula is in the paper. The baseline moves in the sixth decimal. At other parameters the sign can change | Two workers derived it separately, the lead a third time. All agree with a direct solution of the linearized equations in 1,500 random rational cases |
| **Reversal thresholds of 53 and 27** | Kept as numbers for the baseline. The reading "only extreme harm" is **withdrawn**. In one certified case the sign turns at 1.2 times | Same, and a [standalone program](../certificates/verify_reversal.py) |
| **Is the reversal real, or only on a hypothetical branch?** | Real. The paper now proves that equilibria exist near zero response. Three families with a reversed sign are certified | One worker, lead |
| **Binding theorem: an auxiliary variable was taken for a payoff derivative** | **Correct.** One sentence called the limited player's index a gradient behind a switch. It is not. The proof no longer uses it that way | Two workers |
| **Binding theorem as a whole** | Both workers also found that the regions were used before their order was proved. Both arrived at the same new order. No certificate changed. Nothing else in the paper depends on this theorem | Two workers. **Not by anyone outside** |
| **Four cells need tighter bounds for the ordinary difference of retained shares** | Confirmed: cells 72, 87, 88 and 119. A [second program](../certificates/verify_difference.py) settles all 139 cells without subdivision | One worker, rerun by the lead |
| **An error in an earlier-period comparison** | We could not tell which one was meant. Four errors of that kind were found, see section 3 | One worker, lead |
| **A stale digest in the input snapshot** | Reproduced. The register is now checked against the committed files before anything is rebuilt | One worker on a clean clone |
| **164 container claims not confirmed** | See the release record of this version | This project's own container run, same machine |

## 3. What the first wave of workers found

| Area | Finding | Action |
|---|---|---|
| Theorem A | A second equilibrium in discontinuous strategies | Stated in the paper. "Uniqueness is open" is withdrawn |
| Theorem A | The bound $\Lambda<1$ is not needed for responses from 0 to $k/a$ | New proof, constants checked by a program |
| Theorem A | For very large responses no optimal path settles | New part (d) |
| Theorem B | Ranges of response with three more cases. A sharp range $c\le3$ for negative responses | Restated |
| Theorem 5 | Both signs of a country's own response were open on 40% of the square | Now certified on all of it |
| Magnets | "At most 48% sintered" compared a year without shipping time to one with it | Corrected to 51% and 62% on one rule |
| Magnets | The January to July threshold depends on two odd German records: 71% with them, 146% without | Both printed |
| Both cases | "About two thirds" describes two windows only. Others give 17% to 236% | Every window printed. The likeness of the two cases is withdrawn |
| Machines | Since 2021 the Malaysian label alone cannot undo the fall | Added |
| Literature | Two papers were described beyond what had been read | Reading levels stated |

## 4. The last three reviewers, at commit `8a2fd64`

A publication referee, a mathematical reviewer and an evidence reviewer are at work. Their findings will be added here.

## 5. What failed

- A general sign rule for the interaction case at larger responses. None was found.
- A certified equilibrium with a binding limit at responses of .7 from low capability. The method cannot reach it.
- A box of primitives that covers the whole response square. The certified box is small and near zero response.
- Monthly weights by air and sea from the U.S. Census. The host is closed to this environment.
- The effect of a side's own response on the share it keeps. Open on part of the square.
