# When does leverage erode itself?

**Answer.** In this model leverage falls for three separate reasons, and only one is adaptation. Adaptation alone is the smallest of the three at every certified point tested, each starting from capability .25. When the target starts at its unrestricted rest point the catch-up part is zero, and adaptation and the actor's withdrawal decide the direction.

All parameters are hypothetical. The statements about constant restrictions are proved by hand. The equilibrium numbers come from [certified intervals](../outputs/scenario/feedback_certificates/equilibrium_points.csv).

[Code](../src/weaponized/game/erosion.py) · [Run](../scripts/run_erosion_theorem.py) · [Outputs](../outputs/scenario/erosion_theorem) · [Figure](../outputs/scenario/erosion_theorem/decomposition.pdf)

## Setting

Side $i$ restricts at $u_i$. Its leverage is $L_i=u_i(1-r_i)$, where $r_i$ is the capability it targets:
$$\dot r=g(1-r)e^{\beta s}-\delta r,\qquad \dot s=\kappa(u-s).$$
At rest, $r/(1-r)=(g/\delta)e^{\beta u}$. Write $r_{\rm free}=g/(g+\delta)$ for the rest point with no response.

## Theorem

**(a) Three parts.** Suppose a path starts at $(r_0,u_0)$ and settles at $(r_\infty,u_\infty)$ with $u_0,u_\infty>0$. Then exactly
$$\ln\frac{L_\infty}{L_0}=\underbrace{\ln\frac{1-r_{\rm free}}{1-r_0}}_{\text{catch-up}}+\underbrace{\ln\frac{g+\delta}{ge^{\beta u_\infty}+\delta}}_{\text{adaptation}}+\underbrace{\ln\frac{u_\infty}{u_0}}_{\text{own withdrawal}} .$$

**(b) Signs.** Catch-up is negative exactly when $r_0<r_{\rm free}$. Adaptation has the sign of $-\beta$. Withdrawal is zero while the action sits at a limit. So a fall in leverage does not reveal $\beta>0$, and $\beta>0$ does not imply that leverage falls. Under a constant restriction, leverage falls in the long run exactly when $r_0<r_\infty$.

**(c) Costs.** With $\beta=0$, no complementarity and interior actions, $u=a(1-r)/k$, so
$$\frac{L_\infty}{L_0}=\Big(\frac{1-r_{\rm free}}{1-r_0}\Big)^{2}.$$
The benefit $a$ and cost $k$ set the level of leverage and cancel from its retention. If the action is at its limit throughout, the exponent is one.

**(d) Eroding is not backfiring.** Under a constant restriction with $\beta>0$, a marginally higher $u$ lowers *long-run* leverage exactly when $x=\beta u$ satisfies $e^{x}(x-1)>\delta/g$. This requires $\beta u>1$. The thresholds here are 1.20 and 1.21. Over the registered range $\beta u\le.7$, so a tougher constant restriction always keeps more long-run leverage, even though it speeds up the target.

**(e) Which side keeps more.** Let both sides hold the same constant intensity $u$ from the same capability. They retain equal long-run shares exactly when
$$\beta_{\rm US}-\beta_{\rm China}=\frac1u\,\ln\frac{g_1/\delta_1}{g_2/\delta_2},$$
Index 1 is China's capability, which the U.S. targets, and $\beta_{\rm China}$ is its response. Index 2 is U.S. capability, which China targets, and $\beta_{\rm US}$ is its response. The persistence gap $g/\delta$ and the response trade off linearly at rate $u$.

*Proofs.* (a) $1-r_\infty=\delta/(ge^{\beta u_\infty}+\delta)$ and $1-r_{\rm free}=\delta/(g+\delta)$; take logs. (b) is immediate, using $u_\infty>0$. (c) Substitute. (d) $L_\infty(u)=u\delta/(ge^{\beta u}+\delta)$ has a derivative with the sign of $ge^{\beta u}(1-\beta u)+\delta$. The function $e^x(x-1)$ is negative below one and increasing above it. (e) Equate $1-r_\infty$ across sides. ∎

**Cumulative leverage.** Under a common constant $u$, $\int_0^Te^{-\rho t}u(1-r)\,dt$ falls in $\beta$ at every horizon, since a larger $\beta$ gives a larger $r(t)$ at every date once $s>0$ (scalar comparison). This holds even when leverage is rising over time.

## In the certified equilibria

