# Exact equilibria when action limits bind

Every parameter here is hypothetical. This is internal mathematics, checked by exact computation and by adversarial tests. A differential-games specialist has not reviewed it.

**Results.**

1. **The registered complementarity scenario has an exact equilibrium** (complementarity .4, responses .7). It was the one registered scenario without a certificate. On its registered box the action limits do *not* bind: every action is at least .078 inside them. The earlier refusal came from the norm.
2. **Equilibria with binding limits exist and are certified at moderate and unequal responses.** Complementarity is .4 and restrictions sit at their upper limit on an open region of low capability. Certified are every pair in [−.2, .2]², and the points (.3, .3), (−.3, −.3), (.3, −.3), (−.3, .3), (.4, .4) and (.4, −.4), all from capability zero. (.5, .5) is certified from capability .1.
3. **A general sufficient condition** covers a binding region that play leaves once and does not re-enter.
4. **The registered response of .7 with a binding limit remains open.** Three routes were tried, and the reason they fail is [stated below](#what-failed-and-what-that-means).

**Correction.** The second iteration said the limit binds in the complementarity scenario. That is true of the zero-response stage game, whose actions reach exactly one at the start. It is false at the registered response of .7, where the equilibrium actions there are .906 and .908.

[Weighted verifier](../certificates/verify_weighted.py) · [Binding verifier](../certificates/verify_binding.py) · [Search](../scripts/build_binding_certificates.py) and [wider search](../scripts/build_binding_wide.py) · [Certificates](../certificates) · [Outputs](../outputs/scenario/binding_actions) · [Interior theory](feedback_certificates_review.md)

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

This is the second version. A line-by-line review on 2026-12-23 found four weak steps in the first. They are listed [below](#what-the-review-changed) with the repair.

Notation: $\psi=r_0+r_1$, $p_i=\nabla V_i$, and $c_0>0$ is the certified lower bound of $\dot\psi$ outside $D$. $X$ is convex and forward invariant for all admissible actions.

**Step 1, the core.** $u^*>0$ on $X$ and $u^*\le1$ on $D$, so $u^*$ is admissible there and solves the constrained system. By (1) a path cannot leave $D$ through $\Gamma_0$ or $\Gamma_1$, or through a point where both actions equal one. So $D$ is forward invariant. There $V^*$ is bounded and $\rho_iV_i^*=\pi_i+F\cdot\nabla V_i^*$. Integrating along a path, $V_i^*$ is the discounted payoff.

**Step 2, the equations outside the core.** In $S_i$ the actor $i$ holds $u_i=1$. The free player's pair $\pi=\partial_{s_j}V_j$, $\sigma=\partial_{r_j}V_j$ solves
$$F\cdot\nabla\pi=(\rho_j+\kappa_j)\pi-c_j\sigma,\qquad F\cdot\nabla\sigma=(\rho_j+\lambda_j)\sigma+a_ju_j,\qquad u_j=a_j(1-r_j)+\kappa_j\pi+q_j,$$
with $c_j=\partial_{s_j}\dot r_j$ and $\lambda_j=-\partial_{r_j}\dot r_j$. All equations share one characteristic field $F$. In $B$ both actions are one and every equation is linear.

*Exit values.* Across $\Gamma_i$ the actions are continuous and $F$ is transversal, so $V$ and $p$ are continuous. Differentiating the equation of $V_j$ on both sides gives $(H^S-H^D)F=G_jn$ with $n=\nabla u_i^*$ and $G_j=\partial_{u_i}\pi_j+\kappa_i\partial_{s_i}V_j$. The jump of a Hessian across a surface with continuous gradient is $\nu nn^\top$, so $\nu=G_j/(F\cdot n)$.

*Symmetry.* The bounds use $\partial_{s_j}\sigma=\partial_{r_j}\pi$. Their difference $\omega$ satisfies $F\cdot\nabla\omega=(\rho_j+\lambda_j+\kappa_j-\kappa_j^2\partial_{s_j}\pi)\,\omega$, with $\omega=0$ on $\Gamma_i$. So $\omega=0$ in $S_i$.

**Step 3, bounds.** Each first or second derivative $y$ in use satisfies $y'=\gamma y-f$ along the flow with $\gamma>0$. If a product of closed intervals contains all exit values and all $f/\gamma$ that can arise from it, then on each upper face $y'\ge0$ and on each lower face $y'\le0$. So $y$ cannot leave the product backward in time. The same holds for $w=\partial_{s_i}V_i/e_i$ with $e_i=(1-r_i)e^{\beta_is_i}$, where $\gamma$ gains $\dot r_i/(1-r_i)-\beta_i\dot s_i$. This ratio only sharpens the bounds. Where its $\gamma$ is not positive the argument fails, and the verifier then does without it. The verifier finds the intervals and checks the inclusion exactly.

**Step 4, one field on all of $X$.** For a level $c$ put $Y_c=D\cup(X\cap\{\psi\ge c\})$. Let $\mathcal C$ be the set of levels for which $Y_c$ carries a unique continuous policy field that equals $u^*$ on $D$, is $C^1$ on each region with the bounds of Step 3, and satisfies the sign conditions of Step 5.

- *Start.* Let $c_1$ be the largest value of $\psi$ on the closure of $X\setminus D$. A maximizer lies on $\partial D$, since from any point outside $D$ the flow stays in $X$ and raises $\psi$. So $Y_{c_1}=D$ and $c_1\in\mathcal C$.
- *Invariance.* $Y_c$ is forward invariant: $\psi$ rises outside $D$, and $D$ is invariant. $\psi$ need not rise inside $D$, and the argument does not use it there.
- *Closed.* If all levels above $c$ are in $\mathcal C$, the field above $c$ has a uniform local Lipschitz constant and extends to $\psi=c$ in one way.
- *Open.* Take a point $x$ on $\psi=c$ in the closure of $X\setminus D$. The field $F$ crosses $\{\psi=c\}$ upward. Near $x$ let $t_k(y)$ be the time at which the path from $y$ first meets $\{u_k^*=1\}$ or, in $S_i$, $\{u_j=1\}$. By (1) and (3) each such surface is crossed at nonzero speed in one direction, so $t_k$ is a Lipschitz function on a surface transversal to $F$. The core boundary is the graph of $\max(t_0,t_1)$. Behind the part where $t_0>t_1$ lies $S_0$, behind $t_1>t_0$ lies $S_1$, and behind $t_0=t_1$ lies $B$. No angle between $\Gamma_0$ and $\Gamma_1$ is needed: they may touch or cross in any way. In each region the characteristic system with $C^1$ data has a unique local $C^1$ solution. Step 3 keeps its derivatives bounded, so the characteristic map stays invertible. If $x$ lies on $\partial X$, extend the data smoothly a little outside. A path from a point of $X$ stays in $X$, so the solution on $X$ does not depend on the extension. By compactness one step length works for the whole level.
- *Consistency with $D$.* A backward path in $S_i$ or $B$ cannot enter $D$. At a first entry point the field is the one on $Y_c$, which is single-valued and equals $u^*$ on $D$. By (1) it points into $D$ there, so just after that point the path would be in $D$. But the path lies outside $D$ then.

So $\mathcal C$ contains every level down to the least value of $\psi$, and $X=D\cup S_0\cup S_1\cup B$ with one continuous, piecewise $C^1$, Lipschitz field.

**Step 5, the right active sets.** On $\Gamma_i$ the multiplier is zero, and by (3) it is positive in the rest of $S_i$. The free action lies in $(0,1)$ there. A backward path enters $B$ with one multiplier zero and the other nonnegative, and both grow after that. So the policies are the unique fixed point of the two projections everywhere.

**Step 6, the values are $C^1$, without an infinite horizon.** Outside $D$ time is at most $\tau_{\max}=(\max_X\psi-\min_X\psi)/c_0$. So for every start
$$V_i(x)=\int_0^{\tau(x)}e^{-\rho_it}\pi_i\,dt+e^{-\rho_i\tau(x)}V_i^*(z(\tau(x))),\qquad \tau(x)\le\tau_{\max}<\infty .$$
No derivative of an infinite-horizon integral is needed, and nothing has to dominate one. $V_i$ is Lipschitz. In the interior of each region it solves a linear first-order equation with $C^1$ coefficients, so it is $C^1$ there, and its gradient solves the equations of Step 2 along the same paths with the same exit values. That gradient is continuous along paths and in the start, also across the surfaces, because the exit values are continuous. The surfaces are Lipschitz graphs and have measure zero. A Lipschitz function whose gradient equals a continuous field almost everywhere is $C^1$ with that gradient. So $V_i\in C^1(X)$ and $\rho_iV_i=\pi_i+F\cdot\nabla V_i$ on $X$.

**Step 7, optimality.** Fix $i$ and the rival's policy. For any measurable $v:[0,\infty)\to[0,1]$ the state stays in $X$. By Step 5, $\rho_iV_i=H_i\ge\pi_i(z,v,u_j)+F(z,v,u_j)\cdot\nabla V_i$, with $H_i$ the maximized Hamiltonian. $V_i$ is $C^1$ and the path is absolutely continuous, so integrating $e^{-\rho_it}V_i$ gives a payoff of at most $V_i(x)$ plus $e^{-\rho_iT}|V_i|$, which vanishes because $V_i$ is bounded. Equality holds at the policy. ∎

### What the review changed

| Weak step in the first version | Is the result affected? | Repair |
|---|---|---|
| Step 6 claimed that discounting dominates the flow derivative "because the bounds are finite". That does not follow: the derivative could grow faster than $e^{\rho t}$ | No | The finite-time formula above. It needs no domination |
| Step 4 used that $\psi$ rises along every path. Inside $D$ it need not. A backward path re-entering $D$ was not excluded | No | Levels are taken on $D\cup\{\psi\ge c\}$, and re-entry is excluded |
| $\partial_{s_j}\sigma=\partial_{r_j}\pi$ was used without proof | No | One-line equation for the difference |
| The verifier took the least drive over two corners of the region. If the region reached the top capability, a third corner was missed | No certificate reached it | The check now covers the region by sub-boxes and uses no corner argument |

**A refusal during the review.** The revised verifier first refused two older cells, (.15, −.15) and (.15, −.05) with half-width .05. The cause was the optional ratio in Step 3, whose rate can reach zero there. The verifier now drops the ratio in that case. All 24 certificates then pass.

The nature of $\Gamma_0\cap\Gamma_1$ was not discussed before. It turns out not to matter.

**What the verifier checks and what it does not.** Conditions 1–4, box invariance, the core's fixed point and the bound $\tau_{\max}$ are checked by exact arithmetic. Steps 1–7 are a written argument. No specialist has reviewed it.

## Certified cases

Complementarity is .4 and all other parameters are registered. "Fall" is the smallest certified rate at which a multiplier falls, per year.

| Responses | Method | Limits bind | Certified margin |
|---|---|---|---|
| (.7, .7), registered box from .25 | Weighted norm, bound .99 | No | Actions ≥ .078 inside the limits |
| (0, 0) and (.3, .3), box from 0 | Unrestricted core plus Theorem | Yes | See [table](../outputs/scenario/binding_actions/binding_certificates.csv) |
| All pairs in [−.2, .2]², box from 0 | 16 cells, same method | Yes | Same table |
| (−.3, −.3), (.3, −.3), (−.3, .3), box from 0 | Same method, sharper bounds | Yes | Same table |
| (.4, .4), (.4, −.4), box from 0 | Weighted norm for the core plus Theorem | Yes | Same table |
| (.5, .5), box from .1 | Weighted norm for the core plus Theorem | Yes | Same table |

At zero responses the result is explicit. Then $\partial_{s_i}V_i=0$ and the equilibrium is the clipped stage game, a case the [stage-feedback note](stage_feedback_stability_review.md) already allows. The new content is the region of nonzero responses, where the pipeline derivative matters and the switching surface moves with it.

### A path that leaves the limit

From capability .05 at responses of .3, both restrictions stay at their upper limit for about 1.6 years and then fall. While they are at the limit, leverage already falls because the target catches up and adapts. The withdrawal part of the [erosion split](leverage_erosion_theorem.md) is exactly zero in that phase. An observer would also see one constant intensity there, which cannot reveal the response. This path is an ordinary numerical integration. In 32 numerical trials of holding another action for one or five years, no player gained. [Path](../outputs/scenario/binding_actions/binding_path.pdf) · [Trials](../outputs/scenario/binding_actions/numerical_deviations.csv)

### The weighted norm

In the interior proof the strategic term sends component $k$ to its rival only along the pipeline $s_k$. Give component $i$ at exponent $e$ the weight $N/(N+Cx_{s_j})$, with $x_l=\mu_le_l$ and $N=\rho+\mu\cdot e$, raised at finitely many exponents. If every weighted column sum of $T=BA^{-1}$ is at most $\theta<1$, the Neumann series converges in an equivalent norm and the rest of the interior proof is unchanged, up to the ratio of the largest to the smallest weight. The verifier enumerates about 175,000 columns in integers. It covers all longer exponents with a grid on their direction.

The plain norm gives 1.29 for one application and 1.38 for two in this scenario. The weighted bound is .99.

## What failed, and what that means

| Case | Refused because | Reading |
|---|---|---|
| (−.3, −.3), (.3, −.3), (−.3, .3) in the third iteration | A multiplier could rise by at most .007 under the bounds then used | Now certified with sharper bounds on the same construction |
| (.4, .4) in the third iteration | The plain norm is too weak on the larger box | Now certified with the weighted norm |
| (.6, .6), box from .15 | The weighted norm needs a level of about .998, and the check at that level still fails | Just out of reach |
| (.7, 0) and (0, .7), box from .1 | Strategic columns need 1.46 and 1.51. Other player weights did not help | The interaction of one strong and one weak response is the obstacle |
| (.7, .7), box from 0 | The transport bound alone is 1.21 to 1.26 | **Open** |

**Why (.7, .7) resists.** The proof measures functions by the sum of their coefficients. The closed-loop flow maps the polydisc into itself, so transport loses nothing in a supremum norm. In a sum-of-coefficients norm it loses 23% on the box from zero and 5% on the box from .15. Rotating the state coordinates recovers half of that at best. The binding region starts only below capability .15. A proof would need a norm that uses the flow's inward direction and still controls the strategic derivative. This is a limit of the method. Nothing found suggests that the equilibrium fails to exist.

All refusals are recorded: [third iteration](../outputs/scenario/binding_actions/search_log.csv), [fourth](../outputs/scenario/binding_actions/search_log_wide.csv).

## Scope

- **Uniqueness is not claimed.** The core solution is unique in its ball. Given the core, the extension is unique within the described class.
- **Lower limits.** The construction is symmetric, but no case with an action at zero is certified. All certified actions are positive. [A partial result](weak_response_theorem.md#when-does-a-restriction-backfire) explains why such cases are rare: against a constant rival, an actor never withdraws fully at these parameters.
- **Rational bounds, not tolerances.** Every inequality is checked with integers or outward-rounded rationals.
