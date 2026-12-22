# Conditional magnet service through time

A quarterly replacement claim needs the right elements, production route and buyer qualification **at the same time**. This extension checks whether measured customs timing narrows an earlier allocation relaxation, whether the Goschen agreement could clear an illustrative replacement threshold, and when supply could sustain a four-quarter service floor after loss of a named owner. These are three separate exercises. The later customs copy enters the first exercise alone. Neither the agreement nor a roster-stage transition creates observed production. No new empirical forecast is admitted.

## A common floor without repeated use of stocks

The [original issuer inputs](../outputs/conditional/rare_earths/portfolio_material_bounds/source_inputs.csv) are quarterly native product masses for MP Materials and Lynas. The builder rechecks original hashes and public dates. The [processing specification](portfolio_hierarchy_review.md) uses a reference bundle of 25% SH and 75% no-suffix grade, assumed 75:25 Nd:Pr split, and 50:50 split of the Lynas Dy/Tb product. The bundle requires 0.28575 t of Nd plus Pr and 0.0105 t of Dy per tonne. The comparator gives low-grade material zero Dy and permits no Tb substitution. The balance is 0.70375 t of complementary inputs. The effective budgets apply pure oxide proxies, 90% oxide-to-metal recovery and generic DOE serial first-pass yield of 81.3610% or 54.2407% with lower machining. The model leaves actual supplier yields, mix, ownership, eligibility and demand unmeasured.

Let \(B_{et}\) be effective input after losses, \(a_e\) the element recipe, \(p_t\) produced tonnes, \(A_t\) direct magnet mass from the chosen origin basket, \(m_t\) net direct use, \(d_t\) delivery and \(D_t\) fixed demand. Closing stocks \(Z_{et},F_t\) and uncredited material \(w_{et}\) satisfy

\[
Z_{et}+a_ep_t+w_{et}=Z_{e,t-1}+B_{et},\qquad
F_t+d_t=F_{t-1}+p_t+m_t,\qquad
0\le m_t\le f A_t.
\]

All flows and stocks are nonnegative with zero opening stocks. Production is bounded by the qualified route and 3,500 tonnes of quarterly complementary inputs divided by 0.70375. Inventories are either prohibited or limited to 200, 70, 3 and 3 effective tonnes of Nd, Pr, Dy and Tb respectively and 100 tonnes of finished product. These limits are scenario choices. The common delivery floor maximizes \(z\in[0,1]\) with \(zD_t\le d_t\le D_t\) throughout a specified window. The inverse problem minimizes the multiplier \(f\) required for \(z=0.9\). A result above one exceeds the whole observed basket. A blank indicates infeasibility even with arbitrary scaling. The second solve minimizes total direct use at the fixed optimum, with no surplus deliveries or terminal finished stock. Free disposal and continuous nonnegative flows allow any surplus production to be withdrawn. Witness zeros outside the target window carry no service claim. Independent one-quarter maxima can use different stocks and cannot be joined into a path.

The share \(f\) must simultaneously cover upstream independence, survival of the specified outage, no double counting with named production, grade match and allocation to this buyer. Assuming \(f=1\) deliberately relaxes all these conditions. An outage removes every represented product of that owner. The separate customs screen compares losing China alone with losing China and Japan by recorded origin, with demand held fixed. The Japanese screen measures geography. Customs labels alone cannot remove an owner's worldwide upstream network. Hong Kong remains separately reported. [LP implementation](../src/weaponized/rare_earths/service_envelopes.py) · [Builder](../scripts/run_rare_earth_service_envelopes.py)

## What observing monthly mass changes

The [new workbook](../metadata/monthly_magnet_trade_sources.json) identifies direct receipts in the retrospective copy. Their exact historical mass vintages remain unverified. [Aligned inputs](../outputs/conditional/rare_earths/service_envelopes/retrospective_inputs.csv) use complete 2025Q3–2026Q2 quarters. No cumulative kilogram is reallocated in the new solution.

