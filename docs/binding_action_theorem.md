# Exact equilibria when action limits bind

Every parameter here is hypothetical. This is internal mathematics, checked by exact computation and by adversarial tests. This is the fourth version of the proof. On December 26, 2026 two AI reviewers inside the project attacked the third version separately. Both found the same defects and the same repair, given below. An earlier outside AI referee has not seen it, and no differential-games specialist has reviewed it. [Superseded version](superseded/binding_action_theorem_before_20261226.md)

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

**Why not one smooth argument.** Where both actions are interior, the linearized system couples the two players' pipeline derivatives, and in some directions its speeds are complex ([symbol](#the-interior-symbol)). No estimate in a space of finitely differentiable functions can hold for such a system in general. Analytic functions avoid the difficulty, but a clipped action is not analytic. Where at least one action is at its limit, the free player's equation no longer contains the rival's policy derivative. So the proof uses analyticity only where both actions are interior and ordinary characteristics elsewhere.

## Theorem

Let $X$ be a product of capability intervals and $[0,1]^2$. Let $k_i=1$, $q_i\ge0$ and $q_0q_1<1$. Let $V^*$ be analytic near $X$ and solve the system **without** limits, with policies $u^*$ (which may exceed one). Write $D=\{x\in X:u_0^*\le1,\ u_1^*\le1\}$, $\psi=r_0+r_1$, $c_j=\partial_{s_j}\dot r_j$ and $\lambda_j=-\partial_{r_j}\dot r_j$.

**The closed system.** Outside $D$ give each player $j$ a pair $w_j=(\pi_j,\sigma_j)$, a *tentative action* $y_j$ and an action $\hat u_j$:
$$y_j=a_j(1-r_j)+\kappa_j\pi_j+q_j,\qquad \hat u_j=\Pi_{[0,1]}(y_j),$$
$$\pi_j'=(\rho_j+\kappa_j)\pi_j-c_j\sigma_j,\qquad \sigma_j'=(\rho_j+\lambda_j)\sigma_j+a_j\hat u_j\qquad\text{along }\dot z=F(z,\hat u), \tag{C}$$
with $w_j=w_j^*:=(\partial_{s_j}V_j^*,\partial_{r_j}V_j^*)$ where the path enters $D$. On $D$ put $\hat u=u^*$ and $w=w^*$. The tentative action is the best reply to a rival who sits at the limit. Its right-hand side is Lipschitz and never uses a derivative of the rival's policy.

Two regions follow from the solution. They are not part of the construction:
$$S_i=\{x\notin D:\ y_j<1\}\quad(\text{$i$ at the limit, $j$ free}),\qquad B=\{x\notin D:\ y_0\ge1,\ y_1\ge1\}.$$

The pair $w_j$ of the free player will be the true gradient of $V_j$ in its own block. The pair $w_i$ of the limited player is only an *index* that tells whether $i$ is still at the limit. The true gradient of $V_i$ is another function, because $j$'s action moves with the state. That holds in $S_i$ **and in the part of $B$ behind it**. There the two solve the same linear equations from different values and never meet. At responses (.4, .4) they differ by up to 2e−4, and in $S_0$ the true multiplier is .046 where the index gives .119. The signs agree and the sizes do not.

Write $\mu_i=a_i(1-r_i)+\kappa_i\partial_{s_i}V_i+q_i\hat u_j-1$ for the true multiplier.

**Assumptions**, all checked by the verifier in exact arithmetic:

