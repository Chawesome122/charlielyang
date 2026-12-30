# Do Japan's export records show its added magnet sales to the United States?

**Finding.** No. U.S. records of Japanese-origin sintered magnets doubled from August–December 2024 to August–December 2025. Japan's reported exports to the United States, under a broader heading, fell 22% by mass and 13% by value. The two records move in opposite directions. **That does not rule out direct shipment.** If lots took one or two months in different proportions, Japan's direct exports were large enough to cover the whole U.S. line.

[Code](../src/weaponized/rare_earths/japan_exports.py) · [Run](../scripts/run_japan_exports.py) · [Outputs](../outputs/empirical/japan_exports) · [What the added pieces look like](japan_mechanism_review.md)

## Records compared

| August to December | 2024 | 2025 | Change |
|---|---:|---:|---:|
| U.S. imports of Japanese origin, sintered neodymium line 8505.11.0070 (t) | 96.9 | 193.8 | +100% |
| U.S. imports of Japanese origin, heading 8505.11 (t) | 156.2 | 285.1 | +83% |
| Japan's exports to the United States, heading 8505.11 (t) | 201.7 | 157.5 | −22% |
| Japan's exports to Canada and Mexico, heading 8505.11 (t) | 35.3 | 102.3 | +190% |
| U.S. line, customs value (USD million) | 4.83 | 9.06 | +88% |
| U.S. heading, customs value (USD million) | 7.61 | 12.69 | +67% |
| Japan's exports to the United States, free on board (USD million) | 9.91 | 8.60 | −13% |

U.S. figures are general imports by country of origin. Japanese figures are exports by destination. Japan's 2024, 2025 and 2026 tariff schedules have one export code for 8505.11, with no separate line for sintered neodymium. The Japanese total is therefore an upper scope for the U.S. line.

## What the gap shows and does not show

- **Direct exports under the wider heading fell** while the narrower U.S. line rose by 96.9 t. This is a recorded fact about two different scopes.
- **One common shipping time cannot reconcile them.** At a lag of zero, one or two months for every lot, the 2025 line exceeds everything Japan shipped directly by 36.3, 17.7 and 12.0 t. An earlier version concluded that shipping time was ruled out. That was wrong.
- **Relabelling between U.S. lines inside 8505.11 is not enough.** The whole U.S. heading rose 67% by value, which does not depend on estimated weights.
- **North American routing with one common lag** leaves the U.S. heading larger by 21.9 to 25.4 t. With mixed lags it leaves nothing.

## Mixed shipping times

An independent AI referee supplied two counterexamples. We rebuilt them with our own exact program, which reproduces both. [Code](../src/weaponized/rare_earths/lag_allocation.py) · [Run](../scripts/run_lag_allocation.py) · [Allocations](../outputs/empirical/lag_allocation/allocations.csv)

**Rules.** Let $f_{rsdk}\ge0$ be the mass that left Japan in month $s$ on route $r$ and arrived in month $d$ in line $k$. Allowed lags satisfy $\ell_{\min}\le d-s\le\ell_{\max}$. No exports are used twice: $\sum_{d,k}f_{rsdk}\le X_{rs}$. Every arrival is covered: $\sum_{r,s}f_{rsdk}=M_{dk}$. The route is direct, or first declared to Canada or Mexico.

**Mass only: the sintered line, direct exports, August to December 2025.**

| Arrived | Left two months earlier, kg | Left one month earlier, kg | U.S. line, kg |
|---|---:|---:|---:|
| August | 27,842 | 18,153 | 45,995 |
| September | 24,030 | 10,527 | 34,557 |
| October | 28,775 | 8,576 | 37,351 |
| November | 16,400 | 23,206 | 39,606 |
| December | 24,327 | 11,996 | 36,323 |
| **Total** | 121,374 | 72,458 | **193,832** |

