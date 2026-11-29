# Mountain Pass quarterly separation output and held-out evaluation

The February 2024 annual filing originally supplied retrospective production cells for 2023. This extension uses the contemporary quarterly SEC results exhibits. The 12 exhibits and their 12 filing indices span 2023Q3 to 2026Q2. Exact EX-99.1 links and indexed filing dates establish selected public clocks. Existing August 2026 archive bytes are reused. Present archive integrity does not certify historical web bytes or the globally earliest disclosure.

The native KPI measures finished and packaged NdPr oxide in issuer metric tonnes. It rises from 50 tonnes in 2023Q3 to 917 in 2026Q1 and 840 in 2026Q2. Eight overlapping year-ago quarterly cells agree exactly with their corresponding earlier releases. Four quarterly cells sum to the printed annual total in 2024 (1,294 tonnes) and 2025 (2,599 tonnes). The reported early N/A cells remain missing. The 2023 partial year has two numeric quarters, so no complete four-quarter identity is declared. No sales, value, total rare-earth concentrate or magnet production enters this series.

## Forecast design

The origin is the calendar day before the target quarter. Each model receives only completed quarters whose results were already public. Actuals use the earliest selected archive. There are eight candidate targets, with 2024Q3 excluded because only three training points were public. For all seven scored targets, the most recent eligible output was two quarterly indices before the target. First observed positive oxide output anchors age zero for model fitting. No exact commercial commissioning date is inferred.

The five methods share the same targets and training vintages. They are last published output, historical mean, nonnegative linear trend, exponential and logistic. The last two reuse the blueprint's ramp equations and profile a nonnegative output scale at each fixed shape-grid point. The grid and training rule were written before this execution. These are retrospective models for reported plant output. Fitted scales and rates are descriptive and supply no independently measured nameplate, utilization or process yield.

| Method | Held-out quarters | MAE, metric tonnes | RMSE, metric tonnes |
|---|---:|---:|---:|
| Last published output | 7 | 143.86 | 148.26 |
| Historical mean | 7 | 391.88 | 400.19 |
| Linear trend | 7 | 44.08 | 50.70 |
| Exponential | 7 | 48.41 | 58.31 |
| Logistic | 7 | 237.38 | 329.32 |

Nine of 14 nonlinear fits touch a registered grid boundary. A descriptive omission check leaves linear with the lowest MAE five times and exponential twice. This is one changing plant with dependent origins. It yields neither statistical model superiority nor population ramp, capacity, commissioning-hazard or service inference. Missing throughput, assays, final grades, finished deliveries, equipment downtime and matched demand prevent use in the empirical physical network.

## Reproduction and remaining sources

Run `uv run python scripts/build_mp_separation_ramp.py`. The codebook fixes the forecast rules. The processed data preserve native tokens, article hashes, locators, origin eligibility, training claim IDs, first available target claims, fitted shapes and omission comparisons. The exact test alters an unseen outcome and confirms unchanged predictions alongside changed evaluation errors.

The official U.S. January and April 2026 merchandise imports ZIP route, Japanese industry demand series, METI materials, JOGMEC flow publication and EU tariff text were also probed for the demand and sourcing gate. The archive records their exact responses and admits no values from inaccessible bytes. Broad HS 850511 trade cannot identify sintered magnet grade, matched end-use demand or upstream material origin. The source limitations are preserved in `metadata/mp_separation_ramp_acquisitions.jsonl`.
