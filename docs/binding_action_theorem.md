# Exact equilibria when action limits bind

Every parameter here is hypothetical. This is internal mathematics, checked by exact computation and by adversarial tests. A differential-games specialist has not reviewed it.

**Results.**

1. **The registered complementarity scenario has an exact equilibrium** (complementarity .4, responses .7). It was the one registered scenario without a certificate. On its registered box the action limits do *not* bind: every action is at least .078 inside them. The earlier refusal came from the norm.
2. **With weaker responses, equilibria with binding limits exist and are certified.** For complementarity .4 and every response pair in [−.2, .2]², and at (.3, .3), the game has a feedback Nash equilibrium on capabilities [0, .9]² and pipelines [0, 1]². Restrictions sit at their upper limit on an open region of low capability.
3. **A general sufficient condition** covers a binding region that play leaves once and does not re-enter.

**Correction.** The second iteration said the limit binds in the complementarity scenario. That is true of the zero-response stage game, whose actions reach exactly one at the start. It is false at the registered response of .7, where the equilibrium actions there are .906 and .908.

[Weighted verifier](../certificates/verify_weighted.py) · [Binding verifier](../certificates/verify_binding.py) · [Search](../scripts/build_binding_certificates.py) · [Certificates](../certificates) · [Outputs](../outputs/scenario/binding_actions) · [Interior theory](feedback_certificates_review.md)

## The constrained system

Notation follows the [interior note](feedback_certificates_review.md), with $k_i=1$ and $j\ne i$. Player $i$'s Hamiltonian is concave in $u_i$, with marginal gain
$$D_i+q_iu_j-u_i,\qquad D_i=a_i(1-r_i)+\kappa_i\partial_{s_i}V_i .$$
The exact best response is the projection $u_i=\Pi_{[0,1]}(D_i+q_iu_j)$. With multipliers $\bar\mu_i,\underline\mu_i\ge0$ this is
$$u_i=D_i+q_iu_j-\bar\mu_i+\underline\mu_i,\qquad \bar\mu_i(1-u_i)=0,\qquad \underline\mu_iu_i=0 .$$
Because $0\le q_0q_1<1$, the two projections have one common fixed point for any $(D_0,D_1)$, and it is Lipschitz in them. The constrained system is $\rho_iV_i=\pi_i(z,u)+F(z,u)\cdot\nabla V_i$ with these $u$.

**Why not one smooth argument.** Where both actions are interior, the linearized system couples $\partial_{s_0}V_0$ and $\partial_{s_1}V_1$. In direction $\xi$ its symbol has eigenvalues $F\cdot\xi\pm\sqrt{c\,\xi_{s_0}\xi_{s_1}}$ for some coefficient $c$, which are complex for some $\xi$ whenever $c\ne0$. No estimate in a space of finitely differentiable functions can hold for such a system in general. Analytic functions avoid the difficulty, but a clipped action is not analytic. Where at least one action is at its limit, the coupling is triangular: the free player faces a scalar equation, and the other solves a linear one. So the proof uses analyticity only where both actions are interior and ordinary characteristics elsewhere.

## Theorem

Let $X=[0,h]^2\times[0,1]^2$, forward invariant for all admissible actions. Let $V^*$ be analytic near $X$ and solve the system **without** limits, with policies $u^*$ (which may exceed one). Put $D=\{x\in X:u_0^*\le1,\ u_1^*\le1\}$ and $\Gamma_i=\{u_i^*=1,\ u_j^*\le1\}$. Extend backward in time:

- $S_i$: points reached backward from $\Gamma_i$ with $u_i=1$, $u_j=D_j+q_j<1$.
- $B$: the rest of $X$, with $u=(1,1)$.

Assume (checked by the verifier):

1. $u^*>0$ on $X$, and $F\cdot\nabla u_i^*<0$ on $\Gamma_i$.
2. $\dot r_0+\dot r_1>0$ on $X\setminus D$ for all admissible actions.
3. Along the constructed flow, the multiplier $\bar\mu_i=D_i+q_iu_j-1$ falls in $S_i$. In $S_i$ the free action stays positive and falls where it equals one. In $B$ both multipliers fall.
4. The first and second derivatives listed in the verifier have finite backward-invariant bounds.

