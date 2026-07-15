# N59B DIWS Retrospective Decision

This is a viewed-N53 falsification replay. It cannot establish a successful method claim.

Recommendation: `PIVOT_NO_FRESH_DATA`

## Primary Means

| Reader | B | DIWS discoveries | Static | ENS | False risk | Worst risk | Effect MAE | Exchanges | D-eff | G-ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rescomp | 20 | 17.64 | 16.79 | 19.79 | 0.094 | 0.294 | 3.201 | 5.93 | 0.963 | 1.091 |
| rescomp | 40 | 34.50 | 32.86 | 39.21 | 0.089 | 0.254 | 2.335 | 12.07 | 0.971 | 1.078 |
| rescomp | 60 | 51.07 | 48.71 | 57.14 | 0.091 | 0.286 | 2.060 | 15.86 | 0.975 | 1.084 |
| rescomp | 80 | 67.14 | 65.21 | 70.79 | 0.076 | 0.229 | 1.845 | 16.21 | 0.987 | 1.054 |
| var | 20 | 15.40 | 16.80 | 20.00 | 0.064 | 0.224 | 2.494 | 5.00 | 0.994 | 1.048 |
| var | 40 | 30.80 | 32.40 | 39.20 | 0.076 | 0.248 | 2.043 | 10.20 | 0.980 | 1.074 |
| var | 60 | 45.40 | 47.60 | 55.60 | 0.084 | 0.248 | 1.796 | 14.60 | 0.985 | 1.089 |
| var | 80 | 60.00 | 61.00 | 66.00 | 0.088 | 0.272 | 1.756 | 15.80 | 0.986 | 1.043 |

## Gates

- `rescomp`: pass=False; discovery=[0.8000000000000002, 1.5333333333333334, 2.1333333333333333, 1.8333333333333333]; risk=False/False; MAE=False; Pareto=False.
- `var`: pass=False; discovery=[-1.4, -1.6, -2.2, -1.0]; risk=True/True; MAE=True; Pareto=False.

The old N54 reserve remains sealed. W-Ridge diagnostics cannot alter this decision.
