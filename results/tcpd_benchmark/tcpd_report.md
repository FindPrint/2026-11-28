# External Benchmark — Alan Turing Institute TCPD (`UNIVERSAL_LOG v8.0.0` vs `ruptures`, `N = 32` Human-Annotated Real Series)

- **Source:** [`alan-turing-institute/TCPD`](https://github.com/alan-turing-institute/TCPD) (`32` in-repo JSON datasets: `31` univariate + `run_log` multivariate, `5` human annotators per series; metrics per `van den Burg & Williams 2020`, `margin = 5`, zero post-hoc tuning).
- **Runtime:** `137.53s` (`UNIVERSAL_LOG` run with default `mode="fast"`).

| Method | Mean F1 (all 32) | Mean Precision | Mean Recall | Mean Covering (all 32) | Mean F1 (`n >= 30`, 29) | Mean Covering (`n >= 30`, 29) | Zero-Change FP (`bank`, `qc5`) | Mean `k` pred |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **UNIVERSAL_LOG v8.0.0 (Multi-Regime)** | **0.721** | `0.974` | `0.607` | **0.658** | `0.724` | `0.667` | `0/2` | `0.41` |
| **UNIVERSAL_LOG v8.0.0 (MR + Single A/B)** | **0.721** | `0.974` | `0.607` | **0.658** | `0.724` | `0.667` | `0/2` | `0.41` |
| **UNIVERSAL_LOG v8.0.0 (Single A/B only)** | **0.684** | `1.000` | `0.559` | **0.601** | `0.684` | `0.604` | `0/2` | `0.12` |
| **PELT-RBF (ruptures, BIC)** | **0.701** | `0.853` | `0.649` | **0.663** | `0.703` | `0.672` | `0/2` | `1.22` |
| **Window-L2 (ruptures, BIC)** | **0.729** | `0.860` | `0.698` | **0.665** | `0.712` | `0.671` | `1/2` | `1.56` |
| **Binseg-L2 (ruptures, BIC)** | **0.752** | `0.843` | `0.733` | **0.677** | `0.738` | `0.685` | `1/2` | `1.84` |
| **PELT-L2 (ruptures, BIC)** | **0.736** | `0.830` | `0.724` | **0.680** | `0.721` | `0.687` | `1/2` | `1.84` |
| **BOCPD (Adams & MacKay 2007)** | **0.701** | `0.675` | `0.808` | **0.638** | `0.696` | `0.642` | `1/2` | `5.22` |

## Per-Series Breakdown (`32` Bundled TCPD Series)

| Series | `n` | Dim | Human Mean `k` | UL Single | UL MR `k` | UL MR F1 | UL MR Cov | PELT-RBF `k` | PELT-RBF F1 | PELT-RBF Cov |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `bank` | 581 | 1 | `0.0` | **D** (`level_shift`) | `0` | `1.000` | `1.000` | `0` | `1.000` | `1.000` |
| `brent_spot` | 500 | 1 | `6.0` | **D** (`level_shift`) | `1` | `0.489` | `0.443` | `3` | `0.397` | `0.614` |
| `businv` | 330 | 1 | `2.2` | **C** (`level_shift`) | `0` | `0.588` | `0.461` | `3` | `0.312` | `0.493` |
| `centralia` | 15 | 1 | `1.2` | **C** (`level_shift`) | `0` | `0.763` | `0.675` | `0` | `0.763` | `0.675` |
| `children_per_woman` | 301 | 1 | `2.2` | **D** (`volatility_shift`) | `2` | `0.673` | `0.770` | `2` | `0.337` | `0.767` |
| `co2_canada` | 215 | 1 | `4.4` | **C** (`volatility_shift`) | `0` | `0.361` | `0.278` | `2` | `0.691` | `0.609` |
| `construction` | 319 | 1 | `1.2` | **D** (`level_shift`) | `0` | `0.696` | `0.575` | `4` | `0.709` | `0.419` |
| `debt_ireland` | 21 | 1 | `2.4` | **D** (`level_shift`) | `0` | `0.469` | `0.321` | `0` | `0.469` | `0.321` |
| `gdp_argentina` | 59 | 1 | `1.2` | **D** (`level_shift`) | `0` | `0.824` | `0.737` | `1` | `0.889` | `0.674` |
| `gdp_croatia` | 24 | 1 | `0.6` | **D** (`level_shift`) | `0` | `0.824` | `0.708` | `0` | `0.824` | `0.708` |
| `gdp_iran` | 58 | 1 | `1.6` | **D** (`level_shift`) | `0` | `0.652` | `0.583` | `1` | `0.491` | `0.470` |
| `gdp_japan` | 58 | 1 | `0.4` | **C** (`level_shift`) | `0` | `0.889` | `0.802` | `1` | `0.615` | `0.655` |
| `global_co2` | 104 | 1 | `0.8` | **C** (`level_shift`) | `0` | `0.846` | `0.758` | `1` | `0.595` | `0.604` |
| `homeruns` | 118 | 1 | `2.2` | **C** (`level_shift`) | `0` | `0.659` | `0.511` | `1` | `0.812` | `0.694` |
| `jfk_passengers` | 468 | 1 | `1.0` | **A** (`level_shift`) | `1` | `0.775` | `0.842` | `1` | `0.775` | `0.835` |
| `lga_passengers` | 468 | 1 | `3.4` | **D** (`detrended_jump`) | `1` | `0.422` | `0.460` | `2` | `0.492` | `0.438` |
| `nile` | 100 | 1 | `0.6` | **A** (`level_shift`) | `1` | `1.000` | `0.888` | `0` | `0.824` | `0.758` |
| `ozone` | 54 | 1 | `1.0` | **D** (`level_shift`) | `0` | `0.723` | `0.574` | `0` | `0.723` | `0.574` |
| `quality_control_1` | 313 | 1 | `1.0` | **A** (`level_shift`) | `1` | `1.000` | `0.996` | `1` | `1.000` | `0.992` |
| `quality_control_2` | 283 | 1 | `0.8` | **C** (`level_shift`) | `1` | `1.000` | `0.926` | `1` | `1.000` | `0.917` |
| `quality_control_3` | 366 | 1 | `1.0` | **A** (`level_shift`) | `1` | `1.000` | `0.997` | `1` | `1.000` | `0.994` |
| `quality_control_4` | 500 | 1 | `1.2` | **D** (`level_shift`) | `0` | `0.780` | `0.673` | `1` | `0.809` | `0.564` |
| `quality_control_5` | 325 | 1 | `0.0` | **D** (`level_shift`) | `0` | `1.000` | `1.000` | `0` | `1.000` | `1.000` |
| `rail_lines` | 37 | 1 | `1.8` | **C** (`level_shift`) | `0` | `0.537` | `0.428` | `1` | `0.846` | `0.786` |
| `run_log` | 376 | 2 | `6.6` | **D** (`level_shift`) | `1` | `0.544` | `0.394` | `2` | `0.630` | `0.423` |
| `seatbelts` | 192 | 1 | `1.8` | **D** (`level_shift`) | `0` | `0.621` | `0.528` | `0` | `0.621` | `0.528` |
| `shanghai_license` | 205 | 1 | `1.2` | **C** (`level_shift`) | `0` | `0.636` | `0.547` | `1` | `0.966` | `0.930` |
| `uk_coal_employ` | 105 | 1 | `3.8` | **D** (`volatility_shift`) | `0` | `0.513` | `0.356` | `1` | `0.567` | `0.386` |
| `unemployment_nl` | 214 | 1 | `4.0` | **D** (`level_shift`) | `0` | `0.566` | `0.507` | `0` | `0.566` | `0.507` |
| `us_population` | 816 | 1 | `0.4` | **C** (`level_shift`) | `0` | `0.889` | `0.803` | `4` | `0.320` | `0.304` |
| `usd_isk` | 247 | 1 | `2.4` | **C** (`level_shift`) | `1` | `0.785` | `0.853` | `1` | `0.785` | `0.868` |
| `well_log` | 675 | 1 | `9.6` | **D** (`level_shift`) | `2` | `0.533` | `0.665` | `3` | `0.603` | `0.695` |
