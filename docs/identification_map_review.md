# What the evidence can say about self-eroding leverage

**Finding.** The measured margins show that trade moved. They do not show that adaptation moved it. Three results hold across the ambiguities we could test:

1. Chinese magnet *tonnage* entering the U.S. fell from January–July 2024 to 2026, whatever is assumed about Japan. China's *share* may not have fallen.
2. ASML kept less of its China sales than each peer in every 2026 comparison. How much of its fall is common to the industry is not identified.
3. Printed Australian start years overstate reported completion by a factor of three to four.

None of them identifies the sign of the response. All twelve national forecast cells stay empty.

[Run](../scripts/run_identification_map.py) · [Map](../outputs/empirical/identification_map/identification_map.csv) · [Supplier factors](../outputs/empirical/identification_map/supplier_factor_bounds.csv) · [Theory](leverage_erosion_theorem.md) · [Bridge](empirical_strategic_bridge.md)

## Why falling trade is not evidence of adaptation

The [erosion theorem](leverage_erosion_theorem.md) splits leverage loss into catch-up, adaptation and the actor's own withdrawal. A trade series adds a fourth unknown, demand. Each can produce the same fall. In the certified equilibria catch-up and withdrawal are the two larger parts, so reading a decline as adaptation would usually be wrong even if this model were true.

## Map

| Measured or needed | Status | What it can inform | What would close the gap |
|---|---|---|---|
| China's recorded share of U.S. sintered magnets, .913 to .892 | Measured by customs origin | Direct recorded trade. Not Chinese manufacture: [62 t of Chinese-made flow under the Japanese label](japan_attribution_review.md) cancels the change | Country of export and manufacturer for Japanese-origin entries |
| Chinese magnet tonnage, −457 t | Measured | Direct tonnage fell. Not why | Licence decisions, U.S. demand and stocks by grade |
| ASML's retention relative to each peer, .58 to .77 | Measured from issuer sales | The suppliers did not change in one proportion | Sales by tool type and licence status, and a measured demand factor |
| Australian projects due by 2025: 14 of 54 completed, 26% to 33% | Administrative | Timing of replacement supply | Dated first production and qualified output |
| China's imports of chip-making machines, +3% in 2025, U.S. origin −35% | Measured by customs origin | Recorded value of the whole heading did not fall. Not access to restricted tools, since the heading mixes generations and used machines. Not who [controls the added Malaysian supply](equipment_trade_review.md) | Manufacturer and controlled status by entry |
| Capability $r$ | **Unidentified** | – | Qualified output over eligible demand, fixed definition |
| Restriction intensity $u$ | **Unidentified** | Rule dates only | Applications, denials and shipped quantities |
| Response $\beta$ | **Unidentified** | Nothing about its sign | Capability at two settled intensities, read to within .052 for a response of .7 |
| Growth, depreciation, pipeline speed | **Unidentified** | – | Paths before a restriction and after one ends |
| Payoffs and discounting | **Assumed** | – | No public source |

## What comparing suppliers can and cannot show

**Corrected on December 23, 2026.** An earlier version said that a common shock does not explain ASML. That is not what the numbers show.

Write each supplier's retained China sales as $R_i=G\,A_i$, where $G$ is common to all and $A_i$ is its own. Dividing two suppliers removes $G$ and gives $A_{ASML}/A_i=R_{ASML}/R_i$. The level of $G$ stays free. Two extreme readings fit the same data exactly.

| Reading of the first-half comparison | Common factor $G$ | ASML's own factor | Peers' own factors |
|---|---:|---:|---:|
| Nothing is common | 1 | .65–.73 | .95 to 1.13 |
| **ASML's whole fall is common** | .65–.73 | 1 | 1.29 to 1.72 |

In the second reading all peers had offsetting gains, for example from product mix, order timing or older tools. Nothing here rules that out. What the panel does reject is that all suppliers changed in the *same* proportion.

| ASML's retention divided by the peer's | Applied Materials | Lam Research | KLA | Tokyo Electron |
|---|---:|---:|---:|---:|
| 2026H1 to 2025H1 (registered) | .62–.69 | .58–.65 | .64–.72 | .69–.77 |
| 2026H1 to 2025H2 (registered) | missing | .44–.49 | .50–.56 | .41–.46 |
| 2026Q1 to 2025Q1 (exploratory) | .62–.69 | .54–.60 | .70–.78 | .86–.96 |
| 2026Q2 to 2025Q2 (exploratory) | .58–.66 | .61–.69 | .58–.65 | .55–.62 |

All 17 ratios in the five 2026 comparisons are below one. With a full unit of error in every printed figure, 16 still are and the first-quarter ratio to Tokyo Electron reaches 1.01. In 2025H2 against 2024H2 the ratios fall on both sides of one.

**No licensing effect follows.** Demand that differs by supplier, order timing, product mix, services, currency and fiscal dates are all possible. Neither $G$ nor the intensity of a restriction is identified.

## Schedules

| Printed start year in the 2024 roster | Projects | Reported Completed a year later | Unlinked | Share, any outcome for unlinked |
|---|---:|---:|---:|---:|
| 2024 or earlier | 8 | 3 | 1 | 38% to 50% |
| 2025 | 46 | 11 | 3 | 24% to 30% |
| 2026 | 54 | 1 | 6 | 2% to 13% |
| 2027 or later | 70 | 0 | 6 | 0% to 9% |
| No exact year | 208 | 4 | 23 | 2% to 13% |

The 2025 snapshot is dated 31 October, so projects due in the last two months of 2025 had not run out of time. Any supply path built from printed years should be read as an upper bound on timing. [Details and calibration](australian_calibration_review.md)

## What this does to the paper's claim

"Restrictions erode the leverage they rely on" is too strong in both directions. In theory erosion needs a target that starts below its rest point or adapts, and it can coexist with higher value for the restrictor. In the data the clearest movements are in tonnage and in relative sales between suppliers, and neither is tied to a capability. The defensible claim is conditional: **if** adaptation is present, its long-run effect is computable and modest beside catch-up and withdrawal, and current public data cannot tell whether it is present.
