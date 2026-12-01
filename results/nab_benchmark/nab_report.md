# Second External Benchmark — Numenta Anomaly Benchmark (`numenta/NAB`, MIT License, `N = 18` Official Streams)

- **Source:** [`numenta/NAB`](https://github.com/numenta/NAB) (complete categories: `artificialNoAnomaly` [5], `artificialWithAnomaly` [6], `realKnownCause` [7]; zero post-hoc retuning; evaluated directly on raw uncompressed CSV streams; `PELT-RBF` omitted on `n <= 22,695` streams due to `ruptures` `O(n^2)` Gram matrix memory scaling).
- **Runtime:** `479.74s` (`UNIVERSAL_LOG v7.9.3`, `mode="fast"`).

| Method | NoAnomaly Null FPR (5 streams) | Null False Breaks | Stream Hit (13) | Window Recall (25) | Break Precision | Window F1 |
|---|---:|---:|---:|---:|---:|---:|
| **UNIVERSAL_LOG v7.9.3 (Multi-Regime)** | `3/5` (60.0%) | `10` | `5/13` (38.5%) | `5/25` (20.0%) | `6/36` (16.7%) | **0.182** |
| **UNIVERSAL_LOG v7.9.3 (MR + Single A/B)** | `3/5` (60.0%) | `10` | `5/13` (38.5%) | `5/25` (20.0%) | `6/36` (16.7%) | **0.182** |
| **UNIVERSAL_LOG v7.9.3 (Single A/B only)** | `0/5` (0.0%) | `0` | `1/13` (7.7%) | `1/25` (4.0%) | `1/1` (100.0%) | **0.077** |
| **Window-L2 (ruptures, BIC)** | `0/5` (0.0%) | `0` | `5/13` (38.5%) | `7/25` (28.0%) | `11/24` (45.8%) | **0.348** |
| **Binseg-L2 (ruptures, BIC)** | `3/5` (60.0%) | `84` | `9/13` (69.2%) | `12/25` (48.0%) | `28/255` (11.0%) | **0.179** |
| **PELT-L2 (ruptures, BIC)** | `3/5` (60.0%) | `84` | `10/13` (76.9%) | `15/25` (60.0%) | `35/301` (11.6%) | **0.195** |
| **BOCPD (Adams & MacKay 2007)** | `3/5` (60.0%) | `110` | `13/13` (100.0%) | `25/25` (100.0%) | `153/1787` (8.6%) | **0.158** |

## Per-Stream Breakdown (`18` Official NAB Streams)

| Stream | `n` | Labeled Windows | UL Single | UL MR `k` (Hits) | Binseg-L2 `k` (Hits) | BOCPD `k` (Hits) |
|---|---:|---:|---|---|---:|---:|
| `artificialNoAnomaly/art_daily_no_noise.csv` | 4032 | `0` | **D** (`level_shift`) | `4` (`0/0`) | `28` (`0/0`) | `41` (`0/0`) |
| `artificialNoAnomaly/art_daily_perfect_square_wave.csv` | 4032 | `0` | **D** (`level_shift`) | `2` (`0/0`) | `28` (`0/0`) | `28` (`0/0`) |
| `artificialNoAnomaly/art_daily_small_noise.csv` | 4032 | `0` | **D** (`level_shift`) | `4` (`0/0`) | `28` (`0/0`) | `41` (`0/0`) |
| `artificialNoAnomaly/art_flatline.csv` | 4032 | `0` | **D** (`level_shift`) | `0` (`0/0`) | `0` (`0/0`) | `0` (`0/0`) |
| `artificialNoAnomaly/art_noisy.csv` | 4032 | `0` | **D** (`level_shift`) | `0` (`0/0`) | `0` (`0/0`) | `0` (`0/0`) |
| `artificialWithAnomaly/art_daily_flatmiddle.csv` | 4032 | `1` | **D** (`level_shift`) | `4` (`1/1`) | `28` (`1/1`) | `39` (`1/1`) |
| `artificialWithAnomaly/art_daily_jumpsdown.csv` | 4032 | `1` | **D** (`level_shift`) | `4` (`0/1`) | `26` (`1/1`) | `41` (`1/1`) |
| `artificialWithAnomaly/art_daily_jumpsup.csv` | 4032 | `1` | **D** (`detrended_jump`) | `4` (`1/1`) | `28` (`1/1`) | `41` (`1/1`) |
| `artificialWithAnomaly/art_daily_nojump.csv` | 4032 | `1` | **D** (`level_shift`) | `4` (`0/1`) | `26` (`1/1`) | `39` (`1/1`) |
| `artificialWithAnomaly/art_increase_spike_density.csv` | 4032 | `1` | **D** (`level_shift`) | `0` (`0/1`) | `0` (`0/1`) | `82` (`1/1`) |
| `artificialWithAnomaly/art_load_balancer_spikes.csv` | 4032 | `1` | **C** (`level_shift`) | `0` (`0/1`) | `3` (`1/1`) | `101` (`1/1`) |
| `realKnownCause/ambient_temperature_system_failure.csv` | 7267 | `2` | **D** (`level_shift`) | `0` (`0/2`) | `11` (`1/2`) | `102` (`2/2`) |
| `realKnownCause/cpu_utilization_asg_misconfiguration.csv` | 18050 | `1` | **D** (`level_shift`) | `1` (`1/1`) | `3` (`1/1`) | `393` (`1/1`) |
| `realKnownCause/ec2_request_latency_system_failure.csv` | 4032 | `3` | **D** (`level_shift`) | `0` (`0/3`) | `3` (`0/3`) | `15` (`3/3`) |
| `realKnownCause/machine_temperature_system_failure.csv` | 22695 | `4` | **C** (`detrended_jump`) | `4` (`1/4`) | `33` (`3/4`) | `207` (`4/4`) |
| `realKnownCause/nyc_taxi.csv` | 10320 | `5` | **D** (`level_shift`) | `0` (`0/5`) | `6` (`2/5`) | `522` (`5/5`) |
| `realKnownCause/rogue_agent_key_hold.csv` | 1882 | `2` | **A** (`level_shift`) | `3` (`1/2`) | `4` (`0/2`) | `41` (`2/2`) |
| `realKnownCause/rogue_agent_key_updown.csv` | 5315 | `2` | **D** (`level_shift`) | `2` (`0/2`) | `0` (`0/2`) | `54` (`2/2`) |
