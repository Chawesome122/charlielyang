# Was ASML's fall in China shared by other equipment suppliers?

**Finding.** Year on year, no. In the first half of 2026 ASML's China sales were 27% to 35% below the first half of 2025. Applied Materials, Lam Research and KLA rose and Tokyo Electron fell about 5%. The rule fixed before any peer value was read gives `asml_specific_decline`. Two other comparisons give the opposite wording, so the result describes this one contrast and not a lasting split between ASML and the rest.

[Code](../src/weaponized/semiconductors/peer_panel.py) · [Run](../scripts/run_equipment_peer_panel.py) · [Outputs](../outputs/empirical/equipment_peer_panel) · [Registered rule](../configs/claude_iteration2.yaml) · [Supplied values](../data/processed/equipment_peers/supervisor_transcription.csv) · [Sources](../metadata/equipment_peer_sources.json)

| Change in China sales, % | ASML | Applied Materials | Lam Research | KLA | Tokyo Electron | Rule wording |
|---|---:|---:|---:|---:|---:|---|
| **2026H1 against 2025H1 (registered primary)** | −34.6 to −26.7 | 6.22 to 6.32 | 12.56 | 1.97 | −5.4 to −5.2 | asml_specific_decline |
| 2026H1 against 2025H2 (registered secondary) | −60.2 to −55.9 | missing | −10.2 | −21.0 | −3.8 to −3.7 | multi_firm_decline |
| 2026Q1 against 2025Q1 (exploratory) | −26.8 to −18.6 | 17.6 to 17.7 | 36.1 | 4.6 | −15.2 to −15.0 | asml_specific_decline |
| 2026Q2 against 2025Q2 (exploratory) | −42.5 to −35.0 | −1.7 to −1.6 | −6.3 | −0.2 | 5.0 to 5.2 | multi_firm_decline |
| 2025H2 against 2024H2 (exploratory) | 4.7 to 10.5 | missing | 42.7 | −1.3 | −16.4 to −16.3 | undetermined |

## What this means

- **ASML's drop is far larger than any peer's in every 2026 comparison.** The nearest is KLA's 21% fall from the second half of 2025, against at least 56% for ASML.
- **ASML was not the only supplier to decline.** Tokyo Electron fell in the primary contrast. In the June quarter alone Applied Materials, Lam and KLA were all below a year earlier, by 0.2% to 6.3%.
- **From the previous half, every supplier with data fell.** Three of four peers are down, which settles the rule's wording even with Applied Materials missing. Sales to China had been high in late 2025 at Lam and ASML.
- **Direction in the rule ignores size.** KLA's June-quarter fall of 0.2% counts as much as ASML's 40%. The primary result is robust to full-unit rounding, but not to changing the period.

## Effect on the comparison with magnets

U.S. imports of Chinese magnets, by mass, were 104% of their year-earlier level in the first half of 2026. ASML kept 65% to 73%, Tokyo Electron 95% and KLA 102%. Applied Materials kept 106% and Lam 113%. Three suppliers therefore kept less than the magnet flow and two kept more. In the March quarter three of five kept more, and in the June quarter none did.

So "equipment eroded faster than magnets" holds for ASML and is not a statement about equipment suppliers in general. The ranking has no single industry value to give the model.

## Definitions and limits

- **Categories differ.** ASML's split covers net system sales. The other four apply theirs to total revenue or net sales, including services and parts. KLA reports by ship-to location. No currency is converted and no firms are added.
- **Fiscal quarters.** Applied Materials' quarters end in late April and late July. They are matched to calendar quarters by the majority of days, as registered. About a month lies outside the label. Summing Chinese magnet mass over February–April and May–July instead leaves its two orderings unchanged.
- **Derived quarters.** Lam's and KLA's June quarters are the fiscal year less nine months. Each printed figure has a half-unit error, so the difference is known to ±$1 thousand. September plus December quarters come from nine months less the March quarter.
- **Product mix.** Revenue may shift between tool types, services and spare parts. None of these tables shows it.
- **Source status.** The research supervisor read the three U.S. issuers' tables and supplied the values. This checkout has no original bytes for them. The label is `supervisor_transcription, transcribed_without_original_bytes`, with no hash. Filing dates of the four SEC documents were not supplied.
- **Still missing.** Applied Materials for the second half of 2025, all three U.S. issuers for single quarters in 2024 and for 2025Q3 and 2025Q4 separately, and their non-China revenue. Two of four registered secondary contrasts therefore still rest on Tokyo Electron alone.

Revenue by destination does not measure controlled equipment, installed access, technological capability or the effect of a policy.
