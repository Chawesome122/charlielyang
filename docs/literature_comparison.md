# How do the results compare with earlier work?

Updated December 23, 2026. **No statement here is a priority claim.** We read five of these papers in full text or in part and checked none of their proofs. A specialist must check the comparison before submission.

## The three closest papers

| | Bai, Jin and Lu | Bressan and Priuli 2006 | Bressan and Nguyen 2018 |
|---|---|---|---|
| Question | How should a country use trade and innovation policy when it changes a rival's innovation? | Do feedback equilibria exist on an infinite horizon? | Do linear-quadratic equilibria survive nonlinear perturbation? |
| State | Many countries and sectors | One dimension | One dimension |
| Main result | Dynamic motive to influence foreign innovation, under commitment (Ramsey) and without it (Markov) | Existence, uniqueness in some cases, and an example with infinitely many equilibria | They survive small perturbations. Generically there is one or infinitely many |
| Version read | [Working paper, September 2023](https://econ.la.psu.edu/wp-content/uploads/sites/5/2023/08/Technological-Rivalry-and-Optimal-Dynamic-Policy-in-an-Open-Economy.pdf) | [Preprint, 2005](https://arxiv.org/pdf/math/0505212) | [Preprint, 2016](https://tnguye13.math.ncsu.edu/ih-game52.pdf) |

### What Bai, Jin and Lu already have

- **Policy that shapes foreign technology.** This idea is theirs and not ours.
- **Commitment against no commitment.** Only the Markov government subsidizes its own innovation when private innovation is efficient. We solve no commitment problem and cannot say how our result would change under one.
- **Restraint and restriction.** With their preferences the dynamic motive raises or lowers the export tax depending on one parameter. A higher tax can discourage foreign innovation. In our game a restriction can build the target's capability. The two motives can therefore have opposite signs.

What differs here: both sides restrict at once and react to the state, along the whole path. Their main analysis has a passive foreign government, and they treat Nash tariffs in an extension around the steady state. Their model has households, prices and welfare. Ours has none of these and takes payoffs as given, which is a weakness.

### What the mathematics papers already have

- **The question.** At zero response our game is linear-quadratic, and the response makes it nonlinear. Bressan and Nguyen ask exactly whether equilibria survive such a change, for one state.
- **A warning.** A one-state linear-quadratic game can have infinitely many feedback equilibria. We have no reason to think four states are better behaved. We claim uniqueness only near each computed solution.

What differs here: four states, responses of stated size (up to .7) instead of "small enough", and cases with a binding limit. The price is generality. Their theorems cover open sets of games. Each of our certificates covers one parameter point or a small box.

## Other work

| Work | Read as | Known from it | What differs here |
|---|---|---|---|
| Farrell and Newman 2019 (R01) | Abstract | Network position gives coercive power | We take the power as given and study how it decays |
| Clayton, Maggiori and Schreger (R02), [NBER 33309](https://www.nber.org/papers/w33309) | Original, earlier in the project | Coercion and other countries' security policies fragment trade | Dependence falls through a law of motion that restriction speeds up |
| Zou, Poncin and Bertinelli 2022 (R04) | Search summary of the abstract | U.S. and Chinese supply of rare earths from finite reserves, under open-loop and Markovian play. Payoffs are higher overall under open-loop play | There the choice is when and how much to extract. Here it is how much to restrict |
| Liu, Rotemberg and Traiberman 2026 (R36) | Abstract | Sabotage of foreign productivity can be nonmonotone in trade policy | We separate falling leverage from falling payoff |
| ["The Dynamics of Evasion"](https://ceepr.mit.edu/workingpaper/the-dynamics-of-evasion-the-price-cap-on-russian-oil-exports-and-the-amassing-of-the-shadow-fleet/) | Search summary | A target invests in evasion under a price cap | One restrictor and one target there |
| Bressan and Shen 2004 | Abstract | Value equations can be ill-posed | We meet the same obstacle and work with analytic functions |
| Priuli 2006, [non-smooth costs](https://arxiv.org/abs/math/0609729) | Introduction | One, none or infinitely many admissible solutions, depending on slopes | Our costs are smooth |
| Varga and others 2026, [preprint](https://arxiv.org/pdf/2610.04614) | Abstract and introduction | Predictive control that approximates feedback equilibria, with a bound on the distance between paths | Bounds for an approximation. Ours prove an exact equilibrium near a computed one |
| Anwar and others 2024 (R05), Hu and others 2024 (R06), Hayakawa and Yang 2026 (R07) | Abstracts | Mixed effects of export controls on research and patents | None measures qualified output |

## What the paper adds, without a claim of priority

1. Certified feedback equilibria for a coupled nonlinear game with four states. The interior cases have been checked by an AI referee. The cases with a binding limit have not.
2. A closed form for how a target's response lowers leverage, with a separate part for restraint in advance.
3. The direction of bias when policy reacts to capability, computed inside the model.

## What is not new

- That policy can be used to influence foreign technology, or that adaptation limits coercion.
- That policy endogeneity biases a regression.
- Computer-assisted proof by contraction near a numerical solution.

## What could not be read

| Text | Why |
|---|---|
| Bai, Jin and Lu, July 2024 and journal versions | NBER and the journal site refuse automated access (403) |
| Zou, Poncin and Bertinelli 2022, and the related [dissertation](https://orbilu.uni.lu/bitstream/10993/43749/1/Dissertation_Poncin_2020_13.pdf) | The repository's security certificate could not be verified here, and we did not bypass the check |

Versions, digests and retrieval times are in the [source record](../metadata/theory_literature_sources.json). The texts are copyrighted and are not in Git.
