# How much does the attribution result depend on period and unit?

**Finding.** A lot. Over the two periods used first, about two thirds of the gain under one other label would undo the recorded fall. Over longer periods one label is not always enough. Since 2021, the last full year before the U.S. rules, Malaysian relabelling alone **cannot** undo the fall in the U.S. share of China's machine imports. If every other label is in doubt, control over 4% to 52% of the goods under other names is enough (63% in one case, without two odd German records). The records contain nothing that rules that out.

[Run](../scripts/run_attribution_windows.py) · [All windows](../outputs/empirical/attribution_windows/windows.csv) · [Sintered share](../outputs/empirical/attribution_windows/sintered_ceiling.csv) · [Direct shipments](../outputs/empirical/attribution_windows/direct_shipments.csv) · [All runs of months](../outputs/empirical/attribution_windows/month_runs.csv) · [Paper, Table 7](../manuscript/revised_paper.pdf)

**Exploratory.** An internal AI audit of commit `b57db04` raised this on December 26, 2026, after all records had been read. The lead recomputed it with separate code. Every window that was computed is reported.

## The rule

Let the restrictor's recorded share go from $W_0/N_0$ to $W_1/N_1$, and put $T=N_1W_0/N_0-W_1$. If less than $T$ of the goods under other labels in the second period was under its control, its true share fell, whatever was mislabelled in the first. No larger amount has this property. For one label with gain $J$ the threshold is $\varphi^*=T/J$, which assumes that the earlier label was right.

| Period | Unit | Recorded share | One label's gain, φ* | All other labels |
|---|---|---:|---:|---:|
| **Magnets**, Aug–Dec 2024 to 2025 | mass | 91.3% to 89.2% | **64%** | 20% |
| | value | 82.4% to 81.7% | 17% | 4% |
| Jan–Jul 2024 to 2026 | mass | 87.4% to 82.0% | 71% | 30% |
| | value | 84.9% to 72.8% | 236% | 45% |
| Jan–Jul 2025 to 2026 | mass | 91.4% to 82.0% | 140% | 52% |
| | value | 80.8% to 72.8% | 144% | 29% |
| Calendar 2024 to 2025 | mass | 88.9% to 90.3% | share rose | |
| | value | 84.0% to 81.2% | 171% | 15% |
| **Machines**, 2024 to 2025 | value | 9.5% to 6.0% | **67%** | 4% |
| 2023 to 2025 | value | 10.4% to 6.0% | 84% | 5% |
| 2022 to 2025 | value | 15.9% to 6.0% | 144% | 11% |
| **2021 to 2025** | value | 17.4% to 6.0% | **130%** | 12% |

- **Machines since 2021.** Undoing the fall takes $3.97bn. The Malaysian label gained $3.04bn and holds $3.45bn in 2025. With Singapore in doubt as well, 64% of the two gains is enough.
- **Two German records.** Without them the January to July threshold by mass is 146% and not 71%.
- **One odd Japanese record.** August 2024 shows 36.6 t at $17 per kilogram. The next four months show $58 to $104.
- **Value shares also move with prices.** A fall in a value share is not a fall in quantity.
- **The two periods used first.** The machine years were fixed before the files were requested. The magnet months were chosen after the step was seen.

## Every run of months

The months August to December were chosen after the step in the Japanese label had been seen. So every run of consecutive months of 2024 was compared with the same months of 2025.

| Unit | China's share fell in | Range of φ* where it fell | Between 50% and 75% in | One label cannot undo the fall in |
|---|---:|---:|---:|---:|
| Mass | 30 of 78 | 5% to 202% | 9 | 7 |
| Mass, without the two German records | 69 of 78 | 24% to 320% | 8 | 51 |
| Value | 69 of 78 | from 14% | 4 | 55 |

For August to December φ* is 76% without the Japanese record of August 2024. For September to December it is 99%. So "about two thirds" describes the window and nothing more.

## Shipping, like for like

The earlier figure of "at most 48%" for the year before used no shipping time, although the 2025 figure beside it used one or two months. On the same rule:

| Six months of direct exports | Largest sintered share the arrivals allow |
|---|---:|
| June to November 2024 | at most 51.2% |
| December 2024 to May 2025, the highest before the step | at most 62% |
| June to November 2025, needed to cover the label | at least 95% |

| Arrivals labelled Japanese | Assumption | Not shipped directly, at least |
|---|---|---:|
| Aug–Dec 2025, 194 t | none on the product mix | 0 |
| | mix at most 62% | **68 t (35%)** |
| Aug 2025–Jan 2026, 231 t | none on the product mix | **3 t** |
| | mix at most 62% | 91 t (39%) |

The first and third rows need only that no export is used twice and that ships take one or two months. With zero to two or one to three months the 3 t become zero. The 62% rows assume that the product mix did not move beyond its earlier ceiling. That can be defended and not checked. None of this shows who made the goods or which way they came.

**How the first row is computed.** 124,934 of 244,328 kg, or 51.1337…%, printed as 51.2% because it is an upper bound (before December 30, 2026 it was rounded down to 51%). It is the largest amount for which an allocation exists, and a [test](../tests/test_review_corrections.py) builds one and shows with a cut that no larger one does. It assumes that every kilogram arrives one or two months after the month of export, that no kilogram counts twice, and that all arrivals under the U.S. magnet code labelled Japanese from July 2024 to January 2025 could have come from these six months. Shipments from other months would only lower it. Feasible is not actual: the figure says nothing about what the shipments contained.

## What it changes

- "Neither record establishes that dependence fell" was too short. For machines since 2021 it needs doubt about more than the Malaysian label.
- "Both cases give nearly the same answer" was a coincidence of period and unit, and is withdrawn.
