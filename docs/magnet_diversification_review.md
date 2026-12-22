# Matched January to July magnet imports, 2024 to 2026

**Finding.** Recorded direct imports from outside China rose from 499,844 kg to 664,048 kg between January to July 2024 and the same months of 2026. China's share fell from 87.43% to 81.97% by mass and from 84.92% to 72.78% by customs value. Both falls use every origin, Germany included. Japan supplies 284,045 kg of a 164,204 kg net gain, so the mass result depends on Japan. Without Japan, and with Germany retained, imports from outside China fell 28.6% and China's mass share rose 1.74 points. These are recorded countries of origin. They do not show China-independent or qualified supply.

[Code](../src/weaponized/rare_earths/magnet_diversification.py) · [Run](../scripts/run_magnet_diversification.py) · [Outputs](../outputs/empirical/magnet_diversification) · [Tests](../tests/test_iteration_measurements.py) · [Specification](../configs/claude_iteration1.yaml)

The source is the archived USITC DataWeb monthly export for tariff line 8505.11.0070. It was packaged after the information freeze, so the analysis is retrospective and enters no historical forecast. The specification was written after an exploratory look at the main comparison and is not a preregistration.

## Levels

| January to July | Total kg | China kg | Other kg | China share, mass | China share, value | Concentration |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 3,976,311 | 3,476,467 | 499,844 | 87.43% | 84.92% | .770 |
| 2025 | 3,213,430 | 2,935,923 | 277,507 | 91.36% | 80.78% | .837 |
| 2026 | 3,683,874 | 3,019,826 | 664,048 | 81.97% | 72.78% | .682 |

Customs value from outside China rose 83.7%, from USD 23.44 million to USD 43.06 million, in nominal dollars.

## Sensitivities

Change in China's share, January to July 2024 to 2026, with imports from outside China as a multiple of 2024:

| Basket | Mass share, points | Other-origin mass |
|---|---:|---:|
| All origins (primary) | −5.46 | 1.33× |
| Germany excluded | −10.69 | 2.66× |
| Two German cells removed | −11.28 | 2.64× |
| German April and June removed in every year | −11.02 | |
| Japan excluded, Germany retained | **+1.74** | .71× |
| Germany and Japan excluded | −3.51 | 1.66× |

All 28 contiguous windows inside January to July were run, so no endpoint was selected. From 2024 to 2026 the all-origin mass share falls in 26 windows (April and April to May are the exceptions). The value share falls in all 28. Excluding Japan alone, the mass share falls in 8. Excluding both, it falls in 27. The fall by value is the most stable result: it also holds in all 91 pairs of rolling twelve-month windows that share at most five months, under every sensitivity. The mass fall holds in 69 of those 91 pairs with all origins and 38 without Japan.

The 2024 to 2025 comparison is not stable. The all-origin mass share falls in only 30 of 78 windows, against 69 by value and 71 without Germany.

## The two German months

| Month | kg | Pieces | Value, USD | USD/kg | g/piece | USD/piece |
|---|---:|---:|---:|---:|---:|---:|
| April 2024 | 172,733 | 128,301 | 424,280 | 2.46 | 1,346 | 3.31 |
| June 2024 | 75,494 | 124,681 | 376,923 | 4.99 | 605 | 3.02 |

Germany's other months have a median price of USD 125/kg, a minimum of USD 23.2/kg and at most 108 g per piece. Leave-one-out robust scores are −19.0 and −15.5 for price and 7.1 and 5.7 for weight per piece. Value per piece is ordinary (.27 and .05). That pattern points at the kilogram field. **It does not establish a reporting error**, and an unusual low-value shipment remains possible. The same screen over 642 origin-months flags only these two cells and three small Danish cells.

UN records cannot settle the question, because their net weight is zero for both months. A separate result is new. In six months previously set aside for repeated UN partner keys, summed UN lines carry kilograms. They match DataWeb exactly in 116 of 128 origin-months, including Germany for January to March 2024. The 12 differences fall on China, Japan, Germany and the Philippines, so weight records do get revised.

If the true mass of the two cells lies anywhere from zero to the recorded 248,227 kg, the change in China's share from 2024 to 2026 lies in [−11.28, −5.46] points. Its sign does not depend on the anomaly. The 2024 to 2025 change lies in [−1.89, +3.93], and its sign does.

## Which origins

| Origin | Change, kg | Share of net gain |
|---|---:|---:|
| Japan | +284,045 | 173% |
| Germany | −219,927 | −134% |
| Vietnam | +24,890 | 15% |
| Finland | +20,754 | 13% |
| Taiwan | +16,995 | 10% |
| Philippines | −16,815 | −10% |
| Thailand | −16,104 | −10% |

By value Japan is 41% of the gain, Finland 21%, Malaysia 12% and Taiwan 10%. Growth is therefore broader by value than by mass.

Japan's product mix also moved. Pieces were flat (6.25 million and 6.23 million), mass rose 4.5 times, price fell from USD 92.1/kg to USD 42.6/kg and mean weight rose from 12.8 g to 58.5 g. Heavier and cheaper pieces are consistent with a different product or a different reporting practice. The data do not separate them.

## Interpretation limits

Customs origin records where a good was made for tariff purposes. The magnet alloy, metal or oxide can still come from China, and the firm can be Chinese owned. Write qualified independent mass as $e_tN_t$ with $e_t\in[0,1]$ unknown. It rose only if $e_{2026}/e_{2024}$ exceeds .753 with all origins, or .376 without Germany. The export identifies neither ratio. Its lower bound on qualified independent supply remains zero in each year.
