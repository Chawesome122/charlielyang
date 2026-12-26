> **Superseded on December 26, 2026.** Kept as a record: the half share is stated without the case of an upper limit, stability is described too weakly, and the count of 2,234 draws has no script. Current version: [uncoupled_theorem.md](../uncoupled_theorem.md).

# When does use of a chokepoint erode it? A theorem without complementarity

Every parameter is hypothetical. This proof uses no computer search. The author checked it. Nobody else has.

[Code](../../src/weaponized/game/uncoupled.py) · [Run](../../scripts/run_uncoupled.py) · [Outputs](../../outputs/scenario/uncoupled) · [Tests](../../tests/test_uncoupled.py)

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

## Theorem A: equilibrium

Let $\bar u=\min(1,a/k)$ and $E=e^{\beta\bar u}$ if $\beta\ge0$, and $\bar u=E=1$ if $\beta<0$. Put $\tilde g=gE$, $D=\rho+\delta+g\min(1,e^{\beta})$, $\theta(y)=\tilde g/(y+\tilde g)$ and
$$\Lambda=\frac ak\Bigl[|\beta|\theta(\delta)+\frac{\kappa|\beta|\tilde g}{(\rho+\kappa)D}\Bigl(1+\bar u|\beta|\theta(\rho+\delta)+\bar u|\beta|\theta(\delta)+\bar u|\beta|\Bigr)\Bigr].$$
If $\Lambda<1$ for both countries, then on all capabilities in $[0,1]$ and pipelines in $[0,\bar u]$:

1. There is exactly one equilibrium in own-target strategies. Each strategy is a Lipschitz feedback, and it is a best response to the other among *all* measurable action paths, from every state.
2. Along it each target's state converges to one rest state, the same from every start.

**At the baseline with $q=0$**, $\Lambda\le.87$ for the U.S. and $.82$ for China at every response in $[-.7,.7]$. Each term rises with the size of the response, so the two ends suffice. [Bounds](../../outputs/scenario/uncoupled/contraction.csv)

### Proof

**Separation.** If $j$ plays an own-target strategy, nothing that $i$ does moves $j$'s state or action. The second part of $i$'s payoff is then a constant, and $i$ maximizes $J$ alone. So a pair of own-target strategies is an equilibrium exactly when each is optimal in its own problem from every state.

**An optimum exists.** Take a maximizing sequence of controls. A subsequence converges weakly-* in $L^\infty$. The pipeline is linear in $u$, so it converges uniformly on bounded intervals, and then so does $m$. The term $aum$ converges and $-ku^2/2$ is upper semicontinuous. Discounting removes the tail.

**First-order condition.** Define along a control
$$p(t)=\int_t^\infty e^{-\int_t^\tau(\rho+\delta+ge^{\beta s})}a\,u\,d\tau,\qquad w(t)=\int_t^\infty e^{-(\rho+\kappa)(\tau-t)}\beta ge^{\beta s}m\,p\,d\tau .$$
$p$ is the value of a little more lack, and $w$ is the cost of a little more pipeline. Vary $u$ toward another admissible $v$. Linearizing the two states and exchanging the order of integration gives
$$dJ=\int_0^\infty e^{-\rho t}\,(am-ku-\kappa w)(v-u)\,dt .$$
At an optimum this is $\le0$ for every $v$, so for almost every $t$
$$u=T(u):=\Pi_{[0,1]}\bigl[(am-\kappa w)/k\bigr].$$

**$T$ is a contraction.** $T$ maps into $[0,\bar u]$, because $m\le1$ and $w\ge0$ when $\beta\ge0$. Compare two controls with values in $[0,\bar u]$ and the same start. Write $\epsilon=\sup|u_1-u_2|$. Three facts are used.

