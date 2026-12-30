# Checking the equilibrium certificates

These files prove that exact stationary feedback equilibria exist in the hypothetical four-state game. The argument is in the [certificate review](../docs/feedback_certificates_review.md). You need Python 3.10 or later and nothing else for the main verifier. Some other checks also need NumPy, as listed below.

```bash
python3 -I certificates/verify_certificate.py certificates/points.json
```

Add `--pure` to forbid the optional NumPy path. Both paths do the same integer arithmetic and give identical bounds. Add `--json` for machine-readable output. The program exits with an error if any certificate is refused.

| File | Contents |
|---|---|
| `points.json` | Single response pairs, equal and unequal, and registered variants |
| `first_iteration.json.gz` | The 15 polynomials of the first iteration, re-verified by this program |
| `response_square.json.gz` | Cells that together cover every response pair in [−.7, .7]² |
| `parameter_regions.json.gz` | Regions where responses, growth and depreciation rates all vary |
| `complementarity.json` | The registered complementarity scenario. Checked by `verify_weighted.py` |
| `binding.json.gz` | Equilibria where an action sits at its upper limit. Checked by `verify_binding.py` |
| `binding_wide.json.gz` | The same at larger and unequal responses |
| `reversal.json` | Three cases near zero response in which a stronger response *raises* leverage. Checked by `verify_reversal.py` |
| `stronger_response.json.gz` | 28 cells along three ranges of the response, up to .4, .3 and .7, on which leverage rises. Checked by `verify_ray.py` |

| Program | Checks |
|---|---|
| `verify_certificate.py` | Interior equilibria |
| `verify_weighted.py` | Interior equilibria that need a weighted norm |
| `verify_binding.py` | The conditions of the [binding theorem](../docs/binding_action_theorem.md) |
| `verify_connection.py` | That touching cells of the response square carry the [same equilibrium](../docs/equilibrium_branch_review.md) |
| `verify_rest.py` | That each cell's policy has one attracting rest state, and the [signs of long-run effects](../docs/equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) |

The others import the first one. Each prints a refusal with its reason.

**Written apart from everything above** by AI workers inside this project on December 26, 2026. None imports the first program, except `verify_ray.py`, which runs both.

| Program | Checks | Needs |
|---|---|---|
| `verify_difference.py` | The response square again: existence, one rest state, all signs, and the ordinary difference of the two shares kept. Double precision with a bound on every rounding error | NumPy |
| `verify_benchmark.py` | The two constants in the proof of [Theorem 1](../docs/uncoupled_theorem.md), the withdrawal shares at and below the limit, linear growth and a response that fades (Theorem 3). For the second equilibrium: that restraint from capability .25 is worth more at every later date, and two constants. It does not check that no deviation pays from every start. That is a [written proof](../docs/uncoupled_theorem.md#not-unique-among-all-strategies) | Nothing |
| `verify_reversal.py` | Exact equilibria in which the sign of erosion [turns](../docs/weak_response_theorem.md#the-total-can-turn-as-well) | Nothing |
| `verify_ray.py` | [Theorem S2](../docs/weak_response_theorem.md#the-total-can-turn-as-well): leverage and restrictions rise with every response on three ranges. Each cell goes through `verify_certificate.py` with `verify_rest.py` and, separately, through `verify_difference.py`. `verify_connection.py` joins neighbours. The first cell of a range is shown to start at the static equilibrium. Other equilibria [exist nearby](../docs/weak_response_theorem.md#other-equilibria-theorem-s3) | NumPy |
| `verify_region.py` | Near zero response: existence, one rest state and erosion on a *box of primitives* around the baseline | NumPy, `verify_difference.py` |
| `verify_attribution.py` | The attribution thresholds and shipping bounds of the two cases, from the monthly and yearly tables | Nothing |

One command runs these six and writes a [manifest](../outputs/scenario/independent_checks/analysis.json) with the digest of every program and input, the assumptions, the expected result and where the negative tests are:

```bash
.venv/bin/python scripts/check_independent.py
```

It takes about four minutes on four cores. The [negative tests](../tests/test_second_verifier.py) feed false claims to each program and require a refusal.

The longer registered checks, each from the root of the repository. `-I` keeps the environment out. Until December 30, 2026 the last one stopped at once with an import error under `-I`. The certificates were not affected.

```bash
python3 -I certificates/verify_ray.py certificates/stronger_response.json.gz
```

```bash
python3 -I certificates/verify_binding.py certificates/binding.json.gz certificates/binding_wide.json.gz
```

The first takes about two minutes on four cores, the second about twelve on one. A [sampling check](../scripts/sample_enclosures.py) evaluates the game from its own formulas at random points and exponents and compares with the bounds of the first program ([values](../outputs/scenario/review_corrections/enclosure_samples.csv)). It can refute a bound and cannot prove one.

A certificate stores the exact parameters, the box, a polynomial value pair as integers over 2⁵⁰, its center and its radii. The verifier recomputes everything else: exponential enclosures, the residual, the operator bounds, invariance and the action margin. It does not import the search code, and it does not trust how the polynomial was found.

What a pass means: an exact equilibrium exists on the stated box for every parameter in the cell. What it does not mean: global uniqueness, any empirical content, or outside review of the argument.
