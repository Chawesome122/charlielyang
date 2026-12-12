# Fixed-policy strategic leverage regimes

The comparison uses the original bounded response law for the target state. It holds the opponent's action fixed and compares permanent own policy levels \(0<\ell<h\le1\) from common initial conditions. The pipeline under level \(v\) is \(m_v(t)=v+(m_0-v)e^{-\kappa t}\). Define vulnerability \(w_v(t)=1-z_v(t)\) and \(\lambda_v(t)=g e^{\beta m_v(t)}+\delta\). The original law gives

\[
\dot w_v=\delta-\lambda_v w_v,\qquad L_v(t)=a v w_v(t).
\]

Here \(a,g,\delta,\kappa>0\), states and controls are bounded to the unit interval, and time is in years. \(L_v\) is gross leverage in model payoff units per year. The comparison leaves net utility rankings, optimal policies and strategic equilibria open. The formulas apply to either actor with its own target parameters. [Original law](../src/weaponized/game/primitives.py) · [Earlier leverage analysis](leverage_reversals_review.md)

## Regime boundaries and an onset floor

Stationary gross leverage is \(a v \delta/(g e^{\beta v}+\delta)\). Write the ratio \(r=\delta/g\). For fixed \(\ell,h\), the stationary ordering reverses at

\[
r_{\mathrm{tie}}(\beta)=\frac{\ell e^{\beta h}-h e^{\beta\ell}}{h-\ell}.
\]

For \(r<r_{\mathrm{tie}}\) the higher fixed action eventually has lower gross leverage. Equality is a stationary tie. The continuous maximizer of stationary gross leverage over \(v\in[0,1]\) is \(v^*=1\) for \(\beta\le 0\), and

\[
v^*=\min\left\{1,\frac{1+W(r/e)}{\beta}\right\}
\]

for \(\beta>0\), where \(W\) is the real principal Lambert function. Differentiating the gross flow gives the interior first-order condition \(r=e^{\beta v}(\beta v-1)\). Its right side is strictly increasing for \(v>0,\beta>0\), so the first interior root is the unique maximum when it lies below one. This maximizer concerns one fixed-action gross flow. With a negative induced response, \(w_h(t)\ge w_\ell(t)\) because \(m_h(t)\ge m_\ell(t)\), so positive vulnerability gives persistent high-action leverage.

For positive \(\beta\), integrate the vulnerability law. Put \(I_v(s,t)=\int_s^t\lambda_v(\tau)d\tau\), and \(D=h w_h-\ell w_\ell\). Then

\[
D=w_0 e^{-I_\ell(0,t)}\!\left[h e^{-[I_h(0,t)-I_\ell(0,t)]}-\ell\right]
+\delta\int_0^t e^{-I_\ell(s,t)}\!\left[h e^{-[I_h(s,t)-I_\ell(s,t)]}-\ell\right]ds .
\]

The gap \(\lambda_h-\lambda_\ell\) is nonnegative, so each cumulative gap starting at \(s\ge0\) is at most the one starting at zero. A necessary condition for a negative high-minus-low gap is therefore

\[
\int_0^t (\lambda_h-\lambda_\ell)d\tau>\log(h/\ell).
\]

The coefficient of the common initial vulnerability \(w_0\) flips from positive to negative at that threshold. The additive depreciation term can keep the ordering positive after the threshold, so reaching it is only a necessary condition for reversal.

## One crossing and two-crossing counterexamples

The same gap satisfies

\[
\dot D+\lambda_hD=(h-\ell)\delta-\ell(\lambda_h-\lambda_\ell)w_\ell.
\]

If \(m_0\le h\), the growth-rate gap is at most \(g(e^{\beta h}-e^{\beta\ell})\) since \(m_h\le h\) and \(m_h-m_\ell\le h-\ell\). With \(w_\ell\le1\), the sufficient persistence condition

\[
r\ge \frac{\ell(e^{\beta h}-e^{\beta\ell})}{h-\ell}
\]

makes the forcing nonnegative for every common initial vulnerability. With \(D(0)\ge0\), an integrating factor then maintains a nonnegative ranking.

When \(m_0=\ell\) and \(w_0\le w_\ell^\infty\), both \(\lambda_h-\lambda_\ell\) and \(w_\ell\) are nondecreasing, so the forcing is nonincreasing. If the eventual gap is nonnegative, the forcing stays nonnegative and there is no reversal. If the eventual gap is negative, the initial gap is positive (or becomes positive immediately when \(w_0=0\)), and the forcing becomes strictly negative once and stays negative. At every time after that, the integrating-factor-scaled gap is strictly decreasing. Convergence to a negative steady value then gives exactly one sign change. For \(m_0=\ell\), increasing \(\kappa\) raises the high-policy growth rate pointwise when \(\beta>0\) and leaves the low path unchanged. It therefore lowers the high-minus-low gap pointwise by scalar comparison, without shifting the limiting tie condition.

## Executed numerical comparisons

- The grid verifies 605 stationary cases at 121 signed responses and five depreciation-to-growth ratios. Eighteen timing cases compare two vulnerability paths with separately integrated original four-state paths. The maximum absolute state difference was \(5.96\times10^{-10}\) in the focused run. Every timing case obeyed its available theorem and onset floor.
- At \((\ell,h)=(0.4,0.6)\), the U.S. parameters give a stationary tie at \(\beta\approx 2.430821\). Starting fully vulnerable with \(\beta=2.357897,\kappa=0.5\) gives sign changes at 5.896944 and 13.335188 years. Its stationary high-minus-low advantage is still \(0.0009660\). The matched lower-policy steady start has no reversal by theorem. At the same fully vulnerable start, slower adjustment \(\kappa=0.15\) yields no sampled reversal in the 60-year window. The China baseline-lag counterpart gives signs changing at 6.338910 and 15.918607 years.
- At U.S. response \(1.1\) times the stationary tie, the lower-policy steady start gives one reversal. It occurs at 16.855557, 6.962963 and 4.508038 years for \(\kappa=0.15,0.5,1.5\). These are numerical timings at hypothetical parameters. Direct-control dynamics stay stable under each fixed action. The order changes concern trajectories or stationary gross flows, with no bifurcation or equilibrium selection inferred.

The numerical root check detects sign changes on a registered mesh and resolves the brackets by scalar root finding. Its observed crossing counts outside the exact theorem are finite-horizon numerical findings. The exact onset bound is independent of the mesh. [Run](../scripts/run_strategic_regimes.py) · [Boundary data](../outputs/scenario/strategic_regimes/regime_boundaries.csv) · [Timing cases](../outputs/scenario/strategic_regimes/timing_cases.csv) · [Figure](../outputs/scenario/strategic_regimes/regime_geometry.pdf)
