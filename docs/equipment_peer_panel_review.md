# Was ASML's fall in China shared by other equipment suppliers?

**Finding.** It depends on the measure, and both are reported.

- **Sales:** in the first half of 2026 ASML's China sales were 27% to 35% below the first half of 2025. Applied Materials, Lam Research and KLA rose and Tokyo Electron fell about 5%. The rule fixed before any peer value was read gives `asml_specific_decline`.
- **Share of own revenue:** China's share fell for **all five** firms.

Neither measure shows why. No licensing effect is identified.

[Code](../src/weaponized/semiconductors/peer_panel.py) · [Run](../scripts/run_equipment_peer_panel.py) · [Outputs](../outputs/empirical/equipment_peer_panel) · [Registered rule](../configs/claude_iteration2.yaml) · [Supplied values](../data/processed/equipment_peers/supervisor_transcription.csv) · [Sources](../metadata/equipment_peer_sources.json) · [KLA filings](../metadata/kla_sources.json) · [KLA by region](../data/processed/kla/regional_revenue.csv)

| Change in China sales, % | ASML | Applied Materials | Lam Research | KLA | Tokyo Electron | Rule wording |
|---|---:|---:|---:|---:|---:|---|
| **2026H1 against 2025H1 (registered primary)** | −34.6 to −26.7 | 6.22 to 6.32 | 12.56 | 1.97 | −5.4 to −5.2 | asml_specific_decline |
| 2026H1 against 2025H2 (registered secondary) | −60.2 to −55.9 | missing | −10.2 | −21.0 | −3.8 to −3.7 | multi_firm_decline |
| 2026Q1 against 2025Q1 (exploratory) | −26.8 to −18.6 | 17.6 to 17.7 | 36.1 | 4.6 | −15.2 to −15.0 | asml_specific_decline |
| 2026Q2 against 2025Q2 (exploratory) | −42.5 to −35.0 | −1.7 to −1.6 | −6.3 | −0.2 | 5.0 to 5.2 | multi_firm_decline |
| 2026Q2 against 2024Q2 (registered secondary) | −62.5 to −58.2 | missing | missing | −16.5 | −19.6 to −19.5 | undetermined |
| 2025Q4 against 2024Q3 (registered secondary) | −4.4 to 0.5 | missing | missing | −17.0 | −25.0 to −24.9 | undetermined |
| 2025H2 against 2024H2 (exploratory) | 4.7 to 10.5 | missing | 42.7 | −1.3 | −16.4 to −16.3 | undetermined |

"Rule wording" is the registered label for the direction of change in sales. It is a label and not a finding about causes.

## China's share of each firm's revenue

| | China, first half 2025 | Of total | Share | China, first half 2026 | Of total | Share |
|---|---:|---:|---:|---:|---:|---:|
| ASML, EUR million, net system sales | 3,004–3,118 | 11,336 | 26.5–27.5% | 2,041–2,203 | 12,900 | 15.9–17.0% |
| Applied Materials, USD million | 4,322 | 14,402 | 30.01% | 4,593 | 17,025 | 26.98% |
| Lam Research, USD thousand | 3,303,860 | 9,891,568 | 33.40% | 3,718,691 | 12,563,726 | 29.60% |
| KLA, USD thousand | 1,751,738 | 6,237,770 | 28.08% | 1,786,311 | 7,072,634 | 25.26% |
| Tokyo Electron, JPY billion | 436.7 | 1,204.6 | 36.2–36.3% | 413.6 | 1,444.0 | 28.6–28.7% |

The peers' sales elsewhere grew faster than their China sales. The registered text named both "China as a share of the revenue total" and "sum of" quarters. The rule was applied to sales. We report the share beside it and do not change the rule or its label after the fact. An independent AI referee raised this. Revenue totals for Applied Materials and Lam are the referee's readings of public pages. [Shares](../outputs/empirical/equipment_peer_panel/revenue_shares.csv)

## What this means

- **ASML kept less of its China sales than any peer in every 2026 comparison.** The closest case is Tokyo Electron in the first quarter: 85% against 73–81% for ASML. If every firm's printed figures were off by a full unit, that one ordering would no longer be certain: the upper bound of the ratio is 1.011. All other 2026 ratios stay below one. The registered label survives.
- **ASML was not the only supplier to decline.** Tokyo Electron fell in the primary contrast. In the June quarter alone Applied Materials, Lam and KLA were all below a year earlier, by 0.2% to 6.3%.
- **From the previous half, every supplier in the registered data fell.** Three of four peers are down, which settles the rule's wording even with Applied Materials missing. Sales to China had been high in late 2025 at Lam and ASML.
- **Direction in the rule ignores size.** KLA's June-quarter fall of 0.2% counts as much as ASML's 40%. The primary result is robust to full-unit rounding, but not to changing the period.

