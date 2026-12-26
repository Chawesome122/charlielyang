# Checklist for the next AI review

Prepared December 26, 2026. It covers what changed since commit `23490a9`, whose review was cut short. The [version of December 23](superseded/codex_verification_checklist_before_20261226.md) is kept. Answers to the interim objections are in the [response](internal_review_response.md).

**Please try to break each item. A passing program shows only what it computes.**

## A. Points raised in the interrupted review

| Interim objection | What to check now |
|---|---|
| A rival-policy term is missing in the first-order formula | Equation (reply) in Appendix E, and the class `Weak` in [the code](../src/weaponized/game/weak_response.py). Does your correction equal ours at $a=(.3,.2)$, $d=(8,3)$, $k=(1,.75)$, $q=(.5,.4)$, $h=(1,.05)$, $\kappa=(1.5,.25)$, $\rho=.05$, $g=.25$, $\delta=(.2,.04)$? For U.S. leverage we get −.0348. The old formula gives +.0432 |
| An auxiliary variable was taken for a payoff derivative after a switch | The [binding note](binding_action_theorem.md) now calls the limited player's pair an *index* everywhere and never uses it as a gradient. Does your switching example contradict any sentence in Steps 4 to 7? |
| Four cells needed tighter bounds for the ordinary difference | [Second program](../certificates/verify_difference.py). All 139 cells, no subdivision |
| An error in an earlier-period comparison | We could not tell which one was meant. Four such errors were found and corrected, listed in the response. **Please name yours** |
| A stale digest in the input snapshot | `scripts/check_committed_claims.py --release --revision <commit>` runs before anything is rebuilt |

## B. New claims

| Claim | What would refute it |
|---|---|
| Theorem A(a): $d^2J\le-k(1-H)\lVert v\rVert^2$ with $H<.97$ for $\beta\le k/a$ | A direction $v$ and parameters with a positive second variation |
| Theorem A(b): all own-target equilibrium paths settle for $\beta\le k/a$ | An optimal path whose action keeps oscillating |
| Theorem A(d): none settles for very large $\beta$ | A stable rest state at arbitrarily large $\beta$ under the printed inequality |
| The second equilibrium at $\beta=q=0$ | A profitable deviation from a state with empty pipelines |
| Theorem 4: exact equilibria near zero response if $(q_1+\chi_1)(q_2+\chi_2)<k_1k_2$ | Parameters inside that range at which $I-T$ is singular |
| Corollary 1(b): erosion if $d_iL_j+h_iu_j^2\le\frac94a_iL_i$ and $G_j\le0$ | A parameter set with a positive total |
| Three certified reversals | A failed inequality in [`verify_reversal.py`](../certificates/verify_reversal.py), or a gap in the argument in its header |
| The box of primitives, 2.5% around the baseline | A failure of [`verify_region.py`](../certificates/verify_region.py)'s written argument. Only one program covers this |

```bash
.venv/bin/python scripts/check_independent.py
```

## C. Evidence

| Statement | Where |
|---|---|
| Every window and unit for the attribution threshold, 17% to 236% of one label's gain | [Table](../outputs/empirical/attribution_windows/windows.csv) |
| At least 68 t of 194 t did not come directly if the product mix stayed within its earlier ceiling | [Table](../outputs/empirical/attribution_windows/direct_shipments.csv) |
| At least 3 t of 231 t did not, with no such assumption | Same |

```bash
python3 -I certificates/verify_attribution.py
```

## Not in scope

New cases, a causal design and the national forecasts, which stay unestimated.
