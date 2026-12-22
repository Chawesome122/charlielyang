# Reciprocal leverage persistence on a comparable scale

> **Later extension.** [Relative retention for both sales definitions](china_system_sales_review.md) states where the ordering below survives and fails.

Cross-country comparisons of payoff levels require a common scale for strategic utilities, which the evidence does not provide. Instead compare each restriction's gross coercive flow relative to its own initial positive flow. Write \(d_i(t)=1-r_i(t)\) for vulnerability to channel \(i\). At a fixed action \(v_i>0\) with positive loading, first-normalized leverage is \(R_i(t)=d_i(t)/d_i(0)\). The scale factors \(a_i v_i\) cancel. The time comparisons therefore have a shared dimensionless meaning.

## Relative speed and long-run erosion

At fixed actions and initially settled pipelines, let
\[
\lambda_i=g_i e^{\beta_i v_i}+\delta_i,\qquad
\theta_i=\frac{\delta_i}{d_i(0)\lambda_i}.
\]
Then \(R_i(t)=\theta_i+(1-\theta_i)e^{-\lambda_i t}\). In the strictly eroding case \(0\leq\theta_i<1\), write \(b_i=(1-\theta_i)\lambda_i\) for initial loss. If \(\theta_1\leq\theta_2\) and \(\lambda_1\geq\lambda_2\), channel 1 retains weakly less at every horizon. More generally, the derivative of \(D=R_1-R_2\) is \(-b_1 e^{-\lambda_1t}+b_2 e^{-\lambda_2t}\) and changes sign at most once. Since \(D(0)=0\), the ranking reverses once exactly when \(b_2-b_1\) and \(\theta_1-\theta_2\) are strictly opposite. The limiting and initial terms determine the no-reversal signs in tie cases. Equal initial loss and plateau imply identical paths on this strict-eroding domain.

A common exponential horizon with rate \(\rho>0\) gives \(1-b_i/(\rho+\lambda_i)\). If a ranking reversal occurs, the discounted averages tie at \((b_2\lambda_1-b_1\lambda_2)/(b_1-b_2)>0\). In the registered hypothetical comparison, rates \(0.36,0.16\) per year and plateaus \(0.65,0.45\) give early loss slopes \(0.126,0.088\). Channel 1 then retains less up to **4.412895 years** and more afterward. The discounted tie is **0.303158 per year**. A faster rate with very little eventual erosion can also leave channel 1 ahead at every positive horizon. Neither result ranks national welfare or any observed policy. [Comparisons](../outputs/scenario/relative_leverage/settled_comparisons.csv)

For unsettled pipelines the normalized law is \(\dot R_i=\delta_i/d_i(0)-\lambda_i(t)R_i\). If channel 1 has a weakly smaller normalized depreciation term and a weakly larger instantaneous rate throughout, scalar comparison yields \(R_1(t)\leq R_2(t)\) at every horizon. This criterion is robust across different measurement units and does not invoke a common payoff scale.

## Timing in the original technology law

If the same action increase \(\Delta v\geq0\) starts from the prior settled exposure but is delayed by \(\tau\), the maximum pipeline difference is \(\Delta v(1-e^{-\kappa\tau})\). With \(\beta>0\), the early path has a weakly lower normalized vulnerability. With \(\beta<0\), the ordering reverses. This is a comparison of states at a common probe policy; the two actual flows differ mechanically while their own policy actions differ.

Let \(m_{\min}=g e^{\min(0,\beta)}+\delta>0\), \(M_\beta=g|\beta|e^{\max(0,\beta)}\), and \(B=\max\{1,\delta/[d(0)m_{\min}]\}\). The difference of the two equations for \(R\) has damping at least \(m_{\min}\), and forcing bounded by \(B\) times the maximum rate gap. Thus, for all horizons, the normalized state difference in absolute value is bounded by
\[
\frac{B M_\beta\,\Delta v(1-e^{-\kappa\tau})}{m_{\min}}.
\]
If a date could fall anywhere between immediate and delayed activation, that envelope also bounds the consequences of arbitrary mixtures of dates under the specified exogenous exercise. This does not quantify actual beliefs, policy intensity, or intentional opacity. The registered \(\tau\) is the 29 days a selected phase remained scheduled before suspension; it is used only as a timing magnitude. At hypothetical \(\kappa=1\) and \(\beta=0.7\), the peak early-minus-delayed retention is approximately \(-0.002274\), and the uniform ceiling on its magnitude is 0.03165. The real phase never became operative in that interval. [Calendar-sensitive calculations](../outputs/scenario/relative_leverage/advance_notice_sensitivity.csv) · [Original legal chronology](../docs/opacity_warning_review.md)

## Strategic interaction at the exact reference equilibrium

