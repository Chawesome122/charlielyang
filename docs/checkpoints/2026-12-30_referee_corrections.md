# Ledger, December 30, 2026: corrections after the outside AI review

Start: [`97eb6b7`](https://github.com/Chawesome122/charlielyang/commit/97eb6b7af4ff7d5093125083df6543c05d806f1d). Information cutoff October 11, 2026, unchanged. One lead, no other agents. [Response, point by point](../../RESPONSE_TO_REFEREE.md)

## Before any change

The branch and its remote were at `97eb6b7`, main at `4abbae7`, and the tree was clean. The register of 186 claims matched the committed files.

## What changed

| Item | Before | Now |
|---|---|---|
| Second equilibrium | Strict comparison without pipeline damage. Refuted | Full values, closed set, proof for every start at zero response |
| Same, at responses .35 and .7 | Read as an equilibrium | A comparison along one path |
| Small jumps | An affine level taken for granted | Needs $\kappa_1\ne g_l+\delta_l$ |
| Theorem S4(b) | Bound on iterates used for differences | Exact linear step and contraction of differences |
| Theorem 1, proof | Two bounds without the cap, limits of "the" control | Cap written, continuous version named |
| Theorem S1, proof | Index "is not" the derivative | Need not equal it |
| Magnets, June to November 2024 | 51% | 51.2%, with its assumptions |
| Commands | One without its argument, one that failed under `-I` | Both run |
| After the full report arrived, later on the same day | Answered from a summary | Six small changes to the text ([response, Section 11](../../RESPONSE_TO_REFEREE.md#11-what-the-full-report-adds)). No statement was weakened except Corollary 2(c), which now asks for $t_j,\theta_j>0$. No program or saved result changed, so the full runs were not repeated |

## Tried and dropped

1. **Only changing the inequality.** Works at each start as periods shrink, which meets the paper's definition. Not for all starts at once, so a stronger rule was chosen.
2. **The second equilibrium at positive responses.** The step "the rival restricts at once" fails there. Not pursued, and the claim is withdrawn.

## Certificates

**Reconstructed by hand in this session** from the game, then compared with the code:

- `verify_certificate.py`: residual, cross term, reaction matrix, lower bounds of the diagonal speeds, the one-step bound, the table for the two-step bound, **the bound beyond the table**, the fixed-point ball $4qG^2E<1$, the error of the policy, and the derivative bound
- `verify_rest.py`: the squeeze of paths, the contraction, the implicit derivatives, the shares
- `verify_ray.py`: the derivative along the ray, the joins of the cells, the start at zero response
- `verify_binding.py`: the 15 differential equations where one limit binds, the jump of second derivatives at the exit, the falls of multiplier and free action, the part where both limits bind, and how the index covers the region
- `verify_weighted.py`: the finite columns with raised weights, the least share of the rival's pipeline after one step at both ends of each band, the cells of shares, the direction of every rounding, and how the range of the weights enters the fixed-point ball. Three of the 24 certificates of Theorem S1 use it
- `verify_difference.py`: the rounding terms of its polynomials, its operator bound and its smaller ball

The last two were read after the release code was fixed. Nothing had to be changed.

The three registered commands were run once more on the release code, after the last change to the programs. All exit with 0, with 28 of 28 cells and 24 of 24 certificates. The two thinnest margins are multiplier falls of at least .0000497 (`wide[1/2,1/2]`) and .0000833 (`wide[2/5,-2/5]`). Both are printed as `0.0000` and both are positive.

**Bound beyond the table.** Let $a\in[0,\omega]$ be the one-step ratio at exponent $e$. After one step the exponent is $e+m-1_l$, and the ratio is at most
$$a+\frac{(L_m-a\mu_m)^++(a\mu_l-L_l)^+}{\rho_i+\mathrm{reach}-\mu_l}.$$
Summed over $m$ with the coefficients as weights, this is convex in $a$, so it lies below its chord. In the shares $\mu_le_l/(\rho_k+\mu\cdot e)$, which sum to less than one, the column is then a quadratic form with nonnegative coefficients. Pólya's coefficients bound it on the simplex. **This needs a positive denominator, which no program tested.** The speeds are at most 1.73 in all 210 certificates and the table reaches at least 4. Three programs now refuse otherwise. `verify_weighted.py` already asked for more.

**Replayed in this session**

| Command | Result |
|---|---|
| `python3 -I certificates/verify_benchmark.py` | Exit 0 |
| `python3 -I certificates/verify_ray.py certificates/stronger_response.json.gz` | Exit 0. 28 of 28 cells, each by two programs |
| `python3 -I certificates/verify_binding.py certificates/binding.json.gz certificates/binding_wide.json.gz` | Exit 0. 24 of 24 verified, none refused, in 730 seconds. An earlier run without `-I` gave the same. Both ran before the new condition was built in. The release pipeline runs with it |

The 139 cells of Theorem 5 run in the release pipeline by both programs. See the release record.

**Sampled only.** A [new program](../../scripts/sample_enclosures.py) evaluates the game from its own formulas at random points and exponents up to 80, in all 28 cells of Theorem S2 and in 24 of the 139 cells of Theorem 5. No bound was exceeded. The largest sampled values are .80 of the bound for the residual, .999 for the one-step norm and .98 for the two-step norm. The signs of the slopes agree at every sampled response. This can refute a bound and does not prove one. [Values](../../outputs/scenario/review_corrections/enclosure_samples.csv)

**Not checked again by hand**

- `verify_difference.py` from the box onward: the sensitivities and signs on a tile. Replayed, and compared with direct values by tests
- `verify_connection.py`, the bounds behind the joins of the 139 cells. Its argument was read. Replayed

**All of this is the author's side.** Nobody outside has checked the full enclosures.

## Release

See [CLAUDE_HANDOFF.md](../../CLAUDE_HANDOFF.md) for commits, counts and hashes.
