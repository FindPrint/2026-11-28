# Monte Carlo Calibration — `UNIVERSAL_LOG v7.7.0` Falsified Multi-Regime Detector

- **Total trajectories:** `320` (`240` null + `80` signal) in `89.04s`
- **Aggregate Null FPR (`>= 1` break):** **`6/240` (`2.5%`, 95% CI `[1.2%, 5.3%]`)**
- **Aggregate Null FPR (`>= 2` breaks / `multi_regime_confirmed`):** **`0/240` (`0.0%`, 95% CI `[0.0%, 1.6%]`)**

## Null Regimes (`N = 30` each, `n = 240`)

| Null Regime | FPR (`>= 1` break) | Wilson 95% CI | FPR (`>= 2` breaks) |
|---|---:|---|---:|
| `white_noise` | `0/30` (**0.0%**) | [0.0%, 11.3%] | `0/30` (**0.0%**) |
| `ar1_0.50` | `3/30` (**10.0%**) | [3.5%, 25.6%] | `0/30` (**0.0%**) |
| `ar1_0.85` | `2/30` (**6.7%**) | [1.8%, 21.3%] | `0/30` (**0.0%**) |
| `ar1_0.95` | `0/30` (**0.0%**) | [0.0%, 11.3%] | `0/30` (**0.0%**) |
| `random_walk` | `1/30` (**3.3%**) | [0.6%, 16.7%] | `0/30` (**0.0%**) |
| `arima_110_0.65` | `0/30` (**0.0%**) | [0.0%, 11.3%] | `0/30` (**0.0%**) |
| `pure_sine_T24` | `0/30` (**0.0%**) | [0.0%, 11.3%] | `0/30` (**0.0%**) |
| `smooth_linear_ramp` | `0/30` (**0.0%**) | [0.0%, 11.3%] | `0/30` (**0.0%**) |

## Multi-Regime & Single-Step Signal Power (`N = 20` each, `n = 300`)

| Signal Regime | True $k$ | Exact $k$ Hit Rate | Multi-Regime (`>= 2`) Rate | Median Loc. Error |
|---|---:|---:|---:|---:|
| `boxcar_2break_3sigma` | `2` | `18/20` (**90.0%**) | `20/20` (100.0%) | `0.0` |
| `staircase_2break_3sigma` | `2` | `19/20` (**95.0%**) | `20/20` (100.0%) | `0.0` |
| `alternating_3break_3sigma` | `3` | `20/20` (**100.0%**) | `20/20` (100.0%) | `0.0011` |
| `single_step_1break_3sigma` | `1` | `20/20` (**100.0%**) | `0/20` (0.0%) | `0.0` |
