# Can observed leverage loss reveal adaptation?

**Finding.** Not from a single episode. In the exact equilibria most leverage loss can come from capability growth that would have happened anyway. The part due to adaptation is, over two years, smaller than the documented ambiguity in the magnet records. Identifying adaptation needs a measured change in restriction intensity, together with depreciation and capability levels.

[Code](../src/weaponized/game/adaptation_identification.py) · [Run](../scripts/run_adaptation_signal.py) · [Outputs](../outputs/scenario/adaptation_signal) · [Figure](../outputs/scenario/adaptation_signal/adaptation_signal.pdf)

The game side is hypothetical, and the paths are ordinary numerical integrations of certified policies. The measured side uses archived customs and issuer records. Only retained shares are compared.

## Erosion is not evidence of adaptation

Leverage retained is an actor's restriction times the target's remaining vulnerability, relative to its own starting value.

| U.S. leverage retained | 2 years | 10 years | 40 years |
|---|---:|---:|---:|
| **Start with low capability (.25)** | | | |
| Response −.7 | .763 | .514 | .410 |
| Response 0 | .719 | .359 | .286 |
| Response +.7 | .667 | .256 | .220 |
| **Start at the unrestricted rest point** | | | |
| Response −.7 | 1.038 | 1.278 | |
| Response 0 | 1 | 1 | |
| Response +.7 | .958 | .788 | |

From the low start leverage erodes even when restriction *slows* the target. At a response of .7, adaptation explains 16% of the two-year loss and 8% of the 40-year loss. From the rest point it explains all of it. The same response supports either conclusion, depending on where capability starts. A universal claim that restrictions erode their own leverage is therefore not a property of this model.

## One settled outside intensity cannot identify the response

**Proposition.** Let the action be constant at $v$, set from outside, with a settled pipeline and unknown growth $g$. Capability then depends on $(g,\beta)$ only through $ge^{\beta v}$. For every alternative $\beta'$ the growth rate $g'=ge^{(\beta-\beta')v}$ gives exactly the same path.

At $v=.66$, a response of .7 with growth .12 is indistinguishable from no response with growth .190, and from −.7 with growth .302. A longer series does not help. A constant action whose pipeline is still filling does help, because $s$ then varies.

**What would identify it.** Capability observed at two known intensities, with growth and depreciation unchanged between them, gives total rates $\lambda_1,\lambda_2$ and

$$\beta=\frac{\ln\dfrac{\lambda_1-\delta}{\lambda_2-\delta}}{v_1-v_2}.$$

This needs capability in levels. A retained share alone identifies $\lambda$ and $\delta/[\lambda(1-r_0)]$, which leaves $\delta$ and $r_0$ mixed.

## The signal is small beside the measurement ambiguity

| Quantity | Points of retained share |
|---|---:|
| Two-year effect of a response of +.7 or −.7, U.S. | −5.2 or +4.4 |
| China's magnet share retained, 2024 to 2026: change from the treatment of two German records | 5.9 |
| Same, all six registered origin treatments (.879 to 1.020) | 14.0 |
| ASML China sales retained, 2024Q2 to 2026Q2, display rounding (.375 to .418) | 4.2 |
| Equipment China sales retained, ASML against Tokyo Electron (.375–.418 against .804–.805) | 38.6 to 43.0 |

Even with a perfect mapping from these flows to vulnerability, the choice of how to treat two customs records would matter as much as the whole assumed adaptation effect. The six treatments are sensitivities and not a confidence interval. No such mapping is available, so this is a favorable case for the data.

## What each observation can discipline

| Model object | Status | Best available evidence |
|---|---|---|
| Direct trade in the two channels | **Measured** | U.S. magnet imports by origin and month |
| ASML system sales shipped to China | **Partially identified** | Quarterly intervals from rounded shares |
| Tokyo Electron net sales in China | **Measured** in yen, to one display unit | Includes parts and services |
| Fraction of Japan's added flow made in China | **Unidentified** | A fraction of 71% would cancel the two-year decline in China's share |
| Feasible non-Chinese heavy feed for Japan's added flow | **Partially identified** | Depends on grade and stock. In 2026 Q1 grade UH needs slightly more than all of Lynas's combined Dy and Tb |
| Speed of new supply | **Administrative only** | Australian reported completion. Physical commissioning is unobserved |
| Capability levels $r_1,r_2$ | **Unidentified** | No qualified national denominator in either channel |
| Restriction intensity $u_1,u_2$ | **Unidentified** | Rules and dates are coded. A scale is not |
| Response $\beta$, growth $g$, depreciation $\delta$ | **Unidentified**, and confounded as shown above | Two known intensities needed |
| Payoffs $a,d,k,h,b,q$, discounting | **Scenario choices** | None |

The data therefore do not select a sign for $\beta$. All twelve national forecast cells stay unestimated.
