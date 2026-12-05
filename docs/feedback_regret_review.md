# Uniform unilateral regret with signed induced adaptation

The unique instantaneous stage Nash selector from the zero-response game remains a feasible stationary Markov policy at nonzero response. Under a small-gain condition, its maximum unilateral improvement in the original continuous-time game admits an explicit bound that is quadratic near zero response. The bound applies from every initial state in the unit cube, with the nondeviating actor using the selector at the actual state. A single actor is an exact best responder whenever its own control cannot change target capability through induced adaptation. [Original primitives](../src/weaponized/game/primitives.py) · [Zero-response equilibrium and leverage analysis](leverage_reversals_review.md) · [Bound implementation](../src/weaponized/game/feedback_regret.py)

## Stage selector and deviations

Index coordinates by restriction initiator. The U.S. action and target are $(u,x,m)$ with response parameters $(g_C,\delta_C,\beta_C,\kappa_C)$. The Chinese action and target are $(c,y,n)$ with $(g_U,\delta_U,\beta_U,\kappa_U)$. Write $r=(x,y)$, $s=(m,n)$ and let $\sigma(r)$ be the two-action stage Nash selector. Its components are clipped linear reactions to the other action and their respective target state. If $|q_U q_C|/(k_U k_C)<1$, composing the reactions gives a strict contraction. Clipping is nonexpansive, so the componentwise absolute differences between selectors at two states satisfy
$$
 |\Delta\sigma|\le L|\Delta r|,\qquad
 L=(I-B)^{-1}\operatorname{diag}(a_U/k_U,a_C/k_C),\qquad
 B=\begin{pmatrix}0&|q_U|/k_U\\|q_C|/k_C&0\end{pmatrix}.
$$
The inverse in this expression is nonnegative, including when a payoff interaction is negative or an action reaches its boundary.

Fix the deviator $i$, the opponent $j$, and the deviator's discount rate $\rho=\rho_i$. Both paths use the same signed adaptation coefficients and start at the same full state. Both actors follow $\sigma$ in the baseline. On the deviation path the opponent continues to use $\sigma_j(r^{\rm dev}(t))$. Write the deviator's residual as $d(t)=v_i^{\rm dev}(t)-\sigma_i(r^{\rm dev}(t))$ for an arbitrary measurable action $v_i^{\rm dev}(t)\in[0,1]$. This includes unilateral feedback deviations along their induced paths. The Lipschitz stage selector and the original transition equations give well-defined state trajectories for admissible action paths. The boundary drift preserves the state cube.

## State and pipeline gap bounds

For each component use the discounted norm
$$
 \|f\|_\rho=\left(\int_0^\infty e^{-\rho t}|f(t)|^2\,dt\right)^{1/2}.
$$
Use the deviator's discount rate for both component norms throughout. The difference in pipeline trajectories starts at zero and satisfies $\Delta\dot s_l=\kappa_l(\Delta v_l-\Delta s_l)$. Multiplying by $e^{-\rho t/2}$ gives a convolution with the integrable kernel $\kappa_l e^{-(\kappa_l+\rho/2)t}$. Young's inequality yields
$$
 \|\Delta s_l\|_\rho\le K_l\|\Delta v_l\|_\rho,\qquad
 K_l=\frac{\kappa_l}{\kappa_l+\rho/2}.
$$
Here $l$ indexes initiators and the growth, depreciation, adjustment, and response parameters in the equations below refer to their targets. The target-state difference obeys
$$
 \Delta\dot r_l=-[g_l e^{\beta_l s_l^{\rm dev}}+\delta_l]\Delta r_l
    +g_l[e^{\beta_l s_l^{\rm dev}}-e^{\beta_l s_l^{\rm base}}](1-r_l^{\rm base}).
$$
On the cube, the decay coefficient is at least $\lambda_l=g_l e^{\min(0,\beta_l)}+\delta_l$. The absolute forcing is bounded by $M_l|\Delta s_l|$ for $M_l=g_l|\beta_l|e^{\max(0,\beta_l)}$. Variation of constants and the same discounted convolution argument give
$$
 \|\Delta r_l\|_\rho\le \gamma_l\|\Delta v_l\|_\rho,\qquad
 \gamma_l=\frac{M_l}{\lambda_l+\rho/2}\frac{\kappa_l}{\kappa_l+\rho/2}.