- **(H1)** $X$ is forward invariant for all admissible actions.
- **(H2)** $u^*>0$ on $X$. If $x\in D$ and $u_i^*(x)=1$, then $F(x,u^*)\cdot\nabla u_i^*<0$.
- **(H3)** $\dot\psi\ge c_0>0$ on the closure of $X\setminus D$. This does not depend on actions, because $\dot r$ does not.
- **(H4)** For each $S_i$ there is a product $Q_i$ of closed intervals for the pair $w_j$, its first derivatives and $\nabla V_i$. It holds their exit values where $u_i^*=1$. Write $y'=\gamma y-f$ along the flow for each number. At every state with $\mu_i\ge0$ and $0\le y_j\le1$, and all arguments in $Q_i$, whether or not a value agrees with its ratio, $\gamma>0$ and $f/\gamma$ lies in $Q_i$. **The boxes may also bound a ratio:** that of $\partial_{s_j}V_j$ or $\partial_{s_i}V_i$ to $(1-r)e^{\beta s}$ of the same player. A ratio whose $\gamma$ is not shown to be positive is left out. For each player $k$ there is a product $R_k$ for a pair, with a bound on the same ratio of its first entry, left out if it was left out of a $Q$ that feeds $R_k$. It holds $w_k^*$ where $u_k^*=1$, and the values that $Q_0,Q_1$ allow for $w_k$ and for $(\partial_{s_k},\partial_{r_k})V_k$. It has the same property for (C) at every state where the tentative action formed from the pair is at least one.
- **(H5)** Where $Q_i$ was checked, $y_j>0$ for all values in $Q_i$, and $\mu_i$ falls along the flow for all values in $Q_i$ that agree with their ratios. Where $R_k$ was checked, the tentative action of $k$ falls along the flow for all values in $R_k$ that agree with their ratio. A value $p$ agrees with a ratio $\omega$ at a state if $p=\omega(1-r)e^{\beta s}$.

The condition $\mu_i\ge0$ in (H4) matters. Without it the bounds fail, by .042 at responses (.4, .4). The verifier has always used it. The earlier text did not say so.

The ratios matter too. Along the flow $\omega=\pi_j/[(1-r_j)e^{\beta_js_j}]$ solves $\omega'=(\rho_j+\kappa_j+\dot r_j/(1-r_j)-\beta_j\dot s_j)\,\omega-\beta_jg_j\sigma_j$, an equation of the same form. Without these bounds the verifier refuses the certificates at $(-.3,-.3)$, $(.3,-.3)$, $(-.3,.3)$ and $(.4,-.4)$, and it accepts $(0,0)$ and $(.3,.3)$. The printed conditions left them out until December 26, 2026.

**Then** (C) has exactly one Lipschitz solution on $X$. The payoffs $V_i$ of $\hat u$ are $C^1$. $\hat u$ is the unique mutual best reply in the constrained Hamiltonians at $\nabla V$ everywhere on $X$, and it is a Nash equilibrium against every measurable unilateral deviation, from every start in $X$.

### Proof

