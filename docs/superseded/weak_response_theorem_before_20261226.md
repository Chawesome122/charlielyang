> **Superseded on December 26, 2026.** Kept as a record: the formula drops a term proportional to $q_jh_i$, and the reason given for restraint turning positive is wrong. Current version: [weak_response_theorem.md](../weak_response_theorem.md).

# How adaptation lowers leverage in equilibrium: an exact formula

Every parameter is hypothetical. The theorem holds for all parameters with interior actions. It was checked in rational arithmetic and against the certified cells. A differential-games specialist has not reviewed it.

[Code](../../src/weaponized/game/weak_response.py) · [Run](../../scripts/run_weak_response.py) · [Outputs](../../outputs/scenario/weak_response)

## Why start at zero response

At $\beta=0$ actions do not move capabilities, and the analytic equilibrium is explicit. Its first derivative in the responses then solves linear equations. This gives a formula in the primitives. The [certified square](../feedback_certificates_review.md) gives only numbers, for one parameter set.

## Notation

Player $i$ restricts capability $r_i$. Its rival is $j$. At the zero-response rest state $r_i=g_i/(g_i+\delta_i)$, $m_i=1-r_i$, and
$$u_i=\frac{k_ja_im_i+q_ia_jm_j}{\Delta},\qquad \Delta=k_ik_j-q_iq_j>0,\qquad L_i=u_im_i .$$
$x_i=k_ja_im_i/(\Delta u_i)\in(0,1]$ is the part of $u_i$ that comes from $i$'s own gain. It is one without complementarity. The effect of a small rise in the rival's action on $i$ is
$$G_i=q_iu_i-d_im_j-\frac{\kappa_jh_iu_j}{\rho_i+\kappa_j}.$$

## Theorem

Suppose the zero-response actions are interior on the state box. Along the analytic equilibrium branch through $\beta=0$, the derivative of long-run leverage in the target's own response is
$$\boxed{\;\frac{\partial\ln L_i}{\partial\beta_i}\Big|_{\beta=0}=\underbrace{-r_iu_i}_{\text{direct}}\;\underbrace{-\,x_ir_iu_i}_{\text{reaction}}\;\underbrace{-\,\frac{\kappa_i\,g_i\,m_i\,k_ja_i\,(u_i+q_jG_i/\Delta)}{(\rho_i+\kappa_i)(\rho_i+g_i+\delta_i)\,\Delta\,u_i}}_{\text{restraint in advance}}\;}$$

- **Direct:** the target ends up more capable at a given restriction.
- **Reaction:** the actor restricts less because the target lacks less.
- **Restraint in advance:** the actor restricts less because it foresees that restriction builds the capability.

**Sign.** The first two parts are always negative. The third is negative exactly when
$$q_jG_i+\Delta u_i>0 .$$
This holds whenever $q_j=0$. A sufficient condition is $q_j\,\big(d_im_j+\kappa_jh_iu_j/(\rho_i+\kappa_j)\big)<k_ik_ju_i$. If complementarity and harm are both large it can fail. The actor then restricts *more*, in order to slow the rival's retaliation.

**Without complementarity** ($q=0$) the formula reduces to
$$\frac{\partial\ln L_i}{\partial\beta_i}=-\frac{a_im_i}{k_i}\Big[2r_i+\frac{\kappa_ig_i}{(\rho_i+\kappa_i)(\rho_i+g_i+\delta_i)}\Big].$$

- **Cost and benefit.** They enter only as $a_i/k_i$. Doubling the cost halves the erosion that adaptation causes.
- **Harm.** It drops out. Harm matters for this question only through complementarity.
- **Patience.** Discounting affects restraint in advance only. A more patient actor holds back more.
- **Persistence.** Slower depreciation raises $r_i$, lowers $m_i$ and lengthens the horizon over which restriction builds capability.

