> **Superseded on December 27, 2026.** Kept as a record. Current version: [../codex_verification_checklist.md](../codex_verification_checklist.md)

# Checklist for the next AI review

Prepared December 26, 2026. It covers what changed since commit `23490a9`, whose review was cut short. The [version of December 23](codex_verification_checklist_before_20261226.md) is kept. Answers to the interim objections are in the [response](../internal_review_response.md).

**Please try to break each item. A passing program shows only what it computes.**

## A. Points raised in the interrupted review

| Interim objection | What to check now |
|---|---|
| A rival-policy term is missing in the first-order formula | The equation for $R_i$ in Appendix B, and the class `Weak` in [the code](../../src/weaponized/game/weak_response.py). Does your correction equal ours at $a=(.3,.2)$, $d=(8,3)$, $k=(1,.75)$, $q=(.5,.4)$, $h=(1,.05)$, $\kappa=(1.5,.25)$, $\rho=.05$, $g=.25$, $\delta=(.2,.04)$? For U.S. leverage we get −.0348. The old formula gives +.0432 |
| An auxiliary variable was taken for a payoff derivative after a switch | The [binding note](../binding_action_theorem.md) now calls the limited player's pair an *index* everywhere and never uses it as a gradient. Does your switching example contradict any sentence in Steps 4 to 7? |
| Four cells needed tighter bounds for the ordinary difference | [Second program](../../certificates/verify_difference.py). All 139 cells, no subdivision |
| An error in an earlier-period comparison | We could not tell which one was meant. Four such errors were found and corrected, listed in the response. **Please name yours** |
| A stale digest in the input snapshot | `scripts/check_committed_claims.py --release --revision <commit>` runs before anything is rebuilt |

## B. New claims

| Claim | What would refute it |
|---|---|
| Theorem 1(a): $d^2J\le-k(1-H)\lVert v\rVert^2$ with $H<.97$ for $\beta\le k/a$ | A direction $v$ and parameters with a positive second variation |
| Theorem 1(b): all own-target equilibrium paths settle for $\beta\le k/a$ | An optimal path whose action keeps oscillating |
| Remark after Theorem 1, proved in Appendix A: none settles for very large $\beta$ | A stable rest state at arbitrarily large $\beta$ under the printed inequality |
| The second equilibrium at $\beta=q=0$ | A profitable deviation from a state with empty pipelines |
| Theorem 4: exact equilibria near zero response if $(q_1+\chi_1)(q_2+\chi_2)<k_1k_2$ | Parameters inside that range at which $I-T$ is singular |
| Corollary 1(b): erosion if $d_iL_j+h_iu_j^2\le\frac94a_iL_i$ and $\Gamma_j\le0$ | A parameter set with a positive total |
| Theorem 3: leverage falls for other growth, gain and cost functions if $N$ never falls, and at least $\gamma/(\gamma+\varepsilon)$ of the fall is the lower restriction | A growth function that meets the condition and gives a higher rest leverage at a higher response |
| Corollary 1(a): $i$ wants a stronger target exactly if $-q_j\Gamma_i>\Delta u_i$ | A sign error in $\partial_{r_i}V_i^0$ |
| Corollary 1(d): where leverage rises the controller's restriction rises. The rival's does too if $h_i=0$ or $\Gamma_j\ge0$. The controller wants a stronger target if $h_i=0$ or $\Gamma_j\le0$ | A case inside these conditions that fails. Two outside them are printed in Supplement S4 |
| Theorem 3, existence: one equilibrium in continuous own-target strategies for small responses | A $\Phi$, $\gamma$ or $\varepsilon$ that meets the conditions and breaks the contraction |
| Supplement S3: (H4) with ratio bounds is what the verifier checks | A quantity that `verify_binding.py` bounds and the text does not name |
| Theorem S2: leverage rises with every response from 0 to .4, .3 and .7 in three games | A false cell that [`verify_ray.py`](../../certificates/verify_ray.py) accepts, or an equilibrium computed by other means whose rest state lies outside its bounds |
| Theorem S3(a): no other *smooth* equilibrium nearby if $0<S_1<1$ | A second continuously differentiable solution of the one-controller equation with a slope close by |
| Theorem S3(b): infinitely many equilibria near that of Theorem 4 if $-q_2\Gamma_1>\Delta u_1$ or $S_1>1$, with $\beta_2=h_1=0$ | A gap in the method of characteristics on the box, or a profitable deviation from a member that [`one_controller.py`](../../src/weaponized/game/one_controller.py) builds |
| Theorem S4: with a last date and short periods there is one equilibrium for all small $\beta_1$, with one bound for all horizons, and it tends to that of Theorem 4 | A second subgame-perfect equilibrium of the finite game, a term in the derivative of $w^-$ that the smaller polydisc does not absorb, or a constant that grows with the number of periods |
| Supplement S4: equilibria with small jumps next to the static one at the baseline with $h_1=0$ | A profitable deviation at the jump |
| Three certified reversals near zero response | A failed inequality in [`verify_reversal.py`](../../certificates/verify_reversal.py), or a gap in the argument in its header |
| The box of primitives, 2.5% around the baseline | A failure of [`verify_region.py`](../../certificates/verify_region.py)'s written argument. Only one program covers this |

```bash
.venv/bin/python scripts/check_independent.py
```

## C. Evidence

| Statement | Where |
|---|---|
| Every window and unit for the attribution threshold, 17% to 236% of one label's gain | [Table](../../outputs/empirical/attribution_windows/windows.csv) |
| At least 68 t of 194 t did not come directly if the product mix stayed within its earlier ceiling | [Table](../../outputs/empirical/attribution_windows/direct_shipments.csv) |
| At least 3 t of 231 t did not, with no such assumption. This needs one or two months at sea. With zero to two or one to three it is zero | Same |
| All 78 runs of months, 2024 against 2025: the share fell in 30 by mass, and there the threshold runs from 5% to 202% | [Table](../../outputs/empirical/attribution_windows/month_runs.csv) |

```bash
python3 -I certificates/verify_attribution.py
```

## Not in scope

New cases, a causal design and the national forecasts, which stay unestimated.
