# N22 Reviewer-Style Paper Pass

Date: 2026-07-09

## Mini-outline checked

1. Problem: forecast evidence and intervention evidence are separate claim types.
2. Method: FI-Bench creates paired do-futures; ACST exposes risky do-claims; gated repair calibrates limited labels.
3. Main evidence: pooled Transformer and Chronos/EpiCF show forecast-intervention separation.
4. Boundaries: ACST sensitivity, amplitude shift, dimension augmentation, EpiCF selector sensitivity, and regime-switch label recovery.
5. Scope: no real deployment identification claim; graph recovery is reported as a separate evidence axis.

## Edits made

1. Scoped the abstract claim from "repair many failures" to "repair many failures in these stress tests."
2. Scoped the regime-switch claim to "hardest holdout failure in FI-Bench."
3. Revised the gated-repair robustness caption so low false-claim rates are interpreted alongside do-error.
4. Confirmed Figure 3 and the evidence map no longer describe regime-switch as an unexplained failure.

## Claim-evidence map

| Claim | Evidence in paper | Status |
|---|---|---|
| Forecast error does not imply intervention fidelity. | Figure 1 and Table 2: pooled Transformer forecast 0.582, do-error 2.754, false 0.497. | supported |
| Gated repair can reduce false do-claims on the main FI-Bench split. | Table 2: pooled Transformer gated false 0.000 and do-error 0.774. | supported |
| ACST is an exposure method, not a certification method. | Figure 2 and ACST sensitivity paragraph: high selected false-claim rates; explicit "not certify" wording. | supported |
| ACST exposure is not a one-constant artifact. | ACST sensitivity paragraph and evidence map: ACST/ACST-diverse 0.800-1.000 at budgets 5-20. | supported |
| Regime-switch holdout is a recoverable calibration boundary. | Table 4: false 1.000 without labels; random 20/40/80 labels reduce false to 0.091/0.037/0.015 mean; in-family 0.000. | supported |
| External EpiCF evidence is a paired scenario sanity check, not real same-history do validation. | Table 5 caption and Limitations. | supported |
| Graph recovery is a different evidence axis. | Table 6 and evidence map: DYNOTEARS graph correctness 0.954, but do-futures are not evaluated by graph metrics. | supported |

## Remaining reviewer risks

1. External pretrained multivariate TSFM remains bounded; the paper explicitly states this in Limitations.
2. FI-Bench is synthetic; the paper explicitly frames it as controlled paired intervention evidence.
3. EpiCF counterfactuals are ABM-generated, not observed real-world do-futures; the paper states this in Table 5 and Limitations.
4. ACST is strongest as exposure, while repair depends on labels and calibration; the paper now separates those claims.

## Verification

1. `pdflatex -interaction=nonstopmode paper.tex` completed.
2. `paper.pdf` remains 8 pages.
3. Page 8 begins with `References`.
4. No undefined references, citation warnings, rerun warnings, or overfull warnings were found in `paper.log`.

## Next decision

Do not launch another experiment immediately. The next high-value task is final PDF visual QA and reproducibility/checklist alignment, because the current evidence is now strong enough and the remaining risk is presentation and reviewer trust.
