# How the results depend on each other

One page for a reader who wants to know what falls if something is wrong. Statements and proofs are in the [paper](../manuscript/revised_paper.pdf) and its [supplement](../manuscript/revised_supplement.pdf). One record per conclusion is in [evidence to claims](evidence_to_claims.md).

**No human has checked anything.** An outside AI ("Codex") reviewed the version of December 27, 2026. It confirmed Theorems 1 to 5 within their stated scope, Corollaries 1 and 2, and S3(a) and (c), and it refuted two constructions around them ([response](../RESPONSE_TO_REFEREE.md)). **What was changed after that is checked by the lead only:** the second equilibrium, the small jumps and the proof of S4(b). "Workers" are AI agents inside the project. They derived each result again or tried to break it on December 26 and 27, 2026. For reading the proofs, take the [proof packet](../manuscript/proof_packet.pdf).

## Numbers in this version

The paper was renumbered on December 26, 2026. Older documents use the old names.

| Now | Before |
|---|---|
| Theorem 1 | Theorem A. Its part (d) is now a remark |
| Theorem 2 | Theorem B |
| **Theorem 3** | New: other growth, gain and cost functions |
| Theorem 4, Corollary 1(b), (c) | Theorem 4, Corollary 1(a) to (c) |
| **Corollary 1(a), (d)** | New: wanting a stronger target, both restrict more. The conditions in (d) were widened the same day |
| Theorem 5(a), (b), (c) and (d) | Theorems 1, 2 and 5 |
| Proposition 6 | Proposition 6 |
| Propositions 7, 8, 9 | Theorems 7, 8, 9 |
| Propositions 10, 11 | Propositions 10, 11 |
| Theorem S1, in the supplement | Theorem 3, binding limits |
| **Theorem S2**, in the supplement | New: rising leverage on a range of responses |
| **Theorem S3**, in the supplement | New: other equilibria where a controller wants a stronger target. On December 27 part (a) became a uniqueness statement and part (c) was added |
| **Theorem S4**, in the supplement | New: a last date selects one equilibrium |
| **Corollary 2** | New on December 27: retaliation as the cost of a disproportionate answer |
| Theorem 3 | Since December 27 in three parts: direction, share, existence |

## Three tiers

| Tier | Results | If it fell |
|---|---|---|
| **1. The paper's answer** | Theorems 1 and 2 (no interaction), Theorem 5 (baseline), Propositions 6 to 11 | The answer changes |
| **2. Sharpens the answer** | Theorem 3 (other functions). Theorem 4 and Corollaries 1 and 2 (when the sign can turn) | Without Theorem 3 the direction would be tied to the printed functions. Without the other two the sign with interaction would be known at the baseline only. Tier 1 stays |
| **3. Separate** | Theorem S1 (binding limits). Theorem S2 (rising leverage on a range). Theorem S3 (other equilibria). Theorem S4 (last date). Numerical checks | Without S1 one section of the supplement and one sentence of the paper go. Without S2 the reversal is certified near zero response only. S3 is a limit on what Theorem 4 and S2 say. Without it that limit would rest on numerical solutions. S4 and S3(c) are arguments for the family we follow. Without them the reversal would stand as a statement about one family with nothing in its favour |

## Dependencies

```mermaid
flowchart TD
  law["Law of motion and payoffs<br/>(assumed)"]
  opt["Optimality of a feedback inside the limits<br/>concave Hamiltonian, HJB inequality"]
  A["Theorem 1. One equilibrium in continuous<br/>own-target strategies, paths settle"]
  A2["Second equilibrium with a threat<br/>(zero response, corrected Dec 30)"]
  B["Theorem 2. Erosion without interaction"]
  F["Theorem 3. Other functions"]
  T1["Theorem 5(a). Equilibria<br/>on the response square"]
  T2["Theorem 5(b). One attracting rest state"]
  T5["Theorem 5(c), (d). Signs on the square"]
  T4["Theorem 4. Small responses:<br/>existence and formula"]
  C1["Corollary 1. When a controller<br/>wants a stronger target"]
  R["Three certified reversals<br/>near zero response"]
  S2["Theorem S2. Leverage rises<br/>on a range of responses"]
  T3["Theorem S1. Binding upper limits"]
  T6["Prop. 6. Eroding is not backfiring"]
  ID["Props. 7, 8, 9. What data reveal"]
  P["Props. 10, 11. Labels and flows"]
  law --> A --> B
  law --> F
  A --> A2
  law --> opt
  opt --> T1 --> T2 --> T5
  opt --> T4 --> C1
  T4 --> R
  opt --> S2
  T4 -- "value at zero" --> S2
  T4 --> S3["Theorem S3. Other equilibria where a<br/>controller wants a stronger target"]
  C1 --> S3
  T4 --> C2["Corollary 2. Retaliation as<br/>a proportionate answer"]
  T4 --> S4["Theorem S4. A last date"]
  T1 -- "operator bounds" --> T4
  opt --> T3
  T1 -- "analytic core" --> T3
  law --> T6
  law --> ID
  law --> P
```

