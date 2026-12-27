> **Superseded on December 27, 2026.** Kept as a record. Current version: [../independent_review_packet.md](../independent_review_packet.md)

# Packet for an independent reviewer

Two to three hours are enough for the first part. No human reviewer has been contacted. The paper has not been cleared for publication.

**Who has read what.** An AI referee outside the project read commit `78773f8` and began a second review of `23490a9`. AI workers inside the project derived the present results again or attacked them on December 26, 2026. **No human specialist has read any proof.**

## The paper in five lines

1. Two countries restrict each other. A restriction may speed up its target's capability.
2. If the restrictions do not interact, a stronger response lowers long-run leverage wherever play settles (Theorem 2, and Theorem 3 for other functions). It settles for responses up to $k/a$ (Theorem 1).
3. If they interact, the sign can turn. A controller that suffers enough from its rival can want a stronger target. If that motive is strong enough, its leverage rises with the target's response, and in our examples both restrict more (Theorem 4, Corollary 1, Theorem S2). There other equilibria can lie next to these, and the sign then depends on which are compared (Theorem S3, proved without pipeline damage to the controller). With short periods and a distant last date backward induction selects ours, but the argument is fragile (Theorem S4). At the baseline leverage falls (Theorem 5). Exact equilibria on both sides are certified.
4. The controller's own easing hides the effect in data (Proposition 9).
5. Two active cases show recorded shares falling. The records do not show who controls the goods, or any adaptation.

[Paper](../../manuscript/revised_paper.pdf) · [Supplement](../../manuscript/revised_supplement.pdf) · [What depends on what](../theorem_map.md) · [One record per claim](../evidence_to_claims.md)

## Differential games or optimal control: read these pages

| Order | Result | Statement | Proof | Longer version |
|---:|---|---|---|---|
| 1 | Theorems 1 to 3, second equilibrium | Section 5 | Appendix A | [Note](../uncoupled_theorem.md) |
| 2 | Theorem 4 and Corollary 1 | Section 6 | Appendix B | [Note](../weak_response_theorem.md) |
| 3 | Theorem 5(a) | Section 7 | Appendix B, Supplement S1 | [Note](../feedback_certificates_review.md) |
| 4 | Theorem 5(b) to (d) | Section 7 | Supplement S2 | [Note](../equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) |
| 5 | Theorem S2 | Supplement S4 | Same argument as rows 3 and 4 | [Note](../weak_response_theorem.md#the-total-can-turn-as-well) |
| 6 | Theorem S3 | Supplement S4 | Same place | [Note](../weak_response_theorem.md#other-equilibria-theorem-s3) |
| 7 | Theorem S4 | Supplement S4 | Same place | [Note](../weak_response_theorem.md#a-last-date-selects-this-family-theorem-s4) |
| 8 | Theorem S1 | Supplement S3 | Supplement S3 | [Note](../binding_action_theorem.md) |

**The questions**, in order of how much depends on the answer, are in the [theorem map](../theorem_map.md#questions-for-a-specialist-in-differential-games). Row 1 carries the general answer, row 2 the case in which it turns, and rows 3 and 4 the baseline. Row 6 limits what row 2 says, and row 7 answers it in part. Row 8 has the longest proof and nothing else depends on it.

**Where errors were found before.** Knowing this may save time.

| Error | Where | Found by |
|---|---|---|
| The neutrality term of the linear operator was dropped in the first existence proof | Theorem 5(a) | The lead AI |
| A system of 32 equations for rest states left out policy curvature | Withdrawn | AI referee |
| The proof for binding limits assumed the field it was building | Theorem S1 | AI referee |
| The rebuilt proof used the order of regions before proving it, and called an index a gradient | Theorem S1 | Two internal workers. The referee had flagged the second point |
| The printed conditions left out bounds on a ratio that the program uses | Theorem S1 | A third internal worker |
| The rival's reply to the controller's pipeline was missing | Theorem 4 | AI referee, then three internal derivations |
| "More than half" was false at the upper limit | Theorem 2 | A supervisor who works through another AI system |
| "Loses more than twice what it gains", without pipeline damage | Text around Corollary 1 | Internal worker, by a counterexample |
| Uniqueness was called open. A second equilibrium exists | Theorem 1 | One internal worker |
| Existence was used and not stated, and a formula could take the root of a negative number | Theorem 3 | One internal worker |
| "Both restrict more" was stated without the conditions under which it is proved | Text around Corollary 1 | One internal worker |
| Equilibria with rising leverage were presented as if nothing else lay nearby. A continuum does | Theorem 4 at the examples, Theorem S2 | One internal worker |
| "The one analytic family through the static equilibrium", in a draft of the text on Theorem S3. There are infinitely many | Text around Theorem S3 | One internal worker |
| The bound for existence depends on the box | Theorem 3 | The same worker |
| Integers could wrap around in the fast route of the exact verifier. No pinned file was affected | `verify_certificate.py` | The same worker |

## Economics

1. Is the payoff in equation (2) a fair minimal model? Gains are proportional to what the target lacks. That drives the doubling of the loss in Theorem 2. Theorem 3 shows what other powers do.
2. Is the interaction term $q_iu_iu_j$ the right way to model retaliation? The reversal rests on it. The wish for a stronger target does not.
3. Is the bias in Proposition 9 already standard in work on endogenous sanctions?
4. Section 9 reads both cases through the model without testing it. Is that boundary clear throughout?

## Trade data

5. Is HS 8486.20 the right line for restricted machines?
6. Is Malaysia's $36m of exports against China's $1.6bn of imports in 2024 a known reporting pattern?
7. Is the reading of Japan's "final destination" right for magnets shipped through a third country?
8. Are one or two months at sea reasonable limits for these goods?

## Run the certificates

Python 3.10 or later is enough, except where NumPy is named.

| Command | Covers | Time |
|---|---|---|
| `python3 -I certificates/verify_benchmark.py` | Constants in the proof of Theorem 1, withdrawal shares, two examples for Theorem 3, second equilibrium | 1 s |
| `python3 -I certificates/verify_reversal.py certificates/reversal.json` | Three equilibria near zero response in which leverage rises | 1 s |
| `python3 -I certificates/verify_ray.py` | Theorem S2: leverage rises on three ranges, 28 cells, two programs each. Needs NumPy | 2 min |
| `python3 -I certificates/verify_attribution.py` | Attribution and shipping bounds | 1 s |
| `python3 -I certificates/verify_certificate.py certificates/response_square.json.gz` | Theorem 5(a) on 139 cells, integer arithmetic | Long |
| `python3 certificates/verify_difference.py certificates/response_square.json.gz` | Theorem 5 on 139 cells, second program. Needs NumPy | 3 min |

[All programs, files and what a pass means](../../certificates/README.md). The programs check inequalities. The step from these to an equilibrium is a written argument.

The full run takes 45 to 75 minutes on four cores. It ends with exit code 1, because one licensed original (R02) is not distributed.

```bash
python scripts/replicate.py
```

## Pinned inputs

| Input | Pin |
|---|---|
| Game parameters, `configs/game.yaml` | SHA256 `8c36ca06ed22e8ca42516c2b677cadea4b0a82e21065b77c103538cc2e0c0d3b` |
| Locked Australian predictions | SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a` |
| All code, inputs, certificates and outputs | [Run manifest](../../outputs/run_manifest.json). It lists every tracked file except those it [names as left out](../../src/weaponized/reporting/committed_claims.py) |
| Information cutoff | October 11, 2026 |

## What to return

A dated report that names the version read, lists errors by theorem and says which conclusions exceed their support. "I could not follow this step" is a useful finding.
