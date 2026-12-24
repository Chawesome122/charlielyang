# How do the results compare with earlier work?

Updated December 24, 2026. **No statement here is a priority claim.** We read nine texts in full or in part and checked none of their proofs. A specialist must check the comparison before submission.

## What survives the comparison

1. **A sign and a share, for all parameter values.** Without complementarity, a target's stronger positive response strictly lowers long-run leverage at every positive parameter value. More than half of the loss, in logs, is the restrictor's own withdrawal. [Theorem B](uncoupled_theorem.md) proves both by hand. We did not find such a statement in what we read.
2. **Exact equilibria with a binding limit,** in a game with four states and no noise. [Theorem 3](binding_action_theorem.md) is the strongest mathematical claim and the least secure one. It is under review.
3. **An account of why the loss is hard to see,** joined to two active chokepoints. The parts are standard. The combination is ours.

What does *not* survive: that a country may hold back today to keep a rival dependent. Becko and O'Connor have that idea. So do older papers on sellers who deter a substitute.

## What kind of result is each one?

| Result | Kind | Closest earlier work |
|---|---|---|
| Theorem A, equilibrium without complementarity | New statement, standard tools (contraction, first-order condition) | Poncin 2020 also restricts each country to its own stock |
| Theorem B, erosion and the restrictor's share of it | New statement, short proof | None found |
| Theorem 1, interior equilibria | Known method adapted to this game, computer-assisted | Bressan and Nguyen 2018, one state |
| Theorems 2 and 5, rest state and signs | Computer-assisted application at one parameter set | Standard contraction and enclosure methods |
| Theorem 3, binding limit | New proof for this structure, **not yet confirmed by anyone else** | Rowat 2007 for one bounded linear-quadratic class. Hamadène and Mannucci 2018 with noise |
| Theorem 4, first-order parts | New calculation, standard perturbation | None found for this decomposition |
| Proposition 6, backfiring | Elementary | |
| Theorems 7 and 8, bounded drift and imprecise data | Partial identification applied to this model | Standard interval arguments |
| Theorem 9, policy that reacts | Classic simultaneity bias, computed in this model | Textbook |
| Propositions 10 and 11, labels and flows | Accounting identities | |
| Tables of demand paths and the .7 responses | Numerical examples at hypothetical parameters | |

## The closest economics

| | Becko and O'Connor 2024 | Bai, Jin and Lu 2023 | Bertinelli, Poncin and Zou 2019, and Poncin 2020 | Here |
|---|---|---|---|---|
| Choice | Peacetime trade taxes and subsidies, and threats | Trade and innovation policy | Extraction from finite reserves | Restriction of a chokepoint |
| Who is strategic | Home commits. Foreign chooses a geopolitical action. An extension gives it trade policy and subsidies | One government. Nash tariffs in an extension | Two suppliers | Two governments, each restricting the other |
| Time | Two dates, peace and conflict | Infinite horizon | Continuous, with an entry date | Continuous, infinite horizon |
| Equilibrium | Commitment | Ramsey and Markov | Open-loop. The dissertation also solves Markovian strategies in each country's own reserves | Feedback on the state, checked against all measurable deviations |
| Does restriction change the rival's capability? | Yes, through private investment | Yes, through innovation | No. The rival's reserves do not respond | Yes, with an unknown sign |
| Main finding | Peacetime policy should build foreign capital that makes foreign prices more sensitive to trade. In the calibration it promotes trade with China | Only the Markov government subsidizes its own innovation when private innovation is efficient | The entrant waits until reserves are equal. Open-loop play pays more overall | Response lowers leverage, mostly through the restrictor's own withdrawal |

