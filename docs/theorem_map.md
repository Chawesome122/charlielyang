# How the results depend on each other

One page for a reader who wants to know what falls if something is wrong. Statements and proofs are in the [paper](../manuscript/revised_paper.pdf). One record per conclusion is in [evidence to claims](evidence_to_claims.md).

**Nobody outside the project has checked the present versions.** "Workers" are AI agents inside it. They derived each result again or tried to break it on December 26, 2026.

## Three tiers

| Tier | Results | If it fell |
|---|---|---|
| **1. The paper's answer** | A and B (no interaction). 1, 2 and 5 (baseline). 6, 7, 8, 9, 10, 11 | The answer changes |
| **2. Sharpens the answer** | 4 and Corollary 1 (small responses, when the sign can turn) | The paper would say that the sign with interaction is known at the baseline only. Tier 1 stays |
| **3. Separate** | 3 (binding limits). Numerical checks | One theorem, one appendix and one sentence on upper limits go. Nothing else uses it |

## Dependencies

```mermaid
flowchart TD
  law["Law of motion and payoffs<br/>(assumed)"]
  opt["Optimality of an interior feedback<br/>concave Hamiltonian, HJB inequality"]
  A["A. One equilibrium in continuous<br/>own-target strategies, paths settle"]
  A2["Second equilibrium<br/>with a threat"]
  B["B. Erosion without interaction"]
  T1["1. Interior equilibria<br/>on the response square"]
  T2["2. One attracting rest state"]
  T5["5. Signs on the square"]
  T4["4. Small responses:<br/>existence and formula"]
  C1["Corollary 1.<br/>When the sign can turn"]
  R["Three certified reversals"]
  T3["3. Binding upper limits"]
  T6["6. Eroding is not backfiring"]
  ID["7, 8, 9. What data reveal"]
  P["10, 11. Labels and flows"]
  law --> A --> B
  A --> A2
  law --> opt
  opt --> T1 --> T2 --> T5
  opt --> T4 --> C1
  T4 --> R
  T1 -- "operator bounds" --> T4
  opt --> T3
  T1 -- "analytic core" --> T3
  law --> T6
  law --> ID
  P
```

- **B needs little from A.** It needs that a path settles. A gives this for $0\le\beta\le k/a$. Part (f) of B needs nothing from A.
- **5 needs 1 and 2, and two programs.** The first leaves the ordinary difference of retained shares undecided on four cells. The second settles it.
- **10 and 11 use no equilibrium.** 11 uses the law of motion.
- **No case study supports a theorem, and no theorem is fitted to a case study.**

## What each rests on

| Result | Assumptions beyond the model | Written part | Program | Attempts to break it |
|---|---|---|---|---|
| **A** | $q=0$, $0\le\beta\le k/a$, or $\Lambda<1$ | [Appendix A](../manuscript/revised_paper.pdf), [note](uncoupled_theorem.md) | [`verify_benchmark.py`](../certificates/verify_benchmark.py) for two constants | Two workers. One found the second equilibrium |
| **B** | $q=0$, play settles, $\beta\ge0$ | Same | Same program for three examples | Two workers. "Always more than half" was false at the upper limit |
| **1** | Table 1 values | Appendix B, [review](feedback_certificates_review.md) | [`verify_certificate.py`](../certificates/verify_certificate.py), [`verify_connection.py`](../certificates/verify_connection.py), again by [`verify_difference.py`](../certificates/verify_difference.py) | One outside AI referee, one worker |
| **2, 5** | Table 1 values, start in the box | Appendix C, [review](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) | [`verify_rest.py`](../certificates/verify_rest.py), again by `verify_difference.py`. Near zero response also on a box of primitives by [`verify_region.py`](../certificates/verify_region.py) | The 32-equation search was withdrawn. One worker |
| **4, Cor. 1** | $\beta$ near 0, $(q_1+\chi_1)(q_2+\chi_2)<k_1k_2$, actions below one | Appendix E, [note](weak_response_theorem.md) | [`verify_reversal.py`](../certificates/verify_reversal.py) for three cases with stated sizes of $\beta$ | Three derivations. The published formula missed a term |
| **3** | $q=.4$, listed responses, conditions (H1) to (H5) | Appendix D, [note](binding_action_theorem.md) | [`verify_binding.py`](../certificates/verify_binding.py) for the conditions only | Outside AI referee, then two workers. Two earlier proofs had gaps |
| **6** | Constant restriction, $\beta>0$ | Appendix E | None needed | One outside AI referee |
| **7, 8, 9** | Capability observed, stated drift | Appendix E, [note](response_design_theorem.md) | None needed | One outside AI referee |
| **10, 11** | Tables are right. For 11, demand is free | Appendix E, [review](attribution_windows_review.md) | [`verify_attribution.py`](../certificates/verify_attribution.py) | One worker on the numbers |

**What a program cannot tell.** It checks inequalities. That these inequalities give an equilibrium is a written argument. If a written argument has a gap, every certificate still passes.

## Questions for a specialist in differential games

In order of how much depends on the answer.

1. **Theorem A(b).** Does the comparison of upper and lower limits at infinity hold for a general optimal path, before anything is known about convergence?
2. **The second equilibrium.** Is a rule that jumps at empty pipelines acceptable as a Markov strategy here? The closed loop then has two solutions at the start, and we select one through play with short decision periods.
3. **Theorem A(a).** Is Schur's test applied correctly in the discounted norm? Is the resulting feedback Lipschitz up to the edge of the box?
4. **Theorem 4.** Does $\|T\|<1$ follow for large $Y$ from the limit matrix $N$, in one norm for both players? Is the solution space right for the implicit function theorem?
5. **Theorem 1.** Is the transport term bounded by $\|Aw\|/(R_l\mu_l)$ for every power series in the domain?
6. **Theorem 3, Steps 2 and 3.** Two starting points may enter the core through different faces. Is one Lipschitz constant enough there?
7. **Theorem 3, Steps 4 to 6.** Is the order of steps free of circularity? Two workers found that an earlier order was not.
8. **Novelty.** Is a sign result of this kind already known for games with state-dependent substitution? Our [literature reading](literature_comparison.md) is partial.
