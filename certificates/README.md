# Checking the equilibrium certificates

These files prove that exact stationary feedback equilibria exist in the hypothetical four-state game. The argument is in the [certificate review](../docs/feedback_certificates_review.md). You need Python 3.10 or later and nothing else for the main verifier. The other checks also need NumPy, for 64-bit integers.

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

| Program | Checks |
|---|---|
| `verify_certificate.py` | Interior equilibria |
| `verify_weighted.py` | Interior equilibria that need a weighted norm |
| `verify_binding.py` | The conditions of the [binding theorem](../docs/binding_action_theorem.md) |
| `verify_connection.py` | That touching cells of the response square carry the [same equilibrium](../docs/equilibrium_branch_review.md) |
| `verify_rest.py` | That each cell's policy has one attracting rest state, and the [signs of long-run effects](../docs/equilibrium_branch_review.md#one-rest-state-and-signs-on-the-whole-square) |

The others import the first one. Each prints a refusal with its reason.

A certificate stores the exact parameters, the box, a polynomial value pair as integers over 2⁵⁰, its center and its radii. The verifier recomputes everything else: exponential enclosures, the residual, the operator bounds, invariance and the action margin. It does not import the search code, and it does not trust how the polynomial was found.

What a pass means: an exact equilibrium exists on the stated box for every parameter in the cell. What it does not mean: global uniqueness, any empirical content, or outside review of the argument.
