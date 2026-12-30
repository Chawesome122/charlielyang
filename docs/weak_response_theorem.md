# How adaptation changes leverage near zero response: an exact formula (Theorem 4, Corollaries 1 and 2)

Every parameter is hypothetical. **Corrected on December 26, 2026.** The formula published before dropped one term. An outside AI referee reported that a term was missing. We know that point only second-hand and have not seen their formula. Inside the project the version below was derived by the lead, by two workers in three ways (symbolic, by hand, from the nonlinear equations), and later by a reviewer who solved the linearized game at 400 random parameter sets. All agree. All are AI systems. A differential-games specialist has not reviewed it. [Superseded version](superseded/weak_response_theorem_before_20261226.md)

[Code](../src/weaponized/game/weak_response.py) · [Run](../scripts/run_weak_response.py) · [Outputs](../outputs/scenario/weak_response)

## Why start at zero response

At $\beta=0$ actions do not move capabilities, and the analytic equilibrium is explicit. Its first derivative in the responses then solves linear equations. This gives a formula in the primitives. The [certified square](feedback_certificates_review.md) gives only numbers, for one parameter set.

## Notation

Player $i$ restricts capability $r_i$. Its rival is $j$. At the zero-response rest state $r_i=g_i/(g_i+\delta_i)$, $m_i=1-r_i$, and
$$u_i=\frac{k_ja_im_i+q_ia_jm_j}{\Delta},\qquad \Delta=k_ik_j-q_iq_j>0,\qquad L_i=u_im_i .$$
In the paper $x_i$ is called $w_i$, $G_i$ is $\Gamma_i$ and $\Phi_i$ is $\phi_i$.

$x_i=k_ja_im_i/(\Delta u_i)\in(0,1]$ is the part of $u_i$ that comes from $i$'s own gain. It is one without complementarity. The effect of a small rise in the rival's action on $i$ is
$$G_i=q_iu_i-d_im_j-\frac{\kappa_jh_iu_j}{\rho_i+\kappa_j}.$$

## Theorem

Let $q_i\ge0$ and $\chi_i=\kappa_jh_i/(\rho_i+2\kappa_j)$. Suppose $u_i<1$ at the zero-response rest state for both countries and
$$(q_i+\chi_i)(q_j+\chi_j)<k_ik_j .$$
Then for all small enough responses there is an **exact feedback equilibrium** with interior actions on a box around that state with all pipelines in $[0,1]$. These equilibria form one real-analytic family, and every path in the box converges to one rest state. The derivative of long-run leverage in the target's own response is
$$\boxed{\;\frac{\partial\ln L_i}{\partial\beta_i}\Big|_{\beta=0}=\underbrace{-r_iu_i}_{\text{direct}}\;\underbrace{-\,x_ir_iu_i}_{\text{reaction}}\;\underbrace{-\,\frac{\kappa_i\,g_i\,m_i\,k_ja_i\,(u_i+q_jG_i/\Delta)}{(\rho_i+\kappa_i)(\rho_i+g_i+\delta_i)\,\Delta\,u_i}+R_i}_{\text{restraint in advance}}\;}$$
$$R_i=\frac{k_j\kappa_i\kappa_j}{\Delta^2u_i}\Bigl[\frac{k_iG_iB}{\rho_i+\kappa_i}+\frac{q_iG_jA}{\rho_j+\kappa_j}\Bigr],\qquad A=\frac{g_im_i}{\sigma_i(1-\varphi_i\varphi_j)}\cdot\frac{\kappa_j\eta_iq_ja_i}{\Delta(\rho_i+\kappa_j+g_i+\delta_i)},\qquad B=-\varphi_jA,$$
with $\eta_i=h_i/(\rho_i+2\kappa_j)$, $\sigma_i=\rho_i+\kappa_i+\kappa_j$, $\varphi_i=\kappa_j^2\eta_ik_i/(\Delta\sigma_i)$ and $\varphi_j=\kappa_i^2\eta_jk_j/(\Delta\sigma_j)$. The condition of the theorem gives $\varphi_i\varphi_j<\frac14$.

- **Direct:** the target ends up more capable at a given restriction.
- **Reaction:** the actor restricts less because the target lacks less.
- **Restraint in advance:** the actor restricts less because it foresees that restriction builds the capability.
- **$R_i$, the rival's reply to the pipeline:** the rival's policy changes too, and in a way that depends on $i$'s pipeline. It is proportional to $q_jh_i$ and vanishes if either is zero. At the baseline it is −.0000025 for the U.S. It is not small everywhere. With pipeline damage of order one the old formula can have the wrong sign.

**Sign.** The first two parts are always negative. The third can be positive when $q_j>0$ and $G_i$ is strongly negative.

**The reason given here before was wrong.** It said that the actor restricts more to *slow* its target. With a positive response, restriction speeds the target up. The motive is this. A more capable target makes the actor restrict less later, and the rival answers with less restriction of its own. An actor that suffers much from its rival's restriction gains from that. With a positive response the way to get there is to restrict more now. Call it the *calming motive*.

