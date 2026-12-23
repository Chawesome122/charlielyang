# What is behind Japan's added magnet shipments?

**Finding.** Japan's recorded gain is physical weight. The number of pieces did not rise. Published recipes show how much dysprosium it could have needed. Lynas output pooled over six months would cover moderate grades. **Quarter by quarter it does not cover grade UH without stock carried in,** and the element split, stocks, deliveries and recovery are unknown. The records cannot say whether non-Chinese material was used.

[Code](../src/weaponized/rare_earths/japan_mechanism.py) · [Run](../scripts/run_japan_mechanism.py) · [Outputs](../outputs/empirical/japan_mechanism) · [Import totals](magnet_diversification_review.md)

## Weight, not pieces

January to July U.S. imports from Japan under HTS 8505.11.0070 (sintered neodymium magnets) went from 80,365 kg in 2024 to 364,410 kg in 2026. In logs the change is exact:

| 2024 to 2026 | Log change |
|---|---:|
| Pieces | −.004 |
| Average weight per piece | +1.516 |
| **Mass** | **+1.512** |
| Price per kilogram | −.771 |
| **Customs value** | **+.740** |

Pieces fell in 2025 and recovered in 2026, so the zero is a comparison of two years and not a constant. Average weight rose from 12.8 g to 58.5 g. China's average fell from 18.4 g to 15.1 g over the same period.

The change arrives as a step. Every month from August 2025 is at or above 34.6 t. Before that only one month was, August 2024, at 36.6 t and USD 17/kg. The break month was chosen after looking at the series, so this is a description and not a test.

## Two readings of the new flow

Suppose a share of the 2024 flow continued unchanged and the rest is new.

| 2024 flow retained | New mass, t | New pieces | USD/kg | g per piece |
|---|---:|---:|---:|---:|
| None | 364.4 | 6.23 m | 42.6 | 58.5 |
| Half | 324.2 | 3.10 m | 36.5 | 104.5 |
| All | 284.0 | −.03 m | 28.6 | undefined |

China's 2026 average is USD 38.1/kg. The new Japanese flow is therefore priced near ordinary Chinese magnets, far below Japan's own USD 92/kg in 2024. The last row has slightly negative pieces, so full continuation with unchanged weights is impossible. Some of the 2024 product must have shrunk or changed.

The archived Lynas agreement sets a floor of USD 110/kg for NdPr. At published recipes that is USD 21 to 32 of NdPr per kilogram of magnet, before alloying, scrap and manufacture. If most of the 2024 flow continued, the new flow at about USD 29 to 33/kg leaves little or nothing above that cost for ordinary grades. This is weak evidence against floor-priced feed in that case. It fails if the old flow was replaced, if customs values are related-party prices, or if the material was bought earlier.

## Feed requirement by grade

**Corrected on December 23, 2026.** An independent AI referee showed that pooling the half year hid a shortfall in its first quarter. The agreement's 75% also covers *all* heavy rare-earth oxides together. It does not promise 75% of the dysprosium and terbium. Earlier text called 20.25 t of combined Dy and Tb "the Japan offer". That reading is withdrawn.

**What is assumed below.** The recipes are U.S. Department of Energy reference grades. All combined Dy and Tb counts as dysprosium, all of it serves U.S.-bound magnets, and nothing is lost. Each favors feasibility. "Three quarters" assumes that the contract share applies proportionally to Dy and Tb, which no document states. The agreement is dated March 10, 2026, so its use for the whole first quarter is also an assumption.

| Added flow over the same quarter of 2024 | 2025 Q3 | 2025 Q4 | 2026 Q1 | 2026 Q2 |
|---|---:|---:|---:|---:|
| Added mass, t | 45.8 | 58.4 | 108.8 | 135.4 |
| Dy oxide needed at SH, t | 2.2 | 2.8 | 5.2 | 6.5 |
| Dy oxide needed at UH, t | 3.4 | 4.4 | **8.1** | 10.1 |
| Dy oxide needed at EH or AH, t | 4.5–5.8 | 5.7–7.4 | **10.6–13.7** | 13.2–17.1 |
| Lynas Dy and Tb, ready for sale, t | 9 | 26 | 8 | 19 |
| Three quarters of it, t | 6.75 | 19.5 | 6 | 14.25 |

In 2026 Q1 grade UH needs more than three quarters of the output, and even slightly more than all of it. The pooled half year compares 18.2 t with 20.25 t and hides this.

**Stock needed at the start of 2026,** in tonnes of Dy oxide:

| Assumed grade | Same-quarter use, no loss | One quarter from oxide to import | One quarter and 80% recovery |
|---|---:|---:|---:|
| H, three quarters available | 0 | 3.5 | 4.4 |
| SH, three quarters available | 0 | 5.8 | 8.7 |
| UH, three quarters available | 2.1 | 12.2 | 16.8 |
| UH, all output available | .1 | 10.2 | 14.8 |
| EH or AH, three quarters available | 4.6–10.6 | 17.8–24.8 | 23.8–32.5 |

Such stock is not impossible. Lynas made 35 t in the second half of 2025. If all of the surplus had been kept for this use, no opening stock would be needed at UH from July 2025 with same-quarter use. Nobody reports whether it was. The lead time and the 80% are sensitivities and not measurements. [Balance](../outputs/empirical/japan_mechanism/quarterly_balance.csv) · [Stocks](../outputs/empirical/japan_mechanism/opening_stock.csv)

NdPr is not the constraint. The added January–June flow needs at most 87 t of NdPr oxide against 3,853 t from Lynas in the half year. Reported output is ready-for-sale oxide. It is not metal, alloy or magnets, and it is not qualified supply or a delivery to Japan.

## What stays unresolved

- **Japanese export records came later.** This review was written before they were available. They do not show the added flow as direct shipments: see [the export match](japan_exports_review.md). The feed calculation here therefore assumes a Japanese plant that those records do not confirm.
- **Upstream origin.** Japanese customs origin follows the last substantial processing. It says nothing about the alloy, metal or oxide.
- **Capacity and qualification.** No archived original gives Japanese magnet output, order books or U.S. buyer approvals.

The records that would bind China's indirect role are, in order: supplier mill certificates giving alloy origin by lot; Japanese imports of neodymium metal, alloy and dysprosium by origin; Japanese exports to the United States by month; and grade or coercivity by shipment. Even complete Japanese import records would bound the total only, since they cannot trace an exported lot.
