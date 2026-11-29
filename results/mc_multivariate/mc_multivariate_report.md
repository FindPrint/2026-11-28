# Multivariate Monte Carlo Calibration — `UNIVERSAL_LOG v7.8.0` Cholesky-Coupled Surrogate

- **Total trajectories:** `240` (`180` correlated nulls + `60` multivariate break signals) in `14.23s`
- **Aggregate Null FPR:** Legacy i.i.d. permutation = **`141/180` (`78.3%`)** → `v7.8.0` Cholesky-coupled surrogate = **`6/180` (`3.3%`, 95% CI `[1.5%, 7.1%]`)**

| Correlated Null Regime (`K=3, r=0.70`) | Legacy i.i.d. Perm FPR | `v7.8.0` Cholesky Surrogate FPR | Wilson 95% CI |
|---|---:|---:|---|
| `white_corr_K3_r0.7` | `2/30` (6.7%) | `0/30` (**0.0%**) | [0.0%, 11.3%] |
| `ar1_0.50_corr_K3` | `19/30` (63.3%) | `2/30` (**6.7%**) | [1.8%, 21.3%] |
| `ar1_0.85_corr_K3` | `30/30` (100.0%) | `0/30` (**0.0%**) | [0.0%, 11.3%] |
| `ar1_0.95_corr_K3` | `30/30` (100.0%) | `1/30` (**3.3%**) | [0.6%, 16.7%] |
| `random_walk_corr_K3` | `30/30` (100.0%) | `3/30` (**10.0%**) | [3.5%, 25.6%] |
| `smooth_ramp_corr_K3` | `30/30` (100.0%) | `0/30` (**0.0%**) | [0.0%, 11.3%] |

## Multivariate Signal Power (`N = 20` each)

| Signal Regime | `v7.8.0` TPR | Median Loc. Error |
|---|---:|---:|
| `sync_3ch_step_2.5s` | `20/20` (**100.0%**) | `0.0` |
| `partial_2of4_step_3.0s` | `20/20` (**100.0%**) | `0.0` |
| `ar1_0.50_sync_step_3.5s` | `20/20` (**100.0%**) | `0.0` |
