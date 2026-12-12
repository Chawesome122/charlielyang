# Global stability of instantaneous stage feedback under signed adaptation

The instantaneous stage Nash policy gives an exact feedback equilibrium at zero induced adaptation under reaction contraction. At signed nonzero response, the same policy also yields a globally stable dynamical system under a sufficient matrix condition. This result concerns a given policy profile. Its unilateral optimality at nonzero responses is a separate question.

Index each capability \(r_i\) and pipeline \(s_i\) by the actor controlling that pipeline. Write
\[
\lambda_i(s)=g_i e^{\beta_i s}+\delta_i,\quad S_i(s)=g_i e^{\beta_i s}/\lambda_i(s),\quad
\Lambda_i=\min_{s\in[0,1]}\lambda_i(s),\quad C_i=\max_{s\in[0,1]}|\beta_i|S_i(s)(1-S_i(s)).
\]
Strict stage reaction contraction gives a nonnegative matrix \(L\) of componentwise Lipschitz bounds for the instantaneous action selector \(\sigma\), including at clipping boundaries. If \(\operatorname{rad}(\operatorname{diag}(C_i)L)<1\), \(\sigma\) has a unique stationary state under the original closed-loop law, and all initial states in the cube converge exponentially to it. Any rate \(0<\alpha<\min_i(\Lambda_i,\kappa_i)\) is sufficient if
\[
\operatorname{rad}\left(\operatorname{diag}\left(C_i\frac{\Lambda_i}{\Lambda_i-\alpha}
\frac{\kappa_i}{\kappa_i-\alpha}\right)L\right)<1 .
\]
The spectral radius is continuous at zero, so a strictly positive rate exists under the first inequality.

At a stationary point \(r^*=S(\sigma(r^*))\) and \(s^*=\sigma(r^*)\). The static map has componentwise Lipschitz matrix \(\operatorname{diag}(C_i)L\). The Neumann inverse applied to the vector of ones gives positive weights and a strict contraction in the corresponding weighted supremum norm. The invariant cube is complete in this norm, proving existence and uniqueness.

For convergence subtract the stationary equation from \(\dot r_i=\lambda_i(s_i)(S_i(s_i)-r_i)\). The result is a linear damping term in the difference and forcing \(\lambda_i(s_i)[S_i(s_i)-S_i(s_i^*)]\). Variation of constants in the exponential norm bounds the capability gain by \(C_i\Lambda_i/(\Lambda_i-\alpha)\), plus the initial discrepancy. The bound follows because \(\lambda_i\leq\Lambda_i(\lambda_i-\alpha)/(\Lambda_i-\alpha)\) and \((\lambda_i-\alpha)\) integrates to at most one against its own causal damping kernel. The pipeline gain is \(\kappa_i/(\kappa_i-\alpha)\) on the action difference. Solving the nonnegative matrix inequality for finite-interval suprema gives a uniform estimate for all interval lengths. This proof relies on continuity of the clipped selector and does not require a Jacobian at action-region boundaries.

The run checks eight hypothetical configurations, certifies seven, and directly integrates 28 original four-state paths. At equal responses of \(+0.7\) it finds stationary actions \((0.327319,0.334282)\), while at \(-0.7\) it finds \((0.451220,0.460871)\). A mixed-sign case with slower positive adjustment gives \((0.310106,0.493375)\). At equal \(-6\) the sufficient radius test is inconclusive. These results preserve the original payoffs, state law and acceptance thresholds. [Certificates](../outputs/scenario/stage_feedback_stability/certificates.csv) · [Prior regret proof](feedback_regret_review.md)
