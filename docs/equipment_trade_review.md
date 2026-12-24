# Did China's access to foreign chip-making machines shrink?

**Finding.** Recorded import value did not fall through 2025. **That does not show that access to restricted tools held up,** because the heading mixes tool generations, used machines and stockpiling. China's recorded imports of these machines rose 22% in 2024 and 3% in 2025, to $34.7bn. The U.S.-origin part fell 35% in 2025, a loss of $1.1bn. Malaysian origin rose $1.8bn. If 61% of that rise came from U.S.-controlled producers, U.S.-controlled supply did not fall at all. Trade records do not show who controls a machine's maker.

[Rule fixed before the files were requested](../configs/claude_iteration5.yaml) · [Run](../scripts/run_equipment_trade.py) · [Outputs](../outputs/empirical/equipment_trade) · [Sources](../metadata/equipment_trade_sources.json)

## Registered result

The product is HS 8486.20, machines for making semiconductor devices or integrated circuits. The source is UN Comtrade, annual, as reported by China. A year is used only if its latest edition was released by October 11, 2026.

| China's recorded imports, USD billion | 2023 | 2024 | 2025 | 2025 on 2024 | Exporter's own record |
|---|---:|---:|---:|---:|---:|
| **All origins** | **27.4** | **33.5** | **34.7** | **+3%** | |
| Netherlands | 7.2 | 9.5 | 9.8 | +3% | not admitted |
| Japan | 7.5 | 9.6 | 8.6 | −10% | −18% |
| United States | 2.9 | 3.2 | 2.1 | −35% | −48% |
| Singapore | 4.2 | 4.9 | 5.7 | +17% | +5% |
| Malaysia | 1.6 | 1.6 | 3.4 | +113% | not admitted |
| Korea | 1.2 | 1.6 | 1.5 | −9% | −23% |

- **Registered wording: `origin_specific`** for 2024 to 2025 and for 2023 to 2025. The total did not fall by more than 5%, and at least one of the three controlling origins fell by more than 10%.
- **The U.S. fall is robust in sign.** Both sides' records show it. Its size is not: 35% or 48%.
- **Three controlling origins** (Netherlands, Japan, United States) supplied 67% in 2024 and 59% in 2025.
- **No single origin dominates.** The largest, the Netherlands, supplied 28% in 2025.

[Figure](../outputs/empirical/equipment_trade/equipment_trade.pdf) · [Changes](../outputs/empirical/equipment_trade/changes.csv)

## Whose machines carry the new label?

This part is exploratory. It was added after the first reading. The registered plan had already warned that a U.S. firm's tool made in Malaysia or Singapore is not of U.S. origin.

| Question | Threshold |
|---|---:|
| Share of the added Malaysian value that must be U.S.-controlled for U.S.-controlled supply not to have fallen | 61% |
| Share of the added Malaysian value that would restore the three origins' combined share | 143%, so impossible alone |

- **Malaysia's own records do not show these exports.** In 2024 China recorded $1,616m from Malaysia. Malaysia recorded $36m to China on this line.
- **Singapore's records show too much.** They exceed China's by $3.8bn in 2024 and $3.4bn in 2025. Goods made in Malaysia and shipped through Singapore would produce this pattern. So would different product codes. It is not shown which applies.
- **An issuer check points the same way.** KLA's revenue from China fell 9% in 2025, far less than U.S. origin. KLA is one firm, and its revenue includes services.

## The parallel with magnets

| | China's restriction: magnets to the U.S. | U.S. and allied restriction: machines to China |
|---|---|---|
| Origin that fell | China | United States |
| Origin that rose most | Japan | Malaysia |
| Part of the rise that would cancel the fall *in share* | [64%](japan_attribution_review.md) | [67%](two_channels_review.md) |
| Part that would cancel the fall *in the amount itself* | none, Chinese tonnage rose | 61% |
| Does the rising origin's own export record show the rise? | No | Not in 2024. The 2025 edition postdates the cutoff |
| Controlling firm observed? | No | No |

**In both channels the visible diversification rests on one origin label, and about two thirds of its rise would have to belong to the original controller to undo the fall in share.** The likeness of the two numbers has no known cause. The shared structure is not: public trade records report where a good is said to come from, and leverage depends on who can stop it. An earlier version set the 64% beside 61%, which compares a share with a dollar amount. That is corrected.

## What this bounds

- **Import value for the whole heading** is observed up to the mirror gap. It rose. It says nothing about any one tool generation, about used machines or about access that was refused.
- **It does not contradict the 2026 result.** [ASML's fall](equipment_peer_panel_review.md) is in the first half of 2026. No annual file covers it.
- **ASML and Dutch origin differ in 2025.** ASML's China system sales fell between 7% and 12% in euros. China's recorded Dutch imports rose 3% in dollars. Currency, timing, freight and other Dutch makers could explain that. It is not reconciled here.

## Limits

- Value is not capability. The line mixes steps, generations, and new and used machines, and price rises count as access.
- Controlled items cannot be separated.
- No cause is identified. Tariffs, stockpiling and controls all changed in this period.
- Current UN editions are used. Later revisions of the Dutch, German and Malaysian files exist and were not opened.
