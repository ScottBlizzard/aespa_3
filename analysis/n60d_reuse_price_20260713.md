# N60D Reader-Conditioned Reuse Price

Status: viewed N53 caches only; old N54 remains sealed.

| Reader | B | Intrinsic price | Score regret | Oracle reuse | Estimated reuse |
|---|---:|---:|---:|---:|---:|
| rescomp | 20 | 0.067 | 1.600 | 0.997 | 0.917 |
| rescomp | 40 | 0.067 | 3.500 | 0.998 | 0.908 |
| rescomp | 60 | 0.067 | 5.567 | 0.999 | 0.901 |
| rescomp | 80 | 0.067 | 5.367 | 0.999 | 0.925 |
| var | 20 | 0.200 | 2.600 | 0.989 | 0.857 |
| var | 40 | 0.200 | 4.400 | 0.994 | 0.873 |
| var | 60 | 0.000 | 3.800 | 1.000 | 0.924 |
| var | 80 | 0.000 | 2.200 | 1.000 | 0.965 |

| Gate | Pass |
|---|---|
| A: reader support | False |
| B: useful certified family | True |
| C: score attainability | False |
| D: infrastructure | True |

Decision: `REJECT_N60C_METHOD_IDENTITY`

Oracle rows are diagnostic upper bounds, not acquisition results.