*Proof.* At $\beta=0$ the drift of $r$ is $g_i-(g_i+\delta_i)r_i$ and does not involve actions. Policies are the stage equilibrium, which is linear in $m$. So $V_i^0$ is quadratic in $(m,s_j)$ and does not depend on $s_i$. Differentiate player $i$'s equation in $\beta_i$ and then in $s_i$. The response term contributes $g_im_i\partial_{r_i}V_i^0$. The change in the rival's policy enters through a factor that does not depend on $s_i$, so it drops out. With $P_i=\partial_{\beta_i}\partial_{s_i}V_i$,
$$(\rho_i+\kappa_i)P_i=F\cdot\nabla P_i+g_im_i\,\partial_{r_i}V_i^0 ,\qquad \partial_{\beta_i}u_i=\frac{k_j\kappa_iP_i}{\Delta},\qquad \partial_{\beta_i}u_j=\frac{q_j\kappa_iP_i}{\Delta}.$$
At rest $F=0$. Differentiating the equation of $V_i^0$ in $r_i$ and in $s_j$ gives
$$(\rho_i+g_i+\delta_i)\,\partial_{r_i}V_i^0=-a_iu_i-\frac{q_ja_i}{\Delta}G_i,\qquad (\rho_i+\kappa_j)\,\partial_{s_j}V_i^0=-h_iu_j .$$
The rest state moves by $\partial_{\beta_i}r_i=r_im_iu_i$. Collect terms in $\ln L_i=\ln u_i+\ln m_i$. ∎

At the baseline the branch exists because certified cells contain $\beta=0$ and are analytic in the responses. For other parameters the general existence condition of the [interior note](../feedback_certificates_review.md) is needed as well.

## Numbers at the baseline

Log points per unit of the target's response.

| | U.S. leverage | Chinese leverage |
|---|---:|---:|
| Direct | −.227 | −.227 |
| Reaction | −.196 | −.198 |
| Restraint in advance | −.066 | −.061 |
| **Total** | **−.489** | **−.486** |
| Part due to the actor's own withdrawal | 54% | 53% |

- **Withdrawal is as large as the direct effect.** The actor's own restraint, current and in advance, is more than half of what adaptation costs it in leverage.
- **Patience matters most for restraint in advance.** It doubles to −.133 at a discount rate of .05 and falls to −.026 at .5. The total stays between −.45 and −.56.
- **Harm barely matters.** Moving it from 0 to 1 changes the total by .012.
- **Counterexample.** With complementarity .4, harm 5 and cost 1.5, restraint in advance turns positive (+.014 for the U.S.). A stronger response by the target then *raises* the starting restriction. Total long-run leverage still falls. So "adaptation makes actors cautious" is not a general law of this model. [Table](../../outputs/scenario/weak_response/decomposition.csv)

## How far the signs extend

The theorem covers small responses. The certified square covers the baseline. For other primitives, 52 numerical equilibria were computed under [directions fixed in advance](../../configs/claude_iteration4.yaml).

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

The slope of the line of equal retention is 1.00 at zero response and between .69 and 1.47 across the cases. The counterexample above lies outside the registered directions, so 52 of 52 is not evidence of a universal law. The largest equation error is 1.8e−11.

These cases are numerical and not certified. [Cases](../../outputs/scenario/parameter_directions/cases.csv)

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

**When the upper limit binds.** There is no marginal choice there. Reaction and restraint are both zero, and leverage falls only through the target's capability. This is the first phase of the [binding path](../binding_action_theorem.md).

**Lower limit.** Suppose the rival's action is constant, $\beta_i\ge0$, and $r_i$ starts at or below its unrestricted rest point. The actor never stops restricting altogether if
$$\kappa_i\beta_ig_ie^{\beta_i}<(\rho_i+\kappa_i)(\rho_i+\delta_i+g_i).$$
The marginal gain is $a_i(1-r_i)$. The marginal loss from building the target is at most $\kappa_i\beta_ig_ie^{\beta_i}(1-r_i)\,a_i/[(\rho_i+\kappa_i)(\rho_i+\delta_i+g_i)]$, because $1-r_i$ falls along the path and $|\partial_{r_i}V_i|\le a_i/(\rho_i+\delta_i+g_i)$. Both scale with $1-r_i$, so the comparison does not depend on the state. At a response of .7 the loss is at most 30% of the gain for the U.S. and 27% for China. This suggests why no case with a restriction at zero has appeared, and none is claimed. With a reacting rival the bound needs an extra term and is not proved.