The [earlier matched support](import_mass_allocation_review.md) allowed origin kilograms to move between supported months. For each of 2026Q1 and Q2 separately let \(P_t\) be named production after assumed losses and a 440 t qualified route cap. Let \(K(S)\) sum each origin's entire supported mass **once** if it could arrive in any quarter of \(S\). With no storage, the sharp best common floor under that old relaxation is

\[
\min\left(1,\ \min_{\varnothing\ne S\subseteq\{1,2\}}
  \frac{\sum_{t\in S}P_t+fK(S)}{\sum_{t\in S}D_t}\right).
\]

Every subset needs sufficient receipts. Conversely, connect each origin budget to its supported periods. A flow covering the positive residual demands \((zD_t-P_t)_+\) exists when every subset cut holds, since removing nondeficit periods only reduces available origins. Unused allocation can remain at any supported month. Six independent flow LPs check the two singletons and union. Here \(K(\{1\})=662.700\), \(K(\{2\})=663.542\), and \(K(\{1,2\})=663.549\) tonnes. The sum of separate maxima would use the same mass twice.

| 1,000 t/quarter, no named outage | Old best conditional ceiling | With measured direct mass |
| --- | ---: | ---: |
| Q1, all eligible | 90.5757% | 51.3393% |
| Q2, all eligible | 100% | 74.7935% |
| Both quarters, all eligible | 67.3303% | 51.3393% |
| Both quarters, one quarter of receipts eligible | 40.8732% | 31.0641% |

The measured amounts are 270.336 and 307.935 tonnes, respectively. For the two-quarter all-eligible test, knowing the timing lowers the upper limit by **15.9910 percentage points**. Removing Lynas leaves 27.0336% against an earlier 33.17745% two-quarter limit. [Marginal comparison](../outputs/conditional/rare_earths/service_envelopes/retrospective_mass_impact.csv) · [Joint comparison](../outputs/conditional/rare_earths/service_envelopes/joint_mass_impact.csv)

Across all four quarters at 1,000 t demand, full eligibility, immediate use and finite stocks, the common floor reaches 44.4891%. In the opening quarter the named pool yields 273.438737 t and the origin basket adds at most 171.452 t. The 90% test requires at least 3.65444 times those direct arrivals at the observed timing. Also excluding Japan cuts service to 34.5649%. Losing Lynas alone leaves 17.1452%, falling to 7.221% with Japan removed too. A one-quarter release lag with no pre-window import stock caps the no-outage case at 27.3439%. None of 216 retrospective combinations reaches 90% for all four quarters. These sets are conditional on specific contributions and omit unobserved routes. They leave the national service region at \([0,1]\). [Scenarios](../outputs/conditional/rare_earths/service_envelopes/retrospective_scenarios.csv) · [Stock ledgers](../outputs/conditional/rare_earths/service_envelopes/retrospective_paths.csv)

## Can Goschen feed cover both light and heavy inputs?

The [agreement and projection record](../data/processed/australian_endpoint_followup/contract_constraints.csv) links the March 26 VHM slides (pp. 4–5) to the July 2, 2026 Iluka announcement (pp. 1, 3) and VHM terms (p. 4). Iluka cites the March constituent information. Its approximate 4,900 t/y contained REO rate differs from dividing rounded 86,000 t by an approximate 18-year term. Keep both scenarios separate. The agreement covers concentrate and requires investment, funding, approvals and production conditions, with potential suspension. A blending and circuit constraint applies at Eneabba. Neither a reported administrative transition nor a take-or-pay term establishes feed timing, incremental refinery capacity, separated output, conversion rights, delivery or buyer qualification. The analysis credits **zero observed supply** from this route and leaves actual output unknown. [Original source registry](../metadata/australian_endpoint_followup_sources.json) · [Page-level checks](../data/processed/australian_endpoint_followup/claims.csv)

