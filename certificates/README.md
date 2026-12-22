# Checking the equilibrium certificates

These files prove that exact stationary feedback equilibria exist in the hypothetical four-state game. The argument is in the [certificate review](../docs/feedback_certificates_review.md). You need Python 3.10 or later and nothing else.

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

A certificate stores the exact parameters, the box, a polynomial value pair as integers over 2⁵⁰, its center and its radii. The verifier recomputes everything else: exponential enclosures, the residual, the operator bounds, invariance and the action margin. It does not import the search code, and it does not trust how the polynomial was found.

What a pass means: an exact equilibrium exists on the stated box for every parameter in the cell. What it does not mean: global uniqueness, any empirical content, or outside review of the argument.
