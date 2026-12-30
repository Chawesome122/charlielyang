# The paper for an economist, in five minutes

[Paper](../manuscript/revised_paper.pdf) · [Supplement](../manuscript/revised_supplement.pdf) · [Proof packet](../manuscript/proof_packet.pdf)

**Status.** A working draft by AI systems for an author who has not yet reviewed it. To our knowledge no human has checked a proof, a program or a table. All parameters of the model are hypothetical.

## The question

A country controls something that others need. Restricting it brings pressure now and gives the target a reason to build its own. *How does the leverage that is left in the long run depend on how strongly the target responds, and does it matter that the target can hit back?*

**Leverage is not welfare.** Leverage here is pressure in use: the restriction times what the target still lacks. A controller can lose leverage and be better off. At the baseline that happens to both sides if both targets respond more strongly.

## The benchmark: one controller, one target

The controller gains in proportion to what the target lacks. If restriction speeds up the target, two things happen.

1. The target lacks less.
2. So the controller has less reason to restrict, and it restricts less.

Leverage therefore falls twice. With quadratic cost the second part is more than half of the loss, in logs, as long as the restriction is below its limit. A policy maker who asks only how fast the target catches up misses this half.

The direction holds for all other parameters, and for many other gain, cost and growth functions, wherever play settles. For moderate responses it does settle.

## Why a rival changes the answer

Now both sides hold a chokepoint, and each answers restriction with restriction. A stronger target gives its controller less reason to restrict, so the rival calms down too. **A controller that suffers enough from its rival can want a stronger target.** With a positive response the way to get one is to restrict *more*. If this motive is strong enough, long-run leverage rises with the response.

An example that can be checked by hand: with all rates and costs simple, the controller wants a stronger target once the harm parameter exceeds 2, restricts more once it exceeds 10, and has more leverage once it exceeds 18.

| How demanding is it? | |
|---|---|
| Loss from the rival over own gain, at our baseline | .72. Leverage falls |
| In the four certified examples of a reversal | 30 to 145 |
| The least that any reversal needs, without lasting damage to the controller | 3 |
| Needed in the simplest case, if the rival answers one for one | A unit of the rival's restriction hurts more than three times what a unit of its own brings in |

## Where the retaliation term comes from

The payoff contains $q_iu_iu_j$: my restriction is worth more to me when you restrict. This is an assumption, and a reader should ask for its source. One reading is a rule of proportion. Going beyond a proportionate answer is costly, since allies, courts and domestic industry object. Falling short looks weak. A quadratic cost of departing from proportion gives exactly this term, plus one more that only the rival can move. **The extra term changes no reply, and the sign rule keeps its form** (Corollary 2). In our examples the numbers hardly move.

What this does not do: it does not explain why proportion is the norm, it does not measure how strong the norm is, and it says nothing about other forms of retaliation.

## The weak point: which equilibrium?

Where a controller wants a stronger target, infinitely many other equilibria can lie next to ours, some with more leverage and some with less. This is proved for small responses. Two arguments select ours.

| Argument | Works if | Fails if |
|---|---|---|
| Trade could also be promoted | The scale on which it can be promoted is .3 to 5 times the largest restriction, in our examples | Strategies may jump, or promotion on that scale is impossible |
| The game ends one day | Decisions are taken at dates, and little depends on the end | Time is continuous, or the end has a small kink |

We regard selection as **unresolved**. Every statement that leverage rises is about one family of equilibria.

## What the two cases add

The United States restricts chip-making machines to China. China licenses exports of rare-earth magnets. Neither case calibrates or tests the model.

- They show two chokepoints in use at the same time between the same two countries, which is the situation of the model.
- They show how large the visible shifts are. The controller's share fell in both, in the periods first compared. In other windows the magnet share rises.
- They show what is missing. A changed label of origin can mean that control has moved, or only that goods take another route. One number per case decides, and no public record holds it.

## What is new, and what is not

**Not new:** holding back today to keep a rival dependent (Becko and O'Connor), innovation that responds to trade policy (Bai, Jin and Lu), a target that builds evasion capacity (Cardoso, Salant and Daubanes), sellers who deter a substitute (Gerlagh and Liski, abstract read), and many equilibria in near-quadratic games (Bressan and Nguyen).

**What we add:** those papers ask for the best policy or follow a given one. We ask how long-run leverage moves with the strength of the response when that is unknown, and we give its sign for one controller, and the condition under which it turns for two. We know of no earlier statement. That is a report of [what we read](literature_comparison.md), not a claim of priority.

## Objections that remain if every proof is right

1. **The benchmark is simple.** Without interaction the game is two problems with one controller each. The doubling follows from a gain in proportion to what the target lacks.
2. **The payoffs are assumed.** There are no households, prices or welfare. The strength of retaliation is a free parameter.
3. **The reversal takes a loss of at least three times the gain,** and 30 times or more in our examples. It depends on the equilibrium.
4. **The benchmark is not unique among all strategies.** Without any response, both sides can also refrain for good as long as neither has started, if decisions are made in short periods. The first rule we printed for this failed at some starts. The present one has a proof that only the author's side has checked. We do not claim such an equilibrium when targets respond.
5. **The cases do not test the theory.** A reader may ask why they belong in one paper. Our answer is that they show the problem is real and why data cannot yet settle it.

## Journal readiness

No venue has been chosen. Nothing has been submitted.

| Item | State | Who |
|---|---|---|
| Proofs of Theorems 1, 2 and 4 read by a specialist | **Open. Comes first** | A differential-games or optimal-control reader, through the [proof packet](../manuscript/proof_packet.pdf) |
| Contribution compared with the literature by someone who knows it | **Open.** Several close papers were read in part or by abstract | An economist with library access |
| Payoff judged by an economist | **Open.** The proportion reading is a proposal | Same |
| Equilibrium selection | **Unresolved.** Stated as a limit | Later research |
| Two equipment firms rest on a transcription | Open (AR-09) | The author, in a browser |
| One licensed original is absent (R02) | Open (AR-10). It affects no result | The author |
| Replay on a computer outside this project | Open | Anyone |
| Abstract, contributions and AI statement | [Draft with blanks](submission_statements_template.md) | The author |
| Venue, format, length | Open | The author |
| Reproduction from a clean container | Done at each release, see the [handoff](../CLAUDE_HANDOFF.md) | – |
| Numbers in tables tied to saved outputs | Done, by tests | – |
