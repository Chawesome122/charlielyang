# Checklist for the next AI review

Prepared December 30, 2026. **Only what changed after your report of December 28, and the enclosure logic you could not run.** The commit is named in [CLAUDE_HANDOFF.md](../CLAUDE_HANDOFF.md). The [list of December 27](superseded/codex_verification_checklist_before_20261230.md) is kept. No review of the items below has taken place.

Your full report has reached us and every point is answered ([response](../RESPONSE_TO_REFEREE.md)). Section 11 there lists six small changes that it led to.

## Part 1. Three repairs

| # | Claim | Where | What would refute it |
|---:|---|---|---|
| 1 | **Second equilibrium.** At the baseline with $q=\beta=0$ and decisions $\tau$ apart no deviation from the corrected rule gains more than $C\tau$, from any start in $[0,1]^4$ | Paper, Appendix A | A start and a deviation whose gain does not vanish with $\tau$. Try $r_j=1$, the edge of $\mathcal A$, waiting for several periods, and a start just outside $\mathcal A$ at fixed $\tau$ |
| 2 | **Theorem S4(b).** $dF_n(w)[D]=\hat\rho D(z')+\tau A\,\partial_yD(z')$ exactly, and $\lVert F_n(w)-F_n(\tilde w)\rVert\le(1-\rho_1\tau)\lVert w-\tilde w\rVert$ on $\mathcal K$ for all $n$ and short $\tau$ | Supplement S4 | A term missing from $A$. A constant that depends on $n$ or $\tau$. A circular choice of $Y,\eta,R,v_0,\bar\tau,\bar\beta$. A truncation error above $C\tau^2$ |
| 3 | **Small jumps.** With $\kappa_1\ne g_l+\delta_l$ where $b_l\ne0$ the affine function exists, and a deviation gains at most $C\tau$ | Supplement S4, "Small jumps" | A deviation that uses the kink. Another assumption that is needed and not stated |

## Part 2. Three small checks

| # | Item | Expected |
|---:|---|---|
| 4 | Caps in the proof of Theorem 1: $u\le\min\{1,am/k\}\le\hat u$, twice | No later step uses the bound without the cap |
| 5 | June to November 2024: 124,934 of 244,328 kg, 51.2% as an upper bound | An allocation and a cut of the same size, in the [test](../tests/test_review_corrections.py) |
| 6 | Six small changes to the text | [Response](../RESPONSE_TO_REFEREE.md#11-what-the-full-report-adds), Section 11 |

## Part 3. Enclosure logic, if your environment runs

```bash
python3 -I certificates/verify_benchmark.py
```

```bash
python3 -I certificates/verify_ray.py certificates/stronger_response.json.gz
```

```bash
python3 -I certificates/verify_binding.py certificates/binding.json.gz certificates/binding_wide.json.gz
```

About 1 second, 2 minutes and 12 minutes. Exit code 0 each. What the author's side did and did not reconstruct by hand is listed in the [ledger](checkpoints/2026-12-30_referee_corrections.md#certificates). The least checked parts are these.

1. `verify_connection.py`: the bounds that join the 139 cells to one branch. The author's side read the argument and replayed it.
2. `verify_difference.py` from the box onward: the sensitivities on a tile. Same.
3. `verify_weighted.weighted_bound`: the operator bound with weights. Three of the 24 binding certificates use it. The author's side derived it again on December 30.
4. `verify_certificate.column_bounds`: the bound for all exponents beyond the table, by a quadratic form on the simplex. The author's side derived it again on December 30 and found that it needs $\rho_i+\mathrm{reach}>\mu_l$, which no program checked. All of them do now. A second derivation is welcome, because Theorems 5, S1 and S2 use it.

**Thinnest margins.** In two of the 24 binding certificates one multiplier is shown to fall by very little: at least .0000497 for `wide[1/2,1/2]` and .0000833 for `wide[2/5,-2/5]`. The command prints both as `0.0000`. The program works in exact arithmetic and refuses unless the fall is positive. If the enclosure logic has a small gap, these two would show it first.

## Not in scope

Results you confirmed and that did not change. New cases, a broader theorem, a selection model, and the national forecasts, which stay unestimated.