No kilogram is used twice. The pattern needs at least 95% of June–November direct exports to have been sintered neodymium magnets, against at most 51.2% a year earlier on the same rule ([correction](attribution_windows_review.md#shipping-like-for-like)). With January 2026 added, direct exports fall short by at least 3 t. That is a demand on an unobserved product mix and not a contradiction.

**Mass only: the whole heading, every month of 2025.** With lags of one or two months, all arrivals can be covered. The sintered line then comes entirely from direct exports. The rest needs at least 92.9 t first declared to Canada or Mexico.

**Mass and value together.** Here free-on-board and customs values are treated as equal, and every lot must have a unit value inside a stated range.

| Shipping times | USD 10–175 per kg | USD 20–100 per kg |
|---|---|---|
| Both routes one or two months | Infeasible | Infeasible |
| Direct one or two, onward two | Infeasible | Infeasible |
| Direct zero to two, onward one or two | **Feasible** | Infeasible |

Each "infeasible" now has an exact certificate, which the referee's numerical run did not claim. The verdicts hold for August–December and for the full year. They rest on equal valuation rules and on estimated weights. In August 2024 the estimated weight of the whole heading is 14.8 t *below* the recorded weight of its sintered line, so those weights are not reliable enough to reject anything.

**What this means.** Totals can neither establish nor exclude direct shipment, onward shipment or mislabelling. A feasible allocation is an example of arithmetic and not a route. Stocks held before the window, resale and displacement are not modelled.

## Could it have come through a third country?

Every reporting country's exports to the United States under 8505.11 were read for the same months. The gap is the rise in imports of Japanese origin less the change in Japan's direct exports.

| Shipping lag | Gap | Net change, other countries | Only the countries that rose | Same, with files revised after the cutoff |
|---|---:|---:|---:|---:|
| None | 173 t / USD 6.4m | −252 t / −11.2m | 101 t / 3.6m | 123 t / 5.7m |
| One month | 156 t / 6.2m | −184 t / −11.0m | 111 t / 4.1m | 131 t / 5.5m |
| Two months | 152 t / 6.7m | −248 t / −12.4m | 96 t / 4.0m | 129 t / 6.5m |

These are gaps at one common lag. If no country displaced its own goods, and none already carried Japanese product in 2024, the rises elsewhere would not fill them. Canada's exports to the United States rose by 2 t while Japan's shipments to Canada and Mexico rose by 67 t.

- **Coverage.** Only 26 of 42, 26 of 43 and 27 of 43 countries have all five months in both years at the three lags. Others enter with the months they have.
- **What this assumes.** A country with flat or falling exports carried no added Japanese goods. It could have replaced its own sales with them, and totals cannot show that. Mexico's exports fell by 239 t, so there is room.
- **Who is missing.** China, Vietnam and Taiwan have no matched monthly record. They remain possible places of dispatch. No evidence here points to one of them. China's annual file for 2025 was read later: see [China's export records](china_exports_review.md).
- **Late files.** Malaysia, Germany, Türkiye, Bulgaria and Greece were revised after the cutoff. They appear only in the last column and support no claim.
- **Design.** This screen was added after the gap was found. Months are matched by calendar month in both years.

[Screen](../outputs/empirical/japan_exports/third_country_screen.csv) · [By country](../outputs/empirical/japan_exports/third_country_exports_to_us.csv)

## What it leaves open

Dispatch from a country without matched records, displacement inside another country's exports, different reporting rules, omitted small consignments, and inconsistent origin or product coding are all possible. The records do not separate these causes. **They do not show misdeclaration.**

By value the 2025 excess of the U.S. line over direct shipments is small: USD 0.02 to 0.46 million. The opposite directions of change carry the finding. U.S. heading weights are partly estimated by the United Nations. The U.S. line comes from the separate USITC export and its weights are not estimated by the United Nations.

## What it means for China's share

| China's mass share, sintered line | Before | After, as recorded | After, if Japan's added flow is Chinese-made | Break-even fraction of the added flow |
|---|---:|---:|---:|---:|
| January–July, 2024 to 2026 | 87.4% | 82.0% | 89.7% | 71% |
| August–December, 2024 to 2025 | 91.3% | 89.2% | 92.5% | 64% |

If the break-even fraction of the added flow were Chinese-made, the recorded decline would vanish. This is a bound on attribution, and no record shows Chinese manufacture. Both rows use only U.S. records.

## Upstream exposure

| Japan's imports, China's share of mass | 2024 | 2025 |
|---|---:|---:|
| Rare-earth metals and alloys, 2805.30 | 62.9% | 65.7% |
| Rare-earth compounds other than cerium, 2846.90 | 92.4% | 92.6% |
| Permanent magnets of metal, 8505.11 | 35.5% | 33.0% |

These broad headings limit gross availability. They do not trace any exported magnet. China's shares by value are lower: 34%, 87% and 24% in 2025.

## Vintage and choice of window

- The rules set before acquisition named January–July of 2024, 2025 and 2026 and lags of zero, one and two months. The United Nations last released Japan's 2026 files on 17 to 18 November 2026, after the 11 October cutoff. They are archived and tabulated with `released_by_cutoff = False`. **They support no claim.**
- August–December was chosen after seeing that the U.S. step began in August 2025. The Japanese and U.S. files for those months were last released by 1 May 2026.
- The bytes were retrieved on 22 December 2026. They are not certified as the bytes available earlier.
- Japan's March 2024 exports of 109.7 t are far above every other month. They fall outside the main window.

## What would settle it

1. U.S. import records by country of dispatch as well as origin.
2. The producing plant and melt origin declared for the added pieces.
3. Monthly exports to the United States from mainland China, Vietnam and Taiwan, by origin where recorded.