[What each review changed](#what-the-reviews-changed).

**Step 0, the core.** $u^*$ is admissible on $D$. By (H2) a path cannot leave $D$, also not where both actions equal one, since each active $u_i^*$ falls. So $D$ is forward invariant and $V_i^*$ is the discounted payoff there. After entering $D$, a path has $u^*<1$ at all later times: a later time with $u_i^*=1$ would need $u_i^*>1$ just before it.

On $\partial D$ the two definitions of $\hat u$ agree. If $u_i^*=1\ge u_j^*$, then $y_j=D_j+q_j=u_j^*$ and $y_i=u_i^*+q_i(1-u_j^*)\ge1$.

**Step 1, levels.** For a level $c$ let $P_c=X\cap\{\psi\ge c\}$, which is convex, and $Y_c=D\cup P_c$. By (H3) and Step 0, $Y_c$ is forward invariant for every field that equals $u^*$ on $D$, and a path from $P_c$ stays in $P_c$ until it enters $D$. A *solution on $Y_c$* is a pair $(\hat u,w)$ on $Y_c$, Lipschitz on $P_c$, that solves (C) outside $D$ and equals $(u^*,w^*)$ on $D$. Its flow is well defined because the field is given and Lipschitz.

*Start.* Let $c_1$ be the largest $\psi$ on the closure of $X\setminus D$. A point outside $D$ moves to larger $\psi$ while still outside $D$, so the maximum is taken on $\partial D$ and $P_{c_1}\subset D$. So $(u^*,w^*)$ is the solution on $Y_{c_1}$.

**Step 2, entry times are Lipschitz for any given field.** Let $\hat u$ be Lipschitz on $P_c$ with constant $\Lambda$ and equal $u^*$ on $D$. *There are $C_1$, independent of $\Lambda$, and $r_0(\Lambda)>0$ such that, for $x'\in\partial D\cap P_c$ and $y'\in P_c$ with $|x'-y'|\le r_0$, the path from $y'$ enters $D$ within time $C_1|x'-y'|$.*

By (H2) and compactness there are $\eta,\nu>0$ with $F(x,u^*)\cdot\nabla u_k^*\le-2\nu$ whenever $x\in D$ and $u_k^*(x)\ge1-\eta$. Near $x'$, any $k$ with $u_k^*\ge1$ at the current point has $u_k^*(x')\ge1-\eta$, and $\hat u$ is close to $\hat u(x')=u^*(x')$. So each $u_k^*$ that is at least one falls at rate at least $\nu$. Hence $\max_ku_k^*-1$, which is at most $\Lambda^*|x'-y'|$ at $y'$ with $\Lambda^*$ the Lipschitz constant of $u^*$, reaches zero within $\Lambda^*|x'-y'|/\nu$. ∎

Both surfaces $\{u_k^*=1\}$ may be active at $x'$. They may cross, touch or coincide. Nothing was assumed about their normals.

**Step 3, one step down.** *For every $M$ there is $\varepsilon(M)>0$ such that each solution on a $Y_c$ whose bound and Lipschitz constant on $P_c$ are at most $M$ extends in exactly one way to a solution on $Y_{c-\varepsilon}$.*

(a) *The known data are Lipschitz on $Y_c\cap P_{c-\varepsilon}$*, which need not be convex. Take $x\in P_c\setminus D$ and $z\in D$ with $\psi(z)<c$, close to each other. Then $z$ is near $\partial D$, so by continuity of (H3) $\psi$ rises at rate at least $c_0/2$ along the flow in $D$ from $z$. That path reaches $P_c$ at some $z'\in D$ with $|z-z'|\le C|c-\psi(z)|\le C'|x-z|$. Now compare $x$ with $z'$ inside $P_c$, and $z'$ with $z$ inside $D$, where $w=w^*$ is smooth.

(b) *The map.* Let $\mathcal G$ be the functions $w$ on $P_{c-\varepsilon}$ that equal the known data on $Y_c$, with $|w|\le M+1$ and Lipschitz constant at most $M'$. This class is not empty once $M'$ is above the constant of a Lipschitz extension of the data. The two constants are kept apart on purpose: $N$ is bounded on the class by a number that depends on $M$ only. For $w\in\mathcal G$ let $\hat u_w=\Pi(y(z,w))$ outside $D$ and $u^*$ on $D$. This is Lipschitz on the convex set $P_{c-\varepsilon}$, because the two formulas agree on $\partial D$. Follow its flow from $x$ to the first time $\theta(x)$ in $Y_c$. By (H3), $\theta\le\varepsilon/c_0$. Define
$$(\mathcal Tw)(x)=w(\phi_\theta(x))-\int_0^{\theta(x)}N(\phi_t(x),w(\phi_t(x)))\,dt,$$
where $N$ is the right-hand side of (C).

