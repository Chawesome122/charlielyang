# Supervisor handoff: corrections after the outside AI review, December 30, 2026

| | |
|---|---|
| Branch | `claude/blissful-cray-x6rdin` |
| Started from | `97eb6b7af4ff7d5093125083df6543c05d806f1d` |
| Reviewed by Codex | `094d6b214c8efc47345bbc5d5f467285cb3bd09c` |
| Release code | `b447367b29f59ae825e5727849272e5fcdd24ec6`. Both full runs used this commit |
| Results of the runs | `2d634a5b2e55e4fb86ddf2909a45beb917247ce9` |
| Answers to the full report | `842bcec01d86d893fae33238febd196c100a29fc`. This handoff is a later commit |
| Main | Unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367` |

Nothing was merged, submitted or sent to anyone. **To our knowledge no human has checked the proofs, the programs or the certificates.** One lead agent worked. **The three repairs below have been checked by their author only.** Codex has not seen them. The previous candidate stays identifiable: [its handoff](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/docs/handoffs/2026-12-27-claude-094d6b2.md).

**The full Codex report arrived after the release runs.** Until then I had worked from the summary in the assignment. Every point of it is now answered ([Section 11](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/RESPONSE_TO_REFEREE.md#11-what-the-full-report-adds)). It led to six small changes to the text and to no change in any program or saved result. The one change to a statement: Corollary 2(c) now says that it needs retaliation, $t_j,\theta_j>0$.

## What to read

| For | File |
|---|---|
| **Every objection and its answer** | [**Response to the referee**](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/RESPONSE_TO_REFEREE.md) |
| Everyone | [Paper](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/manuscript/revised_paper.pdf), 32 pages, and [supplement](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/manuscript/revised_supplement.pdf), 21 pages |
| A mathematician | [Proof packet](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/manuscript/proof_packet.pdf), 20 pages. [Where to start](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/docs/independent_review_packet.md) |
| Codex | [Short checklist](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/docs/codex_verification_checklist.md), only what changed and the enclosures |
| The supervisor | [Ledger](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/docs/checkpoints/2026-12-30_referee_corrections.md), [theorem map](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/docs/theorem_map.md), [claims](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/docs/evidence_to_claims.md) |

## The objections

| Objection | Answer | Status |
|---|---|---|
| **Second equilibrium fails at a boundary state** | Reproduced exactly, gain 679/260739. Changing $>$ to $\ge$ is not enough for all starts at once. The rule now compares full values, pipeline damage included | Resolved at zero response, for every start in $[0,1]^4$, gains at most $C\tau$. **Withdrawn at positive responses** |
| **Affine function of the small jumps need not exist** | Reproduced exactly, $0\cdot c_1=-1$. Condition added: $\kappa_1\ne g_l+\delta_l$ where $b_l\ne0$ | Narrowed |
| **Theorem S4(b), end of the proof** | The step's exact derivative is $\hat\rho D(z')+\tau A\,\partial_yD(z')$. Differences shrink by $1-\rho_1\tau$ on one domain for all horizons and short periods | Resolved. Statement unchanged |
| Caps in Theorem 1's proof | $u\le\min\{1,am/k\}\le\hat u$, twice | Resolved |
| Limits of measurable controls | Stated for the continuous version | Resolved |
| Index in Theorem S1 | "Need not equal" the derivative | Resolved |
| Japan, 48% ceiling | At most 124,934 of 244,328 kg, printed as 51.2%, with its assumptions | Resolved |
| Packet command | Argument added | Resolved |
| Certificates of S1 and S2 | All rerun here and pass | Replayed by us. Independent check outstanding |
| Points of the full report that the summary left out | Six small changes to the text | Resolved |

**Theorems 1 to 5, Corollary 1 and Theorem S3 keep their content.** Theorem 5(d) is worded more exactly. Corollary 2(c) names a condition that it had left unsaid. The three cases of Theorem 2 and the rival-policy term, which Codex confirmed, are as they were.

## The three repairs, stated exactly

**1. Second equilibrium.** Baseline, $q=\beta=0$, decisions $\tau$ apart. Let $m_j=1-r_j$ and
$$\mathcal G_i=\int_0^\infty e^{-\rho_it}\Bigl[\tfrac{d_ia_j}{k_j}m_j^2+\tfrac{h_i}2s_j^2-\tfrac{a_i^2}{2k_i}m_i^2\Bigr]dt .$$
Both refrain where $\mathcal G_1\ge0$ and $\mathcal G_2\ge0$ now and at every later date. Elsewhere both play Theorem 1. **No deviation gains more than $C\tau$, with one $C$ for all starts in $[0,1]^4$.**

- It is an equilibrium in the limit of short periods. At a fixed $\tau$ it is an approximate one.
- The old rule failed at $(.947148395429387,1,0,0)$, where waiting gains $679/260739$. Replacing $>$ by $\ge$, as Codex proposed, removes the gain at each fixed start, which meets the paper's definition. The new rule adds one bound for all starts.
- The key step is a start where one target lacks nothing. That side's own $\mathcal G$ is at least $500909/32592375$ (U.S.) or $16264/524475$ (China). So the negative value is the deviator's own, and waiting earns at most $C\tau$.
- **Withdrawn:** any second equilibrium at positive responses. At .35 and .7 restraint is worth more along one path, and at 1 it is not. That is all the paper says there.

**2. Small jumps.** Added: $\kappa_1\ne g_l+\delta_l$ for every $l$ with $b_l\ne0$. Kept: $q_2\Gamma_1<0$, $h_1=0$, zero response and a small box. The result holds in the sense of short periods. The counterexample is the paper's own example with $d_1=20$, where the equation reads $0\cdot c_1=-1$. The values have a kink, so this is separate from Theorem S3(a) and (c), which do not use it.

**3. Theorem S4(b).** With $p=\partial_yw(z')$ and $\hat\rho=1-\rho_1\tau$,
$$dF_n(w)[D]=\hat\rho\,D(z')+\tau A\,\partial_yD(z'),\qquad A=\frac{\gamma+(\hat\rho\kappa_1c+2e)\,p}{1-\tau\kappa_1c\,\partial_y^2w(z')} .$$

- **Differences:** $\lVert F_n(w)-F_n(\tilde w)\rVert\le(1-\rho_1\tau)\lVert w-\tilde w\rVert$ on $\lVert\partial_yw\rVert\le v_0$, for all $n$, $\tau\le\bar\tau$ and $|\beta_1|\le\bar\beta$.
- **Iterates:** the factor $1-\frac12\rho_1\tau$ belongs to their separate bound. The old proof mixed the two.
- **Result:** $\lVert w_N-w^*\rVert\le C(1+N\tau)(1-\rho_1\tau)^N+C\tau$, with $C$ independent of $N$ and $\tau$.

## Found on the way

- **The registered command for binding limits did not run.** With `-I` it stopped at an import error. Repaired. The certificates were not at fault.
- **A hidden condition in the certificate programs.** Their bound for all exponents beyond a table needs the table to be long enough. No program tested it. It holds in all 210 certificates with a wide margin, and the programs now refuse without it.

## Certificates

Run once more on the release code after the last change to the programs:

| Command | Result |
|---|---|
| `python3 -I certificates/verify_benchmark.py` | Exit 0 |
| `python3 -I certificates/verify_ray.py certificates/stronger_response.json.gz` | Exit 0, 28 of 28 cells |
| `python3 -I certificates/verify_binding.py certificates/binding.json.gz certificates/binding_wide.json.gz` | Exit 0, 24 of 24 |

Two binding certificates pass by a thin margin: multiplier falls of at least .0000497 and .0000833, which the command prints as `0.0000`. The program requires them to be positive in exact arithmetic.

| Level of check, all on the author's side | What |
|---|---|
| Derived again by hand | The residual, the operator bounds with and without weights, the bound beyond the table, the fixed point, the derivative bounds, the rest state, the joins along a ray, the binding region |
| Replayed | The three commands above. The 139 cells of Theorem 5, by both programs, in the release runs |
| Sampled | All 28 cells of S2 and 24 of 139 of Theorem 5, from the game's own formulas. No bound exceeded |
| **Not derived again** | The joins of the 139 cells, and the sensitivities in the second program. Replayed only |

## What stays unresolved

1. **Selection among equilibria.** Every statement that leverage rises is about one family.
2. A second equilibrium when targets respond, and whether other continuous strategies are equilibria.
3. Small jumps at positive responses.
4. The empirical response of any target. No parameter is estimated.
5. The missing R02 original.

## Validation

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 136 | 136 |
| Tests passed / failed / skipped | 1,086 / 0 / 0 | 1,082 / 0 / 4 |
| Validation checks / failed | 15,996 / 1 | 15,996 / 1 |

In both the only failure is the missing R02 original, so `validate.py` and the pipeline exit with 1. **This is not a fully passing validation.**

- **Before any rebuild,** the committed claim register was checked against the committed evidence: 186 claims, no problems.
- **Host against container:** 615 of 615 compared outputs are identical, and so are all 186 claims. In a wider comparison of 737 result files, 727 are identical. The other 10 differ only in run times or the Python version.
- **Papers:** built with every citation resolved, with the same text in both runs. The packet's numbers agree with the paper's.
- **Skipped in the container:** 4 tests that need Git history. They pass on the host.

Everything was run again, because proofs, a result folder, the certificate programs and the pipeline changed. Records: [validation](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/outputs/diagnostics/claude_corrections_validation.json), [container report](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/outputs/diagnostics/claude_corrections_container_replay.json). The large saved games were re-audited and not solved again. Both runs used one machine. No second machine was used.

Tests check code, printed numbers and stated assumptions. They do not check a written proof.


**After these runs** the paper, supplement and packet were rebuilt with the six changes, without warnings or open references. The whole test suite was run again on that text: 1,088 passed, none failed, with two new tests. The two pipelines were not run again, because no program or saved result changed.

The previous release's figures stay on record: 1,062 host tests, 1,058 in the container with 4 skipped, 606 of 606 outputs, 186 of 186 claims, and the same single failure.

## Audits

| | Before | Now |
|---|---|---|
| Original audit, verified | 20 of 85 | 20 of 85 |
| Revised gates verified within scope | 7 of 10 | 7 of 10 |
| National magnet forecast cells | 0 of 12 | 0 of 12, all unestimated |

No grade was changed. The locked Australian forecast and the pinned configuration are untouched.

## The smallest next tasks

**Codex**

1. Try to break the three repairs: the four cases of the second equilibrium, the difference operator of S4(b), the small jumps.
2. Run the two long commands, and look at the joins of the 139 cells and the two thin margins.

**A human specialist in differential games**, in this order: the second equilibrium's four cases, the contraction in S4(b), then Theorem 1(b) and the norm in Theorem 4.

**You:** author statements ([AR-14](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/ACTION_REQUIRED.md)) and the R02 original ([AR-10](https://github.com/Chawesome122/charlielyang/blob/842bcec01d86d893fae33238febd196c100a29fc/ACTION_REQUIRED.md)).
