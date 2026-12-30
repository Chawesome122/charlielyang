# Response to the outside AI review of December 28, 2026

Dated December 30, 2026. The review covers commit [`094d6b2`](https://github.com/Chawesome122/charlielyang/tree/094d6b214c8efc47345bbc5d5f467285cb3bd09c). The [response to the review of December 23](docs/superseded/RESPONSE_TO_REFEREE_before_20261230.md) is kept.

**We first answered a summary.** The full report reached us later the same day, from the project's owner. Section 11 answers what the summary had left out. Nothing in the report contradicts the summary. The report is not in this repository. Its text has SHA256 `42cdeb098ea9c68a00119846da57fb20b4a7baf08bae113e13125cae98f17c3f`.

**The repairs below are the author side's own.** The reviewer is an AI system outside this project and has not seen them. No human has checked any proof.

## Summary

| # | Objection | Our answer | Status |
|---:|---|---|---|
| 1 | The second equilibrium's rule fails at a boundary state | Correct. Reproduced exactly. New rule, new proof for every start | **Resolved at zero response** with a proof, unreviewed. **Withdrawn** at positive responses |
| 2 | The affine function behind the small jumps need not exist | Correct. Reproduced exactly. Condition added | **Narrowed** |
| 3 | The end of the proof of Theorem S4(b) is incomplete | Correct. The difference operator is derived and its contraction proved | **Resolved**, unreviewed. The statement is unchanged |
| 4 | Two bounds in the proof of Theorem 1 ignore the cap | Correct. The cap is written | **Resolved** |
| 5 | Convergence of measurable optimal controls | Correct. Stated for the continuous version | **Resolved** |
| 6 | S1: "the index is not the payoff derivative" | Too strong. It need not equal it | **Resolved** |
| 7 | Japan: the 48% ceiling | Refuted, as the reviewer says. 51.2% as an upper bound | **Resolved** |
| 8 | A command in the proof packet lacks its argument | Correct | **Resolved** |
| 9 | Theorem 2's three cases, and the rival-policy term | Confirmed by the reviewer. Kept as they are | No change |
| 10 | S1 and S2 certificates not rerun by the reviewer | All rerun here. One command was broken and is repaired | **Replayed by us. Independent check outstanding** |
| 11 | Points of the full report that the summary left out | Six small changes to the text, listed in Section 11 | **Resolved** |

**None of this changes the content of Theorems 1 to 5, Corollary 1, Theorem S3 or any printed number of the certified results.** Corollary 2(c) names a condition that it had left unsaid, and Theorem 5(d) is worded more exactly.

## 1. The second equilibrium

**Original claim.** At the baseline with $q=\beta=0$: both refrain while both pipelines are empty and refraining for good is worth *strictly more* to both, without counting pipeline damage. Otherwise both play Theorem 1. This was called an equilibrium.

**Counterexample.** At $(r_1,r_2,s_1,s_2)=(.947148395429387,\,1,\,0,\,0)$ the U.S. value of restraint is zero, so the rule calls for restriction. China's target lacks nothing, so China restricts nothing. If the U.S. waits one period, both pipelines are still empty and the next state calls for restraint. It gains, in the limit of short periods, the pipeline damage it avoids:
$$\tfrac{679}{260739}=.002604136\ldots$$
We derived this number again from the payoffs in rational arithmetic. [Periods .2 to .025](outputs/scenario/review_corrections/restraint_failure.csv) give .0016 to .0025.

**Is the weak inequality you propose enough? Yes, start by start.** With $\ge$ and the same values the gain vanishes at each fixed start as periods shrink, because the complement of the set is open. That meets the paper's definition of an equilibrium. It does not give one bound for all starts: for each period some starts just outside the set still gain about .0025 ([values](outputs/scenario/review_corrections/restraint_edge.csv)). We chose a rule that gives one.

**Correction.** The comparison uses full values, damage included:
$$\mathcal G_i=\int_0^\infty e^{-\rho_it}\Bigl[\tfrac{d_ia_j}{k_j}m_j^2+\tfrac{h_i}2s_j^2-\tfrac{a_i^2}{2k_i}m_i^2\Bigr]dt,\qquad \mathcal A=\{\mathcal G_1\ge0,\ \mathcal G_2\ge0\text{ now and at every later date}\}.$$

| You asked for | Answer |
|---|---|
| Existence and consistency of the path | With decisions $\tau$ apart the path is unique for every $\tau$. $\mathcal A$ is closed, and play that starts in it stays in it. The continuous-time equation has other solutions, and we say so |
| Starts inside and on the edge of $\mathcal A$ | A deviation that starts a pipeline leads to Theorem 1. It is worth less by $\mathcal G_i\ge0$, up to $C\tau$ |
| Starts outside, delayed entry, empty pipelines | If the rival's target lacks something, the rival restricts at once, and its pipeline is in use from the next date on. If it lacks nothing, the rival is idle for one period, and waiting can lead into $\mathcal A$. Then one of the two values is negative at the start. It is not the rival's: a side whose own target lacks nothing has $\mathcal G\ge$ 500909/32592375 (U.S.) or 16264/524475 (China). So it is the deviator's own, and what waiting earns is at most $\mathcal G_i+C\tau\le C\tau$ |
| Payoffs as $\tau\to0$ | Every gain is at most $C\tau$, with one $C$ for all starts in $[0,1]^4$ |
| All states, or one path? | **All states**, at $q=\beta=0$ and in the sense of short periods. At a fixed $\tau$ it is an approximate equilibrium |

**Revised claim.** At the baseline with $q=\beta=0$ the corrected rule is an equilibrium in play with short decision periods, from every start. At positive responses we report only that restraint is worth more along one path at .35 and .7, and not at 1. **No equilibrium is claimed there.** The proof does not extend, because at a positive response a side may wait when its target lacks little.

**Files.** [Paper](manuscript/revised_paper.pdf), Section 4 and Appendix A · [note](docs/uncoupled_theorem.md#not-unique-among-all-strategies) · [code](src/weaponized/game/mutual_restraint.py) · [tests](tests/test_review_corrections.py). `verify_benchmark.py` checks one path and two constants, and its text now says so.

## 2. Small jumps

**Original claim.** At zero response and without pipeline damage there are equilibria whose restrictions drop a little at a pipeline level $\zeta(r)$, an affine function of capabilities.

**Counterexample.** Its coefficients must solve $(\kappa_1-g_l-\delta_l)c_l=\kappa_1b_l$. In our worked example with $d_1=20$ this reads $0\cdot c_1=-1$. Reproduced in exact arithmetic.

**Correction.** The condition $\kappa_1\ne g_l+\delta_l$ for every $l$ with $b_l\ne0$. It holds at the baseline and in Examples 1 to 4 ([values](outputs/scenario/review_corrections/affine.csv)). It is not needed if capabilities start at rest. The construction also needs $q_2\Gamma_1<0$, $h_1=0$ and a small box, as before, and "equilibrium" in the sense of short periods, which was not said. A deviation gains at most of order $\tau^2$ per period.

**Kept apart.** These values have a kink. Theorem S3(a) and (c) are about continuously differentiable values and do not use the construction. The supplement now says so. Nothing is claimed at positive responses.

## 3. Theorem S4(b)

**Objection.** The proof bounded the iterates and then used that bound as a contraction of their differences.

**Derivation.** With $p=\partial_yw(z')$ and $y'$ containing $p$, the derivative of one step in the direction $D$ is exactly
$$dF_n(w)[D]=\hat\rho\,D(z')+\tau A\,\partial_yD(z'),\qquad A=\frac{\gamma+(\hat\rho\kappa_1c+2e)\,p}{1-\tau\kappa_1c\,\partial_y^2w(z')},\qquad\hat\rho=1-\rho_1\tau.$$
The denominator is the implicit policy. The numerator is the rival's reply and the change of the next state.

- **Domains.** The step maps the polydisc of radii $(R,Y)$ into one with radii $(1-\tau\eta)R$ and $Y-\tau(b+\eta)$. This room pays for $\tau A\,\partial_yD$, since $\lVert A\rVert\le\hat\rho(b+\eta)$. It is used within a step and is there again in the next.
- **Differences.** $\lVert F_n(w)-F_n(\tilde w)\rVert\le(1-\rho_1\tau)\lVert w-\tilde w\rVert$ on the convex set $\lVert\partial_yw\rVert\le v_0$, for all $n$, $\tau\le\bar\tau$ and $|\beta_1|\le\bar\beta$. The factor $1-\frac12\rho_1\tau$ printed before belongs to the separate bound on the iterates.
- **Horizon and truncation.** $\lVert w_N-w^*\rVert\le C(1+N\tau)(1-\rho_1\tau)^N+C\tau$, with $C$ independent of $N$ and $\tau$. The one-step error is $C\tau^2$.
- **Order of the constants.** $Y$, $\eta$, $R$ and $v_0$, $\bar\tau$, $\bar\beta$.

**Revised claim.** The theorem's statement is unchanged. A [program](outputs/scenario/review_corrections/backward_step.csv) compares the formula with difference quotients and finds no larger ratio. That is an illustration. **General equilibrium selection stays unresolved,** and the paper says so in the same places as before.

## 4 to 8. Smaller points

- **4. Caps.** $u\le\min\{1,am/k\}\le\hat u$ replaces $u\le am/k\le\hat u$ in both places. The bound that follows uses $\hat u=\min(1,a\xi/k)$ only. So the statement and the constants .97 and .95 hold as printed.
- **5. Versions.** A measurable optimal control equals $T(u)$ for almost every date, and $T(u)$ is continuous. Limits of $u(t)$ are those of this version. States, payoffs and their limits do not depend on the choice.
- **6. Index in S1.** "Need not equal the derivative of the payoff. The two can agree." The proof uses it as an index only.
- **7. Japan.** From June to November 2024 at most 124,934 of 244,328 kg of direct exports can have been sintered magnets, 51.1337…%, printed as **51.2%** because it is an upper bound. A test builds an allocation of this size and a cut that no allocation exceeds. It assumes complete files, one or two months at sea, no kilogram used twice, and that the label's arrivals from July to January could all come from these months. It says nothing about what the exports were made of. The 48% figure was withdrawn on December 26 and stays listed as an error.
- **8. Command.** `python3 -I certificates/verify_ray.py certificates/stronger_response.json.gz` in the packet and in every other list.

## 9. Confirmed and kept

Theorem 2's three cases: inside the limit, at it, and across it. The rival-policy term of Theorem 4. A test holds its sign-changing case: $+.04323751214236-.07803408952977=-.03479657738742$.

## 10. Certificates

What we reconstructed, replayed, only sampled, and did not check is in the [ledger](docs/checkpoints/2026-12-30_referee_corrections.md#certificates). In short:

- **All three registered commands pass.** 28 of 28 cells for Theorem S2, 24 of 24 certificates for Theorem S1.
- **The third one was broken as registered.** With `-I` it stopped at an import error before it checked anything. The certificates were not at fault.
- **One hidden condition.** The bound for all exponents beyond a table needs $\rho_i+\mathrm{reach}>\mu_l$. No program tested it. It holds with a wide margin in all 210 certificates, and the programs now refuse without it.

These are author-side checks. **They do not replace yours.** The [checklist](docs/codex_verification_checklist.md) names what is left.

## 11. What the full report adds

**Changed in the text**

| Point of the report | Change |
|---|---|
| Theorem 1(b): your closed form of the last bracket | Used, with thanks. The bound is now shown by hand: below .93 for $t\le\frac23$ and below .92 above. Before, only a program showed it was below .95. A test repeats yours |
| Theorem 4: the order of the choices | $R\le1$ is fixed first, so that no constant in $O(1/Y)$ depends on $R$. Then the weights, $Y$, $R$ and last $\beta$ |
| Theorem 5(d): the curve of equal shares exists on part of the square only | Said in the theorem: within the square, and each given response of one side is met at most once |
| Corollary 2(c) presumes retaliation | $t_j,\theta_j>0$ is now a condition. Without it $q_j=0$, and leverage falls |
| Theorem S3(a): the maximum argument | Added as a second proof of one step |
| The weak inequality | The paper now says that this rule too is an equilibrium by its definition. Our first answer said no |

**Already as the report asks**

| Point | Where |
|---|---|
| The difference operator of S4(b) | Yours and ours are the same expression. The estimates you asked for are in Section 3 above |
| Theorem 3 needs the qualification at the limit | Part (b) takes over all of Theorem 2(c), with the cases at and across the limit |
| Start with $m=0$ in Theorem 1(a), and concavity on the reduced set only | Steps 1 and 2 of the proof |
| The later comparison for Japan, 117,211 of 190,374 kg | 61.57%, printed as 62%, which is rounded outward |
| A feasible allocation does not show what was shipped | Said next to the number |
| Restraint at responses .7 and 1, at several dates | Your values and [ours](outputs/scenario/uncoupled/second_equilibrium.csv) differ by less than .0003 at the start. At 1 both find that China stops preferring restraint |

**What the report does not cover, in its own words "not checked"**

- **Theorem S1.** The earlier objection is resolved. The 24 certificates were not rerun.
- **Theorem S2.** 84 sampled evaluations agree with every claim. The enclosures on whole cells were not checked.
- **Theorem 5** is confirmed as stated. That rests on the saved intervals and on your earlier recomputation, because your programs could not run. The signs of the ordinary difference of shares hold in the four cells that were open. The report does not confirm the larger minimum slopes of our second program, and we do not say that it does.
