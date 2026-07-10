# N27 Principled ACST/BICD Results

Date: 2026-07-09

## Status

Completed on the 4090 server.

## Files

```text
outputs/acst_principled_4090_20260709_n27_server_server.json
outputs/acst_principled_4090_20260709_n27_server_server.json.gz
outputs/acst_principled_4090_20260709_n27_server_server.md
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_curve.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_curve_by_trap.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_exposure_curve.csv
analysis/paper_assets/table_acst_principled_4090_20260709_n27_server_exposure_by_trap.csv
analysis/paper_assets/figure_acst_principled_4090_20260709_n27_server_budget_curve.png
analysis/paper_assets/figure_acst_principled_4090_20260709_n27_server_exposure_curve.png
```

## Main Result

The experiment supports a stronger identity than benchmark-only evaluation:

```text
Budgeted false-claim discovery and repair are distinct active objectives.
```

Exposure:

```text
At budgets 5/10/20/40, ACST-product and BICD expose false claims at
1.000/1.000/1.000/1.000, while random is 0.520/0.460/0.420/0.325.
BICD-diverse remains near the oracle: 1.000/1.000/1.000/0.975.
Oracle-false is 1.000 at the same budgets.
```

Repair:

```text
Oracle-false is a poor repair selector: held-out false-claim rates remain
0.805 through budget 40.
Aggressive exposure selectors can also be poor repair selectors:
ACST-product/BICD repair false-claim rates are 0.805/0.630/0.520-0.545 at
budgets 5/20/40.
BICD-diverse and BICD-adaptive recover repair at budget 40, with false-claim
rates 0.015 and 0.020 while keeping exposure rates 0.975 and 0.900.
```

## Interpretation

This is the high-ceiling claim:

```text
The best active probes for discovering unsupported intervention claims are not
the same probes that best calibrate a repair model. False-claim discovery is
therefore a distinct active intervention-auditing objective, not just a
benchmark metric or ordinary active learning for prediction.
```

## Paper Rewrite Implication

The next paper version should:

```text
Move the budgeted discovery objective into Method before FI-Bench details.
Rename the active section around BICD/ACST rather than generic stress testing.
Use one compact table/figure contrasting exposure-optimal, diverse/adaptive,
random, and oracle selectors.
Lead the experiment section with objective separation, then use model zoo and
boundary evidence as support.
```

## Paper Integration

Completed:

```text
Retitled the paper around budgeted discovery of false intervention claims.
Updated abstract/introduction to make budgeted intervention-claim discovery the
method-level identity.
Added the formal objective S_B^* for false-do-claim discovery.
Replaced Figure 2 with a polished exposure-vs-repair objective-separation
figure.
Updated RQ2 text and Figure 2 caption with N27 numbers.
Recompiled aaai2027/paper.pdf to 8 pages; page 8 begins with References.
LaTeX log has no unresolved citation, rerun, label, or overfull warnings.
```
