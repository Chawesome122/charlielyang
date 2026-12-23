# Supervisor handoff: one integrated paper, December 23, 2026

- Results commit: `d97f47985c44c071b68013c2b520012281f807c4` on `claude/blissful-cray-x6rdin`. This handoff is a later commit. Main is unchanged at `4abbae741353a96d5055bae2136a0baa5d8e6367`.
- **Decision by the user:** one interdisciplinary paper, not two. This replaces the earlier recommendation.
- **State: complete.** Nothing was merged, submitted or sent to anyone. Earlier results: [overnight handoff](docs/handoffs/2026-12-23-claude-cba99e5.md).

## The paper

[When Restrictions Erode Their Own Leverage](https://github.com/Chawesome122/charlielyang/blob/d97f47985c44c071b68013c2b520012281f807c4/manuscript/revised_paper.pdf), 20 pages: 12 of argument, then references, proofs and evidence.

| Section | Role |
|---|---|
| 2 · Two chokepoints | Poses the problem with the recorded trends |
| 4 to 6 · Game, equilibrium, erosion | **The central contribution** |
| 7 · Identification | What would have to be observed |
| 8 · The cases read through the model | Turns the identification results into numbers |
| 9 · Implications | What follows for policy if the model holds |
| Appendices A to F | Full proofs, supplier table, physical ceilings, project schedules |

**What the evidence is used for:** relevance, observed trends, uncertainty and the limits of identification. The abstract, introduction, Section 8 and limits all say it is not a test or a calibration. No parameter comes from the data.

## New result: the same two questions for both chokepoints

[Method and limits](https://github.com/Chawesome122/charlielyang/blob/d97f47985c44c071b68013c2b520012281f807c4/docs/two_channels_review.md). Exploratory: designed after the records had been read.

| | Magnets to the U.S. | Machines to China |
|---|---:|---:|
| Restrictor's recorded share | 91.3% to 89.2% | 9.5% to 6.0% |
| Part of the rise under one other label that undoes the shift | **64%** (Japan) | **67%** (Malaysia) |
| Demand accuracy needed to tell a response of −.7 from +.7 | 2–3% | 12–21% |
| Largest one-year change in recorded total imports | 19% | 47% |

- **Proposition 10** states when a recorded fall in share establishes a fall in controlled share. Neither record meets the condition.
- **Proposition 11** shows that a trade flow fits every response with a suitable demand path.
- **The likeness of 64% and 67% has no known cause.** One is a mass and the other a value. It should not be read as a law.
- The earlier 61% for machines still stands. It asks when supply would not have fallen in dollars, and not in share.

## Validation

[Record](https://github.com/Chawesome122/charlielyang/blob/d97f47985c44c071b68013c2b520012281f807c4/outputs/diagnostics/claude_integrated_validation.json) · [container report](https://github.com/Chawesome122/charlielyang/blob/d97f47985c44c071b68013c2b520012281f807c4/outputs/diagnostics/claude_integrated_container_replay.json) · [host logs](https://github.com/Chawesome122/charlielyang/blob/d97f47985c44c071b68013c2b520012281f807c4/outputs/diagnostics/replication_logs)

| | Host | Container without network |
|---|---:|---:|
| Pipeline steps | 124 | 124 |
| Tests passed / failed | 808 / 0 | 808 / 0 |
| Validation checks / failed | 15,965 / 1 | 15,965 / 1 |

- **The one failure is known.** The original NBER PDF (R02) is absent, so neither run is a full pass.
- **Outputs:** all 577 registered files are byte-identical and all 161 claims match. In a wider comparison of 684 files, 10 differ, only in run times or the Python version.
- **Corrected while drafting:** two total tonnages in Table 1 had no source and were replaced from the archived file before any commit. The paper's printed table values are now tested against saved outputs.
- **Not run:** the large grid games were re-audited and not solved again. No second machine and no specialist review.

## Unchanged

- **Original audit:** 22 verified, 58 partial, 4 blocked, 1 not attempted. National forecasts: 0 of 12.
- **Revised gates:** 7 of 10 verified within scope.
- **Archive:** the [98-page record](https://github.com/Chawesome122/charlielyang/blob/d97f47985c44c071b68013c2b520012281f807c4/manuscript/main.pdf), all raw sources, pinned files and earlier results.

## What still stands before submission

1. **A differential-games specialist** for Theorems 1 and 3. This matters most.
2. **Four papers read in full,** or `arxiv.org` and `conference.nber.org` allowed. The related-work section rests on abstracts.
3. **Your choice of venue and authorship.**
4. **Entry records naming the manufacturer** would settle Proposition 10 for either case. They are helpful and not required. [Details](ACTION_REQUIRED.md)

## For the next cycle

> 1. Read the integrated draft for argument, and mark any sentence that sounds like a test of the model.
> 2. Send the review packet to one differential-games specialist and one trade specialist.
> 3. Read the four papers and rewrite the related-work section.
> 4. Add Codex's findings on `78773f8`, starting with the proof of Theorem 1.
