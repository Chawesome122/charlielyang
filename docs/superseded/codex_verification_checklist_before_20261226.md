> **Superseded on December 26, 2026.** Kept as a record. Current version: [../codex_verification_checklist.md](../codex_verification_checklist.md). Links below are relative to the `docs` folder.

# Checklist for the follow-up review by the AI referee

Prepared December 23, 2026. It covers only what changed since commit `78773f8`: the changed proofs, the verifier for rest states, the attribution bounds and the corrected tables. Findings and answers are in the [response](../RESPONSE_TO_REFEREE.md). No part of this has been checked by anyone but the author.

**Please try to break each item. A program that passes shows only what it computes, and not that a proof is right.**

## A. Proof for binding limits (critical)

Read the [proof](binding_action_theorem.md#proof). No program tests these steps. The programs below check assumptions (H1) to (H5) only. The first took nine minutes on this machine.

| Check | What would refute it |
|---|---|
| Step 2: the entry time into $D$ is at most $C_1\lvert x'-y'\rvert$, with $C_1$ independent of the field's Lipschitz constant | A corner or tangency in which $\max_k u_k^*-1$ does not fall at rate $\nu$ |
| Step 3(a): the known data are Lipschitz on $Y_c\cap P_{c-\varepsilon}$, which need not be convex | Two close points, one in $D$ below level $c$ and one outside $D$, with distant values |
| Step 3(c): the Lipschitz constant is $C''(M)+C'''(M')\varepsilon$ | A hidden dependence of $C''$ on $M'$ |
| Step 5: $DE_z$ is invertible, because $w_j$ is already Lipschitz | A path on which that inequality fails, above all at a face of the box |
| Step 7: (H4) and (H5) hold along the whole path | A state where the verifier assumed more than the path satisfies |
| Step 8: one step size serves all levels | A bound that grows with the number of steps |
| (H4): the limited player's index lies in the second product | An exit value outside it |

```bash
python3 certificates/verify_binding.py certificates/binding.json.gz
```

```bash
python3 certificates/verify_binding.py certificates/binding_wide.json.gz
```

## B. Rest states of the certified policies

Read the [argument](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square). The first program runs for tens of minutes, the second for two. It claims one attracting rest state **for each certified policy**, and nothing on other equilibria.

| Check | What would refute it |
|---|---|
| Derivatives of the policy error, $\lvert\partial\delta_i\rvert\le e_i\max_n nt^{n-1}$ | A coordinate whose rescaling to the unit polydisc is missed |
| The squeeze: every path enters and keeps the small box | A path that stays outside |
| The logarithmic norm holds on the whole small box | A state or response in a tile not covered |
| Signs in the comparative statics, and neighbouring cells describing one function | Two cells whose equilibria differ on their overlap |
| The omitted curvature term lies in [.0101908, .0102791] at responses of .7 | Another value |

```bash
python3 certificates/verify_rest.py certificates/response_square.json.gz --workers 4
```

```bash
.venv/bin/python certificates/verify_curvature.py certificates/points.json
```

## C. Bounds for magnets

| Statement | Where |
|---|---|
| The fall in China's share is secure only if more than 132.1 t match direct shipments that were not Chinese-made | [Code](../src/weaponized/rare_earths/japan_attribution.py) · [Values](../outputs/empirical/japan_attribution/thresholds.csv) |
| 61.7 t, or 64% of the added flow, cancels that fall | Same |
| Mixed lags of one and two months cover 193,832 kg, and no common lag does | [Coverage](../outputs/empirical/lag_allocation/coverage.csv) |
| 10 of 12 joint mass-and-value cases are infeasible, each with an exact certificate | [Code](../src/weaponized/rare_earths/lag_allocation.py) · [Results](../outputs/empirical/lag_allocation) |
| Grade UH needs 8.1 t of Dy oxide in 2026 Q1, against 8 t of Dy and Tb together | [Balance](../outputs/empirical/japan_mechanism/quarterly_balance.csv) |

## D. Corrected equipment tables

| Statement | Where |
|---|---|
| China's share of revenue fell at all five firms | [Shares](../outputs/empirical/equipment_peer_panel/revenue_shares.csv) |
| The registered rule was applied to sales and not refitted | [Note](equipment_peer_panel_review.md) |
| ASML's relative retention is .58 to .77 in the first halves. One quarterly upper bound reaches 1.011 | [Bounds](../outputs/empirical/identification_map/supplier_factor_bounds.csv) |
| No text claims a licensing effect or that foreign access did not shrink | [Paper](../manuscript/revised_paper.pdf) |

```bash
.venv/bin/python -m pytest -q tests/test_referee_corrections.py tests/test_lag_allocation.py tests/test_binding_actions.py
```

## Not in scope

New parameter ranges, new cases, the causal design, and the national forecasts, which stay unestimated.
