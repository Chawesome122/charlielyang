# What can reveal whether targets adapt?

**Answer.** Three things have to hold together: restriction must change for reasons unrelated to the target's capability, capability must be read on an index with a stable meaning, and other growth must be bounded or shared with an unrestricted comparison target. Falling trade or sales meet none of these. If policy itself reacts to capability, the raw relation between the two is biased *against* finding adaptation, and by a large amount.

Everything here is a hypothetical model or a synthetic example. No response has been estimated from data.

[Code](../src/weaponized/game/response_design.py) · [Run](../scripts/run_response_design.py) · [Outputs](../outputs/scenario/response_design) · [Earlier result](adaptation_signal_review.md)

## The law

$$\dot r=g(t)(1-r)e^{\beta s}-\delta r,\qquad \dot s=\kappa(u-s),\qquad x(t):=\ln\frac{\dot r+\delta r}{1-r}=\ln g(t)+\beta s(t).$$
$x$ is computed from capability alone when $\delta$ is known. At rest it equals $\ln[\delta r/(1-r)]$.

## Statement 1 (Proposition 7): known restriction, drifting growth

Suppose $r(t)$, $\delta$, $\kappa$ and $u(t)$ are known and $\ln g(t)$ may move within a band of width $\eta$ at an unknown level. The responses compatible with the data are exactly
$$\mathcal B=\{b:\ \max_t[x-bs]-\min_t[x-bs]\le\eta\}.$$

1. $\mathcal B$ is an interval. It contains the truth and lies within $\eta/\mathrm{range}(s)$ of it if growth does not in fact move, and within $2\eta/\mathrm{range}(s)$ otherwise.
2. That the response is not zero, and with it its sign, is revealed exactly when $\max x-\min x>\eta$. (If $\eta=0$ and $x$ is constant while $s$ varies, the set is $\{0\}$.)
3. If $s$ does not vary, $\mathcal B$ is the whole line for every $\eta$. If growth may move freely, it is the whole line for every $s$.

*Proof.* Given $b$, the growth path $\ln g=x-bs$ reproduces the data, and it is the only one that does. It is admissible exactly when its range is at most $\eta$. The range is convex in $b$, which gives an interval. For (2), $0\in\mathcal B$ iff $\mathrm{range}(x)\le\eta$. For the width, $\mathrm{range}(x-bs)\ge|b-\beta|\,\mathrm{range}(s)-\mathrm{range}(\ln g)$. ∎

| Design, 20 years, true response .3 | Restriction pipeline range | Growth fixed | Moves up to 10% | Up to 20% |
|---|---:|---:|---:|---:|
| Constant, years 8 to 20 | .01 | .3 | −8.0 to 8.6 | −16 to 17 |
| Ended or imposed after 10 years | .66 | .3 | .15 to .45 | −.01 to .61 |

Percentages are log changes. A constant restriction with a settled pipeline is useless as soon as growth can move at all. This holds for perfect capability data.

## Statement 2 (Proposition 8, first part): imprecise restriction

Compare two settled episodes. Let the log-odds gap lie in $[\ell,h]$, the stronger restriction in $[a_1,a_2]$, the weaker in $[b_1,b_2]$ with $a_1>b_2$, and let $\ln(g/\delta)$ differ by at most $\eta$. If $\ell>\eta$, then
$$\frac{\ell-\eta}{a_2-b_1}\le\beta\le\frac{h+\eta}{a_1-b_2},$$
and both ends are attained.

**The sign needs only the order of the two restrictions, not their size.** If the intervals overlap, nothing is revealed.

## Statement 3 (Proposition 8, second part): an index without units

Suppose only $y=\varphi(r)$ is seen, with $\varphi$ increasing but unknown and the same in both episodes. Let $g/\delta$ be unchanged and both episodes settled.

- The sign of $\beta$ equals the sign of $y_a-y_b$ when $u_a>u_b$.
- The size is not restricted at all: every response of that sign fits some $\varphi$.

If $\ln(g/\delta)$ may move by any positive amount, not even the sign is revealed, because an unscaled gap cannot be compared with $\eta$.

*Proof.* Rest capability rises in $\beta u$. For any response of the right sign the two rest levels are ordered correctly, and some increasing $\varphi$ maps them to $y_a,y_b$. ∎

## Statement 4 (Proposition 9): policy that reacts to capability

This is the most likely case in practice. Let the actor follow its own rule $u=R(r)$ with $R'<0$: it restricts less as the target lacks less. Suppose targets, or dates, differ only in $\ln(g/\delta)$ and are observed at rest.

**(a)** All observations lie on the curve $u=R(r)$. They are the same for every $\beta$ that generates the same range of $r$. The data trace the *actor's rule*. They contain nothing about the response.

