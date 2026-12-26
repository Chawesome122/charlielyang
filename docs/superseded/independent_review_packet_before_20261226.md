> **Superseded on December 26, 2026.** Kept as a record. Current version: [../independent_review_packet.md](../independent_review_packet.md). Links below are relative to the `docs` folder.

# Packet for an independent reviewer

Prepared for whoever the author chooses. No human reviewer has been contacted. An independent AI referee read commit `78773f8`, not this version. Its findings and our answers are in the [response](../RESPONSE_TO_REFEREE.md). The paper has not been cleared for publication.

## Brief

**Question.** When does a restriction on a chokepoint erode its own leverage, and what data could show it?

**Paper.** [Revised draft](../manuscript/revised_paper.pdf), 21 pages with proofs and an evidence appendix. Everything else in the repository is background.

**Claims.** [One record per conclusion](evidence_to_claims.md), with its status and what speaks against it.

**What would change the paper most:** an error in the proof of Theorem 3 or Theorem 1.

## Questions by specialist

### Differential games or PDE (first priority)

1. **Theorem 3, Steps 1 to 3 and 8.** The policy field is one Lipschitz solution of a closed system, extended level by level. Is the contraction sound where both limits bind at once and at the faces of the box, and is the step size really independent of the level?
2. **Theorem 3, Steps 5 and 6.** Is the projection of characteristics shown to be invertible, and is the flow map $C^1$ through at most two switches?
3. **Theorem 1.** The linear operator is shown to be onto by a Neumann series for a power of $T$. Are the domain and the loss of one derivative handled correctly?
4. **One family.** Is the overlap argument for the 431 pairs, and the indirect link for the last pair, sound?
5. Is any of this already known? The closest works found are in the [comparison](literature_comparison.md).

### Economics (second priority)

6. Is the payoff in equation (2) a fair minimal model? Which conclusion would change first under another?
7. Is the bias in Theorem 9 already standard in work on endogenous sanctions?
8. Section 8 reads both cases through the model without testing it. Is that boundary clear throughout, and are Propositions 10 and 11 the right bridge? [Method](two_channels_review.md)

### Trade data (third priority)

9. Is HS 8486.20 the right line, and is Malaysia's $36m against China's $1.6bn a known reporting pattern?
10. Is the reading of Japan's "final destination" correct for magnets shipped through a third country?

## Reproduce it

Python 3.10 or later is enough for the first command. The others need NumPy.

```bash
python3 -I certificates/verify_certificate.py certificates/points.json
```

```bash
python3 certificates/verify_binding.py certificates/binding_wide.json.gz
```

```bash
python3 certificates/verify_rest.py certificates/response_square.json.gz
```

The full run rebuilds every output and takes about 45 minutes on four cores. [Setup and container](../README.md)

```bash
python scripts/replicate.py
```

It ends with exit code 1, because one licensed original (R02) is not distributed. The [run record](../outputs/diagnostics/end_to_end_replication.json) shows which steps passed.

The comparison of the two chokepoints:

```bash
python scripts/run_two_channels.py
```

## Pinned inputs

| Input | Pin |
|---|---|
| Game parameters, `configs/game.yaml` | SHA256 `8c36ca06ed22e8ca42516c2b677cadea4b0a82e21065b77c103538cc2e0c0d3b` |
| Locked Australian predictions | SHA256 `2e5c80545ce488dcba83020ebd58f3635fa47e3948b066277459ddee96ec6b5a` |
| All code, inputs and outputs | [Run manifest](../outputs/run_manifest.json) |
| Information cutoff | October 11, 2026 |

## Five results to look at

1. [Three parts of leverage loss](../outputs/scenario/erosion_theorem/decomposition.pdf)
2. [Closed form and its parts](weak_response_theorem.md)
3. [Precision needed by design](../outputs/scenario/response_design/designs.pdf)
4. [Both chokepoints under relabelling](../outputs/empirical/two_channels/attribution.pdf)
5. [Table of what is and is not identified](evidence_to_claims.md#unidentified)

## What to return

A dated report that names the version read, lists errors by theorem, and says which conclusions exceed their support. For a second-machine run, the commands, logs and image digest.