- **Over two years all three suppliers with data fell.** From 2024Q2 to 2026Q2 KLA lost 17% and Tokyo Electron 20% of their China sales, against 58% to 62% for ASML.
- **Growth elsewhere explains much of the falling China share.** KLA's sales outside China rose 18% in the primary contrast and 90% over the two years. China's share of its revenue went from 44.6% to 26.2% while its China revenue fell 17%.

## Effect on the comparison with magnets

U.S. imports of Chinese magnets, by mass, were 104% of their year-earlier level in the first half of 2026. ASML kept 65% to 73%, Tokyo Electron 95% and KLA 102%. Applied Materials kept 106% and Lam 113%. Three suppliers therefore kept less than the magnet flow and two kept more. In the March quarter three of five kept more, and in the June quarter none did.

So "equipment eroded faster than magnets" holds for ASML and is not a statement about equipment suppliers in general. The ranking has no single industry value to give the model.

## Definitions and limits

- **Categories differ.** ASML's split covers net system sales. The other four apply theirs to total revenue or net sales, including services and parts. Lam reports by customer facility. KLA reports by ship-to location. No currency is converted and no firms are added.
- **Fiscal quarters.** Applied Materials' quarters end in late April and late July. They are matched to calendar quarters by the majority of days, as registered. The two half-years run from January 27 to July 27, 2025 and from January 26 to July 26, 2026. If more than $273 million of net sales moved across those edges, the sign on exact calendar dates could change. Summing Chinese magnet mass over February–April and May–July instead leaves its two orderings unchanged.
- **Derived quarters.** Lam's and KLA's June quarters are the fiscal year less nine months. Each printed figure has a half-unit error, so the difference is known to ±$1 thousand. September plus December quarters come from nine months less the March quarter.
- **Product mix.** Revenue may shift between tool types, services and spare parts. None of these tables shows it.
- **Source status, kept in three separate parts.**

| Issuer | First extraction | Can a fresh checkout verify the bytes? | Independent check |
|---|---|---|---|
| ASML | Slide images, hashed | Yes, the images are in Git | Referee read the four charts and checked hashes |
| Tokyo Electron | Issuer PDFs, hashed | No, copyrighted and left out of Git | Referee read rendered pages: 420 amounts agree |
| KLA | Ten filings, hashed on 23 December 2026 | No, left out of Git. A run without them uses the committed table | Referee read rendered pages: 264 amounts agree |
| Applied Materials, Lam | `supervisor_transcription, transcribed_without_original_bytes` | No bytes were ever held here | Referee read rendered pages: all ten entries agree |

  Agreement with a rendered page is not a check of bytes. Company sites and the SEC refused automated downloads (HTTP 403). Whether a given run read the KLA filings again is written to `outputs/diagnostics/equipment_source_check.json`. An earlier version reported "issuer filing with archived hash" in every run, also when only the table was read.
- **Still missing.** Applied Materials for the second half of 2025, Applied Materials and Lam for single quarters in 2024 and late 2025, and their non-China revenue. Two of three registered secondary contrasts therefore have two of four peers and give no classification.

## Later additions, outside the registered comparison

The referee read further public pages dated before the cutoff. They fill the six missing entries. We keep them in a separate file. They are transcribed and have no original bytes here.

| Comparison | Applied Materials | Lam Research | Label if they are added |
|---|---:|---:|---|
| 2026H1 against 2025H2 | +13.1% to +13.2% | −10.2% | multi_firm_decline, unchanged |
| 2026Q2 against 2024Q2 | +16.3% to +16.4% | +14.3% | mixed |
| 2025Q4 against 2024Q3 | −2.0% to −1.9% | +19.3% | multi_firm_decline |
| 2025H2 against 2024H2 | −7.4% to −7.3% | +42.7% | multi_firm_decline |

So "every supplier fell from the previous half" does not hold once Applied Materials is added. [Extension](../outputs/empirical/equipment_peer_panel/extension_contrasts.csv)

Revenue by destination does not measure controlled equipment, installed access, technological capability or the effect of a policy.