**Without complementarity** ($q=0$) the formula reduces to
$$\frac{\partial\ln L_i}{\partial\beta_i}=-\frac{a_im_i}{k_i}\Big[2r_i+\frac{\kappa_ig_i}{(\rho_i+\kappa_i)(\rho_i+g_i+\delta_i)}\Big].$$

- **Cost and benefit.** They enter only as $a_i/k_i$. Doubling the cost halves the erosion that adaptation causes.
- **Harm.** It drops out. Harm matters for this question only through complementarity.
- **Patience.** Discounting affects restraint in advance only. A more patient actor holds back more.
- **Persistence.** Slower depreciation raises $r_i$, lowers $m_i$ and lengthens the horizon over which restriction builds capability.

### Proof of existence

At $\beta=0$ capabilities do not depend on actions, the stage equilibrium $u^0$ is linear in $m$, and $V^0$ is a quadratic polynomial that solves the game exactly. Write states as deviations $(\mu,\sigma)$ from the rest state. For power series in $(\mu,\sigma)$ let $\|f\|$ be the sum of the absolute coefficients times $R^{\cdot}Y^{\cdot}$, with radii $R_l$ for capabilities and $Y\ge1$ for pipelines. This is a Banach algebra.

1. **Equation.** Put $V=V^0+v$ and let $w$ be the change of the actions, linear in $\kappa_i\partial_{s_i}v_i$. The diagonal operator $(Av)_e=(\rho_i+\sum_l\text{rate}_le_l)v_e$ is invertible, and $\|\partial_{\sigma_k}v_i\|\le\|f_i\|/(\kappa_kY)$ for $f=Av$. The full equations become $f=Tf+S(\beta)+\Omega(\beta)f+Q(f)$. $S$ and $\Omega$ are analytic and vanish at $\beta=0$, and $Q$ is quadratic.
2. **$T$.** It has two terms. In the first, capabilities feed pipelines. Its norm is of order $R/Y$. The second is $c_iw_j$ with $c_i=\mathcal G_i$ below, linear in the state. $\|c_i\|/Y\to\chi_i$ as $Y\to\infty$ with $R$ fixed.
3. **Condition.** So the norms between the two players tend to
$$N=\frac1\Delta\begin{pmatrix}\chi_1q_2&\chi_1k_1\\ \chi_2k_2&\chi_2q_1\end{pmatrix},\qquad\det N=-\frac{\chi_1\chi_2}{\Delta}\le0 .$$
$N\ge0$ has one eigenvalue $\ge0$ and one $\le0$. The larger one is below one exactly if $1-\operatorname{tr}N+\det N>0$, which is the condition of the theorem. Then for a large $Y$ and suitable weights on the players $\|T\|<1$.
4. **Family.** $I-T$ is invertible. The analytic implicit function theorem gives one small solution $f(\beta)$ for each small $\beta$. Its first derivative is $(I-T)^{-1}\partial S(0)$. $T$ maps polynomials of degree three to such polynomials, so this derivative is the polynomial solution used below, and it is the only solution in this space.
5. **Equilibrium.** $\|w\|\to0$, so actions stay inside $(0,1)$ on a box on which $u^0$ does. For small $\beta$ capability drift points inward at its faces whatever the actions. The Hamiltonian is concave in the own action, so no measurable deviation gains.
6. **Rest state.** At $\beta=0$ the closed loop is linear and triangular with negative rates, so it contracts in a weighted norm. A small $C^1$ change keeps this. ∎