| Log points × 100, from capability .25 | U.S., response −.7 | U.S., 0 | U.S., .7 | China, −.7 | China, 0 | China, .7 |
|---|---:|---:|---:|---:|---:|---:|
| Catch-up | −62.9 | −62.9 | −62.9 | −60.0 | −60.0 | −60.0 |
| Adaptation | +18.8 | 0 | −13.7 | +18.6 | 0 | −13.8 |
| Own withdrawal | −45.6 | −62.5 | −74.7 | −43.5 | −60.3 | −72.6 |
| **Total** | **−89.7** | **−125.3** | **−151.3** | **−84.8** | **−120.3** | **−146.3** |

- **Most erosion would happen without adaptation.** At a response of .7 the direct part is 9% of the total. Moving the response from 0 to .7 adds 25.9 points for the U.S., of which 13.7 are direct and 12.2 are extra withdrawal.
- **Withdrawal is the largest part in 25 of the 50 cases, and catch-up in the other 25.** Withdrawal leads for stronger responses. The gain from restricting is proportional to what the target still lacks, so the actor restricts less as the target catches up. An observer who sees less trade restriction later could misread this as a policy change unrelated to capability.
- **The ranking reversal is explained by (e).** The log gap in $g/\delta$ is .049. At the zero-response steady action of .38 the formula gives an offset of .128. The equilibrium offset is .104 at −.7, .137 at zero and .160 at .5. It moves because actions differ between sides and across responses.

## A counterexample: lower leverage, higher value

Compare both responses at 0 with both at .7. The certified intervals do not overlap.

| | Long-run share kept | Own discounted value |
|---|---:|---:|
| U.S., 0 → .7 | .286 → .220 | .2946 → .3774 |
| China, 0 → .7 | .300 → .231 | .3951 → .4753 |

Values are measured at the start $z_*$. The same directions are [certified](../outputs/scenario/independent_checks/second_verifier.csv) at every point of the square when both responses rise together. Both sides keep less leverage and both are better off in their own units. Each restricts less, bears less harm and benefits as its own capability grows. "Self-eroding leverage" is therefore not a statement about welfare. The two values are in different units and are not compared with each other.

## What would reveal the sign of the response

**From rest states.** Let capability settle at two known intensities $u_a\ne u_b$. Then
$$\beta=\frac{\ln\frac{r_a}{1-r_a}-\ln\frac{r_b}{1-r_b}}{u_a-u_b}.$$
Growth and depreciation both cancel. This is stronger than the earlier design, which needed $\delta$ and transition rates.

If $\ln(g/\delta)$ may also differ by up to $\eta$ between the two episodes for other reasons, then every $\beta$ within $\eta/|u_a-u_b|$ of this value fits. **The sign is identified exactly when the measured log-odds gap exceeds $\eta$ plus the reading error.** More data at the same two intensities do not relax that condition, unless the drift between them is measured or restricted in some other way.

| Largest capability error (on a 0–1 index) that still reveals the sign | No other change in $g/\delta$ | Up to 10% | Up to 20% |
|---|---:|---:|---:|
| Response .7, restriction .66 → 0 | .052 | .041 | .029 |
| Response .7, restriction .66 → .33 | .025 | .014 | .003 |
| Response .2, restriction .66 → 0 | .016 | .004 | none |
| Response .2, restriction .66 → .33 | .008 | none | none |

Columns two and three use log changes of .1 and .2.

**From paths.** Take yearly capability readings with independent noise, known restrictions, a known pipeline speed (.5), and unknown $g$, $\delta$ and starting capability. The table gives the largest noise standard deviation at which a true response of ±.7 is 1.96 standard errors from zero. It is a local calculation.

| 21 yearly readings | Response −.7 | Response .7 | Same, index scale also unknown |
|---|---:|---:|---:|
| Constant restriction, settled pipeline | never | never | never |
| Constant restriction from a standing start | .007 | .013 | .003 / .003 |
| Restriction along the equilibrium path | .010 | .011 | .002 / .004 |
| Halved after ten years | .017 | .018 | .002 / .0003 |
| Ended after ten years | .044 | .032 | .006 / .002 |

- **Ending a restriction is the informative experiment.** It is several times more informative than equilibrium behavior.
- **An index without a known scale is nearly useless.** The readings would need to be accurate to a few tenths of a point out of 100. Trade shares and sales are at best such indices.
- **No case in the project meets these conditions.** Capability is not observed in levels in either channel, and restriction intensity has no measured scale.

## Limits

The path calculation is local, assumes independent noise and treats policy as known. The equilibrium path is one actor's certified policy integrated numerically. Constant-restriction results are not equilibrium results.

## Later results

- [A formula for the effect of a stronger response](weak_response_theorem.md), with its direct, reaction and restraint parts.
- [Drift, imprecise intensity and policy that reacts to capability](response_design_theorem.md). With drift, ending a restriction is no longer enough. An unrestricted comparison target is needed.
- [Certified signs on the whole square](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square).