**Then** $X=D\cup S_0\cup S_1\cup B$. The policies are single-valued and Lipschitz. The closed-loop payoffs $V_i$ are $C^1$ and satisfy the constrained system everywhere on $X$. The policies are a Nash equilibrium against every measurable unilateral deviation, from every start in $X$.

### Proof

**Step 1, the core.** By (1), $D$ is forward invariant under $u^*$. There $V^*$ is bounded and satisfies the linear equation of the closed loop, so it equals the discounted payoff.

**Step 2, one limit.** In $S_i$ the rival's action is constant. The free player's pair $\pi=\partial_{s_j}V_j$, $\sigma=\partial_{r_j}V_j$ satisfies
$$F\cdot\nabla\pi=(\rho_j+\kappa_j)\pi-c_j\sigma,\qquad F\cdot\nabla\sigma=(\rho_j+\lambda_j)\sigma+a_ju_j,\qquad u_j=a_j(1-r_j)+\kappa_j\pi+q_j,$$
with $c_j=\partial_{s_j}\dot r_j$ and $\lambda_j=-\partial_{r_j}\dot r_j$. Both equations share the characteristic field $F$, and $\Gamma_i$ is crossed transversally by (1). Characteristics give a $C^1$ solution as long as $\nabla\pi$ and $\nabla\sigma$ stay bounded, because the Jacobian of the characteristic map solves a linear equation with coefficients bounded by them. Condition (4) supplies the bounds. At $\Gamma_i$ the gradient of $V_j$ is continuous and its Hessian jumps by $\nu\,nn^\top$, where $n=\nabla u_i^*$ and $\nu=G_j/(F\cdot n)$. Here $G_j=\partial_{u_i}\pi_j+\kappa_i\partial_{s_i}V_j$. This follows by differentiating the equation on both sides, since only one side contains $G_j\nabla u_i$.

**Step 3, bounds.** Each first or second derivative $y$ in use satisfies $y'=\gamma y-f$ along the flow with $\gamma>0$. Backward in time $y$ decays toward $f/\gamma$. A product of closed intervals that contains all exit values and all possible $f/\gamma$ is therefore backward invariant. The verifier finds such intervals and checks the inclusion exactly. No bound on the time spent in $S_i$ is needed.

**Step 4, single values and coverage.** Let $\psi=r_0+r_1$. By (2) it rises at a positive rate outside $D$, so every point outside $D$ reaches $D$ in finite time. Suppose two constructions disagree somewhere, and let $c^*$ be the highest level of $\psi$ with a disagreement arbitrarily close below it. Above $c^*$ the policy field is single-valued on the convex set $X\cap\{\psi>c^*\}$, with a uniform Lipschitz constant, so it extends uniquely to the level $c^*$. Forward trajectories from a point on that level are then unique, and both constructions follow the same one. Below, characteristics extend the field uniquely for a uniform distance. This contradicts the choice of $c^*$. A point outside $D\cup S_0\cup S_1$ follows the field with $u=(1,1)$ until it meets that set. It can only meet it where the free action equals one, because near every other point of $S_i$ and $\Gamma_i$ the set contains a full relative neighbourhood. If necessary the construction is made on a slightly larger box, since all inequalities are strict.

**Step 5, the right active sets.** On $\Gamma_i$ the multiplier is zero, and by (3) it is positive in the rest of $S_i$. The free action is in $(0,1)$ there. In $B$ both multipliers are nonnegative where the set is entered backward and grow after that. The policies are therefore the unique fixed point of the two projections everywhere.

