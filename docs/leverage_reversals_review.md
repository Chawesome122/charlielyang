# Exact feedback and leverage comparisons in the reciprocal game

The exercises use the original four-state dynamics and both payoff functions. $(x,y)$ denote the Chinese and U.S. capability or resilience states, $(m,n)$ record the smoothed U.S. and Chinese restriction controls $(u,c)$, and time is in years. The exercises give theoretical results and numerical checks at hypothetical parameters. Direct measurement of an induced response, national utilities, or a calibrated observed policy path remains open. The feedback exercise uses the state-dependent strategic object introduced by Maskin and Tirole and verifies it directly for these continuous-time primitives. [Maskin and Tirole (2001)](https://doi.org/10.1006/jeth.2000.2785) · [Primitives](../src/weaponized/game/primitives.py) · [Implementation](../src/weaponized/game/leverage_reversals.py) · [Run registration](../configs/game.yaml)

## An exact stationary feedback equilibrium at zero induced adaptation

When both response coefficients are exactly zero, $(x,y)$ obey autonomous linear laws with decay rates $g_C+\delta_C$ and $g_U+\delta_U$. At each $(x,y)$, the clipped best responses for the stage actions are
$$
 u=\operatorname{clip}_{[0,1]}\!\left(\frac{a_U(1-x)+q_Uc}{k_U}\right),
 \qquad
 c=\operatorname{clip}_{[0,1]}\!\left(\frac{a_C(1-y)+q_Cu}{k_C}\right).
$$
With positive quadratic cost coefficients and $|q_Uq_C|/(k_Uk_C)<1$, composing the best responses gives a strict contraction. Its fixed point is a unique stage Nash selector, continuous and Lipschitz in $(x,y)$. Extend that policy to the full state by ignoring both pipelines.

Against this opponent policy, the deviating actor cannot change the capability paths, the opponent's action path, or the opponent-controlled pipeline. The only controlled state is the deviating actor's own pipeline. It enters the opponent's payoff and is absent from the deviator's own payoff. Thus any own admissible measurable unilateral deviation affects only the current action terms in the deviator's objective. The pointwise best response maximizes those terms for every time and every starting state, and discounting preserves the ordering on integration. Applying the argument to both actors proves a pure stationary Markov-perfect equilibrium on the continuous state cube for this submodel.

The constructed closed loop is globally attracting. The two autonomous states converge to their scalar stationary values, the continuous action selector converges, and the stable pipelines converge to those limiting actions. Where actions are differentiable the closed-loop Jacobian is block lower triangular with eigenvalues $-(g_C+\delta_C),-(g_U+\delta_U),-\kappa_C,-\kappa_U$. The convergence proof also covers action kinks. The selector is unique among pointwise stage Nash selectors under the stated contraction. Existence and uniqueness of feedback equilibria with nonzero induced response, and uniqueness across unrestricted pipeline-dependent feedback when response is zero, remain open.

| Registered check | Result |
| --- | --- |
| Coupling cases | Three, with contraction products 0.0225, 0.0225 and 0.16. |
| Baseline actions | $(u,c)=(0.705882,0.705882)$ at the registered initial state and $(0.377915,0.386099)$ in the limit. |
| Stage optimality | Largest pointwise best-response gap $1.11\times10^{-16}$, with no positive sampled deviation gain. |
| Restricted constant paths | At the baseline zero-response constant pair, the U.S. and China have discounted gains of 0.01633333 and 0.01431161 from unrestricted time-varying unilateral controls. Integration of the original four-state payoffs verifies the closed forms to $1.59\times10^{-13}$. |

For the last check the opponent genuinely fixes its action. With no clipping along the optimal path, the pointwise best response is $v^{*}(t)=v_\infty+d e^{-rt}$, $r=g+\delta$. Completing the square makes the gain over the incumbent constant $v_0$ equal to $(k/2)\int_0^\infty e^{-\rho t}(v^{*}(t)-v_0)^2dt$. This separates two strategic objects using the same game and starting state. [Exact feedback checks](../outputs/scenario/leverage_reversals/zero_beta_feedback.csv) · [Feedback paths](../outputs/scenario/leverage_reversals/zero_beta_trajectories.csv) · [Time-varying deviations](../outputs/scenario/leverage_reversals/zero_beta_time_path_deviations.csv)

Under a separate small-gain condition, the same selector at weak signed response has a uniform unilateral payoff gain bound that decreases quadratically as the targeted response approaches zero. See the proof and the full original-ODE checks. [Feedback regret proof](feedback_regret_review.md) · [Registered gain bounds](../outputs/scenario/leverage_reversals/feedback_regret_bounds.csv)

## Restricted reciprocal response under signed adaptation

For constant commitments, holding the other control $w$ constant gives the actor's payoff terms $A v W(v)-kv^2/(2\rho)+qvw/\rho$, where $W$ is the discounted residual vulnerability of the targeted capability. With positive induced response, $W$ lies weakly below its matched zero-response value and $W'(v)\le0$. The own-action marginal payoff falls. Negative induced response reverses that comparison. Under the existing sufficient own-concavity and best-response contraction conditions for the compared endpoints, the initiating actor's equilibrium action falls with positive response relative to zero and rises with negative response. Indeed the opponent's best-response map is unchanged, and the contraction implies the difference between the composed best response and the current action is strictly decreasing. The other action weakly follows the initiating change when its cross-payoff coefficient is positive and weakly offsets it when negative. Corners can make either change zero. This comparison concerns a shift from a matched zero baseline. Within-sign rankings and unrestricted feedback comparisons need separate analysis.

The 12 executed comparisons cover both initiators, two nonzero signs and three coupling cases. For the U.S. shift to $\beta_C=0.7$, its constant action changes by $-0.066147$ and China's by $-0.009922$ with $q_C=0.15$. With $q_C=-0.15$, the respective changes are $-0.047912$ and $+0.007187$. These results identify the direction of strategic spillovers conditional on the payoff interaction and the strategy class. [Paired comparisons](../outputs/scenario/leverage_reversals/unilateral_adaptation.csv) · [Constant-commitment method](constant_controls_review.md)

## Restriction pulses and permanent increases

Define gross leverage against the affected state $z$ as $a v(1-z)$, where $v$ is the actor's own control. Following a temporary positive increase in $v$, the two comparison paths return to the same control. The treated pipeline stays larger while its gap decays as $e^{-\kappa s}$. By comparison of the scalar state laws, positive induced response raises $z$ and lowers post-pulse gross leverage. Negative response reverses the inequality. Strictness requires a nonzero pulse and response, positive payoff loading and common control, and positive target vulnerability at some affected time. In the equal-control period, variation of constants bounds the absolute state gap by
$$
 |\Delta z(s)|\le e^{-\lambda s}|\Delta z(0)|
   + g e^{\max(0,\beta)}|\beta|\,|\Delta m(0)|
      \int_0^s e^{-\lambda(s-v)}e^{-\kappa v}\,dv,
 \qquad \lambda=g e^{\min(0,\beta)}+\delta .
$$
Here $\Delta m(0)$ denotes the affected pipeline gap at the end of the pulse. Both terms decay, including at coincident rates. In the executed U.S. one-year pulse comparison, the year-three gross leverage difference is approximately $-0.00144$ for the registered positive response and $+0.00196$ for the negative response. There are 36 numerical checks of the envelope and pipeline formula.

Under a permanently fixed level, gross leverage tends to $av\delta/(g e^{\beta v}+\delta)$. For $0<\ell<h\le1$ and positive $a,g,\delta$, the higher level eventually yields less gross leverage precisely when
$$
 \ell e^{\beta h}-h e^{\beta\ell}>(h-\ell)\delta/g.
$$
After multiplying by $e^{-\beta h}$, the difference is strictly increasing in $\beta$, negative at zero and positive for large positive $\beta$. Hence the tie defines a unique positive threshold. For the hypothetical starting state, the higher control creates greater immediate gross leverage. Above the threshold the ordering therefore reverses at some finite time. A crossing need not be unique. At the registered 25% increase over the zero-response anchor levels the thresholds are 1.970698 for the U.S. and 1.935735 for China. Evaluating response at 1.25 times those thresholds gives crossings at about 4.2848 and 4.6214 years. These threshold-indexed sensitivities concern fixed policy paths and gross leverage. They supply no national forecast, welfare verdict or equilibrium under positive adaptation. [Pulse results](../outputs/scenario/leverage_reversals/restriction_pulse.csv) · [Permanent comparisons](../outputs/scenario/leverage_reversals/permanent_reversal_frontier.csv) · [Figure](../outputs/scenario/leverage_reversals/feedback_and_pulse.pdf)

Run `uv run python scripts/run_constant_controls.py` and then `uv run python scripts/run_leverage_reversals.py`. The second command uses the existing constant-path solution checks and the unchanged original payoff and transition primitives. Its ordinary numerical integrations are consistency checks. The global zero-response result follows from the analytical unilateral comparison. [Diagnostics](../outputs/scenario/leverage_reversals/analysis.json)
