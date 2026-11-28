# Monte Carlo FPR & Power Calibration Study — UNIVERSAL_LOG v7.5.0

- **Total evaluations:** `430` independent trajectories (`220.34s`, frozen `v7.5.0` core, zero gate edits).
- **Aggregate Null FPR (Grade A/B across 7 null regimes, `N = 210`):** **`6/210` (`2.9%`, Wilson 95% CI `[1.3%, 6.1%]`)** vs `PELT-RBF 37.6%`, `Pettitt 61.9%`, `CUSUM 61.9%`, `Sup-F 64.3%`, `PELT-L2 67.1%`.

## Part 1 — Null False Positive Rate Calibration (7 Null Regimes)

| Null Regime | Param | Reps | A | B | C | D | **UL FPR (A/B)** | 95% CI | PELT-L2 | PELT-RBF | Pettitt | CUSUM | Sup-F |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
| `null_white` | iid N(0,1) | 30 | 0 | 0 | 0 | 30 | **0.0%** | [0.0%, 11.3%] | 3% | 0% | 3% | 3% | 7% |
| `null_ar1_050` | phi=0.50 | 30 | 1 | 0 | 8 | 21 | **3.3%** | [0.6%, 16.7%] | 67% | 0% | 40% | 37% | 47% |
| `null_ar1_085` | phi=0.85 | 30 | 0 | 0 | 9 | 21 | **0.0%** | [0.0%, 11.3%] | 100% | 7% | 90% | 93% | 97% |
| `null_ar1_095` | phi=0.95 | 30 | 2 | 0 | 7 | 21 | **6.7%** | [1.8%, 21.3%] | 100% | 67% | 100% | 100% | 100% |
| `null_rw_arima010` | phi=1.00 | 30 | 3 | 0 | 14 | 13 | **10.0%** | [3.5%, 25.6%] | 100% | 90% | 100% | 100% | 100% |
| `null_arima110` | phi_dy=0.65 | 30 | 0 | 0 | 5 | 25 | **0.0%** | [0.0%, 11.3%] | 100% | 100% | 100% | 100% | 100% |
| `null_pure_sine` | T=24 | 30 | 0 | 0 | 0 | 30 | **0.0%** | [0.0%, 11.3%] | 0% | 0% | 0% | 0% | 0% |

## Part 2 — Power (TPR) & Localization Curves

| Scenario | Group | n | Param | Reps | A | B | C | D | **TPR (A/B)** | TPR (A/B/C) | Median |ΔT0|/n | Dominant Detector |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `power_step_snr05` | POWER_SNR | 200 | SNR=0.5 | 20 | 0 | 0 | 2 | 18 | **0.0%** | 10.0% | 0.0400 | `level_shift` |
| `power_step_snr10` | POWER_SNR | 200 | SNR=1.0 | 20 | 1 | 0 | 1 | 18 | **5.0%** | 10.0% | 0.0225 | `level_shift` |
| `power_step_snr15` | POWER_SNR | 200 | SNR=1.5 | 20 | 5 | 0 | 12 | 3 | **25.0%** | 85.0% | 0.0000 | `level_shift` |
| `power_step_snr20` | POWER_SNR | 200 | SNR=2.0 | 20 | 13 | 0 | 7 | 0 | **65.0%** | 100.0% | 0.0000 | `level_shift` |
| `power_step_snr30` | POWER_SNR | 200 | SNR=3.0 | 20 | 19 | 0 | 1 | 0 | **95.0%** | 100.0% | 0.0000 | `level_shift` |
| `power_step_n080` | POWER_N | 80 | n=80 | 20 | 2 | 0 | 4 | 14 | **10.0%** | 30.0% | 0.0000 | `level_shift` |
| `power_step_n120` | POWER_N | 120 | n=120 | 20 | 8 | 0 | 6 | 6 | **40.0%** | 70.0% | 0.0000 | `level_shift` |
| `power_step_n400` | POWER_N | 400 | n=400 | 20 | 19 | 0 | 1 | 0 | **95.0%** | 100.0% | 0.0013 | `level_shift` |
| `power_seasonal_step` | POWER_CHAN | 240 | deseas SNR=2.5 | 20 | 19 | 0 | 0 | 1 | **95.0%** | 95.0% | 0.0000 | `deseasonalized_shift` |
| `power_vol_jump` | POWER_CHAN | 240 | vol 3.5x | 20 | 7 | 0 | 5 | 8 | **35.0%** | 60.0% | 0.0583 | `level_shift` |
| `power_slope_break` | POWER_CHAN | 240 | slope 0.01->0.06 | 20 | 0 | 20 | 0 | 0 | **100.0%** | 100.0% | 0.0104 | `slope_break` |
