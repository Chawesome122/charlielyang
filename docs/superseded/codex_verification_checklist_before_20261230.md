# Checklist for the next AI review

> **Superseded on December 30, 2026.** The present list names only what changed. Kept as it was, with links adjusted.

Prepared December 27, 2026. Compact, and in order of importance. If time runs out, stop at the end of part 2. The commit to review is named in [CLAUDE_HANDOFF.md](../../CLAUDE_HANDOFF.md). The [longer list of December 26](codex_verification_checklist_before_20261227.md) is kept.

**Please try to break each item.** A passing program shows only what it computes. The author's side has checked all this itself. That does not count as review.

## Part 0. What we still need from the interrupted review

Your last review of commit `23490a9` stopped early. We have only summaries of its interim findings. **We do not assume that they are resolved.** Please supply what is missing.

| Interim finding | What we did | What we need from you |
|---|---|---|
| The first-order formula lacks a rival-policy term | Corrected ($R_i$ in Theorem 4) | **Your exact derivation.** Does your term equal ours? At $a=(.3,.2)$, $d=(8,3)$, $k=(1,.75)$, $q=(.5,.4)$, $h=(1,.05)$, $\kappa=(1.5,.25)$, $\rho=.05$, $g=.25$, $\delta=(.2,.04)$ we get −.0348 for U.S. leverage. The old formula gives +.0432 |
| An auxiliary variable is taken for a payoff derivative after a switch | The proof of Theorem S1 now calls it an index and never uses it as a gradient | **Your explicit counterexample**, and whether it contradicts any sentence of the present proof |
| An error in an earlier-period empirical comparison | We could not tell which one. Four errors of this kind were found and corrected ([list](../internal_review_response.md)) | **The exact table, period and number you meant** |
| Four cells (72, 87, 88, 119) need tighter bounds for the ordinary difference | A second program now covers all 139 cells | Your program's result on these four |
| A stale digest, and 164 claims not confirmed in the container | Both fixed. The last release confirmed all 184 | Nothing |

## Part 1. The core

| # | Claim | What would refute it |
|---:|---|---|
| 1 | **Theorem 1(b).** For $0\le\beta\le k/a$ and $q=0$ every path that is optimal for each side against own-target strategies settles, from any start | A step that uses convergence before it is proved. An optimal path whose action oscillates for ever |
| 2 | **Theorem 1(a).** One equilibrium in continuous own-target strategies on the box. $d^2J\le-k(1-H)\lVert v\rVert^2$ with $H<.97$ | A direction $v$ with a positive second variation. A deviation that gains by leaving the box |
| 3 | **Theorem 2.** The only possible rest state, the sign, and the split of the loss with its three cases: inside the limit, at it, and across it | Parameters where the split fails. The example across the limit is $a/k=3$ with all rates one: shares 0, 2.4% and 53% |
| 4 | **Theorem 4.** Existence near zero response if $(q_1+\chi_1)(q_2+\chi_2)<k_1k_2$, and the formula | Parameters in that range where $I-T$ is singular. A circular order of the choices of weights, $Y$, $R$ and $\beta$ |
| 5 | **Corollary 1.** When a controller wants a stronger target, and when its leverage rises. The worked example has thresholds 2, 10 and 18 | A sign error in $\partial_{r_i}V_i^0$. A parameter set that violates (a) to (d) |
| 6 | **Theorem 5.** What is certified is one family and its attracting rest states. No claim of a unique equilibrium | Any sentence that says more |

## Part 2. New since the last release

| # | Claim | What would refute it |
|---:|---|---|
| 7 | **Corollary 2.** With a cost of departing from proportion the same rule holds with $\Gamma_i-\lambda_iu_j$, and the derivative rises in $\lambda_i$ | A changed reply. A wrong sign of the added term. A reversal at $q_i=h_i=\lambda_i=0$ with $d_im_j\le(3/\theta_j)a_im_i$ |
| 8 | **Theorem S3(a), stronger than before.** At most one equilibrium of that kind steers inward at both ends | Two smooth solutions that both do |
| 9 | **Theorem S3(c).** If restrictions can also be negative, down to $-B<S_1$, one smooth equilibrium steers inward: the one of Theorem 4 | A second one. A member of (b) that extends to the wider range |
| 10 | **The second equilibrium.** Rules, the convention of short periods, and what it is used for | A profitable deviation. A sentence that draws more from it than "Theorem 1 is about own-target strategies" |

## Part 3. If time remains

Theorem 3 (direction, share and existence are now separate parts), Theorem S4, Theorem S2, then Theorem S1. **Nothing else uses Theorem S1.** The evidence has not changed since the last release.

## Commands

```bash
python3 -I certificates/verify_benchmark.py
```

```bash
.venv/bin/python -m pytest -q tests/test_retaliation_reading.py tests/test_weak_response.py tests/test_many_equilibria.py
```

```bash
.venv/bin/python scripts/check_independent.py
```

## Not in scope

New cases, a causal design, a broader theorem, and the national forecasts, which stay unestimated.
