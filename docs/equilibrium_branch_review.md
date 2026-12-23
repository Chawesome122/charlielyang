# One equilibrium branch, and what is known about others

**Results.**

1. The 139 certified cells carry **one connected real-analytic equilibrium branch** over every response pair in [−.7, .7]².
2. **Each certified policy has one rest state in its box, and every path from the box approaches it.** Proved exactly on all 139 cells.
3. **A stronger response by the target lowers long-run leverage against it, and the share kept, at every pair in the square.** Between .28 and .76 log points per unit of response.
4. **There is at most one retention tie at each level of either response, and all ties lie on one increasing curve.** For 13 levels of China's response, the U.S. response at which both sides keep equal long-run shares is **bracketed with certified signs**. It exceeds China's response at every one.
5. A numerical search finds other algebraic candidates at rest. In every case tried, exactly one of them is stable, and it is the certified branch. **This is evidence and not a uniqueness proof.**

All parameters are hypothetical.

[Verifier](../certificates/verify_connection.py) · [Links](../outputs/scenario/feedback_certificates/connection.json) · [Run](../scripts/run_equilibrium_branch.py) · [Tie brackets](../outputs/scenario/feedback_certificates/tie_brackets.csv) · [Candidates](../outputs/scenario/feedback_certificates/rest_candidate_counts.csv) · [Interior theory](feedback_certificates_review.md)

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

1. **Derivatives of the unknown part.** For $|x_l|\le t<1$, $|\partial_{x_l}d|\le e\max_n nt^{n-1}$. This holds in the states and in the two responses alike.
2. **Squeeze.** If all states in a box $B$ give actions in $U$, then every path's pipeline ends up in $U$ (up to an arbitrarily small margin, which the program adds), and capability ends up between the rest points at the ends of $U$. Repeating this shrinks the invariant box to a small box that every path enters.
3. **Contraction.** In that box the closed-loop Jacobian has a negative logarithmic norm in $\max(|r_i|,|s_i|/w)$. So two paths approach each other at a fixed rate, at least .10 a year in every cell. A rest state exists by Brouwer's theorem, it is unique, and all paths from the invariant box converge to it.
4. **Signs.** Implicit differentiation at the rest state gives rational intervals for the derivatives of long-run leverage, the share kept and the gap between the two sides' shares.

| Effect of a stronger response, log points per unit | Range over the square | Sign certified on |
|---|---:|---:|
| China's response on long-run U.S. leverage | −.76 to −.28 | 100% |
| U.S. response on long-run Chinese leverage | −.75 to −.29 | 100% |
| China's response on the share the U.S. keeps | −.70 to −.16 | 100% |
| U.S. response on the share China keeps | −.71 to −.17 | 100% |
| China's response on the U.S. lead in shares | −.78 to −.02 | 100% |
| U.S. response on the U.S. lead in shares | +.02 to +.77 | 100% |
| Either response on the *same* side's own leverage | −.15 to +.05 | 60% |

**The tie.** The gap falls strictly in China's response and rises strictly in the U.S. response. So each level has at most one tie, and the implicit function theorem makes the ties an increasing analytic curve. The 13 brackets lie on it. Its slope is [.997 at zero](weak_response_theorem.md). The interval bounds on the slope elsewhere are too wide to be useful.

**What is still open.** The last row: whether one's own adaptation lowers one's own long-run leverage. It does at zero (−.04), and the bounds do not settle it for 40% of the square.

**What this is not.** The rest state is unique *given the certified policy*. Another feedback equilibrium could have another policy.

## Other equilibria

If policies are interior and the values are three times differentiable at a rest state, third derivatives drop out there. The rest state, four gradients and Hessians of both players then solve a closed system of 32 equations in 32 unknowns. Newton's method was started from 1,200 random points for each of seven cases.

| Responses (China, U.S.), complementarity | Roots found | Within action limits | Stable |
|---|---:|---:|---:|
| (0, 0), .15 | 15 | 15 | 1 |
| (.7, .7), .15 | 11 | 11 | 1 |
| (−.7, −.7), .15 | 10 | 5 | 1 |
| (.7, −.7), .15 | 12 | 9 | 1 |
| (−.7, .7), .15 | 11 | 9 | 1 |
| (.7, .7), .4 | 4 | 4 | 1 |
| (0, 0), .4 | 14 | 14 | 1 |

Both random seeds find the stable root in every case. In the five baseline cases it lies inside the certified steady-state interval.

**What the unstable roots mean.** At such a point the players' own policies drive the state away. No equilibrium has been constructed from any of them. They are not excluded either: a smooth equilibrium could have an unstable rest point together with another attractor.

**What this search cannot see.** Rest states with an action at a limit, equilibria with kinks or jumps, history-dependent strategies, and roots that Newton's method missed.
