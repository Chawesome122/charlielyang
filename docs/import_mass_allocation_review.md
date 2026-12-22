# Conditional mass bounds from matched customs records

The [monthly workbook](monthly_magnet_trade_review.md) supersedes these allocation intervals for retrospective calendar weights. They remain the information baseline for measuring the [improvement in conditional service bounds](rare_earth_service_envelopes_review.md).

The later DataWeb workbook reports 3,683,874 kg of U.S. general imports under HTS 8505.11.00.70 over January–July 2026. All 41 positive-mass countries match exactly across that interval on separate measures of UN pieces and FOB value. The matching months have archived publication clocks by October 11. The DataWeb workbook itself has a December 6 UTC creation clock. Its weights are retrospective and enter no forecasts at earlier information origins.

Let \(K_p\) be a partner's seven-month kilograms and \(S_p\) the months in which it records positive UN pieces or FOB value. The conditional support assumption for matching partners is that their kilograms can be allocated arbitrarily across \(S_p\). All months remain possible for an unmatched partner. The model uses no pieces-to-weight or value-to-weight conversion. A matched positive reporting month can have zero allocated kilograms in this relaxed set. For any window \(T\), the sharp total minimum and maximum are
\[
\left[\sum_{p:S_p\subseteq T} K_p,\ \sum_{p:S_p\cap T\ne\varnothing} K_p\right].
\]
Each endpoint follows by allocating each origin's entire weight either inside or outside \(T\) whenever possible. The windows share partner totals, so endpoint choices across different windows need not be jointly feasible. China and other-origin mass can be optimized separately. Share calculations restrict to allocations with positive aggregate mass. Twenty independent linear programs check the analytical total endpoints.

The quarterly bounds remain wide. Q1 lies between 7 and 3,682,526 kg and Q2 between 849 and 3,683,368 kg. The China-origin share in either quarter can be zero or greater than 99.97% in the relaxed set. Exact matching of counts and values establishes a useful scope comparison but cannot recover the monthly mass path. [Bounds](../outputs/conditional/rare_earths/import_mass_allocation/conditional_mass_bounds.csv)

China accounts for 3,019,826 kg, or 81.974%, in the seven-month basket. Excluding recorded China origin leaves at most 664,048 kg, or 18.026%, that could qualify as fully China-free within the same recorded basket. The lower bound is zero since other recorded origins may use Chinese upstream material. Removing Japan, the largest remaining country by mass, lowers the ceiling to 299,638 kg, or 8.134%, under a fixed-basket/no-replacement accounting exercise. An origin is a customs label. Corporate ownership, upstream origin, buyer qualification, demand and replacement flows are unobserved. [Origin removal](../outputs/conditional/rare_earths/import_mass_allocation/recorded_origin_removal.csv)
