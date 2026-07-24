# N76 Stochastic Release Antimonotonicity

Status: `PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY`

## Exact fixed-confidence result

- Both actions have identical KL `2.649995`.
- Exact wrong-release probability: `0.002762431` (`1/362`).
- Before the added record, a valid pathwise-safe SPRT needs `1.209945` expected additional queries.
- After the added record, every pathwise-safe policy needs at least `4` additional queries.
- Strict expected-query gap: `>2.790055`.
- Post/pre lower ratio: `>3.305936x`.

## Seeded finite check

| Environment | Ledger | Mean additions | Wrong rate | Minimum | Unsafe |
|---:|---|---:|---:|---:|---:|
| -1 | before | 1.210830 | 0.002455 | 1 | 0 |
| -1 | after | 4.004880 | 0.000100 | 4 | 0 |
| 1 | before | 1.210090 | 0.002765 | 1 | 0 |
| 1 | after | 4.004470 | 0.000060 | 4 | 0 |

## Locked gates

- [x] `1_actions_have_identical_diagnostic_laws`
- [x] `2_equal_per_record_KL_is_strictly_positive`
- [x] `3_declared_reader_hessian_is_exactly_one`
- [x] `4_exact_safe_set_is_one_sixth_endpoint_union`
- [x] `5_exact_wrong_boundary_probability_is_one_over_362`
- [x] `6_exact_before_expected_additions_is_locked`
- [x] `7_universal_after_alignment_lower_bound_is_four`
- [x] `8_strict_expected_query_gap_exceeds_2p79`
- [x] `9_post_pre_lower_ratio_exceeds_3p30`
- [x] `10_every_before_release_is_reader_safe`
- [x] `11_before_monte_carlo_means_match_exact_value`
- [x] `12_before_wrong_release_rates_match_exact_value`
- [x] `13_every_after_release_is_reader_safe`
- [x] `14_every_after_path_uses_at_least_four_additions`
- [x] `15_locked_family_grid_reconstructs_strict_reversal`

## Scope

The exact gambler's-ruin calculation and deterministic alignment
lower bound prove the reversal. Monte Carlo is an independent finite
check. The result is existential, pathwise-safe at release, and does
not claim a general completion solver or practical prevalence.
