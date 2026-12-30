# For a mathematical reader: where to start

> **Superseded on December 30, 2026.** It said that a second equilibrium had been established. The rule it described is refuted. Kept as it was, with links adjusted.

**Read the [proof packet](../../manuscript/proof_packet.pdf).** It is one document of about 18 pages with the model, the assumptions, the statements and the core proofs in the order in which they depend on each other. A program copies them from the paper, so the two cannot differ. Two to three hours should be enough.

**To our knowledge no human has checked any proof.** AI systems wrote them, and AI systems inside the project attacked them. That is self-review. No one has been contacted.

## The three steps that need an expert most

| Step | The question | If it fails |
|---|---|---|
| **Theorem 1(b)** | The proof compares the upper and lower limits of an optimal path before it knows that the path converges. Is every bound valid for a path that never settles? | Theorem 2 stays, for paths that settle. It would no longer be known when they do, except near zero response (Theorem 3(c)) or under the constant in 1(c) |
| **Theorem 4, one norm** | One norm has to make the linear operator small for both players at once, although one of its terms does not shrink with the box | The reversal would be certified in the examples only, by Theorem S2 and the certificates |
| **Which equilibrium** | The rule in the second equilibrium jumps, and the state equation then has several solutions. Is the limit of play with short periods an acceptable choice? And is there an accepted way to select among the equilibria of Theorem S3? | The first affects one example. The second decides how much the reversal means |

More questions, in order of how much depends on them, are in the [theorem map](../theorem_map.md#questions-for-a-specialist-in-differential-games).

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
python3 -m pytest -q tests/test_weak_response.py tests/test_retaliation_reading.py
```

The [certificates page](../../certificates/README.md) lists the longer ones. The full run is `python scripts/replicate.py`, 45 to 75 minutes on four cores. It ends with exit code 1, because one licensed original (R02) is not distributed.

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
| Existence was used and not stated. Then its bound was stated without its dependence on the box | Theorem 3 | Internal worker |
| Equilibria with rising leverage were presented as if nothing else lay nearby | Theorem 4 at the examples | Internal worker |

The [full list](independent_review_packet_before_20261227.md#differential-games-or-optimal-control-read-these-pages) is kept.

## Readers from other fields

An economist should start with the [overview for economists](../economics_reader_overview.md). For trade data the open questions are these.

1. Is HS 8486.20 the right line for restricted machines?
2. Is Malaysia's $36m of exports against China's $1.6bn of imports in 2024 a known reporting pattern?
3. Is the reading of Japan's "final destination" right for magnets shipped through a third country?
4. Are one or two months at sea reasonable limits for these goods?

## Pinned inputs

| Input | Pin |
|---|---|
| Game parameters, `configs/game.yaml` | SHA256 `8c36ca06ed22e8ca42516c2b677cadea4b0a82e21065b77c103538cc2e0c0d3b` |
| Locked Australian predictions | SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a` |
| All code, inputs, certificates and outputs | [Run manifest](../../outputs/run_manifest.json) |
| Information cutoff | October 11, 2026 |

**What to return:** the version read, errors by theorem, and conclusions that exceed their support. "I could not follow this step" is a useful finding.
