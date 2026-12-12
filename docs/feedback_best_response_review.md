# Fixed-opponent deviations at signed adaptation

This analysis compares the original four-state stage-feedback profile with unilateral feasible paths. It keeps the original continuous transition equations, payoffs and discount rates. At every point on a deviating trajectory, the opponent plays the stage Nash selector evaluated at that trajectory's actual capability states. At the registered initial state \((x,y,m,n)=(.25,.25,0,0)\), each new candidate adds constant own-action residuals on nested 3-, 6- and 12-bin grids from year 0 through year 24 and resumes the original selector thereafter. These are particular clock-dependent deviations, with a floor on the feasible path values. They leave open the maximum gain over the entire continuous strategy set. [Game primitives](../src/weaponized/game/primitives.py) · [Uniform deviation-gain upper bound](feedback_regret_review.md) · [Exact and restricted strategy distinctions](leverage_reversals_review.md)

## Numerics and admissibility

For each signed response pair, the capability range bounded by the initial state and the extreme fixed-pipeline stationary values contains the entire path. This follows from inward drift at those endpoints. Within that box the stage profile solves the two simultaneous interior reaction equations. The feasible action margin is checked at each box corner. Both stage actions are strictly admissible, and the deviating action remains admissible with residuals in \([-0.12,0.12]\). The pipelines are forward invariant on the unit interval with these controls. No smooth extrapolation across the clipping boundaries enters these reported cases.

Each registered set of starts contains an inherited solution and the projected first-order correction. The three-bin search also starts in the opposite direction to the correction. A refined path always retains the previously found coarse path as a feasible candidate. Optimization uses the forward sensitivity of the actual state and accumulated reward under the given offset, with direct changes in own action as in the original payoff. Each solver objective is truncated at year 96; the reported selected path is evaluated through year 144. The independent check uses a different ODE method, the repository's nine-regime stage Nash solver, and the original state and payoff functions. Finest and first-order gains must agree between these implementations to \(10^{-8}\) in the ordinary numerical check. An analytic upper bound on the remaining discounted payoff difference comes from

\[
\left|\int_H^\infty e^{-\rho_i t}(\pi_i^{d}-\pi_i^\sigma)\,dt\right|
\leq \frac{2 e^{-\rho_i H}}{\rho_i}
  (a_i+d_i+k_i/2+h_i/2+b_i+|q_i|).
\]

The finite ODE integration error has no interval certificate. A tail bound and agreement of both integrators leave formal numerical lower endpoints and global best-response values unavailable. The recorded ratio to the absolute baseline discounted payoff describes the size of the analytical upper bound and feasible gains on the specified utility scale. It changes if the payoff level is shifted. Entries marked exact zero follow from the erased-target best-response theorem, with ordinary integration used only as a check. [Nested outcomes](../outputs/scenario/feedback_best_response/nested_search.csv) · [Optimizer starts](../outputs/scenario/feedback_best_response/optimizer_multistarts.csv) · [Feasible residual levels](../outputs/scenario/feedback_best_response/direct_control_offsets.csv)

The execution recorded 78 nested cases and 154 optimizer starts. One U.S. three-bin start at \(\beta=(.025,.025)\) returned SciPy's abnormal line-search status at five iterations. Its search gain was \(2.62895516984\times10^{-6}\) and the maximum scaled gradient magnitude was \(6.75\times10^{-6}\). The zero and opposite starts met the prescribed projected-gradient tolerance and agreed on the gain to \(7\times10^{-16}\). All three reached locally comparable feasible values, which still supply no global certificate. The first complete numerical run also failed when its summary tried to serialize a NumPy boolean count. The rerun now records native JSON fields with the scientific computations preserved. [Initial logging failure](../outputs/diagnostics/feedback_best_response_initial_json_failure.log)

| Equal targeted coefficients | Feasible gain, U.S. | Analytic ceiling, U.S. | Feasible gain, China | Analytic ceiling, China |
| --- | ---: | ---: | ---: | ---: |
| \(-0.70\) | 0.00220213 | 0.30922201 | 0.00194195 | 0.24478400 |
| \(-0.05\) | \(1.09531\times10^{-5}\) | \(5.60650\times10^{-4}\) | \(1.02735\times10^{-5}\) | \(4.78438\times10^{-4}\) |
| \(0\) | 0 | 0 | 0 | 0 |
| \(+0.05\) | \(1.08040\times10^{-5}\) | \(5.96293\times10^{-4}\) | \(1.02180\times10^{-5}\) | \(5.10345\times10^{-4}\) |
| \(+0.70\) | 0.00186147 | 1.36787009 | 0.00184176 | 1.09891687 |

The four symmetric weak-response ceilings at \(\pm .05\) are \(0.122\%\) to \(0.200\%\) of absolute stage-profile payoff, and the checked direct-control gains are about \(0.00256\%\) to \(0.00377\%\) on the same scale. The ceilings at \(\pm .70\) are \(72.4\%\) to \(394\%\) of payoff, making the certificate too coarse for claims of a close approximation on this scale. The current tests of deviations leave a wide gap at those response magnitudes. The first-order clock correction reaches roughly \(99.997\%\) of the finest achieved gains at \(\pm .05\). At \(\pm .70\) its analogous numerical ratio is \(99.16\%\) to \(99.67\%\). It is a fitted unilateral comparison with the opponent kept fixed. The effect of applying both corrections concurrently and the stability of an improved equilibrium profile remain open.

## Sharp small-response order at the registered initial state