- **What theirs have and ours lacks.** Becko and O'Connor and Bai, Jin and Lu have households, prices and welfare. Ours takes payoffs as given. That is a weakness.
- **Commitment.** We solve no commitment problem and cannot say how the result would change under one.
- **Direction.** In Bai, Jin and Lu a higher export tax can discourage foreign innovation, so the dynamic motive can call for more restriction. Here a restriction can build the target's capability and then calls for less. Which applies is an empirical question that we leave open.
- **Sellers and substitutes.** Harris and Vickers 1995 study an exporter whose customer invents a substitute. In Gerlagh and Liski 2011 a seller raises supply to compensate a buyer for waiting. We read only the abstracts. The restraint in our game has the same motive.

## The closest mathematics

| Work | Setting | Result | What it means for us |
|---|---|---|---|
| Bressan and Priuli 2006 | One state, infinite horizon | Existence, uniqueness in some cases, a game with infinitely many equilibria | No claim about how many equilibria exist |
| Bressan and Nguyen 2018 | One state, near linear-quadratic | Solutions survive small nonlinear changes. Generically there is one or infinitely many | Our Theorem 1 asks the same question with four states |
| Priuli 2006 | One state, costs with a kink | One, none or infinitely many admissible solutions | Existence cannot be assumed, even in simple games |
| Hamadène and Mannucci 2018 | Bounded controls, noise in every state, finite horizon | Regular values and Nash equilibria | Noise smooths the equations. We have none |
| Rowat 2007 (abstract) | Linear-quadratic, controls bounded below | A linear solution and a condition for a continuum of others | Limits on actions can multiply equilibria |
| Varga and others 2026 | Linear-quadratic with input limits | Approximate equilibria by predictive control. A bound on the distance between paths in the unconstrained case | They treat the exact constrained solution as intractable. Theorem 3 gives exact ones, for a few parameter sets |

**The price of Theorems 1 and 3 is generality.** Published theorems cover open sets of games. Each of our certificates covers one parameter point or a small box.

## Other work

| Work | Read as | Known from it | What differs here |
|---|---|---|---|
| Farrell and Newman 2019 (R01) | Abstract | Network position gives coercive power | We take the power as given and study how it decays |
| Clayton, Maggiori and Schreger (R02), [NBER 33309](https://www.nber.org/papers/w33309) | Original, earlier in the project | Coercion and other countries' security policies fragment trade | Dependence falls through a law of motion that restriction speeds up |
| Liu, Rotemberg and Traiberman 2026 (R36) | Abstract | Sabotage of foreign productivity can be nonmonotone in trade policy | We separate falling leverage from falling payoff |
| ["The Dynamics of Evasion"](https://ceepr.mit.edu/workingpaper/the-dynamics-of-evasion-the-price-cap-on-russian-oil-exports-and-the-amassing-of-the-shadow-fleet/) | Search summary | A target invests in evasion under a price cap | One restrictor and one target there |
| Bressan and Shen 2004 | Abstract | Value equations can be ill-posed | We meet the same obstacle and work with analytic functions |
| Anwar and others 2024 (R05), Hu and others 2024 (R06), Hayakawa and Yang 2026 (R07) | Abstracts | Mixed effects of export controls on research and patents | None measures qualified output |

## What could not be read

| Text | Why |
|---|---|
| Bai, Jin and Lu, July 2024 and journal versions | NBER and the journal site refuse automated access (403). Our comparison rests on the September 2023 version |
| Zou, Poncin and Bertinelli 2022 (R04), published version | The [repository](https://orbilu.uni.lu/handle/10993/50252) offers it only on request to the author. No one was contacted. We read the [2019 preprint](https://orbilu.uni.lu/handle/10993/39982) by the same authors and the [dissertation](https://orbilu.uni.lu/handle/10993/43749) instead |
| Harris and Vickers 1995, Gerlagh and Liski 2011, Rowat 2007 | Only abstracts and bibliographic records were open to us |

An unread text supports no claim of novelty here. Versions, digests and retrieval times are in the [source record](../metadata/theory_literature_sources.json). The texts are copyrighted and are not in Git.