(c) *$\mathcal T$ maps $\mathcal G$ into itself.* Take $x,y$ at distance $d$ with $\theta(x)\le\theta(y)$. At time $\theta(x)$ the two paths are at most $2d$ apart. The path from $y$ then needs at most $Cd$ more time: if $x$ arrived through $\{\psi=c\}$ this is (H3), and if it arrived through $\partial D$ it is Step 2. The constant $C$ does not depend on $M'$. (For $d>r_0(M')$ the paths move by at most $C\varepsilon$, which is small against $r_0$.) So the Lipschitz constant of $\mathcal Tw$ is at most $C''(M)+C'''(M')\varepsilon$. The order of choices is $M$, then $M'$ above $C''(M)+1$ and the extension constant, then $r_0(M')$, then $\varepsilon$.

(d) *Contraction.* If $w,\tilde w\in\mathcal G$ differ by at most $e$, their fields differ by $Ce$, their paths over time $\varepsilon/c_0$ by $C\varepsilon e$, their entry times by $C\varepsilon e$ (as in (c)), and so $\mathcal Tw$ and $\mathcal T\tilde w$ by $C\varepsilon e$. For small $\varepsilon$ this is at most $e/2$. The fixed point is the extension. Any other Lipschitz extension lies in such a class for a smaller step and so agrees. ∎

Gaps, overlaps and inconsistent extensions cannot arise. The field is a function on $P_{c-\varepsilon}$ from the outset and not a union of swept sheets.

**A fact about boxes.** *Let $y'=\gamma y-f$ start in a closed product of intervals and be followed backward. Let $h\ge0$ at the start. Suppose that whenever $y$ is in the product and $h\ge0$, we have $\gamma>0$ and $f/\gamma$ in the product, and that $h$ falls forward whenever in addition the values in $y$ agree with their ratios, as they do along the path. Then backward $y$ stays in the product and $h>0$.*

Let $t^*$ be the last backward time up to which both hold, and $e$ the distance of $y$ from the product a little later. At $t^*$ the field does not point outward, so $e=o(t)$ with $t$ the time since $t^*$. There the values agree with their ratios, so $h$ grows backward at a positive rate and $h\ge ct$. Let $C_h$ be a Lipschitz constant of $h$. While $C_he\le ct$, also $h\ge0$ at the projection of $y$ onto the product. Values and ratios need not agree at the projection, and the first assumption does not ask for it. So the field does not point outward there, $e'\le L'e$ with $e(0)=0$, and $e=0$. So $C_he\le ct$ never fails and $t^*$ was not the last such time. ∎ Weak inclusions suffice.

**Step 4, the limited player.** By (H3) each path from $x\in P_c\setminus D$ enters $D$, once, after at most $\tau_{\max}=(\max_X\psi-\min_X\psi)/c_0$. Let $x'$ be its entry point and $u_i^*(x')=1$. Then $w_i(x')=w_i^*(x')$ is in $R_i$ and $y_i(x')=1+q_i(1-u_j^*(x'))\ge1$. **This is where $q_i\ge0$ is needed.** While $y_i\ge1$, $\hat u_i=1$ and $(r_i,s_i,w_i)$ is a closed system that does not involve $j$. The fact above with $h=y_i-1$ gives $y_i>1$ at all earlier times. So player $i$ is at the limit on the whole path before $x'$.

**Step 5, the region $S_i$.** Let $O_i$ be the set of points whose path enters where $u_i^*=1>u_j^*$ and has $0<y_j<1$ until then. By Step 4, $\hat u=(1,y_j)$ there. By continuity of paths and entry points $O_i$ is relatively open.

*Smoothness.* Let $x_0\in O_i$. Its path runs to a point of $\Gamma_i^\circ=\{u_i^*=1>u_j^*\}$, an analytic surface with normal $n=\nabla u_i^*$ and $F\cdot n<0$. Near this path $(z,w_j)$ solves an analytic autonomous system in $\mathbb R^6$. Let $E(\xi,t)$ be its backward solution from $(\xi,w_j^*(\xi))$, $\xi\in\Gamma_i^\circ$. Because $F\cdot n\ne0$, $E$ is an immersion. Let $E_z$, $E_w$ be its parts. On $X$, $E_w=w_j\circ E_z$ with $w_j$ Lipschitz, so $|DE_wv|\le M|DE_zv|$ for every direction $v$. This holds first at interior points of $X$, whose paths stay interior until entry, and then by continuity at faces. If $DE_zv=0$, then $DE_wv=0$, so $DEv=0$ and $v=0$. So $DE_z$ is invertible, and $w_j=E_w\circ E_z^{-1}$ is analytic near $x_0$, up to and including the exit surface. **This is where the projection of characteristics is shown to be invertible.** It follows from the Lipschitz solution of Step 3 and is not assumed.

*Values are analytic.* Paths cross $\Gamma_i^\circ$ at a positive speed, so the entry time is analytic on $O_i$, and so are $V_j$ and $V_i$ there once the path is known to be.

*Exit values.* On the $S_i$ side of $\Gamma_i^\circ$, the derivatives of $\pi_j$ along the surface equal those of $\pi_j^*$, and the derivative along $F$ is given by (C). In $D$ the derivative along $F$ has the extra term $-(\partial_{s_j}u_i^*)G_j$ with $G_j=\partial_{u_i}\pi_j^{\rm flow}+\kappa_i\partial_{s_i}V_j^*$. So
$$\nabla\pi_j^{S}=\nabla\pi_j^*+\frac{G_j}{F\cdot n}\,n_{s_j}\,n,\qquad \nabla\sigma_j^{S}=\nabla\sigma_j^*+\frac{G_j}{F\cdot n}\,n_{r_j}\,n .$$
This is the rank-one Hessian jump that the verifier uses. Here it is derived from (C) alone.

*Symmetry.* $\omega=\partial_{s_j}\sigma_j-\partial_{r_j}\pi_j$ is zero at the exit, since the two jumps agree. Differentiating (C) gives $\omega'=(\rho_j+\lambda_j+\kappa_j-\kappa_j^2\partial_{s_j}\pi_j)\,\omega$. So $\omega=0$ in $S_i$.

*Values.* *Lemma. Let $f$ be Lipschitz on a forward invariant set and $C^1$ on a relatively open part $O$, and let each path of $\dot z=f$ lie in $O$ at all but finitely many times. Then its flow $\phi_t$ is $C^1$ in the start.* Difference quotients of $\phi_t$ are bounded by Gronwall. At each time with $\phi_t(x)\in O$ the integrand of the variational equation converges, so by dominated convergence every limit of the quotients solves $Y'=Df(\phi_t(x))Y$, $Y(0)=I$, whose solution is unique. The same argument with $x_k\to x$ gives continuity of the derivative. ∎

$D\cup O_i$ is forward invariant, and its paths meet the exit surface once. So the lemma applies to it. Fix $T>\tau_{\max}$, the same for all starts. Then $\phi_T(x)\in D$ and
$$V_k(x)=\int_0^Te^{-\rho_kt}\pi_k(\phi_t(x),\hat u)\,dt+e^{-\rho_kT}V_k^*(\phi_T(x)),$$
which is $C^1$. **No derivative of an infinite-horizon integral occurs, and no hitting time is differentiated.** Hence $\rho_kV_k=\pi_k+F\cdot\nabla V_k$ on $O_i$, and the components of $\nabla V_k$ solve the differentiated equations along paths.

*The free player's pair is its gradient.* Let $e=(\partial_{s_j},\partial_{r_j})V_j-w_j$. Since $\hat u_j=y_j$, the marginal value of $j$'s action is $\kappa_je_1$, and
$$e_1'=(\rho_j+\kappa_j-\kappa_j\partial_{s_j}\hat u_j)\,e_1-c_je_2,\qquad e_2'=(\rho_j+\lambda_j)\,e_2-\kappa_j(\partial_{r_j}\hat u_j)\,e_1 .$$
This is linear and homogeneous with $e=0$ at the exit. So $e=0$, and $j$'s first-order condition holds.

*Bounds.* Go backward from the exit, where $\mu_i=u_i^*-1=0$. As long as the path is in $O_i$ we have $0<y_j<1$. The fact about boxes with $Q_i$ and $h=\mu_i$ shows that all listed numbers stay in $Q_i$ and that $\mu_i>0$. By (H5) $y_j$ stays above a positive number. So the path can leave $O_i$ backward only through $y_j=1$.

**Step 6, the region $B$ and the order.** At such a point $w_j$ is in $R_j$ by (H4). With $h=y_j-1$ we get $y_j>1$ at all earlier times, and $y_i>1$ by Step 4. If both $u_k^*(x')=1$, Step 4 applies to both players and the path is in $B$ up to entry. So $S_i=O_i$ and $X\setminus D=S_0\cup S_1\cup B$. Forward itineraries are $B\to S_i\to D$, $S_i\to D$ or $B\to D$. There is no re-entry, and there are at most two switches. The corner $u_0^*=u_1^*=1$ needs no separate treatment: which case applies is decided by the entry point alone.

**Step 7, values and multipliers everywhere.** At all but at most two times a path is in the interior of $D$, in $S_i$ or in $\{y_0>1,y_1>1\}$, and these sets are relatively open. The lemma now applies on all of $Y_c$. So $V_k\in C^1$ and $\rho_kV_k=\pi_k+F\cdot\nabla V_k$ there. In $B$ actions are constant, so $(\partial_{s_k},\partial_{r_k})V_k$ solves the linear equations of (C) with action one, for **both** players. The starts are these. Behind $S_i$: for $i$ a value that $Q_i$ allows, with $\mu_i>0$, and for $j$ the pair $w_j$, with $\mu_j=0$. Behind $D$: $w_k^*$, with $\mu_k=0$. By (H4) all of them lie in $R_k$. With $h=\mu_k$ both multipliers are positive at all earlier times.

**Step 8, constants that do not depend on the level.** On $P_c$ the gradient of $\hat u$ is bounded on $D$, bounded in $S_i$ by the products $Q_i$, and zero almost everywhere in $B$, because a Lipschitz function has zero gradient almost everywhere on a set where it is constant. $\partial D$ lies in two analytic surfaces with nonzero normal and has measure zero. $\hat u$ is Lipschitz on the convex set $P_c$, so its Lipschitz constant is the essential supremum of its gradient, a number $\Lambda$ that depends only on the certified bounds. Along the flow $w$ solves a linear equation for time at most $\tau_{\max}$. With Gronwall and Step 2 its bound and Lipschitz constant are at most a number $M$ that depends only on $\Lambda$, $c_0$, $\nu$ and the game.

So every step of Step 3 can use the same $\varepsilon(M)$. Finitely many steps lead from $c_1$ to $\min_X\psi$, and $Y_c=X$.

**Step 9, optimality.** By Steps 5 and 7, $\hat u$ satisfies both players' first-order conditions with the right multiplier signs at every state, and the Hamiltonians are concave in the own action. Since $q_0q_1<1$, this mutual best reply is unique. Fix $i$ and the rival's policy. For any measurable $v:[0,\infty)\to[0,1]$ the path exists, is unique and stays in $X$. Because $V_i\in C^1(X)$ and the path is absolutely continuous, $\frac{d}{dt}(e^{-\rho_it}V_i)\le-e^{-\rho_it}\pi_i(z,v,\hat u_j)$ almost everywhere. Integrating, the payoff is at most $V_i(x)$, since $e^{-\rho_iT}V_i\to0$. The deviating path may visit the regions in any order. Equality holds for $v=\hat u_i$. ∎

### Horizon

$\tau_{\max}$ is computed for each certificate on its own box. The smallest climb is .0121 a year, at responses in $[-.2,-.1]^2$, and gives **149** model years. The referee found the same number. Other cases need between 11 and 138. The horizon enters only as a finite number. [All cases](../outputs/scenario/binding_actions/binding_certificates.csv), columns `least_capability_climb` and `horizon_years`.

### What the reviews changed

| Weak step | Found by | Is the result affected? | Repair |
|---|---|---|---|
| Step 6 claimed that discounting dominates the flow derivative "because the bounds are finite". That does not follow | Own review, and independently the referee | No | Fixed finite horizon $T$ |
| Step 4 used that $\psi$ rises along every path. Inside $D$ it need not | Own review | No | Levels on $D\cup\{\psi\ge c\}$ |
| $\partial_{s_j}\sigma=\partial_{r_j}\pi$ was used without proof | Own review | No | One-line equation for the difference |
| The verifier took the least drive over two corners only | Own review | No certificate reached it | Sub-boxes, no corner argument |
| **Regions were defined by hitting times of a field whose existence was being proved. Simultaneous switches were dismissed with "the angle does not matter"** | **Referee** | **The proof was incomplete. The result stands** | **The closed system (C). Its solution is constructed first, and regions are read off afterwards** |
| **Steps 4 to 7 were circular. Step 4 placed $w_j$ in the first product. That was checked only for $\mu_i\ge0$, which Step 7 proved with the help of Step 4** | **Two reviewers inside the project, separately, December 26, 2026** | **The proof was incomplete. The result stands** | **$S_i$ is treated first and locally, then $B$. No new hypothesis** |
| $q_i\ge0$ was not stated. Without it the claim is false: at $q_i=-1/5$ the action jumps by .126 on $\partial D$ | One of the two | No certificate has $q<0$, and the verifier refuses it | Added |
| (H4) was printed without the condition $\mu_i\ge0$ that the verifier uses | One of the two | No | Stated |
| (H4) was printed without the ratio bounds that four listed certificates need | A third internal reviewer | No. The result stands | Stated |
| (H5) and the fact about boxes did not say that $h$ is checked only where values agree with their ratios. The program uses that. The proof needs it nowhere else | A fourth internal reviewer | No. The result stands | Stated |
| The paper called $w_i$ the gradient of $V_i$ in $B$. Behind $S_i$ that is false | Both | No. Nothing used it | Corrected |
| Step 3 used one constant for the bound and the slope of $w$ | Both | No | Two constants |
| The interior symbol was stated for zero complementarity only | Referee | No | [Corrected below](#the-interior-symbol) |

**Why (C) was available all along.** The check that both multipliers fall in $B$ uses exactly the equations of (C), on all states where a tentative action is at least one, and with intervals that contain the limited player's exit values. So it already covered the index of the limited player inside $S_i$. The verifier now asserts this inclusion. All 24 certificates pass unchanged.

**A numerical cross-check by another route.** For six certificates, (C) was integrated backward from random points of $\partial D$ and compared with forward shooting, which chooses its region first. Regions, order and actions agree, and neighbouring points swept by different characteristics give nearby actions. [Counts](../outputs/scenario/binding_actions/field_crosscheck.csv). This is ordinary numerics and no part of the proof.

**What the verifier checks and what it does not.** (H1)–(H5) and $\tau_{\max}$ are checked by exact arithmetic. Steps 0–9 are a written argument. The two reviewers of December 26 are AI agents that ran inside this project. That is not outside review. No specialist has read any version.

### The interior symbol

With both actions interior and direction $\xi$, the linearized system has speeds $F\cdot\xi+\alpha$ where
$$\alpha^2-\alpha\,\frac{C_0q_1\kappa_0\xi_{s_0}+C_1q_0\kappa_1\xi_{s_1}}{\Delta}-\frac{C_0C_1\kappa_0\kappa_1}{\Delta}\,\xi_{s_0}\xi_{s_1}=0,\qquad \Delta=1-q_0q_1,$$
and $C_i$ is the effect of the rival's action on $i$'s Hamiltonian. The discriminant is an indefinite quadratic form in $(\xi_{s_0},\xi_{s_1})$ whenever $C_0C_1\ne0$, so some directions have complex speeds. For $q=0$ this is the formula $\pm\sqrt{c\,\xi_{s_0}\xi_{s_1}}$ given here before.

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
