# How much of the recorded Japanese flow could be something else?

**Finding.** China's recorded share of U.S. sintered magnet imports fell 2.1 points from August–December 2024 to August–December 2025. To cancel that, 62 t of the 194 t recorded as Japanese would have to be Chinese-made. If Japan's direct shipments to the U.S. were almost all sintered neodymium magnets, the flow missing from its records is too small for this and the decline stands. If they kept the earlier product mix, the missing flow is large enough. **Japan publishes no such split, so the decline is not established.**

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

## Bounds, from fewest to most assumptions

August–December 2025, in tonnes, at shipping lags of zero, one and two months.

| Step | Result | What it assumes |
|---|---|---|
| 1. Chinese-made mass that would cancel the share decline | **62** | Only that total recorded mass is right and the 2024 split is right |
| 2. Recorded as Japanese, yet more than Japan shipped directly under the whole heading | **at least 36, 18, 12** | Matching months and complete Japanese reporting |
| 3. The same, if direct shipments kept at most the earlier share of sintered magnets (47–48%) | **at least 118, 110, 108** | Also an unchanged product mix, which is not observed |
| 4. Part of step 3 that other countries' rising exports could carry | at most 101, 110, 96 | Also no displacement, and files released by the cutoff |

**Where the sign turns.** If no direct shipment was Chinese-made, the decline can vanish only if fewer than 84%, 75% or 73% of Japan's direct shipments were sintered neodymium magnets. A year earlier the figure was at most 48%. At that mix, 52–57% of the missing flow would have to be Chinese-made.

**Without the assumption about direct shipments** nothing in step 2 or 3 limits the Chinese-made part, because Japan's exports can include goods made elsewhere.

## The 71% threshold against its denominators

The earlier note gave 71% and 64% as shares of the *added* flow. Other denominators are equally legitimate and differ widely.

| Chinese-made fraction that cancels the decline | January–July, 2024 to 2026 | August–December, 2024 to 2025 |
|---|---:|---:|
| Of the added Japanese flow | 71% | 64% |
| Of all flow recorded as Japanese in the later year | 55% | 32% |
| Of the Japanese flow in *both* years, at the same rate | 69% | 77% |
| Of the flow missing from direct records, at the earlier mix | 63%\* | 52–57% |
| Of the smallest possible missing flow | above 100%\* | above 100% |

\* Uses Japanese files released after the cutoff. Sensitivity only, and it supports no claim.

**One result does not depend on Japan at all.** From January–July 2024 to 2026 recorded Chinese mass fell by 457 t, from 3,477 to 3,020 t. Adding every kilogram recorded as Japanese in 2026 (364 t) would not restore it. So the fall in Chinese *tonnage* survives any reattribution of Japan's flow, while the fall in China's *share* does not. In August–December Chinese mass rose by 328 t.

## What the flow could be

| Category | What the records allow |
|---|---|
| Made in Japan and shipped directly | At most 157–182 t of 194 t. No minimum |
| Made in Japan from Chinese feed | Any part of the above. Japan's imports of rare-earth metal were 66% Chinese by mass in 2025. A melt or alloy cannot be traced |
| Made in Japan and dispatched from a third country | Possible for all the missing flow if displacement or unread countries are allowed |
| Made elsewhere, recorded as Japanese | Between none and all. No record tests it |
| Different coding, timing or reporting thresholds | Possible for any part of the missing flow |
| Unidentified | The whole split between these categories |

These records do not show misdeclaration, a particular route or a particular plant.

## Smallest extract that would settle it

For entries under 8505.11.0070 with Japanese origin, August to December 2024 and 2025: month, **country of export**, declared manufacturer, kilograms and pieces. Country of export alone would replace steps 2 to 4 with a measurement. The manufacturer field would separate Japanese from Chinese manufacture. Neither field would reveal the alloy's origin, which needs mill certificates by lot.

Public tables cannot substitute. The U.S. line has no dispatch country, and Japan's code has no sintered neodymium line.

## Limits

- August–December was chosen after the U.S. step was seen. It was not registered.
- China, Vietnam and Taiwan had no matched monthly record when this was written.
- "Fall in share" is by mass. No range here is a confidence interval.
