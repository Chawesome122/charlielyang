# Did other equipment suppliers' China sales fall with ASML's?

> **Superseded in part on 23 December 2026.** This review could read one of four peers. [The completed panel](equipment_peer_panel_review.md) has all four and applies the registered rule.

**Finding.** Only one of four chosen peers could be read, so the rule fixed in advance gives no classification. Tokyo Electron's China sales fell about 5% in the first half of 2026 from a year earlier. ASML's fell 27% to 35%. The size and timing of the decline differ between the two suppliers.

[Code](../src/weaponized/semiconductors/peer_sales.py) · [Run](../scripts/run_equipment_peers.py) · [Outputs](../outputs/empirical/equipment_peers) · [Rules fixed first](../configs/claude_iteration2.yaml) · [ASML series](china_system_sales_review.md)

| Change in sales, % | ASML, China | ASML, elsewhere | Tokyo Electron, China | Tokyo Electron, elsewhere |
|---|---:|---:|---:|---:|
| First half 2026 against first half 2025 (primary) | −34.6 to −26.7 | 27.6 to 33.0 | −5.4 to −5.2 | 33.9 to 34.5 |
| First half 2026 against second half 2025 | −60.2 to −55.9 | 30.6 to 36.4 | −3.8 to −3.7 | 36.7 to 37.3 |
| 2026Q2 against 2024Q2 | −62.5 to −58.2 | 128.4 to 139.3 | −19.6 to −19.5 | 82.8 to 83.7 |
| 2025Q4 against 2024Q3 | −4.4 to 0.5 | 51.9 to 57.3 | −25.0 to −24.9 | 12.9 to 13.5 |

- **Common part.** Both sold less to China than a year earlier, and China's share of sales fell at both. At Tokyo Electron the share fell from 36.3% to 28.6%, mostly because sales elsewhere grew by a third.
- **Different part.** Tokyo Electron's drop came in 2025Q4, when ASML was near its peak. Its China sales then rose in 2026Q1 and 2026Q2 while ASML's fell.
- **Effect on the cross-industry ranking.** In eight same-quarter comparisons, swapping ASML for Tokyo Electron changes whether equipment sales or Chinese magnet mass kept more of its earlier level in three. Tokyo Electron's quarters match calendar months, so its three orderings do not depend on daily timing. ASML's do.

## Definitions

Tokyo Electron reports net sales by region in billions of yen, including parts and services, with "China" not further defined. ASML's split covers net system sales. No currency is converted, and the two firms are never added. Each printed yen figure is treated as an interval wide enough for rounding or truncation. Tokyo Electron says it cuts off fractions.

The series covers 13 quarters, 2023Q2 to 2026Q2. Seven announcements dated 6 February 2025 to 30 July 2026 print the table. No overlapping value was revised. Results published after 11 October 2026 were not used.

## Missing peers

| Issuer | Outcome |
|---|---|
| Applied Materials | The investor site refused the automated request (403) |
| Lam Research | SEC refused the automated request (403) and asks for contact details that this project does not send |
| KLA | SEC refused as above; the investor site is outside the allowed network |

The original Tokyo Electron reports are copyrighted and stay out of Git. Their addresses and SHA256 values are in [the source list](../metadata/tokyo_electron_sources.json). The committed [transcription](../data/processed/tokyo_electron/regional_sales.csv) was compared with the reports and matches. A run without the reports uses that transcription.

Sales by destination do not measure controlled tools, installed access, yield or domestic capability.