At zero induced adaptation and under the strict stage reaction condition, the interior exact reference policy is given by the two linear stage reactions. For actor \(i\), with rival \(j\), normalizing the gross flow at time zero cancels the common determinant of that system:
\[
 R_i^\sigma(t)=\frac{d_i(t)}{d_i(0)}
 \frac{k_j a_i d_i(t)+q_i a_j d_j(t)}
      {k_j a_i d_i(0)+q_i a_j d_j(0)} .
\]
Holding the autonomous vulnerability paths fixed and staying interior, the sign of its derivative with respect to \(q_i\) is the sign of \(d_j(t)/d_j(0)-d_i(t)/d_i(0)\). Stronger strategic complements increase actor \(i\)'s normalized persistence when the other target's vulnerability retains more. If the other target adapts faster in this sense the effect reverses. Own cost can change controls and the opponent's normalized channel through the coupled reaction system. Clipping and nonzero-response equilibrium are outside this comparative derivative. This comparison and the timing result show why observed speed asymmetries matter even without cross-country payoff normalization. [Original-law numerical checks](../outputs/scenario/relative_leverage/feedback_interaction.csv)

## A joint test using measured margins

The [aligned comparison](../outputs/scenario/relative_leverage/matched_margin_retention.csv) has 48 rows, eight pairs of complete quarters with matching season and six date treatments. Column 1 identifies the baseline. Source 1 is the China ship-to share of the **combined** ArFi and EUV sales pool expressed in nominal euros, bounded using the separate share margins. Source 2 is China-origin mass of the direct sintered magnet tariff line. These are two positive baseline business flows. They are neither national inputs nor observed policy losses. The direct historical contrast addresses which *measured business flow* retained more of its own baseline. It never equates a euro with a kilogram.

Let \(I_i=[l_i,u_i]\) be the interval for a final margin divided by its positive baseline. With no cross-time restrictions its endpoints divide opposite endpoints of the two level intervals. In a conditional exposure account with a positive weight \(w_{it}\) per unit, the upper bound for channel 1 is below the lower bound for channel 2 precisely when
\[
 \frac{w_{1t}/w_{10}}{w_{2t}/w_{20}} < \frac{l_2}{u_1}, \quad u_1>0.
\]
A nonzero physical substitution rate, changes in nominal prices, eligibility, deployment or the cost of a lost input can all change the weights. An omitted source of service can also invalidate a one-margin representation entirely. Observed weights do not fix these structural choices.

For the 2024Q2 to 2026Q2 comparison \(u_1=964.25/1356.7425=0.710710\) and the own-calendar mass ratio is \(1325773/1516162=0.874427\). Relative weight growth below 1.230358 preserves the ranking for all admissible nearest-display allocations. In 2025Q2 to 2026Q2 a ratio below 1.190245 also suffices even though the change in the equipment margin alone can have either sign. The other six pairs have overlapping retention intervals at equal weight growth. Under the wider two-point error model for 2024Q2 to 2026Q2, even the own-calendar conclusion loses robustness because \(1064/1142.52=0.9313\) exceeds the mass ratio. A decline in sales is more robust than an ordering of two relative declines.

The 2024Q2 dates coincide. The 2026Q2 issuer period begins March 30 and ends June 28. For \(k\) days of a month of length \(d\) with mass \(M\) and daily maximum \(hM/d\), \(h\ge1\), the sharp continuous allocation range is
\[
 M[\max(0,1-h(d-k)/d),\,\min(1,hk/d)].
\]
Saturate excluded days first to attain the minimum and included days first for the maximum. Full months are exact. Without a cap a partial month contributes anywhere from zero to its full mass. This gives 812,432–1,720,421 kg or 53.585–113.472% retention, crossing the accounting ceiling. With hypothetical caps of 2, 4 and 8 times each monthly mean the relative-weight thresholds are 1.166838, 1.103319 and 0.976280. The evidence does not select a cap. These intervals reflect timing and reporting uncertainty, independently of the strategic examples in panel B. [Figure](../outputs/scenario/relative_leverage/retention.pdf) · [Reported margins](../data/processed/semiconductor_longitudinal/quarterly_bounds.csv) · [Recorded monthly mass](../data/processed/monthly_magnet_trade/monthly_rollups.csv)

In the original game, qualified replacement can improve capability only when all indispensable inputs are present. The [Goschen example](rare_earth_service_envelopes_review.md) makes this constraint quantitative at an assumed scale. ASML's [annual filing](../data/processed/semiconductor_longitudinal/annual_context.csv) identifies a real input link from magnets into lithography systems. The quantity, substitutability and destination of affected tools are missing. An engineering scenario in which that input blocks new tools and an alternative with fully effective mitigation both remain feasible. The supply chain can affect both channels. No cross-input coefficient is estimated here.
