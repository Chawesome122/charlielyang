# Exact feedback equilibria over the whole registered response range

This is a separate mathematical result. Every parameter is hypothetical, and nothing here calibrates either government's preferences. It replaces the existence section of the [first-iteration note](response_continuation_review.md), whose inverse argument had a gap that is explained and closed below.

**Results.**

1. **Existence for every response pair in [−.7, .7]².** For each pair of adaptation responses, equal or unequal, positive or negative, the game has an exact stationary Markov equilibrium in interior feedback policies. It holds on an explicit invariant box containing the registered start. The square is covered by 139 pinned certificates with no gaps.
2. **The −.7 case is resolved.** The earlier refusal came from the norm estimate. It was not caused by a poor polynomial, and there is no mathematical obstruction there.
3. **A general sufficient condition.** Any game of this form with interior zero-response policies and a small enough pipeline-damage coefficient has an exact equilibrium for all small enough responses. The condition is explicit.
4. **A six-parameter region.** One certificate covers both responses in ±.2 together with independent ±10% changes in both growth rates and both depreciation rates.
5. **Signed comparative statics**, certified across the square, are in the [last section](#what-the-certified-equilibria-say).

[Verifier](../certificates/verify_certificate.py) · [How to check](../certificates/README.md) · [Search code](../src/weaponized/game/analytic_feedback.py) · [Outputs](../outputs/scenario/feedback_certificates) · [Tests](../tests/test_certificate_verifier.py)

## What was wrong before

The first note bounded $\|\mathcal Lw\|$ from below and concluded that $\mathcal L$ is invertible. A lower bound gives injectivity and a closed range. It does not give surjectivity. For example, the right shift on sequences preserves the norm and is not onto. The fixed-point step needs $\mathcal L^{-1}$ on the whole space, so the published argument was incomplete.

The conclusion was correct. The same quantities that were already being checked give a Neumann series, as shown next, so no earlier certificate has to be withdrawn. All 15 were pinned and re-verified by new code.

Two smaller points were also tightened. Start values and actions were computed in floating point and padded. They now come from rational arithmetic with outward decimal rounding. The invariant box must lie strictly inside the polydisc, because that is what makes the policies Lipschitz up to the edge of the box.

## Setting

The indices are $i$ for the initiator and $j\ne i$ for the rival. Capability targeted by $i$ is $r_i$ and its pipeline is $s_i$:

$$\dot r_i=g_i(1-r_i)e^{\beta_is_i}-\delta_ir_i,\qquad \dot s_i=\kappa_i(u_i-s_i),\qquad u_i\in[0,1],$$
$$\pi_i=a_iu_i(1-r_i)-d_iu_j(1-r_j)-\tfrac12k_iu_i^2-\tfrac12h_is_j^2+b_ir_j+q_iu_iu_j .$$

Let $K=\begin{pmatrix}k_1&-q_1\\-q_2&k_2\end{pmatrix}$ with $\Delta=\det K>0$ and $k_i>0$. Interior stage policies satisfy $(Ku)_i=a_i(1-r_i)+\kappa_i\partial_{s_i}V_i$. The stationary system is $\rho_iV_i=\pi_i(z,u)+F(z,u)\cdot\nabla V_i$.

**Exact expansion.** Take a polynomial pair $P$ with policies $u_P$ and residual $E$. Write $V=P+w$ and $\delta u=K^{-1}(\kappa_k\partial_{s_k}w_k)_k$. Then the system is exactly $\mathcal Lw=-E+Q(w)$, where

$$(\mathcal Lw)_i=\rho_iw_i-F\cdot\nabla w_i-c_i\,\delta u_j,\qquad c_i=\partial_{u_j}\pi_i+\kappa_j\partial_{s_j}P_i,\qquad Q_i(w)=\tfrac12k_i\delta u_i^2+\kappa_j\,\delta u_j\,\partial_{s_j}w_i .$$

This follows from the first-order condition at $u_P$ and from payoffs being quadratic and drift affine in actions. Computer algebra confirms it with every parameter symbolic.

## Existence theorem

**Space.** Fix a center $c$ and radii $R$, and write $z_l=c_l+R_l\eta_l$. Let $X$ be the pairs of power series in $\eta$ with $\|w\|=\sum_{k,e}|w_{k,e}|<\infty$. It is a Banach space, and the norm is submultiplicative. When a cell of parameters is treated, the parameters are extra variables $\tau$ with $|\tau_j|\le1$ and enter the same norm.

**Splitting.** Write $F_l/R_l=-\mu_l\eta_l+G_l$, where $\mu_l$ comes from the coefficient on the own coordinate, and assume $\mu_l>0$. Let

$$(Aw)_{k,e}=(\rho_k+\mu\cdot e)\,w_{k,e},\qquad D(A)=\Big\{w:\sum_{k,e}(\rho_k+\mu\cdot e)|w_{k,e}|<\infty\Big\},$$
$$(Bw)_i=\sum_lG_l\,\partial_{\eta_l}w_i+\sum_k c_i\,(K^{-1})_{jk}\frac{\kappa_k}{R_{s_k}}\partial_{\eta_{s_k}}w_k ,\qquad \mathcal L=A-B .$$

$A$ is diagonal with entries at least $\rho_k>0$, so it is a bijection from $D(A)$ onto $X$. On $D(A)$ each derivative satisfies $\|\partial_{\eta_l}w_k\|\le\mu_l^{-1}\|Aw\|$, so $B$ maps $D(A)$ into $X$ and $T=BA^{-1}$ is bounded on $X$.

**Lemma.** If $\|T^n\|<1$ for some $n$, then $\mathcal L=(I-T)A$ is a bijection from $D(A)$ onto $X$, with $\|A\mathcal L^{-1}\|\le(1+\|T\|+\dots+\|T\|^{n-1})/(1-\|T^n\|)$.

*Proof.* $I-T$ is a factor of $I-T^n$, which a Neumann series inverts. The factors commute, so $(I-T)^{-1}=(I+T+\dots+T^{n-1})(I-T^n)^{-1}$. ∎

**One application.** Since $T$ acts on monomials, its norm is its largest column sum. That gives $\|T\|\le\max_{k,l}L_{kl}/\mu_l$, with $L_{kl}=\|G_l\|$ plus, when $l=s_k$, the strategic term $\sum_i\|c_i\||(K^{-1})_{jk}|\kappa_k/R_{s_k}$. In the first note's notation this is $\max(1-\sigma_{kl}/\mu_l)$. It is below one exactly when every $\sigma_{kl}$ is positive. **This closes the gap for all 15 earlier certificates.**

**Two applications.** The strategic term sends component $k$ to the other component, where it can act only along the other pipeline. One application can therefore exceed one while two do not. For large $|e|$ only the direction $y_l\propto\mu_le_l$ matters, and $T$ behaves like the $2\times2$ matrix

$$M(y)=\Big(\sum_l\frac{\|G_l\|}{\mu_l}y_l\Big)I+\Big(\frac{\|c_i\||(K^{-1})_{jk}|\kappa_k}{R_{s_k}\mu_{s_k}}\,y_{s_k}\Big)_{i,k}.$$

The off-diagonal entries carry $y_{s_1}$ and $y_{s_2}$, which cannot both be one. The verifier bounds $\|T^2\|$ over every monomial. It enumerates all exponents with $\mu\cdot e\le4$ (or 8, or 12), and bounds the rest by a quadratic form on the simplex.

**Contraction.** Let $G$ bound $\|A\mathcal L^{-1}\|$. There is an explicit $q$ with $\|Q(w)-Q(w')\|\le q(\|Aw\|+\|Aw'\|)\|A(w-w')\|$. If $4qG^2\|E\|<1$, the map $S\mapsto-E+Q(\mathcal L^{-1}S)$ contracts the ball $\|S\|\le2\|E\|$. So $V=P+w$ solves the system, with $|w_i|\le2G\|E\|/\rho_i$. In a parameter cell $w$ is analytic in $\tau$ as well.

**From the equations to an equilibrium.** Let $B$ be a box strictly inside the polydisc, with these properties:

- it is forward invariant for every pair of measurable actions in $[0,1]$;
- the exact policies stay strictly inside $(0,1)$ on it.

The policies are analytic near $B$, hence Lipschitz. Against the rival's feedback, any measurable own action gives a unique absolutely continuous path that stays in $B$. The own Hamiltonian is strictly concave in the own action, so the interior stationary point is its unique maximizer over $[0,1]$. Integrating $\frac{d}{dt}(e^{-\rho_it}V_i)$ along the path, and using that $V_i$ is bounded on $B$, shows that no deviation gains from any state in $B$. The feedback path attains equality. ∎

## A general sufficient condition

**Theorem.** Let $\rho_i,\kappa_i,k_i,g_i>0$, $\delta_i\ge0$ and $\Delta>0$. Suppose the zero-response policies $u^0_i=[k_ja_i(1-r_i)+q_ia_j(1-r_j)]/\Delta$ are strictly inside $(0,1)$ on a box of capabilities that is invariant at zero response with strict inward drift. Put $\eta_i=\kappa_jh_i/(\rho_i+2\kappa_j)$. If

$$\max_k\sum_i\eta_i\,|(K^{-1})_{jk}|<1\qquad(j\ne i),$$

then there is $\varepsilon>0$ such that an exact interior stationary Markov equilibrium exists on that box for all $|\beta_1|,|\beta_2|<\varepsilon$, and for all parameters within $\varepsilon$ of the given ones.

*Proof.* At zero response capability evolves on its own and the own pipeline has no value. The quadratic polynomial $P$ then solves the system exactly, so $E=0$. Its only quadratic pipeline term is $-h_is_j^2/(2(\rho_i+2\kappa_j))$. Center capabilities at their rest points, fix their radii, and let both pipeline radii equal $S$. The capability rows of $L$ vanish because the drift is affine. In the pipeline rows $\|G\|=O(1/S)$ and $\|c_i\|=\eta_iS+O(1)$. So the one-application bound tends to the left side of the condition as $S\to\infty$. Fix an $S$ for which it is below one. For fixed radii, every quantity in the test is a continuous function of the parameters. The strict inequalities therefore survive on a neighbourhood, where $E$ is small. ∎

At the registered baseline the left side is .0245. The condition is sufficient only. Since $\eta_i<h_i/2$, it holds whenever $h_1+h_2$ is below $2\Delta/\max(k_i,|q_i|)$. The six-parameter certificate puts numbers on one such neighbourhood.

## Certificates

| Certificate (response of China, of U.S.) | One application | Two applications | Contraction | Action margin | Largest action error |
|---|---:|---:|---:|---:|---:|
| −.7, −.7 | 1.122 | 0.9396 | 1.2e-03 | 0.2433 | 5.9e-06 |
| −.7, .7 | 1.165 | 0.9751 | 2.5e-02 | 0.2464 | 5.1e-05 |
| 0, 0 | 0.345 | 0.1002 | 1.1e-10 | 0.2941 | 6.4e-11 |
| .7, −.7 | 1.163 | 0.9647 | 1.1e-02 | 0.2401 | 3.1e-05 |
| **.7, .7** | 1.010 | 0.8779 | 2.1e-03 | 0.2181 | 2.5e-05 |
| Substitution scenario, .7 | 1.100 | 0.9642 | 2.4e-02 | 0.1031 | 8.1e-05 |
| Response square, 139 cells (worst) | 1.174 | 0.9934 | 7.0e-01 | 0.2118 | 3.2e-03 |
| Region: responses (−0.70,−0.70) ±0.005, rates ±0.50% | 1.136 | 0.9772 | 4.8e-01 | 0.2420 | 8.9e-04 |
| Region: responses (+0.00,+0.00) ±0.2, rates ±10.00% | 0.758 | 0.5737 | 5.4e-01 | 0.2384 | 3.9e-02 |
| Region: responses (+0.70,−0.70) ±0.0025, rates ±0.25% | 1.169 | 0.9667 | 3.2e-01 | 0.2378 | 8.3e-04 |
| Region: responses (+0.70,+0.70) ±0.01, rates ±1.00% | 1.051 | 0.9162 | 1.4e-01 | 0.2110 | 1.1e-03 |

Every number is an upper bound rounded up, except the margin, which is rounded down. (Several entries were rounded to nearest before December 23, 2026. The referee found four of them. All are now rounded in the safe direction by a script and tested.) The uniqueness that comes with each certificate is local, inside a ball of analytic value functions. Neighbouring cells were later [joined into one proved branch](equilibrium_branch_review.md).

## Why −.7 failed, and what that shows

| Attempt at −.7 | Best one-application ratio |
|---|---:|
| First iteration's radii | refused |
| Free center and four free radii | 1.029 |
| Sheared coordinates (12 shears) | no gain over zero shear |
| Capability scale varying with the pipeline | 1.034 |
| Curved pipeline coordinate | 1.035 |
| Higher degree (residual fell to 5e−10) | unchanged |
| Smaller deviation set (start capability .30) | 1.031 |
| **Two applications** | **.940, certified** |

These ratios except the last are floating-point search results. The polynomial was never the problem, since its residual was already tiny. A smaller state box did not help either. The strategic term needs a pipeline radius of about .7 whatever the box, and over that radius $e^{\beta s}$ varies too much for a one-application bound. Counting two applications removes the double charge. The earlier refusal therefore described the estimate and carried no information about existence.

**Resolved later.** The registered complementarity scenario ($q=.4$, $\beta=.7$) was refused here because of the norm. A weighted norm certifies it, with both actions at least .078 inside their limits. An earlier version of this paragraph said that a limit binds in that scenario. That holds only for the zero-response stage game. Equilibria where a limit does bind are treated in the [binding-action note](binding_action_theorem.md). Nothing is claimed about responses beyond ±.7.

## What ill-posedness does and does not say

The linearization has complex characteristic speeds in an open cone of directions, as the first note shows. That makes the linearized terminal-value problem, with frozen coefficients, ill-posed in Sobolev and smooth classes. Published work reports the same generic feature for feedback Nash systems and builds existence in other ways: Bressan and Shen (2004) for the Cauchy problem, and Bressan and Priuli (2006) for infinite-horizon existence, uniqueness and counterexamples. Bressan's tutorial states that the Cauchy problem is usually ill-posed in two or more state dimensions. We read abstracts and search excerpts of these works, and the full papers still need to be checked. One search found no computer-assisted existence proof for a stationary feedback Nash system. That is not evidence of novelty.

The theorem is consistent with ill-posedness. It uses an analytic norm with fixed radii in which contraction toward the steady state dominates. It gives no estimate in weaker norms and no stability under rough perturbations of the policies.

## What the certified equilibria say

Everything here uses the hypothetical baseline with growth .12 and .10, and depreciation .08 and .07, for the capabilities targeted by the U.S. and China. "China's response" is the adaptation of the capability that the U.S. restricts.

| Responses (China, U.S.) | U.S. action | China action | U.S. value | China value | U.S. long-run share kept | China long-run share kept |
|---|---:|---:|---:|---:|---:|---:|
| −.7, −.7 | .7565 | .7535 | .1977 | .2906 | .408 | .428 |
| 0, 0 | .7059 | .7059 | .2946 | .3951 | .286 | .300 |
| .7, .7 | .6600 | .6616 | .3774 | .4753 | .220 | .231 |
| .7, −.7 | .6722 | .7410 | .0475 | .6248 | .227 | .408 |
| −.7, .7 | .7449 | .6747 | .5279 | .1415 | .388 | .238 |

Actions and values are at the registered start. Rigorous intervals are in [equilibrium_points.csv](../outputs/scenario/feedback_certificates/equilibrium_points.csv). The largest action error in this table is below .0002. The long-run share is leverage at the certified interior steady state divided by leverage at the start. The enclosure comes from a Brouwer argument.

**Certified signs over the square.** Analytic dependence on the responses gives rigorous slope bounds on each tile.

| Raising | Own start action | Rival's start action | Own value | Rival's value |
|---|---|---|---|---|
| the target's response to your own restriction | falls, 100% of the square | falls, 59% certified | falls, 94% certified | rises, 100% |
| both responses together | falls, 100% | falls, 100% | rises, 67 to 70% certified | (same row) |

Where a sign is not certified the bound is too wide. On a 15 by 15 grid the numerical slope of the rival's action is negative everywhere, between −.0101 and −.0075.

So a target that adapts faster makes *both* sides restrict less. It harms the side whose target adapts and helps the target. When both adapt faster, both values rise wherever the sign is certified. Each side then restricts less, and each side's own capability grows faster.

**Which side keeps more leverage.** This splits into a baseline part and a response part.

- With equal responses China keeps more at every tested level, by 2.1 points at −.7 and 1.1 at .7. Only the baseline rates differ between the sides, so this gap comes from baseline growth and depreciation.
- The ranking reverses once the U.S. response exceeds China's by about .10 at −.7, .14 at zero and .16 at .5. When China's response is .6 or more, no U.S. response up to .7 reverses it.
- At the opposite corners the gap is 18 points in China's favor and 15 in the U.S. favor. Response asymmetry can therefore outweigh the assumed baseline gap many times over.

[Tie points](../outputs/scenario/feedback_certificates/retention_ties.csv) · [Map](../outputs/scenario/feedback_certificates/retention_ranking.pdf). These use numerical steady states of certified policies and agree with the certified points to within .0001.

**No universal erosion.** From the registered start both sides lose leverage at every certified point response, including −.7, because the target's capability starts below its rest point. From the unrestricted rest point, with equal responses, the sign decides. The certified U.S. long-run share is .759 at .7, exactly 1 at zero and 1.450 at −.7. The rival's response matters too: with no response by China and −.7 by the U.S., the U.S. share is 1.027. The [signal note](adaptation_signal_review.md) develops this.

## Limits

- All parameters are hypothetical. Discounted payoffs are in each actor's own units and are never compared across actors.
- Uniqueness is local. The cells were later shown to form [one connected branch](equilibrium_branch_review.md). Other equilibria, including nonsmooth ones, are not excluded.
- Steady states and long-run shares are certified. Convergence to them was numerical here and was [proved later](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) for the certified policies.
- This review was done by the same agent that wrote the first proof. It is adversarial, and it is not an outside specialist review.
