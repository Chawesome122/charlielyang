# Exact feedback equilibria at moderate response, and what ill-posedness does not show

> **Corrected later.** The inverse step below proved injectivity only. A lower norm bound does not give surjectivity. The [certificate review](feedback_certificates_review.md) supplies the missing Neumann-series argument from the same checked quantities, so all 15 results stand. It also settles −.7 and extends existence to every response pair in [−.7, .7]². The sentences marked † are superseded there.

This is a separate mathematical result. All parameters are hypothetical, and nothing here calibrates either government's preferences.

**Results.**

1. The coupled value equations are not hyperbolic at zero-response equilibrium states in the registered box. Their linearized terminal-value problem is ill-posed in Sobolev and smooth function classes. This blocks one standard route to existence. It does not show that equilibria fail to exist.
2. An exact stationary Markov equilibrium in interior feedback policies **does** exist, on an explicit invariant box containing the registered start, at 15 of the 16 registered common responses. These are 0, .05, .1 to .7 in steps of .1, and −.1 to −.6. They include the project's default of .7. The proof is computer assisted, with every inequality checked in exact fractions.
3. The certificate is refused at −.7. That case stays unresolved.†
4. The jointly corrected policy has strictly lower regret than the stage policy at the registered start, for both actors, at common responses from −.35 to .3 on the .05 grid.

[Linearization](../src/weaponized/game/feedback_linearization.py) · [Series](../src/weaponized/game/feedback_series.py) · [Existence](../src/weaponized/game/feedback_existence.py) · [Run](../scripts/run_response_continuation.py) · [Outputs](../outputs/scenario/response_continuation) · [Tests](../tests/test_feedback_existence.py)

## Setting

Notation follows the [joint correction review](joint_feedback_correction_review.md). Let $K=\begin{pmatrix}k_1&-q_1\\-q_2&k_2\end{pmatrix}$ and $\Delta=\det K>0$. Interior stage actions satisfy $(Ku)_i=a_i(1-r_i)+\kappa_i\partial_{s_i}V_i$, and the stationary system is

$$\rho_iV_i=\pi_i(z,u)+F(z,u)\cdot\nabla V_i,\qquad i=1,2.$$

Define the cross effect $c_i=\partial_{u_j}\pi_i+\kappa_j\partial_{s_j}V_i$. A player's own first-order term vanishes, so the linearization at $V$ is

$$(\mathcal Lw)_i=\rho_iw_i-F\cdot\nabla w_i-c_i\,(K^{-1}\operatorname{diag}(\kappa)\,(\partial_{s_1}w_1,\partial_{s_2}w_2)^\top)_j .$$

## Characteristic equation

For a frequency $\xi$, with the common transport speed removed, the characteristic speeds $\alpha$ solve

$$\alpha^2+\alpha\,\frac{c_1q_2\kappa_1\xi_3+c_2q_1\kappa_2\xi_4}{\Delta}-\frac{c_1c_2\kappa_1\kappa_2}{\Delta}\,\xi_3\xi_4=0 .$$

$\Delta^2$ times the discriminant is a quadratic form in $(\xi_3,\xi_4)$ with determinant $-4(c_1c_2\kappa_1\kappa_2)^2k_1k_2\Delta$. This is negative whenever $c_1c_2\ne0$. The form therefore takes both signs, and an open cone of directions has complex speeds. Computer algebra confirms both identities. Finite differences of the original nonlinear Hamiltonians reproduce the symbol to $8\times10^{-12}$.

At zero response, exact range bounds put both $c_i$ in $[-.356,-.089]$ on $D=[.23,.63]^2\times[0,1]^2$. About half of the directions in the pipeline plane are complex. With coefficients frozen, a mode of frequency $|\xi|$ grows like $e^{\omega|\xi|T}$ with $\omega>0$ over backward time $T$. No Sobolev or smooth-norm stability estimate can hold for that problem.

**Scope.** The statement concerns the linearized evolution problem with frozen coefficients, in those function classes. It rules out a proof that iterates such an estimate. It says nothing against stationary solutions, or against analytic ones. The game at zero response shows the gap directly: it has the same complex directions and an exact polynomial equilibrium. The polynomial expansion around it is also solvable, since its blocks of degree 1 to 10 are exactly nonsingular.

Generic ill-posedness of feedback Nash value systems is known: Bressan and Shen (2004), *International Journal of Game Theory* 32, 561–593. Bressan and Priuli (2006), *Journal of Differential Equations* 227, 230–257, study infinite-horizon existence, uniqueness and counterexamples. Only abstracts were read. The characteristic calculation is an application of that observation to this game and is not claimed as new.

## Existence theorem

Fix $\beta$ and a rational center $\bar z$. For radii $R\in\mathbb R_{>0}^4$ let $X$ be the pairs of power series in $y=z-\bar z$ with finite norm $\|w\|=\sum_i\sum_e|w_{i,e}|R^e$. This norm is submultiplicative. Let $P$ be a polynomial pair, $u_P$ its stage actions and $E_i=\rho_iP_i-\pi_i-F\cdot\nabla P_i$ its residual.

**Exact expansion.** With $\delta u=K^{-1}\operatorname{diag}(\kappa)(\partial_{s_k}w_k)_k$, the equation for $V=P+w$ is $\mathcal Lw=-E+Q(w)$, where

