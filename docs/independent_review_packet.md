# Packet for an independent reviewer

Two to three hours are enough for the first part. No human reviewer has been contacted. The paper has not been cleared for publication.

**Who has read what.** An AI referee outside the project read commit `78773f8` and began a second review of `23490a9`. AI workers inside the project derived the present results again or attacked them on December 26, 2026. **No human specialist has read any proof.**

## The paper in five lines

1. Two countries restrict each other. A restriction may speed up its target's capability.
2. If the restrictions do not interact, a stronger response lowers long-run leverage wherever play settles (Theorem B). It settles for responses up to $k/a$ (Theorem A).
3. If they interact, the sign can turn. A comparison of two flows says when, near zero response (Corollary 1). Exact equilibria on both sides are certified.
4. The controller's own easing hides the effect in data (Theorem 9).
5. Two active cases show recorded shares falling. The records do not show who controls the goods, or any adaptation.

[Paper](../manuscript/revised_paper.pdf) · [What depends on what](theorem_map.md) · [One record per claim](evidence_to_claims.md)

## Differential games or optimal control: read these pages

| Order | Result | Statement | Proof | Longer version |
|---:|---|---|---|---|
| 1 | Theorems A and B, second equilibrium | Sections 5.1 and 6.2 | Appendix A | [Note](uncoupled_theorem.md) |
| 2 | Theorem 4 and Corollary 1 | Section 6.3 | Appendix E, first three parts | [Note](weak_response_theorem.md) |
| 3 | Theorem 1 | Section 5.2 | Appendix B | [Note](feedback_certificates_review.md) |
| 4 | Theorems 2 and 5 | Sections 5.2 and 6.3 | Appendix C | [Note](equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) |
| 5 | Theorem 3 | Section 5.2 | Appendix D | [Note](binding_action_theorem.md) |

**The questions**, in order of how much depends on the answer, are in the [theorem map](theorem_map.md#questions-for-a-specialist-in-differential-games). Rows 1 and 2 carry the paper. Row 5 has the longest proof and nothing else depends on it.

**Where errors were found before.** Knowing this may save time.

| Error | Where | Found by |
|---|---|---|
| The neutrality term of the linear operator was dropped in the first existence proof | Theorem 1 | The author |
| A system of 32 equations for rest states left out policy curvature | Withdrawn | AI referee |
| The proof for binding limits assumed the field it was building | Theorem 3 | AI referee |
| The rebuilt proof used the order of regions before proving it, and called an index a gradient | Theorem 3 | Two internal workers. The referee had flagged the second point |
| The rival's reply to the controller's pipeline was missing | Theorem 4 | AI referee, then three internal derivations |
| "More than half" was false at the upper limit | Theorem B | Supervisor |
| Uniqueness was called open. A second equilibrium exists | Theorem A | One internal worker |

## Economics

1. Is the payoff in equation (2) a fair minimal model? Gains are proportional to what the target lacks. That drives the doubling of the loss in Theorem B.
2. Is the interaction term $q_iu_iu_j$ the right way to model retaliation? The sign reversal rests on it.
3. Is the bias in Theorem 9 already standard in work on endogenous sanctions?
4. Section 8 reads both cases through the model without testing it. Is that boundary clear throughout?

## Trade data

5. Is HS 8486.20 the right line for restricted machines?
6. Is Malaysia's $36m of exports against China's $1.6bn of imports in 2024 a known reporting pattern?
7. Is the reading of Japan's "final destination" right for magnets shipped through a third country?
8. Are one or two months at sea reasonable limits for these goods?

## Run the certificates

Python 3.10 or later is enough for the first four commands. The last one needs NumPy.

| Command | Covers | Time |
|---|---|---|
| `python3 -I certificates/verify_benchmark.py` | Constants in the proof of Theorem A, withdrawal shares, second equilibrium | 1 s |
| `python3 -I certificates/verify_reversal.py certificates/reversal.json` | Three equilibria in which leverage rises | 1 s |
| `python3 -I certificates/verify_attribution.py` | Attribution and shipping bounds | 1 s |
| `python3 -I certificates/verify_certificate.py certificates/response_square.json.gz` | Theorem 1 on 139 cells, integer arithmetic | Long |
| `python3 certificates/verify_difference.py certificates/response_square.json.gz` | Theorems 1, 2 and 5 on 139 cells, second program | 3 min |

[All programs, files and what a pass means](../certificates/README.md). The programs check inequalities. The step from these to an equilibrium is a written argument.

The full run takes about 45 minutes on four cores. It ends with exit code 1, because one licensed original (R02) is not distributed.

```bash
python scripts/replicate.py
```

## Pinned inputs

| Input | Pin |
|---|---|
| Game parameters, `configs/game.yaml` | SHA256 `8c36ca06ed22e8ca42516c2b677cadea4b0a82e21065b77c103538cc2e0c0d3b` |
| Locked Australian predictions | SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a` |
| All code, inputs and outputs | [Run manifest](../outputs/run_manifest.json) |
| Information cutoff | October 11, 2026 |

## What to return

A dated report that names the version read, lists errors by theorem and says which conclusions exceed their support. "I could not follow this step" is a useful finding.