Ask instead what would have to be true if this feed alone supported a steady 90% of 1,000 t quarterly demand. This annual screen presumes the projected mix applies throughout, with no stock drawdown. At 25% SH, annual requirements are 1,028.7 t Nd plus Pr and 37.8 t Dy. The printed March line gives 992 t/y of NdPr in concentrate, with oxide basis unspecified on that line. Even crediting all 992 tonnes as usable light mass leaves 36.7 t/y short. Using 20.3% of 4,900 t/y gives 994.7 t/y, leaving at least 34 t/y short before losses. The reported 2.0% Dy share is assumed to represent Dy₂O₃, giving 98 t/y. At the reference yield of 0.638023719 usable Dy per tonne of separated Dy₂O₃, at least 60.455% of the projected Dy oxide pool must be separated and allocated to this route before conversion. With machining at 60% the requirement rises to 90.682%. With the alternative 86 kt over 18 years the thresholds are 62.001% and 93.002%.

Allow even the SH share \(s\) to change. Use the full 994.7 t of light mass without losses and convert all 98 t of projected Dy oxide at the reference yield. To make 3,600 t, the light cut requires \(s\ge(0.295-994.7/3600)/0.037=0.50526\). The Dy cut requires \(s\le62.526324/(3600\cdot0.042)=0.41353\). No common choice works. In general, write \(L,H\) for usable light and Dy. Each high-grade tonne saves 0.037 t of light, so the optimistic maximum is

\[
h^*=\min(H/0.042,L/0.258),\qquad
Q^*=(L+0.037 h^*)/0.295.
\]

After allocating \(h^*\), use any residual light for the low grade. A two-grade LP verifies the expressions. The reference ceiling is 3,558.59 t/y, or 88.965% coverage, falling to 86.746% under the alternative annualization. Break-even REO is 4,957.03 t/y, just 1.16% above the approximate annual figure. The comparison identifies a sensitive threshold rather than a certain deficit. The contract provides no verified annual maximum here. These sustained-average conditions do not establish quarterly sufficiency. [Twelve conditional screens](../outputs/conditional/rare_earths/service_envelopes/goschen_thresholds.csv)

## Replacement after losing Lynas

The eight prospective quarters (indices 0–7) use no DataWeb observations or Goschen supply. They repeat MP's 2026Q2 light product amount as a maintained assumption and remove all Lynas products. The independent hypothetical Dy₂O₃ schedules in tonnes are \((0,5,10,17,21,21,21,21)\) or \((0,3,5,7,9,10,10,10)\). The main ramp can qualify immediately, at index 4 with early supply discarded, or at index 2 with up to 20 t of unqualified stock retained. The assumed qualified plant cap stays at 440 t or follows \((540,540,800,1000,1000,1000,1000,1000)\). Demand is 800, 1,000 or 1,200 t per quarter. These schedules test constraints. There is no statistical distribution over the cases.

An unchanged 440 t cap and 100 t finished storage imply \(4Dz\le4(440)+100\), giving at most 46.5% for \(D=1000\). At the expanded cap and reference yield the first feasible 90% window starts at index 2. It requires 100 t of finished stock entering that quarter plus the full 800 t of new production. Retaining early raw oxide through a qualification gate at index 2 prevents that early finished stock and moves the first start to 3. Delaying qualification to 4 moves it to 4. With lower machining, immediate qualification and expansion, the first start is 3, while a gate at 4 prevents a successful four-quarter window. The smaller ramp and all 1,200 t cases fail the four-quarter test. Eleven of 48 cases have at least one qualifying window. This count is a feasibility comparison, with no implied chance of success, calendar date, or extrapolation to all 12 original forecast cells. [Cases](../outputs/conditional/rare_earths/service_envelopes/forward_scenarios.csv) · [240 windows](../outputs/conditional/rare_earths/service_envelopes/forward_windows.csv) · [Witnesses](../outputs/conditional/rare_earths/service_envelopes/forward_paths.csv)

The solver checks stock balances and primal capacities to \(10^{-7}\) before writing the ledgers. All 108 zero-storage comparisons agree with independent per-period minima to within \(5.56\times10^{-17}\). Other checks verify the grade and timing formulas and exercise inventory, admission and infeasibility cases. These are internal consistency checks. Rebuild the portfolio, prior import allocation, monthly trade and Australian endpoint ledgers before running the service builder. [Tests](../tests/test_rare_earth_service_envelopes.py) · [Validation](../outputs/diagnostics/rare_earth_service_envelopes_validation.json)
