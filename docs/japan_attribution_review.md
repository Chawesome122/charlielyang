# How much of the recorded Japanese flow could be something else?

**Finding.** China's recorded share of U.S. sintered magnet imports fell 2.1 points from August–December 2024 to August–December 2025. If 62 t of the 194 t recorded as Japanese were Chinese-made, it did not fall. The fall is certain only if more than **132.1 t** of that flow is matched to direct entries that were not Chinese-made. No public record makes such a match, so **the fall in share is not established.**

**Corrected on December 23, 2026.** An independent AI referee found that an earlier version used a lower bound as an upper one. Japan's direct exports give the *most* that could have come directly. What remains is therefore the *least* that came some other way. The earlier text read that remainder as the most, and concluded that the fall "stands" if direct shipments were almost all sintered magnets. That does not follow, because a direct export need not be a matched entry.

[Code](../src/weaponized/rare_earths/japan_attribution.py) · [Run](../scripts/run_japan_attribution.py) · [Outputs](../outputs/empirical/japan_attribution) · [Figure](../outputs/empirical/japan_attribution/japan_attribution.pdf) · [Earlier match](japan_exports_review.md)

## What each number measures

| | U.S. line 8505.11.0070 | U.S. heading 8505.11 | Japan's heading 8505.11 |
|---|---|---|---|
| Product | Sintered neodymium magnets | All permanent magnets of metal | All permanent magnets of metal |
| Country means | Origin | Origin | Final destination |
| Place of dispatch | Not reported here | Not reported here | Not applicable |
| Value | Customs value | Customs value | Free on board |
| Mass | Recorded | Partly estimated by the UN | Recorded |
| Month | Entry | Entry | Export |

Japan's customs describe the country of export as the ["final destination"](https://www.customs.go.jp/toukei/sankou/howto/gaiyou_e.htm). This matters. Magnets declared in Japan as bound for the United States count as exports to the United States even if they stop elsewhere. A Japanese-made magnet missing from that record must have left with another declared destination, left in another period, or gone unrecorded. The page was retrieved on 23 December 2026 and its first publication date is unknown.

## Bounds in the right direction

Let $J=193.8$ t be the recorded Japanese flow and $m=61.7$ t the Chinese-made part that cancels the fall. Let $D$ be the mass matched to direct entries that were not Chinese-made. The Chinese-made part then lies between 0 and $J-D$. The fall is certain exactly when $J-D<m$, that is $D>132.13$ t.

| Matched direct mass $D$, no lag | Chinese-made part, t | China's share after (91.3% before) | Is the fall certain? |
|---|---:|---:|---|
| Nothing | 0 to 193.8 | 89.2% to 95.8% | No |
| All that the earlier product mix allows, 75.7 t | 0 to 118.2 | 89.2% to 93.2% | No |
| 130 t | 0 to 63.8 | 89.2% to 91.4% | No |
| Every kilogram Japan shipped directly, 157.5 t | 0 to 36.3 | 89.2% to 90.4% | Yes, under that assumption |

- **What Japan's records do bound.** At most 157, 176 or 182 t could have come directly at one common lag of zero, one or two months. So at least 36, 18 or 12 t came otherwise *if every lot took the same time*. [Mixed shipping times remove even that](japan_exports_review.md#mixed-shipping-times).
- **What is necessary.** To secure the fall, at least 84%, 75% or 73% of direct shipments had to be sintered neodymium. This is necessary and not sufficient. A year earlier the figure was at most 51.2% on the same shipping rule, and at most 62% in any six months before the step (corrected December 26, 2026, from 48% without shipping time). At that mix, direct shipments could not have secured the fall at any of these lags.
- **What would help.** An upper bound on the Chinese-made part needs entry data that show dispatch and maker. Export totals can never give one.

## The 71% threshold against its denominators

The earlier note gave 71% and 64% as shares of the *added* flow. Other denominators are equally legitimate and differ widely.

| Chinese-made fraction that cancels the decline | January–July, 2024 to 2026 | August–December, 2024 to 2025 |
|---|---:|---:|
| Of the added Japanese flow | 71% | 64% |
| Of all flow recorded as Japanese in the later year | 55% | 32% |
| Of the Japanese flow in *both* years, at the same rate | 69% | 77% |

Earlier versions also divided by the flow "missing" from direct records. Those rows are withdrawn, because that flow is a lower bound.

**One result does not depend on Japan at all.** From January–July 2024 to 2026 recorded Chinese mass fell by 457 t, from 3,477 to 3,020 t. Adding every kilogram recorded as Japanese in 2026 (364 t) would not restore it. So the fall in Chinese *tonnage* survives any reattribution of Japan's flow, while the fall in China's *share* does not. In August–December Chinese mass rose by 328 t.

## What the flow could be

| Category | What the records allow |
|---|---|
| Made in Japan and shipped directly | At most 157–182 t of 194 t at one common lag, and all of it with mixed lags. No minimum |
| Made in Japan from Chinese feed | Any part of the above. Japan's imports of rare-earth metal were 66% Chinese by mass in 2025. A melt or alloy cannot be traced |
| Made in Japan and dispatched from a third country | Any part, if displacement, existing trade or unread countries are allowed |
| Made elsewhere, recorded as Japanese | Between none and all. No record tests it |
| Different coding, timing or reporting thresholds | Possible for any part |
| Unidentified | The whole split between these categories |

These records do not show misdeclaration, a particular route or a particular plant.

## Smallest extract that would settle it

For entries under 8505.11.0070 with Japanese origin, August to December 2024 and 2025: month, **country of export**, declared manufacturer, kilograms and pieces. Country of export alone would replace the direct bound with a measurement. The manufacturer field would separate Japanese from Chinese manufacture. Neither field would reveal the alloy's origin, which needs mill certificates by lot.

Public tables cannot substitute. The U.S. line has no dispatch country, and Japan's code has no sintered neodymium line.

## Limits

- August–December was chosen after the U.S. step was seen. It was not registered.
- China, Vietnam and Taiwan had no matched monthly record when this was written.
- "Fall in share" is by mass. No range here is a confidence interval.