- $|s_1-s_2|\le\epsilon$, so $|e^{\beta s_1}-e^{\beta s_2}|\le|\beta|e_+\epsilon$ with $e_+=\max(e^{\beta s_1},e^{\beta s_2})\le E$.
- If $y'=-c(t)y+f(t)$, $|f|\le Cc$ and $|y(0)|\le C$, then $|y|\le C$. The same holds backward in time for bounded $y$.
- The equation for a difference can be written with the decay rate of either path, at each time. Choose the larger.

They give
$$|m_1-m_2|\le\sup\frac{|\beta|ge_+}{\delta+ge_+}\,\epsilon\le|\beta|\theta(\delta)\epsilon,\qquad p\le\frac{a\bar u}{D},\qquad |p_1-p_2|\le\frac aD\bigl[1+\bar u|\beta|\theta(\rho+\delta)\bigr]\epsilon .$$
Split the integrand of $w$ into the changes in $p$, $m$ and $e^{\beta s}$, with $m\le1$:
$$|w_1-w_2|\le\frac{|\beta|\tilde g}{\rho+\kappa}\cdot\frac aD\bigl[1+\bar u|\beta|\theta(\rho+\delta)+\bar u|\beta|\theta(\delta)+\bar u|\beta|\bigr]\epsilon .$$
A projection does not increase distances, so $|T(u_1)-T(u_2)|\le\Lambda\epsilon$. With $\Lambda<1$ there is one fixed point. An optimum exists and must be a fixed point, so the fixed point is the optimum.

**Feedback.** The tail of the fixed point from a later state is the fixed point from that state. So the action is a function of the state. The bounds above, with an extra term for a change in the start, show that this function is Lipschitz.

**Convergence.** If $u(t)$ has a limit, then so do $s$, $m$, $p$ and $w$ in turn, and so does $T(u)$. Controls with a limit form a closed set that $T$ maps into itself. The fixed point is in it. ∎

## Theorem B: the rest state and what the response does to it

Let $q=0$. No bound on $\Lambda$ is used here. Suppose only that an own-target equilibrium path settles.

1. **Where it settles.** For $\beta\ge0$ there is exactly one possible rest state, the unique solution of
$$u=\min\Bigl\{1,\;\frac{a}{k}\,m\,(1-xn)\Bigr\}.$$
2. **Erosion.** For $\beta\ge0$ and *all* positive parameters, a stronger response strictly lowers long-run leverage $L=um$. It never raises the action.
3. **Withdrawal.** Let $u<1$. For any rise in the response from $\beta\ge0$, *more than half* of the fall in $\ln L$ is the restrictor's own withdrawal, the fall in $\ln u$. At $\beta=0$ the share is between one half and two thirds, whatever the parameters.
4. **Patience.** For $\beta>0$ and $u<1$, a more patient restrictor settles at a lower action. Its long-run leverage is lower too if $xr<1$, that is, if a tougher permanent restriction would still leave more leverage. At the baseline $xr<.18$.
5. **Limits.** As $\beta\to\infty$, long-run leverage tends to zero.
6. **Negative responses.** On any interval $[-c,c]$ with $c\le3$ on which $\Lambda<1$, long-run leverage is strictly decreasing in the response.

### Proof

**1.** If $u(t)\to u$, then $p\to aum^{*}$ with $m^{*}=1/(\rho+\delta+G)$, and $w\to\beta Gm\,p/(\rho+\kappa)$. So $\kappa w=am\,xn$ and the fixed-point equation is the one printed, with a lower limit at 0 that cannot bind because the right side is positive at $u=0$. For $\beta\ge0$ the factor $m$ falls in $u$ and $xn$ does not fall. So the right side is non-increasing in $u$ wherever it is positive, and meets $u$ once.

**2.** For fixed $u>0$ the right side falls in $\beta$, strictly where it is below 1. So $u$ falls or stays at 1. At $u=1$ capability rises with $\beta$, and $L=m$ falls. Where $u<1$, use $x$ as the parameter:
$$u(x)=\frac ak\,m(x)\,[1-xn(x)],\qquad \beta(x)=\frac{x}{u(x)} .$$
On $x\ge0$ with $xn<1$, $u$ falls and $\beta$ rises strictly. So $x$ rises with $\beta$, and $L=u(x)m(x)$ falls.

