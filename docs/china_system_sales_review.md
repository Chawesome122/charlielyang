# ASML system sales shipped to China: full series and relative retention

**Finding.** Total net system sales shipped to China fell by EUR 1,345 to 1,473 million between 2024Q2 and 2026Q2. The path was not a steady decline. 2025Q4 reached EUR 2,692 to 2,768 million, close enough to 2024Q3 (EUR 2,755 to 2,815 million) that rounding leaves the peak undetermined. Only sales in the first half of 2026 fell back below EUR 1.25 billion a quarter.

[Code](../src/weaponized/semiconductors/china_sales.py) · [Run](../scripts/run_china_system_sales.py) · [Outputs](../outputs/empirical/china_system_sales) · [Tests](../tests/test_iteration_measurements.py)

## Two definitions, reported side by side

Total China system sales equal the ship-to share times net system sales. The only uncertainty is rounding: half a point on the share and half a display unit on sales. The narrower ArFi and EUV intersection published earlier adds an unreported overlap between two margins, so it is far wider. The broad series covers all tools, including dry and older systems. It cannot stand in for controlled tools, installed access, domestic capability, adaptation or a policy effect.

| Quarter | China system sales, EUR million | Quarter | China system sales, EUR million |
|---|---:|---|---:|
| 2022Q4 | 404–451 | 2025Q1 | 1,521–1,579 |
| 2023Q1 | 401–454 | 2025Q2 | 1,483–1,539 |
| 2023Q3 | 2,415–2,469 | 2025Q3 | 2,305–2,361 |
| 2024Q1 | 1,923–1,963 | 2025Q4 | 2,692–2,768 |
| 2024Q2 | 2,309–2,357 | 2026Q1 | 1,156–1,238 |
| 2024Q3 | 2,755–2,815 | 2026Q2 | 884–964 |
| 2024Q4 | 1,886–1,957 | | |

All 18 quarters are in `quarterly_intervals.csv`. The common sales label begins in 2022Q4.

## Which comparisons resolve

| Comparison (up / down / unresolved) | Total | Intersection |
|---|---:|---:|
| All 105 common-label pairs | 55 / 45 / 5 | 30 / 14 / 61 |
| 11 same-quarter, one year | 5 / 6 / 0 | 2 / 0 / 9 |
| 7 same-quarter, two years | 4 / 3 / 0 | 2 / 2 / 3 |
| 14 baselines ending 2026Q2 | 2 / 12 / 0 | |
| 12 baselines ending 2025Q4 | 11 / 0 / 1 | |

The endpoint decides the sign. Ending in 2026Q2, sales are lower than in 12 of 14 earlier quarters but still above 2022Q4 and 2023Q1. Ending in 2025Q4, they are higher than in 11 of 12. Rolling four-quarter totals fall year on year in each of the five windows ending 2025Q2 to 2026Q2. The latest is EUR 7,037 to 7,332 million against EUR 7,645 to 7,890 million. The intersection resolves none of the seven most recent year-on-year rolling comparisons.

Issuer annual China net sales, which include installed-base revenue, exceed the corresponding quarterly system-sales sums in 2023, 2024 and 2025.

## Relative retention against Chinese magnet imports

Each series is divided by its own baseline. The two are never added. "Equipment lower" means China system sales retained less of their baseline than recorded imports of Chinese magnets did.

| Eight same-quarter pairs, ±.5 point | Equipment lower | Magnets lower | Unresolved |
|---|---:|---:|---:|
| Total, each source's own calendar | 7 | 1 | 0 |
| Total, dates matched, daily cap 1×, 2× or 4× | 7 | 1 | 0 |
| Total, dates matched, cap 8× | 4 | 1 | 3 |
| Total, dates matched, no cap | 1 | 0 | 7 |
| Total, own calendar, ±2 points | 5 | 1 | 2 |
| Intersection, own calendar | 2 | 0 | 6 |
| Intersection, no cap, or any calendar at ±2 points | 0 | 0 | 8 |

**Where the ordering survives.** For 2024Q2 to 2026Q2 the total retained 37.5 to 41.8%. It stays below the magnet ratio under unrestricted dates and up to 3.47 points of common error on each printed share. Calendar 2024 against the four quarters ending 2026Q2 also survives any dates (.774 to .826 against .892 to 1.038).

**Where it fails.** The order reverses for 2024Q4 to 2025Q4, when equipment sales rose to 1.38 to 1.47 times baseline and magnets to 1.14. Different-quarter pairs split 20 to 15. The intersection fails for 2024Q2 to 2026Q2 with unrestricted dates even at zero share error, and its four-quarter totals never resolve.

A daily cap is an assumption about arrival timing. The data do not supply it. Equal growth in the unmeasured loss per unit is also assumed throughout.