*What it does not give.* The size of "small enough". Equilibria on all capabilities in $[0,1]$. That the stage equilibrium is the only equilibrium at $\beta=0$. Uniqueness beyond this space. [Other equilibria](#other-equilibria-theorem-s3) exist nearby where a controller wants a stronger target. An earlier remark here, that such solutions break down inside the box, is wrong for the examples below.

### Proof of the formula

At $\beta=0$ the drift of $r$ is $g_i-(g_i+\delta_i)r_i$ and does not involve actions. Policies are the stage equilibrium, which is linear in $m$. So $V_i^0$ is quadratic in $(m,s_j)$ and does not depend on $s_i$. Differentiate player $i$'s equation in $\beta_i$ and then in $s_i$. The response term contributes $g_im_i\partial_{r_i}V_i^0$. The change in the rival's policy enters through $\mathcal G_i=q_iu_i-d_im_j+\kappa_j\partial_{s_j}V_i^0$. This factor is free of $s_i$. *The change it multiplies is not.* The earlier proof overlooked that. With $P=\partial_{\beta_i}\partial_{s_i}V_i$ and $Q=\partial_{\beta_i}\partial_{s_j}V_j$,
$$\dot u_i=\frac{k_j\kappa_iP+q_i\kappa_jQ}{\Delta},\qquad \dot u_j=\frac{k_i\kappa_jQ+q_j\kappa_iP}{\Delta},$$
$$(\rho_i+\kappa_i)P=F\cdot\nabla P+g_im_i\,\partial_{r_i}V_i^0+\mathcal G_i\,\partial_{s_i}\dot u_j,\qquad (\rho_j+\kappa_j)Q=F\cdot\nabla Q+\mathcal G_j\,\partial_{s_j}\dot u_i .$$
The solution has $P$ quadratic in $(m,s_j)$ and $Q$ quadratic in $(m,s_i)$. Since $\partial_{s_j}\mathcal G_i=-\kappa_j\eta_i$, the slopes $A=\partial_{s_j}P$ and $B=\partial_{s_i}Q$ solve two linear equations. Their values at rest are those in the theorem. There $\mathcal G_i=G_i$.

At rest $F=0$. Differentiating the equation of $V_i^0$ in $r_i$ and in $s_j$ gives
$$(\rho_i+g_i+\delta_i)\,\partial_{r_i}V_i^0=-a_iu_i-\frac{q_ja_i}{\Delta}G_i,\qquad (\rho_i+\kappa_j)\,\partial_{s_j}V_i^0=-h_iu_j .$$
The rest state moves by $\partial_{\beta_i}r_i=r_im_iu_i$. Collect terms in $\ln L_i=\ln u_i+\ln m_i$. ∎

## Numbers at the baseline

Log points per unit of the target's response.

| | U.S. leverage | Chinese leverage |
|---|---:|---:|
| Direct | −.227 | −.227 |
| Reaction | −.196 | −.198 |
| Restraint in advance | −.066 | −.061 |
| **Total** | **−.489** | **−.486** |
| Part due to the actor's own withdrawal | 54% | 53% |

- **Withdrawal is as large as the direct effect.** The actor's own restraint, current and in advance, is 54% and 53% of what adaptation costs it in leverage at the baseline. With complementarity this is not a rule. It is 49% at complementarity .4, and 49.5% at a discount rate of .5.
- **Patience matters most for restraint in advance.** It doubles to −.133 at a discount rate of .05 and falls to −.026 at .5. The total stays between −.45 and −.56.
- **Harm barely matters.** Moving it from 0 to 1 changes the total by .012.
- **Restraint can turn.** With complementarity .4, harm 5 and cost 1.5, restraint in advance is positive (+.014 for the U.S.). A stronger response by the target then *raises* the starting restriction. Long-run leverage still falls there. It need not: see [below](#the-total-can-turn-as-well). [Table](../outputs/scenario/weak_response/decomposition.csv)

## The total can turn as well

Compare two flows at rest: what the actor gains from its own restriction, $a_iL_i$, and what it loses to its rival's, $d_iL_j$.

**Corollary 1.** In the theorem:

- **(a) Wanting a stronger target.** At the zero-response rest state $i$'s value rises in its target's capability exactly if $-q_jG_i>\Delta u_i$. This requires $d_iL_j+h_iu_j^2>a_iL_i$: at the margin $i$ loses more to its rival's restriction than it gains from its own. The term $h_iu_j^2$ is pipeline damage. It counts twice its payoff flow, because it is a marginal loss.
- **(b) Safe range.** Leverage falls in the response if $q_j=0$. It also falls if more restriction by $i$ hurts $j$ at the margin ($G_j\le0$) and $d_iL_j+h_iu_j^2\le\frac94\,a_iL_i$.
- **(c) Exact rule.** No condition on $d_i/a_i$ alone is enough. With $q_i=h_i=0<q_j$ leverage *rises* exactly if
$$\frac{d_i}{a_i}>\frac{m_ik_j}{m_jq_j}\Bigl(1+\frac2{\Phi_i}\Bigr),\qquad\Phi_i=\frac{\kappa_i(g_i+\delta_i)}{(\rho_i+\kappa_i)(\rho_i+g_i+\delta_i)}<1 .$$

- **(d) Both restrict more.** Where leverage rises, $i$'s long-run restriction rises. Its rival's does too if $h_i=0$ or $G_j\ge0$. And $i$ wants a stronger target if $h_i=0$ or $G_j\le0$. Outside these conditions [either half can fail](#two-cases-outside-the-conditions-of-d).

*Proof.* (a) is the slope $\partial_{r_i}V_i^0$ above. If $-q_jG_i>\Delta u_i$, multiply by $u_j$ and use $k_ju_j\ge q_ju_i$, $\Delta u_i\ge k_ja_im_i$ and $-G_i\le d_im_j+h_iu_j$. For the rest put $N_i=-G_i$, $z_i=q_ia_jm_j/(k_ja_im_i)$ and $\epsilon_i=\frac{\varphi_i\varphi_j}{1-\varphi_i\varphi_j}\cdot\frac{\rho_i+g_i+\delta_i}{\rho_i+\kappa_j+g_i+\delta_i}$. The formula is the same as
$$\frac{\partial\ln L_i}{\partial\beta_i}\Big|_0=-\frac{r_iu_i}{1+z_i}\Bigl\{2+z_i+\Phi_i\Bigl[1-(1+\epsilon_i)\frac{q_jN_i}{\Delta u_i}\Bigr]+\frac{e_iN_j}{u_i}\Bigr\},$$
$$e_i=\frac{q_iq_j\kappa_i\kappa_j^2h_i(g_i+\delta_i)}{\Delta^2(\rho_j+\kappa_j)(\rho_i+\kappa_j+g_i+\delta_i)(\rho_i+2\kappa_j)\,\sigma_i(1-\varphi_i\varphi_j)}\ge0 .$$
(b) If $q_j=0$, the bracket is at least $2$. If the sign turns and $N_j\ge0$, then $(1+\epsilon_i)q_jN_i>\Delta u_i\bigl(1+\frac{2+z_i}{\Phi_i}\bigr)>3\Delta u_i\ge3k_ja_im_i$. Multiply by $u_i$ and use $q_ju_i\le k_ju_j$ to get $(1+\epsilon_i)\,u_jN_i>3a_iL_i$. Here $u_jN_i\le d_iL_j+h_iu_j^2$, and $\varphi_i\varphi_j<\frac14$ gives $\epsilon_i<\frac13$. (c) $\epsilon_i=z_i=e_i=0$, $N_i=d_im_j$ and $u_i=a_im_i/k_i$. (d) The direct part is negative, so $\ln u_i$ rises where $\ln L_i$ does. *The rival.* Its first-order condition at rest is $k_j\dot u_j=q_j\dot u_i+\kappa_jQ$, and $Q$ at rest is $G_jA/(\rho_j+\kappa_j)$ with $A\ge0$. If $h_i=0$ then $A=0$. In both cases $Q\ge0$. *The wish.* If $G_j\le0$ or $h_i=0$ then $e_iN_j\ge0$, so the bracket is negative only if $(1+\epsilon_i)q_jN_i>\Delta u_i(1+(2+z_i)/\Phi_i)$. With $\epsilon_i<\frac13$ this gives $q_jN_i>\Delta u_i$. ∎

The condition is linear in $d_i$, so there is one threshold.

| Case | Harm over gain, $d_1/a_1$ | Sign turns at | Effect on own leverage | Certified |
|---|---:|---:|---:|---|
| Baseline | .6 | 53 | −.489 | |
| Baseline, complementarity .4 | .6 | 27 | −.632 | |
| Example 1, harm twice the gain | 2 | **1.2** | **+.142** | All of $0\le\beta_1\le.4$. At .4 log leverage is at least .047 higher |
| Example 2, baseline pipeline speeds | 3.3 | 1.9 | +.198 | All of $0\le\beta_1\le.3$. At .3 at least .047 higher |
| Example 3, baseline with complementarity .4 and harm 30 | 37.5 | 27 | +.246 | $\beta_1\le1/4000$ only, rises at least $.18\,\beta_1$ |
| Example 4, little gain and strong retaliation | 4 | 1.2 | +.154 | All of $0\le\beta_1\le.7$. At .7 at least .097 higher |

[Table](../outputs/scenario/weak_response/turning.csv) · Near zero: [parameters](../certificates/reversal.json), [verifier](../certificates/verify_reversal.py) · Ranges: [28 cells](../certificates/stronger_response.json.gz), [verifier](../certificates/verify_ray.py)

- **The thresholds 53 and 27 describe the baseline and not the model.** An earlier version read them as "only extreme harm reverses the sign". That was too strong.
- **What the reversing cases share.** The loss is large: $d_1L_2+h_1u_2^2$ is 40, 30, 39 and 145 times $a_1L_1$. The sign turns at 25, 18, 28 and 45. At the baseline the ratio is .72 and .65, and the sign would turn at 55. In the first case the target is already nearly independent, the actor is not, and the rival answers strongly. The third is the baseline with large harm.
- **The wish comes well before the turn.** Move the harm $d_1$ alone. The controller wants a stronger target, then restricts more, then has more leverage once its loss exceeds its gain 7, 15 and 25 times (Example 1), 4, 11 and 18 times (Example 2), 4, 14 and 28 times (Example 3) and 13, 29 and 45 times (Example 4). A stronger target also lowers what it gains from restricting, which works against the motive.
- **Both sides restrict more in these examples.** Per unit of $\beta_1$ the long-run restrictions change by $+.025$ and $+.020$, by $+.043$ and $+.032$, by $+.306$ and $+.122$, and by $+.005$ and $+.003$.
- **The motive is not tied to the printed retaliation term.** Take smooth payoffs $\pi_i(u_i,u_j,m_i,m_j)$ without pipeline damage. At $\beta=0$ capabilities move on their own, so play is a static game at each date. By the envelope theorem $d\pi_i/dm_i=\partial_{m_i}\pi_i+\partial_{u_j}\pi_i\,du_j/dm_i$. A small change of $m_i$ at rest decays at rate $g_i+\delta_i$, so $V_i$ falls in $m_i$ exactly if this is negative. Only the motive is general. That leverage then rises was worked out for the printed payoff and for [one other reading](#another-reading-of-retaliation-corollary-2).
- **Three times is the least without pipeline damage.** If $h_i=0$, leverage rises only if $d_iL_j>3a_iL_i$, and 3 cannot be replaced by a larger number. At $a=(1,.01)$, $d=(1.8,3)$, $q=(0,.95)$, $g=(5,.01)$, $\delta=(5,1)$, $\kappa=(200,1)$, $\rho=(.01,.2)$, $k_i=1$ and $h_i=0$ the ratio is 3.46 and the derivative $+.096$. So the 30 to 145 times of the examples are not a requirement.
- **The bound $\frac94$ is not sharp.** A reviewer's search found no reversal below about 2.6. Leaving pipeline damage out of the loss gives a false rule: with $h_1=1.2$ leverage can rise although $d_1L_2$ is only .14 of $a_1L_1$.
- **What the ranges say (Theorem S2).** For every $\beta_1$ in the range and $\beta_2=0$ there is an exact feedback equilibrium with interior actions on a box with all pipelines in $[0,1]$ and all capabilities from a printed lower corner up. The equilibria of one range form one analytic family. Each has one rest state in the box, and every path in the box converges to it. There both restrictions and both leverages rise strictly in $\beta_1$. Two programs that share no code check existence and the rest state in each of the 28 cells. One function turns their bounds into the signs. One program shows that the 25 pairs of neighbours carry the same equilibrium and that each range starts at the static equilibrium. The parameters of Example 4 were searched for so that the proof works up to .7.
- **What the first certificate says.** For every $\beta_1$ up to 1/200 (Examples 1 and 2) or 1/4000 (Example 3) and $\beta_2=0$ there is an exact equilibrium with interior actions on a box of capabilities of half-width .01 and all pipelines in $[0,1]$. Leverage at its rest state is above the zero-response level by at least the stated amount. The program uses rational arithmetic and shares no code with the project. It makes the existence proof above explicit.
- **Beyond the certified ranges** there are numerical solutions only. Without pipeline damage to country 1 they [follow the family of Theorem 4](../outputs/scenario/weak_response/one_controller.csv) by construction. In Examples 1, 2 and 4 leverage rises up to .7. **In Example 3 the reversal does not last:** log leverage peaks near a response of .1, .013 above its level without a response, and is .016 below it at .3, .128 below it at .6 and .173 below it at .7. [Collocation with the printed damage](../outputs/scenario/weak_response/larger_responses.csv) stays within .007 of these values where it converges. Its small residual alone would not single out this family.

## An example to check by hand

Let $q_1=0$, $q_2=\frac12$, $g=\delta=\frac12$, $h=0$, $\beta_2=0$, and let $a$, $k$, $\kappa$, $\rho$ and $d_2$ be one. At zero response each target lacks half, $u_1=\frac12$, $u_2=\frac34$ and $G_1=-d_1/2$. The formula gives
$$\frac{\partial\ln L_1}{\partial\beta_1}\Big|_0=-\frac14-\frac14+\frac{d_1-2}{32}.$$
So the controller wants a stronger target if $d_1>2$, restricts more if $d_1>10$ and has more leverage if $d_1>18$. [Exact values](../outputs/scenario/retaliation_reading/worked_example.csv)

## Another reading of retaliation (Corollary 2)

Added on December 27, 2026. [Code](../src/weaponized/game/retaliation_reading.py) · [Run](../scripts/run_retaliation_reading.py) · Proof in Appendix B of the [paper](../manuscript/revised_paper.pdf)

**The question.** The term $q_iu_iu_j$ says that a rival's restriction makes one's own worth more. Why should it?

**One answer.** Let $i$ pay $\frac{c_i}2u_i^2$ for restricting and $\frac{t_i}2(u_i-\theta_iu_j)^2$ for departing from an answer in proportion $\theta_i$. Expanding the square gives the printed payoff with
$$k_i=c_i+t_i,\qquad q_i=t_i\theta_i,\qquad\text{less }\tfrac{\lambda_i}2u_j^2,\qquad\lambda_i=q_i\theta_i\ge\frac{q_i^2}{k_i}.$$

**What it changes.** The added term is moved by the rival alone. No best reply changes, so without interaction nothing does. With interaction it adds to the harm:

- **(a)** Theorem 4 and Corollary 1 hold with $G_i-\lambda_iu_j$ in place of $G_i$ and $h_iu_j^2+\lambda_iu_j^2$ in place of $h_iu_j^2$. Part (c) of Corollary 1 is for $\lambda_i=0$.
- **(b)** The derivative rises in $\lambda_i$ if $q_j>0$. It never rises in $\lambda_j$. Together the two can undo a reversal.
- **(c)** If $j$ answers in proportion with $t_j,\theta_j>0$ and $q_i=h_i=\lambda_i=0$, a reversal needs $d_im_j>\frac3{\theta_j}a_im_i$.

If all of the cost is that of departing from proportion ($c_i=0$), the effect on $\ln L_1$ is $-.488$ at the baseline and $+.143$, $+.198$, $+.252$ and $+.154$ in Examples 1 to 4. The printed payoff gives $-.489$, $+.142$, $+.198$, $+.246$ and $+.154$. [Values](../outputs/scenario/retaliation_reading/readings.csv)

**Limits.** The norm is assumed and not derived. The rival's restriction can still serve as cover for one's own. The certificates and Theorem 5 are for $\lambda=0$ only. Other forms of retaliation were not examined.

## Other equilibria (Theorem S3)

Found by an internal reviewer in the four examples on December 26, 2026, then proved by the lead. A third AI worker attacked the proof. It held, and several sentences around it were changed. [Code](../src/weaponized/game/one_controller.py) · [Run](../scripts/run_many_equilibria.py) · Proof in [Supplement S4](../manuscript/revised_supplement.pdf)

**One controller's equation.** Let only country 1's target respond, and let country 1 bear no pipeline damage ($\beta_2=h_1=0$). Look at continuously differentiable values that do not depend on $s_2$, with continuous restrictions strictly between their limits. Then country 2 chooses its static best reply, and with $p=\partial_{s_1}V_1$
$$\rho_1V_1=\pi_1^\circ(r)+\kappa_1(S_1^\circ-s_1)\,p+\frac{\kappa_1^2k_1k_2^2}{2\Delta^2}\,p^2+\dot r\cdot\nabla_rV_1,\qquad S_1=u_1+\frac{q_2}{\Delta}\,(q_1u_1-d_1m_2).$$
$S_1^\circ$ is $S_1$ at the static equilibrium. This is a single controller who steers the pipeline toward $S_1$ and not toward $u_1$. The rival's reply makes the difference.

- **(a) At most one steers inward.** At most one equilibrium of this kind has $S_1>0$ at an empty pipeline and $S_1<1$ at a full one. (Until December 27 this was stated for nearby slopes only. $S_1$ is affine in $p$, so if two solutions steer inward, so does their mean, and the argument needs no closeness.)
- **(b) A continuum.** $S_1<0$ at the zero-response rest state is exactly the condition of Corollary 1(a): the controller wants a stronger target. Then, under the conditions of Theorem 4, for every small $\beta_1\ge0$ infinitely many smooth equilibria lie around that of Theorem 4. Their long-run leverages fill an interval that does not shrink to a point as $\beta_1\to0$. The same holds if $S_1>1$, which needs $q_1q_2>0$ and is not a wish for a stronger target.

- **(c) If trade could also be promoted.** Let restrictions and pipelines range over $[-B,1]$ and let $-B<S_1$. Then for small $\beta_1\ge0$ the equilibrium of Theorem 4 exists on that range and is the only one of this kind that steers inward at both ends. Without pipeline damage this needs $B$ above .51, .90, 5.2 and .29 in Examples 1 to 4. It fails for strategies that may jump. [Values](../outputs/scenario/retaliation_reading/promotion.csv)

**What follows.** With one responding target and $h_i=0$ every rise of leverage in Theorem 4 lies in case (b). So there the sign depends on which equilibria are compared. Theorem 4, the table above and Theorem S2 follow *one* analytic family through the static equilibrium at zero response. In it the single controller above would come to rest at the pipeline $S_1<0$, which never occurs. Analyticity alone does not single it out: for every number $c$ there is another analytic family through the same equilibrium whose slope of $\ln L_1$ at zero differs by $c$ times a fixed number. At zero response, without pipeline damage, pipelines affect no payoff, and strategies that ignore them are the natural choice. For positive responses a [last date](#a-last-date-selects-this-family-theorem-s4) gives an argument, and so does room for promoting trade (part (c)). Both are fragile. **Selection is unresolved.**

**Why.** If both sides restrict less once the pipeline is fuller, a fuller pipeline is worth having to a controller whom its rival hurts much, and it restricts more to fill it. These are the equilibria with more leverage. If both restrict more once it is fuller, the controller keeps it low. Those have less leverage, and the controller is better off in them.

**Small jumps.** Parts (a) and (c) are about smooth values. At zero response and without pipeline damage to country 1 there are equilibria, as close to the static one as we like, in which both restrictions drop a little when the pipeline passes a certain level. This needs $q_2\Gamma_1<0$ and, since December 30, 2026, also **$\kappa_1\ne g_l+\delta_l$ for each capability $l$ on which $S_1$ depends**. The level is an affine function of capabilities, and without this condition there is none. An outside AI review found the gap: in the worked example of Section 6 the equation for its first coefficient reads $0\cdot c_1=-1$. The baseline without pipeline damage meets the condition, and so do Examples 1 to 4. [Values](../outputs/scenario/review_corrections/affine.csv). "Equilibrium" is meant for short decision periods, as in Section 4 of the paper. These values have a kink, so they do not touch (a) or (c). Long-run leverage is slightly lower. The proof is in Supplement S4, and a [test](../tests/test_many_equilibria.py) checks every inequality on 4,000 random states. We have not extended them to positive responses.

| Example, response | Family of Theorem 4 | Other equilibria found, at least from | to |
|---|---:|---:|---:|
| 1, 0 | 0 | −1.29 | +.85 |
| 1, .4 | +.043 | −.98 | +.79 |
| 2, 0 | 0 | −1.05 | +1.01 |
| 2, .3 | +.047 | −.79 | +.93 |
| 3, 0 | 0 | −1.47 | +.38 |
| 3, .3 | −.016 | −1.01 | +.27 |
| 4, 0 | 0 | −3.76 | +1.31 |
| 4, .7 | +.097 | −.36 | +1.27 |

Change in $\ln L_1$ from the static equilibrium at zero response, without pipeline damage to country 1, numerical. [Values](../outputs/scenario/weak_response/many_equilibria.csv)

- **With the printed pipeline damage** ($h_1=.05$ in all four examples) the theorem does not apply. Other solutions still turn up in Example 1, with residuals below 1e−6: −.22 to +.21 at zero response and −.13 to +.49 at .4. [Values](../outputs/scenario/weak_response/printed_games.csv)
- **At the baseline** $S_1=.35$ and $S_2=.36$. The theorem does not cover it, because both sides bear pipeline damage. The same program, started away from the certified equilibrium, returns to it at responses 0 and .7. In Examples 1 to 4 $S_1$ is −.53, −.91, −5.25 and −.30.
- **Precedent.** For a linear-quadratic game Rowat (2007) reports in the abstract a continuum of nonlinear strategies that vanishes as the lower bounds on state and control are removed.

## A last date selects this family (Theorem S4)

Found by the lead on December 26, 2026. Two AI workers attacked it. The first showed that the text around it was false in continuous time and that its bound was too weak. The second derived the proof again and found one constant chosen in the wrong order. On December 28 an outside AI review confirmed (a) and found the end of the proof of (b) incomplete: it bounded the iterates and used the bound for their differences. **The proof of (b) was then completed by the lead, and nobody else has checked that part.** The theorem did not change. [Code](../src/weaponized/game/last_date.py) · [Run](../scripts/run_last_date.py) · Proof in [Supplement S4](../manuscript/revised_supplement.pdf)

**The game.** There are $N$ periods of length $\tau$. In each, both sides see the state and choose at the same time. Then the state moves, and after the last period nothing is earned. Such a game is solved backwards.

- **At zero response** its only subgame-perfect equilibrium is the static one, with or without pipeline damage.
- **For every small response,** if only one target responds and its controller bears no pipeline damage, there is again exactly one. One bound on the response serves every number of periods and all short enough periods. As the end recedes and periods shrink, the first rule and its long-run leverage tend to those of Theorem 4.
- **Why it works.** One step back in time, applied to the difference $D$ of two values, is exactly $(1-\rho_1\tau)D(z')+\tau A\,\partial_yD(z')$, where $A$ holds the rival's reply and the implicit policy. The derivative costs $\tau\lVert A\rVert$, and the step moves pipelines inward by more than that. So differences shrink by $1-\rho_1\tau$ per period, for all horizons and short periods. This is separate from the bound on the values themselves. [Check of the step](../outputs/scenario/review_corrections/backward_step.csv)
- **At ordinary responses** there is no proof. Numerically, with an end 40 years away, the change in $\ln L_1$ is within .0001 of our family:

| Game | Response | Last date, short periods | Family of Theorem 4 |
|---|---:|---:|---:|
| Baseline | .7 | −.3059 | −.3059 |
| Example 1 | .7 | +.0637 | +.0638 |
| Example 2 | .7 | +.0790 | +.0790 |
| Example 3 | .1 | +.0129 | +.0129 |
| Example 3 | .7 | −.1732 | −.1732 |
| Example 4 | .7 | +.0966 | +.0966 |

Without pipeline damage to country 1, extrapolated from periods of .1 and .05. Before extrapolation the gap is at most .0014. With the printed damage the four digits equal those of our solutions at the end of the certified ranges. [All cases](../outputs/scenario/weak_response/last_date.csv), [slopes at zero](../outputs/scenario/weak_response/last_slope.csv).

**Where the argument is weak.**

- **It needs periods.** In continuous time the other equilibria survive a last date, even if nothing is left at it. Supplement S4 shows how.
- **It needs very regular values at the end.** Going back one period uses a derivative, so small irregularities near the rest state grow. A kink of size $10^{-6}$, rounded over .03, ends concavity within 18 periods of .1 in all four examples, to first order. At the baseline it dies out, but a sharper one, rounded over .002, does not. The further $S_1$ lies from $u_1$, the blunter the kinks that suffice. [Values](../outputs/scenario/weak_response/last_kink.csv). In an AI reviewer's computation, rounding pipelines to a grid of 6,001 points had the same effect in Examples 1 and 4.
- **A rivalry between states may have no end.**

**Precedent.** Cartigny and Michel (2003) and de Frutos and Martín-Herrán (2018) choose among equilibria of simpler games. We read their abstracts only.

### Two cases outside the conditions of (d)

Both have pipeline damage to the controller. Both are [tests](../tests/test_publication_candidate.py).

- **The rival restricts less while leverage rises.** $a=(.5,.5)$, $d=(1,20)$, $q=(0,.5)$, $g=(.3,.1)$, $\delta=(.06,.1)$, $\kappa=(1,.5)$, $\rho=(.05,.2)$, $k_i=1$, $h=(1,.05)$. Per unit of $\beta_1$: $\ln L_1$ $+.070$, $u_1$ $+.012$, $u_2$ $-.004$.
- **Leverage rises although the controller does not want a stronger target.** $a=(.05,.1)$, $d=(.025,.005)$, $q=(.2,4)$, $g=(1,.5)$, $\delta=(1,1)$, $\kappa=(5,.5)$, $\rho=(.02,.02)$, $k_i=1$, $h=(.03,.001)$. $\ln L_1$ $+.016$, and the slope of $V_1$ in $r_1$ is $-.0036$. The rise comes from $R_1$ alone. A random search met no such case.

**Wanting a stronger target is not enough.** In Example 1 with $d_1=.3$ the controller wants one, and yet both sides restrict less and leverage falls.

## How far the signs extend

The theorem covers small responses. The certified square covers the baseline. For other primitives, 52 numerical equilibria were computed under [directions fixed in advance](../configs/claude_iteration4.yaml).

Costs, harm, complementarity, discounting, adjustment speed and depreciation were each moved down and up, at four pairs of responses of ±.4.

| Claim about a stronger response by the target | Holds in |
|---|---:|
| Lowers long-run leverage against it | 52 of 52 |
| Lowers the share of starting leverage kept | 52 of 52 |
| Lowers the actor's starting action | 52 of 52 |
| Lowers discounted cumulative leverage | 52 of 52 |
| Lowers the actor's own value | 52 of 52 |
| Raises the target's value | 52 of 52 |
| All paths approach one rest state | 52 of 52 |

The slope of the line of equal retention is 1.00 at zero response and between .69 and 1.47 across the cases. The reversing cases above lie outside the registered directions, so 52 of 52 is not evidence of a universal law. The largest equation error is 1.8e−11.

These cases are numerical and not certified. [Cases](../outputs/scenario/parameter_directions/cases.csv)

## When does a restriction backfire?

**Permanent restriction.** Let $u$ be constant, $\beta>0$ and $x=\beta u$. The share of a marginal rise in long-run leverage that adaptation undoes is exactly
$$1-\frac{\partial\ln L_\infty}{\partial\ln u}=\beta u\,r_\infty(u)=\frac{x\,ge^{x}}{\delta+ge^{x}} .$$
For leverage discounted at $\rho$, from any starting capability with an empty pipeline, the share undone is **at most**
$$S=\frac{x\,ge^{x}}{\rho+\delta+ge^{x}} .$$
So a tougher permanent restriction cannot lower discounted leverage while $e^x(x-1)\le(\rho+\delta)/g$.

*Proof of the bound.* Let $m=1-r$ and $C(u)=\int_0^\infty e^{-\rho t}um\,dt$. With $y=\partial r/\partial u$,
$$u\,C'(u)=C(u)-u\int_0^\infty e^{-\rho t}uy\,dt .$$
The sensitivity solves $y'=-\lambda y+\beta gme^{\beta s}\,\partial_us$, with $\lambda=\delta+ge^{\beta s}$ and $0\le\partial_us\le1$. Exchange the order of integration:
$$\int_0^\infty e^{-\rho t}uy\,dt=\int_0^\infty e^{-\rho\tau}\,\beta u\,gme^{\beta s}\,\partial_us\,A(\tau)\,d\tau,\qquad A(\tau)=\int_\tau^\infty e^{-\rho(t-\tau)-\int_\tau^t\lambda}dt .$$
The pipeline rises, so $\lambda$ rises and $A(\tau)\le1/(\rho+\lambda(\tau))$. The factor $ge^{\beta s}/(\rho+\delta+ge^{\beta s})$ rises in $s\le u$. The integral is therefore at most $S\int_0^\infty e^{-\rho\tau}m\,d\tau=S\,C(u)/u$, and $u\,C'(u)\ge(1-S)\,C(u)$. ∎

| At most undone, at response .7 and full restriction | U.S. restriction | Chinese restriction |
|---|---:|---:|
| Long-run leverage | 53% | 52% |
| Discounted leverage | 32% | 30% |
| Response times intensity above which long-run leverage falls | 1.20 | 1.21 |
| Below this product discounted leverage cannot fall | 1.51 | 1.56 |

**Three different statements.**

| | Meaning | In this model |
|---|---|---|
| **Self-eroding** | A stronger target response lowers leverage | Certified at every pair of the baseline square |
| **Backfiring for leverage** | More permanent restriction lowers leverage | Impossible in the registered range. It needs $\beta u>1.2$ |
| **Backfiring for the actor** | More restriction lowers the actor's own value | Not implied by either. In equilibrium the action is optimal at the margin |

**When the upper limit binds.** There is no marginal choice there. Reaction and restraint are both zero, and leverage falls only through the target's capability. This is the first phase of the [binding path](binding_action_theorem.md).

**Lower limit.** Suppose the rival's action is constant, $\beta_i\ge0$, and $r_i$ starts at or below its unrestricted rest point. The actor never stops restricting altogether if
$$\kappa_i\beta_ig_ie^{\beta_i}<(\rho_i+\kappa_i)(\rho_i+\delta_i+g_i).$$
The marginal gain is $a_i(1-r_i)$. The marginal loss from building the target is at most $\kappa_i\beta_ig_ie^{\beta_i}(1-r_i)\,a_i/[(\rho_i+\kappa_i)(\rho_i+\delta_i+g_i)]$, because $1-r_i$ falls along the path and $|\partial_{r_i}V_i|\le a_i/(\rho_i+\delta_i+g_i)$. Both scale with $1-r_i$, so the comparison does not depend on the state. At a response of .7 the loss is at most 30% of the gain for the U.S. and 27% for China. This suggests why no case with a restriction at zero has appeared, and none is claimed. With a reacting rival the bound needs an extra term and is not proved.