**(b)** The slope of log-odds on restriction is $1/[R'(r)\,r(1-r)]<0$. For the rule without complementarity, $R=a(1-r)/k$, it is
$$-\frac{k}{a\,r(1-r)}\le-\frac{4k}{a}.$$

**(c)** If the actor's own motive also varies, independently of $\ln(g/\delta)$, then to first order the regression slope is a weighted average of $\beta$ and the slope in (b). It is therefore **below $\beta$**.

*Proof.* (a) Each observation satisfies $u=R(r)$ and $\ln\frac r{1-r}=\ln(g/\delta)+\beta u$. For another response $b$, the values $\ln(g/\delta)+(\beta-b)u$ give the same pairs. (b) Differentiate. (c) Linearize: $x=\varepsilon+\beta u$ and $u=\nu-cx$ with $c>0$ and $\varepsilon,\nu$ independent. Then $u=(\nu-c\varepsilon)/(1+c\beta)$, and the slope is $\beta+\mathrm{cov}(\varepsilon,u)/\mathrm{var}(u)=\beta-c(1+c\beta)\sigma_\varepsilon^2/(\sigma_\nu^2+c^2\sigma_\varepsilon^2)$ for $1+c\beta>0$. This equals $w\beta+(1-w)(-1/c)$ with $w=\sigma_\nu^2/(\sigma_\nu^2+c^2\sigma_\varepsilon^2)$. ∎

| Exact zero-response equilibrium, true response 0 | Naive slope |
|---|---:|
| Target's growth rises or falls by up to a factor of two | −4.9 to −5.6 |
| The actor's own motive changes | 0 |
| Both, 4,000 simulated targets | −2.2 |
| Both, true response .3 | −2.3 |

**Consequences.**

- Inside the model, at hypothetical parameters, the bias is about seven times the largest response in the registered range and has the opposite sign to adaptation. It is not an estimate of a bias in real data.
- "Restrictions were eased where capability grew" is what a model *without* adaptation predicts.
- Under the assumptions of (c), a naive slope is a lower bound. A clearly positive one would be evidence for adaptation. A negative one says nothing.
- The bound can fail if the actor restricts more when the target is stronger, or if shocks to motive and growth are related. A technology race could do both.

## Trade is not capability

What is seen is usually $X(t)=D(t)\,u(t)\,(1-r(t))$ or sales, with unknown demand $D$. For any alternative response $b$, the demand path $D\,(1-r_\beta)/(1-r_b)$ gives identical trade. To reveal the sign from two settled episodes, demand and restriction together must be known to within $|\ln(1-r_a)-\ln(1-r_b)|$, which is at most $|\beta||u_a-u_b|$. At a response of .3 and full removal of a .66 restriction this is 12 log points. ASML's sales in China fell by 31 to 43 log points between the first halves of 2025 and 2026, for reasons that are not known. The recorded [origin treatments](adaptation_signal_review.md) alone move the magnet share by 14 points.

## Designs that survive drift

The table gives the largest noise in a yearly 0–1 capability reading at which a true response of ±.7 is 1.96 standard errors from zero. The worse sign is shown. Unknown are the response, growth, depreciation, starting capability and the drift. It is a local calculation with independent noise.

| 20 years | No drift | Linear drift | Quadratic drift | Quadratic drift, with comparison target |
|---|---:|---:|---:|---:|
| Constant from a standing start | .007 | .003 | .001 | .002 |
| Halved after 10 years | .024 | .002 | .001 | .008 |
| Imposed after 10 years | .024 | .005 | .002 | .010 |
| Off for years 7 to 14 | .030 | .006 | **.005** | .014 |
| Ended after 10 years | .041 | .003 | .002 | **.015** |

- **The earlier advice needs a caveat.** The second and third iterations found that ending a restriction is the most informative event. That holds only if nothing else drifts. With a linear drift its precision requirement tightens by a factor of twelve.
- **A comparison target restores most of it.** This is an unrestricted target with its own level and depreciation that shares the drift.
- **Without a comparison, switch twice.** Off and on again separates the response from smooth trends better than a single change.

[Figure](../outputs/scenario/response_design/designs.pdf)

## Audit of the earlier result

| Assumption in the third iteration | Needed? | Without it |
|---|---|---|
| Both episodes settled | For the log-odds formula only | Statement 1 uses the path |
| $\ln(g/\delta)$ differs by at most $\eta$ | Yes, or a comparison target | Nothing is revealed |
| Restriction intensity known | Only the order, for the sign | Statement 2 |
| Capability on a known scale | Not for the sign if $\eta=0$. Yes otherwise | Statement 3 |
| Restriction varies for outside reasons | **Yes. It was not stated** | Statement 4: biased toward no adaptation |
| Independent reading errors | For the noise table only | An error common to both episodes cancels at rest only on the log-odds scale |
| Pipeline speed known | For paths | Free speed adds one unknown. It was not studied |

## Minimum data for a real test

1. **An outside reason for a change in restriction.** Examples of the type needed: a rule change driven by a third country, a court ruling, or an administrative date that applies to all targets regardless of capability.
2. **At least one comparable target or product** that the change does not touch and that shares supply shocks.
3. **Capability in physical terms** with a stable denominator: qualified domestic output divided by qualified use, for one grade or one process step.
4. **Yearly readings from about five years before to ten years after,** accurate to about 1 point out of 100. Quarterly readings with just under twice the noise are about equivalent.
5. **Demand for the same product,** if trade must stand in for capability.

The project has none of these for either channel. The [identification map](identification_map_review.md) lists what each source does support.