In the following theorem the payoff, growth, depreciation, adjustment and discount coefficients are fixed to the canonical unmodified registration. Let \(\sigma\) denote the interior stage profile on a box containing the trajectories from the registered initial state. For each deviating actor \(i\), \(\beta_i\) denotes its targeted capability's response parameter. Let \(V_i^\beta\) be the infinite-horizon value of **following this specified profile** in the game with targeted-response vector \(\beta=(\beta_C,\beta_U)\).

On the invariant interior box \(\sigma\) is affine and the stage first-order condition makes the contemporaneous change from an own residual \(d\) exactly \(-k_i d^2/2\). Only the actor's own pipeline drift changes directly by \(\kappa_i d\). Differentiating \(e^{-\rho_i t}V_i^\beta\) along a deviating path and using the continuation under \(\sigma\) after year \(T\) gives the exact performance identity

\[
\Delta J_i
=\int_0^T e^{-\rho_i t}
\bigl[-k_i d(t)^2/2+\kappa_i d(t)
\partial_{s_i}V_i^\beta(z_d(t))\bigr]\,dt.
\]

The response derivatives in this equation are smooth near \(\beta=0\) on an open neighborhood of the zero-response trajectories. In the canonical registration one such continuation uses the capability rectangle \([.23,.63]^2\) and a pipeline rectangle \([-.01,1.01]^2\). The affine stage actions have strictly positive margins on the capability rectangle. For sufficiently small \(|\beta_i|\), the fixed-pipeline capability targets are interior to their rectangles, and the extended rectangles have inward drift. In these domains the closed-loop drift Jacobian at zero response is a constant block-triangular Hurwitz matrix. At sufficiently weak signed response, the drift Jacobian is a uniformly small perturbation of that matrix. A positive definite Lyapunov matrix for the constant Jacobian bounds the perturbed fundamental matrices by a uniform exponential. Applying variation of constants to the state and parameter variational equations bounds derivatives through order three, since nonlinear forcing and lower-order derivatives are bounded there. The discounted integral therefore permits the requisite differentiations. Also, \(\partial_{s_i}V_i^\beta=0\) whenever the actor's target coefficient \(\beta_i=0\), for all sufficiently weak counterpart coefficients. This is the value version of the erased-target theorem since own pipeline motion affects neither target capability nor the other actor's behavior and payoff-relevant states. Taylor expansion with that vanishing hyperplane gives, uniformly along the finite departure interval,

\[
\partial_{s_i}V_i^\beta(z_d(t))
=\beta_i W_i(t)+O\!\left(|\beta_i|\|\beta\|\right)
\quad\text{for } d(t)=O(|\beta_i|).
\]

Here \(W_i(t)=\partial_{\beta_i}\partial_{s_i}V_i^0(z_0(t))\) is evaluated on the autonomous zero-response closed-loop path \(z_0\). The \(O(|\beta_i|\|\beta\|)\) term includes substituting the deviating state for \(z_0(t)\), because that state differs by \(O(\|\beta\|)\) on the finite departure interval. Use the opponents' payoff-relevant pipeline shadow \(p_j(t)\), the targeted capability shadow \(P_i(t)\), and the zero-slope adjoint chain

\[
\begin{aligned}
p_j(t)&=\int_t^\infty e^{-(\rho_i+\kappa_j)(v-t)}(-h_i s_j(v))\,dv,\\
P_i(t)&=\int_t^\infty e^{-(\rho_i+g_i+\delta_i)(v-t)}
  \bigl[-a_i\sigma_i(v)+B_{ji}(-d_i(1-r_j(v))+q_i\sigma_i(v)+\kappa_j p_j(v))\bigr]\,dv,\\
W_i(t)&=\int_t^\infty e^{-(\rho_i+\kappa_i)(v-t)}
  g_i(1-r_i(v)) P_i(v)\,dv .
\end{aligned}
\]

Here \(B_{ji}\) is the derivative of the other stage action with respect to the affected capability, and \(j\) indexes the other actor. The equations follow by differentiating the payoff integral in the initial conditions at zero response and then differentiating the controlled capability's coupling to its pipeline. The forcing in \(P_i\) is strictly negative for both reported actors. Specifically \(r_l(t)\in[.25,.6]\), \(\sigma_i\ge.32\), \(\sigma_i\le.706\), \(|B_{ji}|<.123\), \(|-d_i(1-r_j)+q_i\sigma_i|\le.375\), and \(\kappa_j|p_j|\le .05(.5)/(.2+.5)\). The upper bound \(-.8(.32)+.123(.375+.05(.5)/(.2+.5))\) is strictly negative. Each \(W_i(t)\) is consequently strictly negative.

The feasible clock residual \(d(t)=\beta_i\kappa_i W_i(t)/k_i\) on \([0,T]\), followed by the stage policy, has gain

\[
\Delta J_i=\beta_i^2\frac{\kappa_i^2}{2k_i}
\int_0^T e^{-\rho_i t}W_i(t)^2\,dt+
O\!\left(\beta_i^2\|\beta\|\right).
\]

The strictly positive coefficient supplies an asymptotic lower bound. Together with the existing uniform analytic upper bound, the maximal unilateral gain at this initial state is \(\Theta(\beta_i^2)\) as both targeted-response parameters approach zero, with the exact erased-target case remaining zero. This lower-order result is local in the vector of response parameters and specific to the canonical primitives and starting state. It yields no nonzero exact equilibrium. The finite-bin numerical seed projects the correction in the discounted \(L^2\) norm. Its adjoint integration uses zero terminal values in year 144, which approximates the infinite integrals in the proof, and gives coefficients approximately \(0.0043687704\) and \(0.0041110836\) for \(T=24\). The analytic strict sign and order proof do not require those quadratures. [Implementation](../src/weaponized/game/feedback_best_response.py) · [Executed first-order comparisons](../outputs/scenario/feedback_best_response/first_order_correction.csv)