**Step 6, regularity.** The closed-loop field is Lipschitz and is $C^1$ off the switching surfaces. Every trajectory meets those surfaces at finitely many times, since each is crossed in one direction. Hence the linear variational equation has coefficients that converge for almost every time as the start varies, and by dominated convergence the flow is $C^1$ in the start. Discounting dominates because all backward-invariant bounds are finite. So $V_i$ is $C^1$ and differentiating along the flow gives $\rho_iV_i=\pi_i+F\cdot\nabla V_i$. In $S_i$ the characteristic solution for the free player solves the same linear equation with the same exit values, so its derivatives are those of $V_j$.

**Step 7, optimality.** Fix $i$ and the rival's policy. For any measurable $v:[0,\infty)\to[0,1]$ the state stays in $X$. Let $H_i$ be the maximized Hamiltonian. By Step 5, $\rho_iV_i=H_i\ge\pi_i(z,v,u_j)+F(z,v,u_j)\cdot\nabla V_i$. $V_i$ is $C^1$ and the path is absolutely continuous, so integrating $e^{-\rho_it}V_i$ gives a payoff of at most $V_i(x)$ plus a term $e^{-\rho_iT}|V_i|$ that vanishes because $V_i$ is bounded. Equality holds at the policy. ∎

## Certified cases

Complementarity is .4 and all other parameters are registered. "Fall" is the smallest certified rate at which a multiplier falls, per year.

| Responses | Method | Limits bind | Certified margin |
|---|---|---|---|
| (.7, .7), registered box from .25 | Weighted norm, bound .99 | No | Actions ≥ .078 inside the limits |
| (0, 0) and (.3, .3), box from 0 | Unrestricted core plus Theorem | Yes | See [table](../outputs/scenario/binding_actions/binding_certificates.csv) |
| All pairs in [−.2, .2]², box from 0 | 16 cells, same method | Yes | Same table |

At zero responses the result is explicit. Then $\partial_{s_i}V_i=0$ and the equilibrium is the clipped stage game, a case the [stage-feedback note](stage_feedback_stability_review.md) already allows. The new content is the region of nonzero responses, where the pipeline derivative matters and the switching surface moves with it.

### A path that leaves the limit

From capability .05 at responses of .3, both restrictions stay at their upper limit for about 1.6 years and then fall. While they are at the limit, leverage already falls because the target catches up and adapts. The withdrawal part of the [erosion split](leverage_erosion_theorem.md) is exactly zero in that phase. An observer would also see one constant intensity there, which cannot reveal the response. This path is an ordinary numerical integration. In 32 numerical trials of holding another action for one or five years, no player gained. [Path](../outputs/scenario/binding_actions/binding_path.pdf) · [Trials](../outputs/scenario/binding_actions/numerical_deviations.csv)

### The weighted norm

In the interior proof the strategic term sends component $k$ to its rival only along the pipeline $s_k$. Give component $i$ at exponent $e$ the weight $N/(N+Cx_{s_j})$, with $x_l=\mu_le_l$ and $N=\rho+\mu\cdot e$, raised at finitely many exponents. If every weighted column sum of $T=BA^{-1}$ is at most $\theta<1$, the Neumann series converges in an equivalent norm and the rest of the interior proof is unchanged, up to the ratio of the largest to the smallest weight. The verifier enumerates about 175,000 columns in integers. It covers all longer exponents with a grid on their direction.

The plain norm gives 1.29 for one application and 1.38 for two in this scenario. The weighted bound is .99.

## What failed, and what that means

| Case | Refused because | Reading |
|---|---|---|
| (−.3, −.3), (.3, −.3), (−.3, .3) | The interval bounds let a multiplier rise by at most about .007 | The method's bounds are too wide. Nothing suggests nonexistence |
| (.4, .4), box from 0 | Transport no longer dominates in the plain norm on the larger box | Method limit |
| (.7, .7), box from 0 | Same, more strongly (long-exponent bound 1.26) | Open. The binding region starts near capability .15 and lies outside the certified box |

## Scope

- **Uniqueness is not claimed.** The core solution is unique in its ball. Given the core, the extension is unique within the described class.
- **Lower limits.** The construction is symmetric, but no case with an action at zero is certified. All certified actions are positive.
- **Rational bounds, not tolerances.** Every inequality is checked with integers or outward-rounded rationals.
