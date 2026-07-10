# Source Code Plan

This folder will hold experiment code for AAAI_3.

Planned modules:

```text
fi_bench.py             trap-family SCM generators
metrics.py              ForecastError, InterventionError, EffectError, FIG
forecasters.py          persistence, VAR, MLP, small Transformer wrappers
tsfm_wrappers.py        Chronos / TimesFM / Moirai / MOMENT wrappers
active_probing.py       random, uncertainty, ACST acquisition
evaluate_fig1.py        minimal forecast-intervention gap experiment
evaluate_budget.py      active probe budget curve
summarize_results.py    JSON -> Markdown/CSV paper assets
```

Implementation order:

1. `fi_bench.py`
2. `metrics.py`
3. `forecasters.py`
4. `evaluate_fig1.py`
5. server multi-seed
6. TSFM wrappers
7. ACST budget curve

Do not add TSFM dependencies before the minimal Figure 1 gate works.
