# N74 Formal Output Audit

Decision: `PASS_N74_OUTPUT_AUDIT`

Frozen formal decision: `PASS_N74_LEDGER_CONDITIONED_RELEASE_COMPLETION`

This audit reads the retained N74 outputs and independently
reconstructs the analytic envelope and all 13 gates. It does not
call the formal simulator or generate new Monte Carlo paths.

## Checks

| Check | Pass |
|---|---|
| `formal_status_is_pass` | `True` |
| `exactly_13_locked_gates_all_pass` | `True` |
| `locked_protocol_matches_preregistration` | `True` |
| `twelve_exact_twelve_noisy_six_completion_rows` | `True` |
| `csv_rows_match_json_rows` | `True` |
| `preregistration_predates_all_formal_outputs` | `True` |
| `ridge_geometry_and_information_reconstruct` | `True` |
| `exact_rows_reconstruct_from_frozen_formula` | `True` |
| `independent_dense_grid_confirms_all_plans` | `True` |
| `crossover_reconstructs_independently` | `True` |
| `all_noisy_cells_match_locked_contract` | `True` |
| `completion_rows_are_same_seed_lower_envelope` | `True` |
| `all_13_gates_recompute_without_simulator` | `True` |
| `novelty_and_scope_language_remains_locked` | `True` |
| `seven_primary_pdf_hashes_and_manifest_close` | `True` |

## Reconstructed Values

- Component crossover: `4211.960818442261`.
- L=100 information-only penalty: exact `79.144x`, stochastic `75.734x`.
- L=12000 debt-only penalty: exact `2.430x`, stochastic `2.434x`.

The retained claim is the exact divisible deterministic KL
completion envelope plus a candidate-conditioned ridge witness.
It is not a general expected-stopping equality or a component
discovery theorem.