- **Theorem 2 needs little from Theorem 1.** It needs that a path settles. Theorem 1 gives this for $0\le\beta\le k/a$. Part (f) of Theorem 2 needs nothing from it.
- **Theorem 3 repeats the argument of Theorem 2** and does not use its result. It gives existence and settling for small responses only.
- **Theorem 5(c) and (d) need (a), (b) and a program.** A second program repeats everything and alone settles the *difference* of retained shares, the effect of a side's own response and the signs of the values.
- **Propositions 10 and 11 use no equilibrium.** 11 uses the law of motion.
- **No case study supports a theorem, and no theorem is fitted to a case study.**

## What each rests on

| Result | Assumptions beyond the model | Written part | Program | Attempts to break it |
|---|---|---|---|---|
| **Theorem 1** | $q=0$, $0\le\beta\le k/a$, or $\Lambda<1$ | [Appendix A](../manuscript/revised_paper.pdf), [note](uncoupled_theorem.md) | [`verify_benchmark.py`](../certificates/verify_benchmark.py) for two constants | Four workers, then outside AI, which confirmed it and asked for the cap in two bounds |
| **Second equilibrium** | Baseline with $q=\beta=0$, short decision periods | Appendix A, [note](uncoupled_theorem.md#not-unique-among-all-strategies) | Same program for the constants. [`run_review_corrections.py`](../scripts/run_review_corrections.py) for the best deviation by state, numerical | Outside AI refuted the first rule. The present one: the lead only. Nothing uses it |
| **Theorem 2** | $q=0$, play settles, $\beta\ge0$ | Same | Same program for three examples | Four workers. "Always more than half" was false at the upper limit |
| **Theorem 3** | $q=0$, play settles, $N$ never falls | Appendix A, [note](uncoupled_theorem.md#theorem-3-other-growth-gain-and-cost-functions) | Same program for two rest states of one example and for linear growth | See the [response](internal_review_response.md#later-checks) |
| **Theorem 4** | $\beta$ near 0, $(q_1+\chi_1)(q_2+\chi_2)<k_1k_2$, actions below one | Appendix B, [note](weak_response_theorem.md) | [`verify_reversal.py`](../certificates/verify_reversal.py) for three cases with stated sizes of $\beta$ | Derived five times inside the project. The formula published before missed a term, as an outside AI referee had said |
| **Corollary 1** | Same | Same | Same | (b), (c): three workers. (a), (d): see the [response](internal_review_response.md#later-checks) |
| **Corollary 2** | Same, with $\lambda_i\ge0$ | Appendix B, [note](weak_response_theorem.md#another-reading-of-retaliation-corollary-2) | None for the proof. [`run_retaliation_reading.py`](../scripts/run_retaliation_reading.py) in exact arithmetic | One worker, by 1,056 random games with a program of its own. The corollary held. A sentence drawn from it was false |
| **Theorem S2** | $\beta_2=0$, the printed parameters, start in the box | Supplement S4, with the arguments of S1 and S2 | [`verify_ray.py`](../certificates/verify_ray.py), which runs two programs without shared code on each cell | See the [response](internal_review_response.md#later-checks). Outside AI: 84 sampled evaluations agree. It did not check the enclosures |
| **Theorem S3** | $\beta_2=h_1=0$, small $\beta_1\ge0$, continuously differentiable values that do not depend on $s_2$. None of the certified examples has $h_1=0$ | Supplement S4, [note](weak_response_theorem.md#other-equilibria-theorem-s3) | None for the proof. [`run_many_equilibria.py`](../scripts/run_many_equilibria.py) shows sizes | See the [response](internal_review_response.md#later-checks) |
| **Theorem S4** | (a) $\beta=0$. (b) $\beta_2=h_1=0$, small responses, short periods, nothing left at the end, start near the rest state | Supplement S4, [note](weak_response_theorem.md#a-last-date-selects-this-family-theorem-s4) | None for the proof. [`run_last_date.py`](../scripts/run_last_date.py) solves the games numerically | Two internal workers. Outside AI confirmed (a) and found the end of the proof of (b) incomplete. The completed proof: the lead only |
| **Theorem 5(a)** | Baseline values (Table 3) | Appendix B and Supplement S1, [review](feedback_certificates_review.md) | [`verify_certificate.py`](../certificates/verify_certificate.py), [`verify_connection.py`](../certificates/verify_connection.py), again by [`verify_difference.py`](../certificates/verify_difference.py) | One outside AI referee, two workers |
| **Theorem 5(b) to (d)** | Baseline values, start in the box | Supplement S2, [review](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) | [`verify_rest.py`](../certificates/verify_rest.py), again by `verify_difference.py`. Near zero response also on a box of parameters by [`verify_region.py`](../certificates/verify_region.py) | The 32-equation search was withdrawn. Two workers |
| **Proposition 6** | Constant restriction, $\beta>0$ | Appendix C | None needed | One outside AI referee, one worker |
| **Propositions 7 to 9** | Capability observed, stated drift | Appendix C, [note](response_design_theorem.md) | None needed | One outside AI referee, one worker |
| **Propositions 10, 11** | Tables are right. For 11, demand is free | Appendix C, [review](attribution_windows_review.md) | [`verify_attribution.py`](../certificates/verify_attribution.py) | Two workers on the numbers |
| **Theorem S1** | $q=.4$, listed responses, conditions (H1) to (H5) | Supplement S3, [note](binding_action_theorem.md) | [`verify_binding.py`](../certificates/verify_binding.py) for the conditions only | Outside AI referee, then four workers. Two earlier proofs had gaps, and the printed conditions left out a bound. The outside AI found its earlier objection answered on December 28 and did not rerun the certificates |

**What a program cannot tell.** It checks inequalities. That these inequalities give an equilibrium is a written argument. If a written argument has a gap, every certificate still passes.

## Questions for a specialist in differential games

In order of how much depends on the answer.

1. **Theorem 1(b).** Does the comparison of upper and lower limits at infinity hold for a general optimal path, before anything is known about convergence?
2. **The second equilibrium.** Is a rule that jumps at empty pipelines acceptable as a Markov strategy here? The closed loop then has several solutions at the start, and we select one through play with decision periods $\tau$, in which deviations gain at most $C\tau$. Do the four cases of the present proof cover every start?
3. **Theorem 1(a).** Is Schur's test applied correctly in the discounted norm? Is the resulting feedback Lipschitz up to the edge of the box?
4. **Theorem 4.** Does $\|T\|<1$ follow for large $Y$ from the limit matrix $N$, in one norm for both players? Is the solution space right for the implicit function theorem?
5. **Theorem S4(b).** Is the bound for differences right, with one polydisc for all horizons and periods? The room between the two radii is used and restored in each step.
6. **Theorem S3.** Is there an accepted argument that selects one of these equilibria at a positive response? Does the method of characteristics give a smooth value on the whole box, as claimed?
7. **Retaliation.** Without pipeline damage the motive holds for any payoff in which the rival answers strongly enough. Corollary 2 covers one other form, the cost of a disproportionate answer. Does leverage also rise under forms that are not quadratic?
8. **Theorem 5(a).** Is the transport term bounded by $\|Aw\|/(R_l\mu_l)$ for every power series in the domain?
9. **Theorem S1, Steps 2 to 6.** Two starting points may enter the core through different faces. Is one Lipschitz constant enough there? Is the order of steps free of circularity? Two workers found that an earlier order was not.
10. **Novelty.** Is a sign result of this kind already known for games with state-dependent substitution? Our [literature reading](literature_comparison.md) is partial.
