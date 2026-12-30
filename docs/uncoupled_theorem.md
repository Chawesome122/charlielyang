# When does use of a chokepoint erode it? Theorems 1 to 3, without interaction

Every parameter is hypothetical. This proof uses no computer search. On December 26, 2026 an AI reviewer inside the project attacked every line and another derived the results again from the model. Their corrections are in [What the review changed](#what-the-review-changed). No specialist has read it. Theorem 3 was added later that day. [Superseded version](superseded/uncoupled_theorem_before_20261226.md)

[Code](../src/weaponized/game/uncoupled.py), [other functions](../src/weaponized/game/functional_forms.py) · [Run](../scripts/run_uncoupled.py) · [Outputs](../outputs/scenario/uncoupled) · [Tests](../tests/test_uncoupled.py)

## Why this case

The certified results cover one parameter set, or small boxes around it. Their signs could be accidents of the numbers. If neither side's restriction changes the other's marginal gain ($q_1=q_2=0$), the game separates and the signs can be proved for all positive parameters. The baseline has $q=.15$, so this is a benchmark next to it and not a replacement.

## Setting

Drop the index of the restrictor. Its target lacks $m=1-r$, and
$$\dot m=\delta-(\delta+ge^{\beta s})m,\qquad \dot s=\kappa(u-s),\qquad u(t)\in[0,1].$$
With $q=0$ the payoff of country $i$ is
$$\underbrace{a_iu_im_i-\tfrac{k_i}{2}u_i^2}_{\text{moved only by }i}\;+\;\underbrace{b_ir_j-d_iu_jm_j-\tfrac{h_i}{2}s_j^2}_{\text{moved only by }j}.$$
Call $J$ the discounted integral of the first part. A strategy is *own-target* if it depends only on the state $(m_i,s_i)$ of the country's own target.

Notation at a constant action $u$, with $x=\beta u$ and $G=ge^{x}$:
$$r=\frac{G}{\delta+G},\qquad m=\frac{\delta}{\delta+G},\qquad n=\frac{\kappa}{\rho+\kappa}\cdot\frac{G}{\rho+\delta+G}.$$
$n$ is the part of each unit of response that a restrictor with discount rate $\rho$ takes into account. Always $0<n<r<1$.

## Theorem 1: equilibrium

Let $q_1=q_2=0$ and let all other parameters be positive. Write $\xi=\delta/(\delta+g)$ for what the target lacks at rest without a response.

1. **Moderate responses.** If $0\le\beta\le k/a$ for both countries, there is exactly one equilibrium in *continuous* own-target strategies on the box $m\le\xi$, $s\le\min(1,a\xi/k)$. Each strategy is a Lipschitz feedback, and it is a best response to the other among *all* measurable action paths.
2. **Settling.** Under the same condition take any start in $[0,1]^4$ and any path on which each side is optimal against an own-target strategy, as on every own-target equilibrium path. It enters every neighbourhood of that box and converges to one rest state, the same for all of them. This does not say that there is only one path from outside the box, or a continuous strategy there. Part 3 does.
3. **Either sign.** Let $\bar u=\min(1,a/k)$ if $\beta\ge0$ and $\bar u=1$ if $\beta<0$. Put $\tilde g=g\max(1,e^\beta)$, $D=\rho+\delta+g\min(1,e^{\beta})$, $\theta(y)=\tilde g/(y+\tilde g)$ and
$$\Lambda=\frac ak\Bigl[|\beta|\theta(\delta)+\frac{\kappa|\beta|\tilde g}{(\rho+\kappa)D}\Bigl(1+\bar u|\beta|\theta(\rho+\delta)+\bar u|\beta|\theta(\delta)+\bar u|\beta|\Bigr)\Bigr].$$
If $\Lambda<1$ for both countries, 1 and 2 hold on all of $[0,1]^4$.
4. **Some bound is needed.** If $\kappa\ln\frac{\rho+\kappa}{2g}<3\rho+2\delta+\kappa$, then for every large enough $\beta$ no optimal path settles.

**At the baseline with $q=0$** part 1 covers responses from 0 to 1.25. $\Lambda\le.97$ for the U.S. and $.90$ for China at every response in $[-.7,.7]$. Each term rises with the size of the response, so the two ends suffice. If pipelines start at or below $\bar u$, the bounds are .87 and .82. [Bounds](../outputs/scenario/uncoupled/contraction.csv) The inequality in 4 holds for both countries.

### Not unique among all strategies

**Corrected on December 30, 2026.** The rule printed here until then is [refuted](#the-refuted-rule).

Take the baseline with $\beta=0$ and $q=0$. From empty pipelines let $\mathcal G_i(m)$ be what refraining for good is worth to $i$ less what the strategies of Theorem 1 are worth to it, pipeline damage included:
$$\mathcal G_i=\int_0^\infty e^{-\rho_it}\Bigl[\tfrac{d_ia_j}{k_j}m_j^2+\tfrac{h_i}2s_j^2-\tfrac{a_i^2}{2k_i}m_i^2\Bigr]dt .$$
Let $\mathcal A$ be the capabilities from which $\mathcal G_1\ge0$ and $\mathcal G_2\ge0$, now and at every later date. This is a second equilibrium, from every start in $[0,1]^4$:

> Refrain while both pipelines are empty and capabilities lie in $\mathcal A$. Otherwise play the strategy of Theorem 1.

- **What equilibrium means here.** The rule jumps at empty pipelines, so the differential equation has a second solution, which starts to restrict at once. We take play in which both look at the state at dates $\tau$ apart and act on it until the next date. Then no measurable deviation gains more than $C\tau$, with one $C$ for all starts. For a fixed $\tau$ this is an approximate equilibrium. Along the other solution the same rules give the outcome of Theorem 1.
- **Proof.** Four cases: a pipeline in use, both empty inside $\mathcal A$, both empty outside it with the rival's target lacking something, and with it lacking nothing. The last one is where the old rule failed. It uses that a side whose own target lacks nothing always prefers restraint, by at least 500909/32592375 for the U.S. and 16264/524475 for China. [Appendix A](../manuscript/revised_paper.pdf), [constants](../certificates/verify_benchmark.py), [best deviations by state](../outputs/scenario/review_corrections/restraint_states.csv)
- **From capability .25** both sides refrain for good. The values are at least .083 for the U.S. and .041 for China at every later date, even without the damage term.
- **At other responses there is a comparison along one path only.** From capability .25, by numerical solution, refraining is worth more to both at every later date at .35 and .7 (smallest .0071) and not to China at 1. [Table](../outputs/scenario/uncoupled/second_equilibrium.csv) **We do not claim an equilibrium there.** The proof needs that each side restricts whenever its target lacks something. At positive responses it may wait for a while when its target lacks little.
- **What it means, and what not.** The state records whether restriction has ever begun, so a Markov strategy can carry a threat. This shows one thing: the results are about own-target strategies. It does not show that such an equilibrium exists at other responses, that continuous strategies allow it, or that it is likely. With decision periods it does not survive exact backward induction from a last date (Theorem S4(a)). In continuous time it does.

#### The refuted rule

Until December 30, 2026 the rule asked for $\mathcal G_i>0$ *without* the damage term. An outside AI review of December 28 found a start where it fails: $r=(.947148395429387,\,1)$ with empty pipelines. There the U.S. value without the damage term is zero, so the rule calls for restriction. If the U.S. waits one period, no pipeline fills, because China's target lacks nothing, and the next state calls for restraint. The gain tends to the damage avoided, exactly $\frac{679}{260739}=.0026$. [Reproduced from the primitives](../tests/test_review_corrections.py), [values](../outputs/scenario/review_corrections/restraint_failure.csv)

Asking for $\ge$ instead of $>$, as the review proposed, is enough start by start, and so by the paper's definition. It is not enough for a bound that holds for all starts. For each period there are then starts just outside the set where waiting still gains about .0025. [Values](../outputs/scenario/review_corrections/restraint_edge.csv) With the damage term it does not.

So uniqueness holds among continuous strategies that use the own target only. Whether other *continuous* strategies are equilibria is open.

### Proof

**Separation.** If $j$ plays an own-target strategy, nothing that $i$ does moves $j$'s state or action. The second part of $i$'s payoff is then a constant, and $i$ maximizes $J$ alone. So a pair of own-target strategies is an equilibrium exactly when each is optimal in its own problem from every state.

**An optimum exists.** Take a maximizing sequence of controls. A subsequence converges weakly-* in $L^\infty$. The pipeline is linear in $u$, so it converges uniformly on bounded intervals, and then so does $m$. The term $aum$ converges and $-ku^2/2$ is upper semicontinuous. Discounting removes the tail.

**First-order condition.** Define along a control
$$p(t)=\int_t^\infty e^{-\int_t^\tau(\rho+\delta+ge^{\beta s})}a\,u\,d\tau,\qquad w(t)=\int_t^\infty e^{-(\rho+\kappa)(\tau-t)}\beta ge^{\beta s}m\,p\,d\tau .$$
$p$ is the value of a little more lack, and $w$ is the cost of a little more pipeline. Vary $u$ toward another admissible $v$. Linearizing the two states and exchanging the order of integration gives
$$dJ=\int_0^\infty e^{-\rho t}\,(am-ku-\kappa w)(v-u)\,dt .$$
At an optimum this is $\le0$ for every $v$, so for almost every $t$
$$u=T(u):=\Pi_{[0,1]}\bigl[(am-\kappa w)/k\bigr].$$
The control is determined up to a set of dates of measure zero. The right side is continuous in $t$, so one version of $u$ is continuous. Values and limits of $u(t)$ below are those of this version. States and payoffs are the same for every version.

**1. The payoff is strictly concave for moderate responses.** Let $\chi=a\beta/k\le1$ and $\hat u=\min(1,a\xi/k)$, and start with $m\le\xi$, $s\le\hat u$. Every control keeps $m\le\xi$, because growth is at least $g$. So the first-order condition gives $u\le\min(1,am/k)\le\hat u$ at an optimum. (Printed as $u\le am/k$ until December 30, 2026, which fails as a bound by $\hat u$ where $am/k>1$.) Take the convex set of controls with $0\le u\le\hat u$ and a direction $v$. With $\sigma=ds$, $\mu=-dm$, $G=ge^{\beta s}$ and $z=\mu/m$,
$$\dot\sigma=\kappa(v-\sigma),\qquad\dot\mu=-(\delta+G)\mu+\beta Gm\sigma,\qquad\dot z=\beta G\sigma-\tfrac\delta mz,$$
$$d^2J=\int_0^\infty e^{-\rho t}\bigl[-kv^2-2av\mu+pGm\,(2\beta\sigma z-\beta^2\sigma^2)\bigr]dt,\qquad2\beta\sigma z-\beta^2\sigma^2\le z^2 .$$
Write $\|f\|^2=\int e^{-\rho t}f^2$ and $\zeta=(1-\xi)e^{\chi\xi}$. On these paths $\beta s\le\chi\xi$, so $G\le(\delta+g)\zeta$, and $\delta/m\ge\delta+g$.

- Multiply $\dot\sigma$ by $\sigma$ and integrate: $\|\sigma\|\le\|v\|$. The same step for $z$ gives $\|z\|\le\beta\zeta\|\sigma\|$.
- $\mu(t)=\beta\int_0^te^{-\int_\tau^t(\delta+G)}Gm\sigma\,d\tau$. The kernel has row sums at most $\sup\frac{Gm}{\delta+G}\le\frac{\xi\zeta}{\xi+\zeta}$ and column sums at most $\frac{\sup Gm}{\delta+g}\le\xi\zeta$. Schur's test gives $\|\mu\|\le\beta\xi\zeta(\xi+\zeta)^{-1/2}\|\sigma\|$.
- $p\le a\hat u/(\rho+\delta+g)$, so $pGm\le a\hat u\xi\zeta$.

Together $d^2J\le-k(1-H)\|v\|^2$ with $H=\frac{2\chi\xi\zeta}{\sqrt{\xi+\zeta}}+\chi^2\xi^2\zeta^3$. $H$ rises in $\chi$. At $\chi=1$ we have $\zeta\le1$ and $\sqrt{\xi+\zeta}\ge\sqrt2(\xi\zeta)^{1/4}$. So $H\le\sqrt2\,\omega^{3/4}+\omega^2$ with $\omega=\xi(1-\xi)e^\xi\le.438$, and $H<.97$. The optimum is unique. The tail argument below makes it a feedback. It is Lipschitz, because $am-\kappa w$ is Lipschitz in the start for a fixed control and $J$ is strongly concave.

**2. Every optimal path settles for moderate responses.** At $\beta=0$ this is clear. Let $\beta u$ have lower and upper limits $\ell\le h$ along an optimal path, $D=h-\ell$, $G_\pm=ge^{h},ge^{\ell}$ and $t=\delta/(\delta+G_-)$. The pipeline and $m$ average the past, and $p$ and $w$ average the future. So in the limit $m$ lies between $\delta/(\delta+G_+)$ and $t$, and $\beta\kappa w/k$ between $\frac{\kappa}{\rho+\kappa}\chi\psi_-$ and $\frac{\kappa}{\rho+\kappa}\chi\psi_+$, where
$$\psi_+=\frac{hG_+\delta}{(\delta+G_-)(\rho+\delta+G_-)},\qquad\psi_-=\frac{\ell G_-\delta}{(\delta+G_+)(\rho+\delta+G_+)} .$$
The first-order condition gives $h\le\chi t\le t$ and $D\le[t-\frac{\delta}{\delta+G_+}]+[\psi_+-\psi_-]$. The first bracket is at most $D/4$, since the logistic function has slope at most $\frac14$. For the second take $\psi(y)=\frac{(\ell+y)G_-e^y\delta}{(\delta+G')(\rho+\delta+G')}$, $G'=G_-e^{D-y}$, which runs from $\psi_-$ to $\psi_+$. Its slope is at most $t(1-t)e^y[1+3(\ell+y)]$. With $\ell\le t-D$,
$$D\le D\Bigl[\tfrac14+t(1-t)\int_0^1e^{Dy}\bigl(1+3t-3D(1-y)\bigr)dy\Bigr],\qquad0\le D\le t\le1 .$$
The bracket is below $.93$. (With $A=(e^D-1)/D\in[1,e-1]$ the integral is $3+(3t-2)A$. For $t\le\frac23$ use $A\ge1$, above it $A<1.72$. This shorter bound is from the outside AI review of December 28.) So $D=0$ and $u$ converges, and then so do $s$, $m$, $p$ and $w$. The limit solves the rest equation of Theorem 2, which has one solution. [Rational check of .97 and .95](../certificates/verify_benchmark.py) ∎

**3. $T$ is a contraction.** $T$ maps into $[0,\bar u]$, because $m\le1$ and $w\ge0$ when $\beta\ge0$. Compare two controls with values in $[0,\bar u]$ and the same start. Write $\epsilon=\sup|u_1-u_2|$. Three facts are used.

- $|s_1-s_2|\le\epsilon$, so $|e^{\beta s_1}-e^{\beta s_2}|\le|\beta|e_+\epsilon$ with $e_+=\max(e^{\beta s_1},e^{\beta s_2})\le E$.
- If $y'=-c(t)y+f(t)$, $|f|\le Cc$ and $|y(0)|\le C$, then $|y|\le C$. The same holds backward in time for bounded $y$.
- The equation for a difference can be written with the decay rate of either path, at each time. Choose the larger.

They give
$$|m_1-m_2|\le\sup\frac{|\beta|ge_+}{\delta+ge_+}\,\epsilon\le|\beta|\theta(\delta)\epsilon,\qquad p\le\frac{a\bar u}{D},\qquad |p_1-p_2|\le\frac aD\bigl[1+\bar u|\beta|\theta(\rho+\delta)\bigr]\epsilon .$$
Split the integrand of $w$ into the changes in $p$, $m$ and $e^{\beta s}$, with $m\le1$:
$$|w_1-w_2|\le\frac{|\beta|\tilde g}{\rho+\kappa}\cdot\frac aD\bigl[1+\bar u|\beta|\theta(\rho+\delta)+\bar u|\beta|\theta(\delta)+\bar u|\beta|\bigr]\epsilon .$$
A projection does not increase distances, so $|T(u_1)-T(u_2)|\le\Lambda\epsilon$. With $\Lambda<1$ there is one fixed point. An optimum exists and must be a fixed point, so the fixed point is the optimum.

**Feedback.** The tail of the fixed point from a later state is the fixed point from that state. So the action is a function of the state. It is Lipschitz: for starts that differ by $\eta$ in $m$ and $\varsigma$ in $s$ the bounds above give $\epsilon\le\Lambda(\epsilon+\varsigma)+C\eta$ with $C=\frac ak\bigl[1+\frac{\kappa|\beta|\tilde g\bar u}{(\rho+\kappa)D}\bigr]$.

**Uniqueness.** Let another continuous own-target strategy be optimal from every state. Along its paths it takes the optimal action at almost every time. By continuity it equals the optimal feedback at every state. Without continuity this fails: change the feedback at one state that is not the rest state, and every path stays the same.

**Convergence.** If $u(t)$ has a limit, then so do $s$, $m$, $p$ and $w$ in turn, and so does $T(u)$. Controls with a limit form a closed set that $T$ maps into itself. The fixed point is in it. The limit solves the fixed-point equation for constant actions, which has one solution by the same contraction. ∎

**4. Large responses.** Suppose a path settles. Its limit is the rest state of Theorem 2, and for large $\beta$ it is interior. Linearize the equations of $m$, $s$ and their shadow values there. With $X=\lambda^2-\rho\lambda$ the characteristic equation is $P(X)=X^2+KX+D_0=0$,
$$K=2\chi\kappa Gm-\frac{\kappa^2\beta^2Gmp}{k}-(\delta+G)(\rho+\delta+G)-\kappa(\rho+\kappa),\qquad D_0>0 .$$
As $\beta\to\infty$, $x=\beta u$ tends to the root $\bar x$ of $xn(x)=1$. Put $b=1-xn\to0$ and $\bar G=ge^{\bar x}$. The rest equation gives $\chi m=x/b$, so $bK\to\kappa\bar x[2\bar G-(\rho+\kappa)]$, and $bD_0$ has a positive limit. The inequality in 4 says exactly that $2\bar G>\rho+\kappa$. So $K\to\infty$ and $K^2/D_0\to\infty$. Both roots $X$ are negative and one tends to $-\infty$. All four eigenvalues $\lambda$ then have positive real parts. A path that converges to such a point must sit on it from some date on, so staying there would be optimal. It is not: the second variation in the direction $e^{\rho t/2}\cos\omega t$ over $N$ periods is $-P(-\frac{\rho^2}4-\omega^2)$ times a positive multiple of $N$, up to a bounded term, and for some $\omega$ it is positive. ∎

## Theorem 2: the rest state and what the response does to it

Let $q=0$. Suppose only that an own-target equilibrium path settles. By Theorem 1 every one does if $0\le\beta\le k/a$.

1. **Where it settles.** For $\beta\ge0$ there is exactly one possible rest state, the unique solution of
$$u=\min\Bigl\{1,\;\frac{a}{k}\,m\,(1-xn)\Bigr\}.$$
2. **Erosion.** For $\beta\ge0$ a stronger response strictly lowers long-run leverage $L=um$. It never raises the action.
3. **Withdrawal.** Compare two responses $0\le\beta<\beta'$. The *withdrawal share* is the fall in $\ln u$ divided by the fall in $\ln L$.

| Action at $\beta$ | Action at $\beta'$ | Withdrawal share |
|---|---|---|
| below one | below one | **more than one half** |
| at one | at one | **zero** |
| at one | below one | positive, and as small as one likes. More than one half of what is lost after the action leaves the limit |
| below one | at one | impossible |

At the margin at $\beta=0$ with $u<1$ the share is between one half and two thirds.

4. **Patience.** For $\beta>0$ and $u<1$, a more patient restrictor settles at a lower action. Its long-run leverage is lower too if $xr<1$ at the rest state of the *less* patient one. At the baseline $xr<.18$.
5. **Negative responses.** On any interval $[-c,c]$ with $c\le3$ on which $\Lambda<1$, long-run leverage is strictly decreasing in the response.
6. **Without settling.** For *all* positive parameters and from every start, the most that the restrictor can earn from its own chokepoint, $\max_uJ$, falls strictly in $\beta\ge0$.

**Example with zero share.** $a/k=3$ and $g=\delta=\rho=\kappa=1$. At responses .05 and .10 the action is one, and leverage falls from .4875 to .4750. The action leaves its limit at a response of .505. Between .05 and .515 lower restriction explains 2.4% of the loss, and between .05 and 3 it explains 53% (rest states only, since settling is proved up to 1/3). $\Lambda\le.23$, so Theorem 1 applies and paths do settle. A supervisor who works through another AI system found this case. [Comparisons](../outputs/scenario/uncoupled/comparisons.csv)

### Proof

**1.** If $u(t)\to u$, then $p\to aum^{*}$ with $m^{*}=1/(\rho+\delta+G)$, and $w\to\beta Gm\,p/(\rho+\kappa)$. So $\kappa w=am\,xn$ and the fixed-point equation is the one printed, with a lower limit at 0 that cannot bind because the right side is positive at $u=0$. For $\beta\ge0$ the factor $m$ falls in $u$ and $xn$ does not fall. So the right side is non-increasing in $u$ wherever it is positive, and meets $u$ once.

**2.** For fixed $u>0$ the right side falls in $\beta$, strictly where it is below 1. So $u$ falls or stays at 1. At $u=1$ capability rises with $\beta$, and $L=m$ falls. Where $u<1$, use $x$ as the parameter:
$$u(x)=\frac ak\,m(x)\,[1-xn(x)],\qquad \beta(x)=\frac{x}{u(x)} .$$
On $x\ge0$ with $xn<1$, $u$ falls and $\beta$ rises strictly. So $x$ rises with $\beta$, and $L=u(x)m(x)$ falls.

**3.** From $m'=-mr$ and $n'=n\nu$ with $\nu=(\rho+\delta)/(\rho+\delta+G)$,
$$-\frac{d\ln m}{dx}=r,\qquad -\frac{d\ln u}{dx}=r+c,\qquad c=\frac{n(1+x\nu)}{1-xn}>0 .$$
The withdrawal share of a small change is $(r+c)/(2r+c)>\tfrac12$, and integrating keeps the inequality. At $x=0$, $c=n<r$, so the share is below $\tfrac23$. By 2 the action never rises with $\beta$. So it equals one up to some response $\beta_c$ and is below one after it. Below $\beta_c$ only $m$ moves. Just after $\beta_c$ the fall in $\ln u$ is small while the fall since $\beta$ is not.

**4.** $n$ falls in $\rho$. For $\beta>0$ the right side in 1 rises in $\rho$, so $u$ rises. Leverage as a function of a constant action has $d(u\,m(\beta u))/du=m(1-xr)$.

**5.** For $x<0$,
$$\frac{d\ln L}{dx}=-2r-c,\qquad -c=\frac{n(|x|\nu-1)}{1+|x|n}\le n\,(|x|-1)\le2n<2r\quad(1\le|x|\le3),$$
and $-c\le0$ for $|x|\nu\le1$. So $L$ falls in $x$. By Theorem 1 each $\beta\in[-c,c]$ has one rest state, so $\beta\mapsto x$ is one-to-one and continuous there, hence increasing. Where the action is at its limit, $L=m$ falls in $\beta$ directly. The bound $c\le3$ cannot be raised: at $a/k=.1$, $g=.001$, $\delta=1$, $\kappa=100$, $\rho=.001$ leverage is .10000099 at $\beta=-60$ and .10000366 at $\beta=-40$.

**6.** Let $0\le\beta<\beta'$ and let $u'$ be optimal at $\beta'$ from a given start. It is not zero almost everywhere, because a small constant action has a positive payoff. For the same control, capability is nowhere lower at $\beta'$ than at $\beta$, and strictly higher once the pipeline has been positive. So $\int e^{-\rho t}u'm\,dt$ is strictly larger at $\beta$, and $\max J$ at $\beta$ is at least the payoff of $u'$ there. ∎

**Relation to backfiring.** At rest $xn<1$, and $n\to r$ as $\rho\to0$. So with all other parameters fixed, a restrictor that is patient enough does not settle where a weaker permanent restriction would leave more long-run leverage ($xr>1$). How patient is enough depends on the other parameters.

## Theorem 3: other growth, gain and cost functions

Replace $e^{\beta s}$ by $\Phi(\beta s)$, the gain by $aum^\gamma$ and the marginal cost $ku$ by $ku^\varepsilon$, with $\gamma,\varepsilon>0$ and $\Phi$ positive, twice continuously differentiable and strictly increasing. Let
$$N(x)=\frac{\kappa}{\rho+\kappa}\cdot\frac{g\,x\,\Phi'(x)}{\rho+\delta+g\Phi(x)}\quad\text{never fall in }x\ge0 .$$
Then the only possible rest state solves $u=\min\{1,[\frac akm^\gamma(1-\gamma N(\beta u))]_+^{1/\varepsilon}\}$ with $[v]_+=\max(v,0)$, and this has one solution. Parts 2, 4 (for the restriction) and 6 of Theorem 2 hold. In part 3 "more than one half" becomes "at least $\gamma/(\gamma+\varepsilon)$". For small enough $\beta\ge0$ every own-target equilibrium path settles. On each box $r\le\bar r<1$ that growth cannot leave there is exactly one equilibrium in continuous own-target strategies for all $\beta\ge0$ below a bound that may depend on the box.

*Corrected on December 26, 2026.* An earlier version did not say that such an equilibrium exists for these functions, and its formula had no $[\cdot]_+$, although $\gamma N$ can exceed one. An internal reviewer found both. Another found that the bound for existence may depend on $\bar r$, which was not said.

*Why.* Below the limit $\varepsilon|\Delta\ln u|=\gamma|\Delta\ln m|+|\Delta\ln(1-\gamma N)|$. The rest of the proof is that of Theorem 2, with $x=\beta u$ as parameter. It is written out in the paper, Appendix A.

| Growth | Marginal cost | Fall in log leverage, response 0 to .7 | Part that is the lower restriction | Bound |
|---|---|---:|---:|---:|
| exponential | $u$ | .284 | 58% | 50% |
| exponential | $u^2$ | .373 | 42% | 33% |
| $1+x$ | $u$ | .259 | 58% | 50% |
| $1+x$ | $u^2$ | .319 | 41% | 33% |

[All cases](../outputs/scenario/uncoupled/functional_forms.csv), U.S. values with $q=0$. A direct numerical optimization settles at each printed rest state.

- **When it holds.** For the exponential, for $1+x^p$ with $p=1$ or $p\ge2$, and whenever $\ln\Phi$ is convex.
- **When it must fail.** If growth has a ceiling, because $x\Phi'(x)$ then returns to zero. A marginal response that merely declines can meet the condition: $\Phi=(1+x)^p$ with $0<p<1$ does.
- **Convex growth.** If $\Phi$ is convex and each response has one rest state, leverage falls even where $N$ falls. There $1/x\le1/x+\Phi''/\Phi'<g\Phi'/(\rho+\delta+g\Phi)<-(\ln m)'$, while $(\ln u)'\le1/x$ because $\beta=x/u(x)$ rises. So a reversal without interaction needs growth that flattens somewhere, or several rest states for one response. (One worker proposed this argument and the lead checked it.)
- **An example of failure.** With $\Phi=1+2x^4/(1+x^4)$ and $g=\delta=.3$ a response of 25 instead of 8 *raises* the restriction from .17 to .20 and leverage by 3%. The target is close to the most it can reach, so holding back no longer buys anything. Leverage is then still about a quarter of its level without a response. Growth without a ceiling does not help: adding $x^2/500$ to $\Phi$ keeps the failure. The rest states are exact. That play settles there is numerical.
- **What it means.** The direction is robust. The half is a property of quadratic cost.

## What is not claimed

- **Global convergence at every parameter.** The rest state can lose stability, and then more is wrong than convergence. Take $a/k=50$, $g=\kappa=1$, $\delta=.5$, $\rho=.05$, $\beta=1.5$. An oscillation around the rest action that grows at rate $\rho/2$ pays .016 more than staying, *starting from the rest state itself*. So no optimal path settles there, and 1 to 4 say nothing about play. Part 6 still holds. This is numerical integration at two step sizes and not a proof. [Case](../outputs/scenario/uncoupled/unsettled.csv)
- **Where that happens.** Two numerical searches agree that it needs a large product $\beta a/k$, about 28 or more. With the other baseline values it needs responses above 100. These are search results and not bounds.
- **Uniqueness among all strategies.** A country could condition on the rival's block and so create threats. Theorem 1 does not speak to those.
- **The baseline itself.** It has $q=.15$. There the [certificates](feedback_certificates_review.md) and [signs](../outputs/scenario/rest_state/signs.csv) apply.

## With complementarity the answer can reverse

With $q>0$ the actor may gain from a more capable target, because it then restricts less later and the rival answers less. If the rival's restriction costs it much more than its own restriction earns, leverage *rises* in the response. This happens in exact equilibria in which no single coefficient is extreme, although the losses are 30 to 145 times the gains. The rule and the certified cases are in the [note on small responses](weak_response_theorem.md#the-total-can-turn-as-well).

## Checks

| | |
|---|---|
| The two constants in the proof of Theorem 1, the three withdrawal shares and the margins of restraint, in rational arithmetic by a [standalone program](../certificates/verify_benchmark.py) | .960 and .943; 0, .039 and .584; .083 and .041 |
| Closed form against the fixed-point path after 120 model years | gap below 1e−11 |
| Fixed-point path against direct maximization of the payoff, first ten years, without shadow costs | gap below .002 |
| Closed-form share at $\beta=0$ against the [exact first-order program](../outputs/scenario/weak_response/decomposition.csv) | 57.6% and 57.0%, equal |

## How it relates to earlier work

The separation, the contraction argument and the first-order condition are standard tools. What we have not found in the [works we read](literature_comparison.md) is the statement itself: the sign wherever play settles, and the bound of one half on the restrictor's own share below its limit. That is a report of what we read and not a claim of priority.

## What the review changed

| Earlier statement | Problem | Now |
|---|---|---|
| More than half of the loss is the restrictor's own withdrawal | False if the action stays at its upper limit | Four cases, above |
| Exactly one equilibrium in own-target strategies | A strategy can be changed at one state without changing play | One in *continuous* strategies |
| Erosion at all positive parameters | At some parameters no path settles at the rest state | "Wherever play settles", and part 6 for all parameters |
| Leverage tends to zero as the response grows | True of the formula. At the baseline the rest state loses stability on the way | Removed |
| 2,234 of 172,824 random draws did not attract, smallest response 1.8 | No script, ranges or seed were kept, and the count depends on the ranges | Withdrawn |
| A patient restrictor never settles where a weaker restriction leaves more | False for every fixed discount rate | Restated |
| Equilibrium uniqueness is open | A second equilibrium exists in discontinuous strategies | Shown above |
| The second equilibrium's rule compares values without pipeline damage | A deviation pays from some starts (outside AI, December 28, 2026) | Full values and a closed set. Proof for every start |
| The second equilibrium exists at responses of .7 | Shown along one path only | A comparison of values, no equilibrium claimed |
| Settling needs a bound on $\Lambda$ | True as a method, but not needed for $0\le\beta\le k/a$ | Theorem 1, 1 and 2 |
| Patience lowers leverage if $xr<1$ | At whose rest state was not said, and it matters | The less patient one's |
