# One equilibrium branch, and what is known about others

**Results.**

1. The 139 certified cells carry **one connected real-analytic equilibrium branch** over every response pair in [−.7, .7]².
2. **Each certified policy has one rest state in its box, and every path from the box approaches it.** Proved exactly on all 139 cells.
3. **A stronger response by the target lowers long-run leverage against it, and the share kept, at every pair in the square.** Between .27 and .76 log points per unit of response.
4. **There is at most one retention tie at each level of either response, and all ties lie on one increasing curve.** For 13 levels of China's response, the U.S. response at which both sides keep equal long-run shares is **bracketed with certified signs**. It exceeds China's response at every one.
5. **Withdrawn:** an earlier search for other equilibria through 32 closed equations at a rest state. [The equations are wrong](#withdrawn-a-closed-system-at-the-rest-state). Results 1 to 4 never used them.

An independent AI referee checked result 1 and the bracketed ties on the review commit. Results 2 to 4 are newer. The referee proposed a separate contraction bound that supports result 2 and has not seen the program behind results 2 to 4.

All parameters are hypothetical.

[Verifier](../certificates/verify_connection.py) · [Links](../outputs/scenario/feedback_certificates/connection.json) · [Run](../scripts/run_equilibrium_branch.py) · [Tie brackets](../outputs/scenario/feedback_certificates/tie_brackets.csv) · [Omitted curvature](../outputs/scenario/feedback_certificates/omitted_curvature.csv) · [Interior theory](feedback_certificates_review.md)

## Why the cells needed connecting

Each cell proves an equilibrium that is unique only in a small ball around that cell's polynomial. Two neighbouring cells could in principle hold different equilibria on their shared edge. Earlier results that compared points across cells assumed they did not.

## Link test

Take two touching cells $a,b$, a response pair in both, and a polydisc $c$ inside both state polydiscs. Let $P$ be cell $a$'s polynomial there, $\mathcal L$ its linear operator, and $G$ and $q$ the inverse and quadratic constants on $c$.

**Lemma.** The equilibrium system has at most one solution $V$ on $c$ with $\|\mathcal L(V-P)\|<1/(2qG^2)$.

*Proof.* Solutions correspond to fixed points of $S\mapsto-E+Q(\mathcal L^{-1}S)$. The quadratic part satisfies $\|Q(w)-Q(w')\|\le qG^2(\|S\|+\|S'\|)\|S-S'\|$, which is strictly less than $\|S-S'\|$ inside the ball. ∎

The verifier bounds the left side for both cells' true solutions, using exact rationals. If both pass, the solutions agree on $c$ at that pair. The inequality is strict and continuous in the responses, so they agree nearby. Both are analytic in states and responses, so they agree on their whole common domain.

**Third-cell rule.** If $a=b$ and $b=c$ on their common domains and one pair lies strictly inside all three parameter polydiscs, then $a=c$ on an open set and so everywhere on their common domain.

| | Count |
|---|---:|
| Cells | 139 |
| Touching pairs, corners included | 432 |
| Linked directly | 431 |
| Linked through a third cell | 1 |
| Unlinked | 0 |

The one indirect pair is at the corner (−.7, .7). Its two solutions are within 7.82e−5 against a required 7.16e−5.

The branch does not extend beyond the square by this argument. The binding equilibria and the complementarity scenario are separate results and are not joined to it.

## The retention tie

At each level of China's response, exact intervals show China keeping the larger long-run share at the lower end and the United States at the upper end.

| China's response | U.S. response at the tie lies in |
|---:|---:|
| −.7 | −.6014 to −.5914 |
| −.6 | −.4937 to −.4897 |
| −.5 | −.397 to −.377 |
| −.4 | −.2873 to −.2773 |
| −.3 | −.2375 to −.1175 |
| −.2 | −.1428 to −.0028 |
| −.1 | −.038 to .102 |
| 0 | .0667 to .2067 |
| .1 | .1415 to .3415 |
| .2 | .2462 to .4462 |
| .3 | .441 to .461 |
| .4 | .5507 to .5607 |
| .5 | .6554 to .6654 |

- **Existence.** The interval at each end holds for every interior steady state in the box, because the enclosing radius uses a Lipschitz bound valid on the whole box. Along the segment, Browder's theorem gives a connected set of steady states over the responses. The share gap changes sign on it, so a tie exists in the bracket.
- **Width.** Middle brackets are wide because those cells carry larger certified errors. The numerical ties are accurate to about .001.
- **Upper corner.** At (.7, .7) China's lead is certified.
- **One tie per level.** Proved in the next section. The sign inside a bracket remains undecided.

## One rest state, and signs on the whole square

[Verifier](../certificates/verify_rest.py) · [Run](../scripts/run_rest_state.py) · [Signs](../outputs/scenario/rest_state/signs.csv) · [All cells](../outputs/scenario/rest_state/tiles.json)

Signs of policy derivatives do not settle these questions, because the rest state moves too. The program therefore works with the certified policy itself, $u=p+d$, where $p$ is a known polynomial and $d$ is analytic with coefficients summing to at most $e$.

1. **Derivatives of the unknown part.** Write $d=\sum_e d_ex^e$ with $\sum_e|d_e|\le e_{\max}$. If $|x_l|\le t<1$ and the other coordinates are at most one in size, then $|\partial_{x_l}d|\le\sum_e|d_e|e_lt^{e_l-1}\le e_{\max}\max_nnt^{n-1}$. The bound covers states and responses alike, because the certified norm sums over both. The maximum is over integers: the sequence rises until $n=t/(1-t)$ and then falls.
2. **Squeeze.** Suppose all paths are in a box $B$ after some common time, and that states in $B$ give actions in $[\underline u_i,\bar u_i]$. Since $\dot s_i=\kappa_i(u_i-s_i)$, every pipeline is within $[\underline u_i-\epsilon,\bar u_i+\epsilon]$ after a further common finite time. At those pipelines $\dot r_i$ is negative above the upper rest point and positive below the lower one, so after another common time $r_i$ is within $\epsilon$ of the interval between them. With $\epsilon=2^{-24}$ this gives a smaller box, and finitely many repetitions give a small box $B$ that every path enters by a common time and does not leave again.
3. **Contraction.** For $x,y\in B$ the difference of the drifts is $\bar J(x-y)$ with $\bar J$ the average Jacobian on the segment, which lies in the convex box. Every entry of $\bar J$ is in the verified interval for that entry. In the norm $\max_i(|r_i|,|s_i|/w)$ the logarithmic norm of $\bar J$ is at most the largest of
$$-(g_ie^{\beta_is_i}+\delta_i)+w\,|\beta_i(1-r_i)g_ie^{\beta_is_i}|,\qquad \kappa_i\Bigl(\partial_{s_i}u_i-1+|\partial_{s_j}u_i|+\tfrac1w\sum_k|\partial_{r_k}u_i|\Bigr),$$
with the worst values on $B$. The verifier finds it at most $-.10$ on every cell. So two paths in $B$ approach each other at that rate. A rest state is a constant path, so it lies in $B$ and there is at most one. One exists by Brouwer's theorem on the invariant box. Every path from the invariant box converges to it exponentially. The rate holds inside $B$, that is, after the common entry time.
4. **Signs.** At rest $s_i=u_i$ and $r_i/(1-r_i)=(g_i/\delta_i)e^{\beta_iu_i}$, so $dr_l=r_l(1-r_l)(\beta_l\,ds_l+s_l\,d\beta_l)$. Inserted in $u=u(r,s,\beta)$ this gives $M\,ds=(\partial_{\beta_j}u+\partial_{r_j}u\,r_j(1-r_j)s_j)\,d\beta_j$ with $M_{il}=\delta_{il}-\partial_{s_l}u_i-\partial_{r_l}u_i\,r_l(1-r_l)\beta_l$. The program encloses $M$ on $B$, refuses if its determinant may vanish, and solves by Cramer's rule in rational intervals rounded outward. Then $d\ln L_i=ds_i/u_i-r_i(\beta_ids_i+s_id\beta_i)$, and the share kept subtracts $d\ln u_i$ at the start.
5. **One function over the square.** Neighbouring cells have different state boxes, and each statement above concerns the cell's own box. All boxes contain the start $z_*$. On a shared response pair the two policies agree near the path from $z_*$, which stays in both boxes. That path converges to both rest states, so they are the same. Long-run leverage and the shares kept are therefore single-valued functions on the whole square, and a sign that holds on every cell is a sign on the square.

**A second route to the unique rest state.** The referee bounded the same policies on the larger set $r_i\ge.4$ with absolute coefficient sums and a different norm. We reran that calculation: the largest row sum is .5844, so the pipeline rate is at most $-.5(1-.5844)<-.2$ and the overall logarithmic norm at most $-.07$. It uses the saved error bounds. Two different estimates thus agree on result 2. Neither says anything about equilibria with other policies.

| Effect of a stronger response, log points per unit | Range over the square, rounded outward | Sign certified on |
|---|---:|---:|
| China's response on long-run U.S. leverage | −.76 to −.27 | 100% |
| U.S. response on long-run Chinese leverage | −.76 to −.28 | 100% |
| China's response on the share the U.S. keeps | −.71 to −.15 | 100% |
| U.S. response on the share China keeps | −.71 to −.17 | 100% |
| China's response on the U.S. lead in shares | −.78 to −.02 | 100% |
| U.S. response on the U.S. lead in shares | +.02 to +.78 | 100% |
| Either response on the *same* side's own leverage | −.15 to +.06 | 60% |

**The tie: what is shown where.**

| Statement | Range | Reason |
|---|---|---|
| At most one tie per level of either response | Whole square | The gap falls strictly in China's response and rises strictly in the U.S. response |
| A tie exists | Each of 13 levels of China's response from −.7 to .5 | Certified opposite signs |
| A tie exists | *Every* level of China's response from −.7 to .5 | Between two levels with ties at $y'<y''$ the gap is negative at $y'$ and positive at $y''$ |
| The ties form one increasing analytic curve | Where they exist | The two rows above and the implicit function theorem |
| Existence above .5 | Not shown | At (.7, .7) China's lead is certified |

Its slope is [.997 at zero](weak_response_theorem.md). The interval bounds on the slope elsewhere are too wide to be useful.

**A second program settles what these bounds left open.** [`verify_difference.py`](../certificates/verify_difference.py) was written by an AI worker inside the project on December 26, 2026. It shares no code with the first program but follows the same argument. It repeats existence, the rest state and all signs above on the 139 cells with tighter bounds. [Results](../outputs/scenario/independent_checks/second_verifier.csv)

| Left open by the first program | Second program, whole square |
|---|---|
| The *same* side's response on its own long-run leverage, 60% certified | Lowers it, by .010 to .087 per unit |
| The *ordinary* difference of the two shares. The first program signs their ratio, and its bounds leave the difference undecided on 4 cells | Falls by .036 to .230 in China's response, rises by .041 to .237 in the U.S. response |
| Values at the start $z_*$ | Each side's value falls in its target's response, rises in its own, and rises when both rise together |

*Not settled:* whether a side's own response lowers the share it keeps. That is undecided on 14 cells.

**What this is not.** The rest state is unique *given the certified policy*. Another feedback equilibrium could have another policy.

## Withdrawn: a closed system at the rest state

Earlier versions said that at a smooth interior rest state all third derivatives drop out, so that the rest state, gradients and Hessians solve 32 equations in 32 unknowns. **That is false.** An independent AI referee found the error.

Differentiate $\rho_iV_i=\pi_i(z,u)+F\cdot\nabla V_i$ in $z_a$ and $z_b$ where $F=0$. The third derivatives that multiply $F$ vanish, and player $i$'s own policy curvature drops out because $\partial H_i/\partial u_i=0$. The rival's does not:
$$C_i\,\partial_{ab}u_j=C_i\sum_k(K^{-1})_{jk}\,\kappa_k\,\partial_{ab}\partial_{s_k}V_k,\qquad C_i=q_iu_i-d_i(1-r_j)+\kappa_j\partial_{s_j}V_i .$$

[A new exact program](../certificates/verify_curvature.py) encloses this term at the true rest state of the certified equilibria.

| Responses (China, U.S.) | Second-order equations | Changed by a certified nonzero amount |
|---|---:|---:|
| (0, 0) | 20 | 0 |
| (.7, .7) | 20 | 15 |
| (−.7, −.7) | 20 | 16 |
| (.7, −.7) and (−.7, .7) | 20 each | 15 each |

At (.7, .7) the largest term, in the U.S. equation with $a=b=r_2$, lies in [.0101908, .0102791]. The referee's separate calculation gave [.0101904, .0102796]. At zero response policies are linear and the term is zero for the certified equilibrium. It need not be zero for other candidates.

So the certified equilibrium itself does not satisfy the 32 equations. The 4 to 15 roots per case solve a quadratic truncation. They are not equilibrium candidates, and their number and stability say nothing about multiplicity or uniqueness. We withdraw all statements based on them. The old files remain as history and are [marked](../outputs/scenario/feedback_certificates/superseded.json). No current result reads them.

**What is known about other equilibria:** nothing beyond local uniqueness in each certificate's ball. Equilibria with other policies, with kinks, or with history-dependent strategies are not excluded.
