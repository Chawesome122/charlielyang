# For a mathematical reader: where to start

**Read the [proof packet](../manuscript/proof_packet.pdf).** It is one document of about 18 pages with the model, the assumptions, the statements and the core proofs in the order in which they depend on each other. A program copies them from the paper, so the two cannot differ. Two to three hours should be enough.

**To our knowledge no human has checked any proof.** AI systems wrote them, and AI systems inside the project attacked them. That is self-review. On December 28, 2026 an AI referee outside the project confirmed the core and refuted two constructions around it ([response](../RESPONSE_TO_REFEREE.md)). **No review has covered the repairs.** No one has been contacted.

## What changed on December 30, 2026 and needs fresh eyes

In this order. None of the three carries Theorems 1 to 5.

| Priority | New proof | The question | If it fails |
|---:|---|---|---|
| 1 | **Second equilibrium**, Appendix A | Do the four cases cover every start in $[0,1]^4$? Is the gain at most $C\tau$ with one $C$? Look at starts where one target lacks nothing, where the old rule failed | The example goes. Theorem 1 keeps the word *continuous*, and uniqueness among all strategies is open again |
| 2 | **Theorem S4(b)**, Supplement S4 | Is the linear step exact, and is it a contraction of differences on one polydisc for all horizons and periods? Is the order of the constants free of circularity? | S4(a) stays. That backward induction selects our family would be numerical only |
| 3 | **Small jumps**, Supplement S4 | With $\kappa_1\ne g_l+\delta_l$, does the one-period bound hold when play or a deviation crosses the jump? | One remark on jumps goes. S3(a) and (c) do not use it |

## The three steps of the core that need an expert most

| Step | The question | If it fails |
|---|---|---|
| **Theorem 1(b)** | The proof compares the upper and lower limits of an optimal path before it knows that the path converges. Is every bound valid for a path that never settles? | Theorem 2 stays, for paths that settle. It would no longer be known when they do, except near zero response (Theorem 3(c)) or under the constant in 1(c) |
| **Theorem 4, one norm** | One norm has to make the linear operator small for both players at once, although one of its terms does not shrink with the box | The reversal would be certified in the examples only, by Theorem S2 and the certificates |
| **Which equilibrium** | Is there an accepted way to select among the equilibria of Theorem S3? | It decides how much the reversal means. **Selection is unresolved** |

More questions, in order of how much depends on them, are in the [theorem map](theorem_map.md#questions-for-a-specialist-in-differential-games).

## What stands behind each kind of statement

| Kind | Examples | What it shows |
|---|---|---|
| Written proof | Theorems 1 to 4, Corollaries 1 and 2, Theorems S3 and S4 | As much as the argument. No program tests its assumptions |
| Program check of a written argument | Theorem 5, Theorems S1 and S2 | That the listed inequalities hold. That they give an equilibrium is written |
| Exact example | The worked example in Section 6, Table 4 at zero response | That the formula gives these numbers |
| Numerical | Anything beyond a certified range, sizes of other equilibria | Only what was computed |
| Empirical | Tables 2 and 7, Propositions 10 and 11 applied to records | Nothing about any theorem |

## Reproduce

Python 3.10 or later. The first two need nothing else.

```bash
python3 -I certificates/verify_benchmark.py
```

```bash
python3 -I certificates/verify_reversal.py certificates/reversal.json
```

```bash
python3 -m pytest -q tests/test_weak_response.py tests/test_retaliation_reading.py tests/test_review_corrections.py
```

The [certificates page](../certificates/README.md) lists the longer ones. The full run is `python scripts/replicate.py`, 45 to 75 minutes on four cores. It ends with exit code 1, because one licensed original (R02) is not distributed.

## Where errors were found before

Each was found by a reader and none by a program.

| Error | Where | Found by |
|---|---|---|
| The neutrality term of the linear operator was dropped in the first existence proof | Theorem 5(a) | The lead AI |
| A system of 32 equations for rest states left out policy curvature | Withdrawn | AI referee |
| The proof for binding limits assumed the field it was building, and used the order of regions before proving it | Theorem S1 | AI referee, then two internal workers |
| The rival's reply to the controller's pipeline was missing | Theorem 4 | AI referee, then three internal derivations |
| "More than half" was false at the upper limit | Theorem 2 | A supervisor who works through another AI system |
| Uniqueness was called open. A second equilibrium exists | Theorem 1 | Internal worker |
| **The rule of that second equilibrium fails** where one target lacks nothing. The gain is 679/260739 | Around Theorem 1 | Outside AI, December 28 |
| The affine function behind the small jumps need not exist | Supplement S4 | Outside AI, December 28 |
| A bound for iterates was used as a contraction of differences | Theorem S4(b) | Outside AI, December 28 |
| Existence was used and not stated. Then its bound was stated without its dependence on the box | Theorem 3 | Internal worker |
| Equilibria with rising leverage were presented as if nothing else lay nearby | Theorem 4 at the examples | Internal worker |

The [page before December 30](superseded/independent_review_packet_before_20261230.md) and an older [full list](superseded/independent_review_packet_before_20261227.md#differential-games-or-optimal-control-read-these-pages) are kept.

## Readers from other fields

An economist should start with the [overview for economists](economics_reader_overview.md). For trade data the open questions are these.

1. Is HS 8486.20 the right line for restricted machines?
2. Is Malaysia's $36m of exports against China's $1.6bn of imports in 2024 a known reporting pattern?
3. Is the reading of Japan's "final destination" right for magnets shipped through a third country?
4. Are one or two months at sea reasonable limits for these goods?

## Pinned inputs

| Input | Pin |
|---|---|
| Game parameters, `configs/game.yaml` | SHA256 `8c36ca06ed22e8ca42516c2b677cadea4b0a82e21065b77c103538cc2e0c0d3b` |
| Locked Australian predictions | SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a` |
| All code, inputs, certificates and outputs | [Run manifest](../outputs/run_manifest.json) |
| Information cutoff | October 11, 2026 |

**What to return:** the version read, errors by theorem, and conclusions that exceed their support. "I could not follow this step" is a useful finding.
