# 13th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.3`)

- **SHA-256 Manifest verified before single-look evaluation:** `28/28` files intact (13 `universal_log/*.py` modules + `PROTOCOL_v793.md` + `holdout_v793_metadata.json` + 13 unseen CSVs)
- **Negative Controls (`n = 6`):** **`0/6`** false Grade A/B and **`0/6`** false multi-regime breaks (`6/6` full criteria passed; one-sided 95% Wilson upper bound = `31.1%`)
- **Core Positive Controls (`n = 6`):** **`5/6`** passed
- **Boundary Stress Probe (`n = 1`):** **`1/1`** passed
- **Overall Pre-Registered Criteria:** **`12/13`** passed (**1 failure(s) reported transparently below**)

| ID | Role | Axis | Detector | T0 | $d$ | Grade | MR breaks | Verdict | Détails |
|---|---|---|---|---:|---:|---:|---:|---|---|
| `h13_neg_01_cadence5x_line` | `NEG-CADENCE` | `irregular` | `level_shift` | `145.0` | `+3.73` | **C** | `0` | **PASS** | axis=irregular, MR_k=0, phi_sb=0.000 |
| `h13_neg_02_pow15_exp_lownoise` | `NEG-CURVATURE` | `irregular` | `level_shift` | `182.78` | `+3.99` | **D** | `0` | **PASS** | MR_k=0, surr=ar1, p_surr=0.6318 |
| `h13_neg_03_log_irreg4x_lownoise` | `NEG-CURVATURE` | `irregular` | `level_shift` | `124.0` | `+4.03` | **D** | `0` | **PASS** | MR_k=0, surr=arima_1_1_0, p_surr=0.9851 |
| `h13_neg_04_rw_exp_irreg` | `NEG-VOL-RW` | `irregular` | `volatility_shift` | `139.43` | `+0.85` | **C** | `0` | **PASS** | MR_k=0, surr=vol_arima_0_1_0, p_surr=0.2886 |
| `h13_neg_05_ar1_085_drift_irreg` | `NEG-VOL-AR1` | `irregular` | `detrended_jump` | `108.0` | `+5.20` | **D** | `0` | **PASS** | MR_k=0, surr=ar1, p_surr=0.0597 |
| `h13_neg_06_arima110_corr_3ch_irreg` | `NEG-MV-MR` | `irregular` | `level_shift` | `200.0` | `-4.63` | **D** | `0` | **PASS** | MV=rejected_autocorrelated_null (p_surr=0.7860696517412935), MR_k=0 |
| `h13_pos_07_boxcar_2break_irreg` | `POS-MR` | `irregular` | `level_shift` | `440.0` | `-3.34` | **D** | `2` | **PASS** | MR_k=2, idxs=[100, 200] |
| `h13_pos_08_staircase_2break_exp` | `POS-MR` | `irregular` | `level_shift` | `218.78` | `+2.90` | **C** | `2` | **FAIL** | MR_k=2, idxs=[100, 200] |
| `h13_pos_09_vol_boxcar_2break_rw_irreg` | `POS-VOL-MR` | `irregular` | `volatility_shift` | `440.0` | `-1.62` | **C** | `2` | **PASS** | MR_k=2, idxs=[101, 199], models=['vol_arima_0_1_0', 'vol_arima_0_1_0'] |
| `h13_pos_10_vol_1break_rw_irreg` | `POS-VOL-1BRK` | `irregular` | `volatility_shift` | `154.04` | `+1.23` | **A** | `1` | **PASS** | MR_k=1, idxs=[139], models=['vol_arima_0_1_0'] |
| `h13_pos_11_slope_irreg5x` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `240.0` (Δ=5.0) | `+22.19` | **B** | `0` | **PASS** | err=5.00/75.5, phi_sb=0.000 (two_lines_x), MR_k=0 |
| `h13_pos_12_sync_3ch_step_irreg` | `POS-MV` | `irregular` | `level_shift` | `229.0` (Δ=4.0) | `+2.62` | **A** | `1` | **PASS** | err=4.00/70.1, MR_k=1, MV=multivariate_break_confirmed (p_surr=0.004975124378109453) |
| `h13_probe_13_steep_sigmoid_vs_smooth` | `POS-BOUNDARY` | `regular` | `level_shift` | `0.03` | `+3.95` | **C** | `1` | **PASS** | MR_k=1, idxs=[110], single=level_shift/C |

## Failures / Misses (Reported Without Post-Hoc Tuning)

- **`h13_pos_08_staircase_2break_exp`** (`POS-MR`): expected _Grade A/B AND multi_regime n_breaks=2 near indices [100, 200]_, obtained **Grade C** (`level_shift`, `MR_k=2`, `d=+2.90`) — MR_k=2, idxs=[100, 200]