**3.** From $m'=-mr$ and $n'=n\nu$ with $\nu=(\rho+\delta)/(\rho+\delta+G)$,
$$-\frac{d\ln m}{dx}=r,\qquad -\frac{d\ln u}{dx}=r+c,\qquad c=\frac{n(1+x\nu)}{1-xn}>0 .$$
The withdrawal share of a small change is $(r+c)/(2r+c)>\tfrac12$, and integrating keeps the inequality. At $x=0$, $c=n<r$, so the share is below $\tfrac23$.

**4.** $n$ falls in $\rho$. For $\beta>0$ the right side in 1 rises in $\rho$, so $u$ rises. Leverage as a function of a constant action has $d(u\,m(\beta u))/du=m(1-xr)$.

**5.** $xn<1$ keeps $x$ below the root $\bar x$ of $\bar xn(\bar x)=1$, so $u=x/\beta<\bar x/\beta\to0$.

**6.** For $x<0$,
$$\frac{d\ln L}{dx}=-2r-c,\qquad -c=\frac{n(|x|\nu-1)}{1+|x|n}\le n\,(|x|-1)\le2n<2r\quad(1\le|x|\le3),$$
and $-c\le0$ for $|x|\nu\le1$. So $L$ falls in $x$. By Theorem A each $\beta\in[-c,c]$ has one rest state, so $\beta\mapsto x$ is one-to-one and continuous there, hence increasing. Where the action is at its limit, $L=m$ falls in $\beta$ directly. ∎

**Relation to backfiring.** At rest $xn<1$, and $n\to r$ as $\rho\to0$. So a patient restrictor never settles where a weaker permanent restriction would leave more long-run leverage ($xr>1$). An impatient one can.

## What is not claimed

- **Global convergence at every parameter.** The rest state can lose stability. In 172,824 random parameter draws with an interior rest state, 2,234 had one that does not attract nearby optimal paths. The smallest response among them was 1.8. Theorem A excludes this under its condition.
- **Uniqueness among all strategies.** A country could condition on the rival's block and so create threats. Theorem A does not speak to those.
- **The baseline itself.** It has $q=.15$. There the [certificates](../feedback_certificates_review.md) and [signs](../../outputs/scenario/rest_state/signs.csv) apply.

## With complementarity the answer can reverse

The [first-order formula](../weak_response_theorem.md) has a third motive when $q_j>0$: restricting *more*, to slow the target's build-up and so soften the rival's own restriction. It grows with the harm $d_i$ that the rival does. With the other baseline values, U.S. long-run leverage would *rise* with its target's response, to first order, once harm exceeds

| Complementarity | Harm needed | Relative to the gain of .8 |
|---:|---:|---:|
| 0 | never | |
| .15 | 42.2 | 53 times |
| .4 | 21.7 | 27 times |

These rows assume that the analytic family exists at those parameters. No certificate covers them. The lesson is qualitative: *erosion is general without complementarity, and only a very strong deterrence motive could undo it.*

## Checks

| | |
|---|---|
| Closed form against the fixed-point path after 120 model years | gap below 1e−11 |
| Fixed-point path against direct maximization of the payoff, first ten years, without shadow costs | gap below .002 |
| Closed-form share at $\beta=0$ against the [exact first-order program](../../outputs/scenario/weak_response/decomposition.csv) | 57.6% and 57.0%, equal |

## How it relates to earlier work

The separation, the contraction argument and the first-order condition are standard tools. What we have not found in the [works we read](../literature_comparison.md) is the statement itself: the sign for all parameters and the bound of one half on the restrictor's own share. That is a report of what we read and not a claim of priority.
