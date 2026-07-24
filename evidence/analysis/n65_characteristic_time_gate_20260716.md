# N65 Viability-Restricted Characteristic Time

Decision: `PASS_VIABLE_CHARACTERISTIC_TIME`

Two symmetric environments are observed through a high-information
channel `(delta=0.05, Z=-X)` and a lower-information channel
`(delta=0.20, Z=X)`. Every response is forced into an intercept
correction reader; completion labels carry no environment information.
The reader-risk threshold is `rho=0.10`.

## Asymptotic rates

| Metric | High fraction | Low fraction | Completion fraction | Viable rate | Ordinary rate | Time inflation |
|---|---:|---:|---:|---:|---:|---:|
| Sequential KL | 0.000 | 0.791 | 0.209 | 0.6576 | 2.6500 | 4.03x |
| Fixed-horizon Chernoff | 0.000 | 0.791 | 0.209 | 0.1764 | 0.8304 | 4.71x |

The more informative high channel is not selected: its information per
unit of reader contamination is lower. A positive fraction of the total
budget must be spent on zero-information completion queries.

## Finite certified policy

| B | High | Low | Complete | Info rate | Reader UCB | ID success | Reader pass given ID | Joint success | High-only ID | High-only joint |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 20 | 1 | 1 | 18 | 0.0527 | 0.0943 | 0.9500 | 1.0000 | 0.9500 | 1.0000 | 0.0000 |
| 40 | 3 | 2 | 35 | 0.0734 | 0.0988 | 0.9928 | 1.0000 | 0.9928 | 1.0000 | 0.0000 |
| 80 | 9 | 0 | 71 | 0.0934 | 0.0996 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| 160 | 20 | 0 | 140 | 0.1038 | 0.0982 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0000 |
| 320 | 0 | 165 | 155 | 0.1151 | 0.0994 | 1.0000 | 0.9994 | 0.9994 | 1.0000 | 0.0000 |

The finite policy uses a two-sided Hoeffding allowance for the
realized correction labels. Exact binomial enumeration is used only
to audit the bound and the joint success probability.

## Reproduction

```powershell
python scripts/run_n65_characteristic_time_gate.py
python -m pytest src/test_viable_characteristic_time.py -q
```