$$Q_i(w)=\tfrac12k_i\,\delta u_i^2+\kappa_j\,\delta u_j\,\partial_{s_j}w_i .$$

There is no remainder, since payoffs are quadratic in actions and drift is affine in them.

**Inverse.** Write $F_l=-\mu_ly_l+\tilde F_l$, where $\mu_l$ is the coefficient on the own coordinate. A monomial $y^e$ in component $k$ contributes at least

$$|w_{k,e}|R^e\Big(\rho+\sum_le_l\sigma_{kl}\Big),\qquad \sigma_{kl}=\mu_l-\frac{\|\tilde F_l\|}{R_l}-\mathbf 1_{l=s_k}\frac{\kappa_k}{R_l}\sum_i\|c_i\|\,|K^{-1}_{jk}|\quad(j\neq i)$$

to $\|\mathcal Lw\|$. If every $\sigma_{kl}>0$, then $\mathcal L$ is invertible† and $\|\partial_lw_k\|\le(R_l\sigma_{kl})^{-1}\|(\mathcal Lw)\|$. The inverse gains one derivative because every coordinate contracts and the radii are fixed. The argument works in this analytic norm only. No Sobolev or smooth-class estimate is claimed.

**Fixed point.** These bounds give $\|Q(\mathcal L^{-1}f)-Q(\mathcal L^{-1}g)\|\le q(\|f\|+\|g\|)\|f-g\|$ for an explicit $q$. If $4q\|E\|<1$, then $f\mapsto-E+Q(\mathcal L^{-1}f)$ contracts the ball of radius $2\|E\|$, and an exact solution $V=P+w$ exists with $\|\mathcal Lw\|\le2\|E\|$.

**Verification.** Let $B$ be a box inside the open polydisc $|y_l|<R_l$, forward invariant under *every* pair of controls in $[0,1]$, on which the exact actions stay strictly inside $(0,1)$. Then $V$ is continuously differentiable on $B$ and the policies are Lipschitz. Each player's Hamiltonian is strictly concave in the own action, so the interior first-order condition is the unique maximum over $[0,1]$. For any measurable own control against the opponent's feedback, the state stays in $B$, $V$ is bounded and the discounted terminal value vanishes. Integrating the Hamilton–Jacobi inequality shows that no deviation gains, from any state in $B$. ∎

**What is checked in exact arithmetic.** Inward drift at each capability face for all pipelines in $[0,1]$, containment of $B$ in the polydisc, all $\sigma_{kl}>0$, $4q\|E\|<1$ and the strict action margin. Exponentials use rational Taylor sums with explicit remainders. Floating point only proposes $P$, $\bar z$ and $R$.

## Certificates

| Common response | Order | $4q\lVert E\rVert$ ≤ | Smallest $\sigma$ ≥ | Action error ≤ | Action margin ≥ |
|---:|---:|---:|---:|---:|---:|
| −.7 | 8 | refused | | | |
| −.6 | 8 | .0355 | .0060 | 6.5e−4 | .229 |
| −.5 | 7 | .0015 | .0022 | 1.2e−4 | .237 |
| −.3 | 6 | 1.1e−4 | .046 | 1.6e−5 | .253 |
| .05 | 4 | 5.5e−7 | .154 | 9.1e−8 | .278 |
| .3 | 6 | 1.1e−4 | .075 | 1.3e−5 | .293 |
| .5 | 7 | .0012 | .0082 | 1.1e−4 | .252 |
| .6 | 8 | .0085 | .0095 | 3.5e−4 | .231 |
| **.7** | 9 | **.116** | .0098 | 1.1e−3 | .209 |

At the default .7 the box is $[.23,.76]\times[.23,.75]\times[0,1]^2$. From the registered start, equilibrium actions are .65999 (US, error at most .0009) and .66165 (China, error at most .0011), against .70588 for both at zero response. Discounted payoffs lie in [.37726, .37745] and [.47518, .47536]. Every inequality is strict, so each certificate also covers some open interval of nearby responses. One explicit interval, .1 ± .002, is certified directly. The gaps between grid points are not.

Independent checks in floating point: the residual sampled at 3,000 states with the original payoff and drift functions stays below its rational bound, integrated policy values agree with $P$ at the start, and the expansion and inverse inequality are tested on random polynomials by separately written code.

## Limits

- The equilibrium is unique only within the small ball of analytic value functions around $P$. Other equilibria, including nonsmooth ones, are not excluded.
- Nothing is claimed for states outside the printed box, unequal responses, other parameters or −.7.
- The radii for .7 were tuned after a coarse grid failed. This affects how the certificate was found, not its validity.
- The proof and code have had no outside specialist review.
- The jointly corrected policy is still only an approximation. Its sampled distance from the certified equilibrium polynomial is .0067 at .7.

## Regret at moderate response

The comparison uses the earlier certified lower bound for departing from the stage policy and the upper bound for the joint policy. Both actors' bounds separate from −.35 to .3. At .35 only the US bound separates, and at ±.4 and ±.5 neither does. Non-separation is a limit of the bounds and does not show that improvement fails. With exact equilibria now available, this comparison matters mainly for the simple closed-form policy.