$$

Let $X=(\|\Delta r_U\|_\rho,\|\Delta r_C\|_\rho)^\mathsf{T}$ and $\Gamma=\operatorname{diag}(\gamma_U,\gamma_C)$. The selector inequality and the residual imply $X\le\Gamma L X+\Gamma e_i\|d\|_\rho$, where $e_i$ is the $i$-th coordinate vector. If the spectral radius of $\Gamma L$ is strictly less than one, the Neumann-series inverse is entrywise nonnegative, so
$$
 X\le z\|d\|_\rho,\qquad z=(I-\Gamma L)^{-1}\Gamma e_i.
$$
It follows that $\|\Delta v_j\|_\rho\le(Lz)_j\|d\|_\rho$ and $\|\Delta s_j\|_\rho\le K_j(Lz)_j\|d\|_\rho$. For fixed remaining primitives and response pair tending to zero, $\Gamma$ is of order $\max_l|\beta_l|$ and the inverse tends to $I$.

## Payoff and regret bound

With states and the opponent's current action held fixed, the stage payoff has own-action curvature $-k_i$. The optimality condition of its constrained maximizer gives
$$
 \pi_i^{\rm dev}(t)-\max_{v\in[0,1]}\pi_i(r^{\rm dev}(t),s^{\rm dev}(t),v,v_j^{\rm dev}(t))
 \le -\frac{k_i}{2}d(t)^2.
$$
The baseline achieves the corresponding stage maximum at its own state. For each possible own action, the actor's flow payoff has uniform Lipschitz coefficients $a_i$ in the target state, $d_i+b_i$ in the other state, $h_i$ in the opponent-controlled pipeline and
$$
 D_i=\max\{d_i-\min(0,q_i),\,\max(0,q_i)\}
$$
in the opponent's action. The last inequality bounds the absolute derivative $-d_i(1-r_j)+q_i v_i$ on the unit cube. The actor's own pipeline is absent from its payoff. Maximizing over the own action preserves these bounds for the payoff envelope, including at kinks. Consequently its discounted $L^2$ gap is at most $C_i\|d\|_\rho$, where
$$
 C_i=a_i z_i+(d_i+b_i)z_j+(D_i+h_iK_j)(Lz)_j.
$$
Cauchy–Schwarz and $\|1\|_\rho=1/\sqrt{\rho_i}$ yield the uniform unilateral bound
$$
 J_i^{\rm dev}-J_i^{\rm base}
 \le -\frac{k_i}{2}\|d\|_\rho^2+\frac{C_i}{\sqrt{\rho_i}}\|d\|_\rho
 \le \frac{C_i^2}{2k_i\rho_i}.
$$
The discounted gain is expressed in the units of the actor's discounted objective. The formula is of order $\max_l|\beta_l|^2$ for either sign of response near zero, with other primitives fixed. A pair of valid bounds gives a pure stationary $\varepsilon$-Markov-perfect profile, with $\varepsilon$ equal to their maximum. The upper bounds can be conservative. They supply no exact equilibrium existence or uniqueness result at nonzero response and no empirical estimates of the adaptation coefficients or payoff weights.

## Exact unilateral response when the controlled channel vanishes

If $\beta_l=0$ for the target of actor $i$, $r_i$ follows the same autonomous scalar equation on both paths. Given this common $r_i(t)$, the opponent's $(r_j,s_j)$ obey a closed subsystem driven by $\sigma_j(r_i(t),r_j(t))$ and independent of $s_i$ and $v_i$. The subsystem has unique trajectories from the common starting state because the selector is Lipschitz and the drift is Lipschitz on the invariant cube. Thus the opponent state, action and pipeline agree between paths for any counterpart response coefficient. The deviator can change its own pipeline, which is absent from its own payoff. The pointwise stage best response is therefore an exact best response to the opponent selector. This unilateral result needs the stage selector and applies even when the small-gain condition fails for the remaining dynamic channel.

The analytic inequalities use exact real arithmetic. The implementation evaluates the coefficients in floating-point arithmetic, and tests check sign symmetry of the quadratic order, stage clipping, rate units, and exact unilateral response with a large counterpart coefficient. [Focused checks](../tests/test_feedback_regret.py)
