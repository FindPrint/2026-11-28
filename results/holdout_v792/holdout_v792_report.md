# 11th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.2`)

- **SHA-256 Manifest verified before single-look evaluation:** `25/25` files intact (11 core code files + `PROTOCOL_v792.md` + `holdout_v792_metadata.json` + 12 unseen CSVs)
- **Negative Controls (`n = 6`):** **`0/6`** false Grade A/B (`5/6` full criteria passed; one-sided 95% Wilson upper bound = `31.1%`)
- **Core Positive Controls (`n = 5`):** **`5/5`** passed
- **Boundary Stress Probe (`n = 1`):** **`0/1`** passed
- **Overall Pre-Registered Criteria:** **`10/12`** passed (**2 failure(s) reported transparently below**)

| ID | Role | Axis | Detector | T0 (err) | $d$ | $p_{\text{adj}}$ | $\phi_{\text{sb}}$ | Grade | Verdict | Détails |
|---|---|---|---|---|---:|---:|---:|---:|---|---|
| `h11_neg_01_cadence_5x_line` | `NEG-CADENCE` | `irregular` | `level_shift` | `160.0` | `+3.75` | `0.0020` | `0.064` | **C** | **PASS** | axis=irregular, phi_sb=0.064, dBIC=-5.2052 |
| `h11_neg_02_parabola_irreg4x` | `NEG-CURVATURE` | `irregular` | `detrended_jump` | `123.0` | `-2.55` | `0.0440` | `0.730` | **C** | **PASS** | phi_sb=0.730, dBIC=-327.8116, p_quad=0.746268656716418 |
| `h11_neg_03_power15_exp_grid` | `NEG-CURVATURE` | `irregular` | `level_shift` | `70.91` | `+4.08` | `0.0020` | `0.708` | **C** | **PASS** | phi_sb=0.708, dBIC=-214.768, p_quad=0.4577114427860697 |
| `h11_neg_04_log_irreg4x` | `NEG-CURVATURE` | `irregular` | `level_shift` | `115.0` | `+4.17` | `0.0020` | `0.726` | **C** | **PASS** | phi_sb=0.726, dBIC=0.2051, p_quad=0.004975124378109453 |
| `h11_neg_05_ar1_085_drift_irreg` | `NEG-AUTOCORR` | `irregular` | `volatility_shift` | `291.0` | `-0.76` | `0.0030` | `0.841` | **D** | **PASS** | phi_sb=0.841, dBIC=-1.1149, p_quad=0.7014925373134329 |
| `h11_neg_06_rw_corr_3ch_irreg` | `NEG-MV` | `irregular` | `volatility_shift` | `272.0` | `+0.94` | `0.0020` | `0.877` | **D** | **FAIL** | MR k=1, MV=rejected_autocorrelated_null (p_surr=0.7611940298507462) |
| `h11_pos_07_slope_flatten_irreg4x` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `224.0` (Δ=4.0) | `-19.18` | `0.0100` | `0.000` | **B** | **PASS** | err=4.00/63.6, phi_sb=0.000 (two_lines_x), dBIC=761.7195 |
| `h11_pos_08_slope_steepen_irreg6x` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `252.0` (Δ=12.0) | `+16.37` | `0.0100` | `0.000` | **B** | **PASS** | err=12.00/86.4, phi_sb=0.000 (two_lines_x), dBIC=708.9084 |
| `h11_pos_09_slope_ar1_025_irreg4x` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `183.0` (Δ=8.0) | `+12.82` | `0.0100` | `0.239` | **B** | **PASS** | err=8.00/59.1, phi_sb=0.239 (two_lines_x), dBIC=662.852 |
| `h11_pos_10_slope_exp_grid` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `126.98` (Δ=1.24) | `+7.42` | `0.0100` | `0.118` | **B** | **PASS** | err=1.24/24.6, phi_sb=0.118 (two_lines_x), dBIC=331.0025 |
| `h11_pos_11_sync_3ch_step_irreg` | `POS-MV` | `irregular` | `level_shift` | `190.0` (Δ=0.0) | `+2.53` | `0.0020` | `0.146` | **A** | **PASS** | err=0.00/54.7, MR k=1, MV=multivariate_break_confirmed (p_surr=0.004975124378109453) |
| `h11_probe_12_weak_slope_ar1_030_irreg` | `POS-BOUNDARY` | `irregular` | `level_shift` | `271.0` (Δ=96.0) | `+3.69` | `0.0020` | `0.457` | **C** | **FAIL** | err=96.00/70.9, phi_sb=0.457 (two_lines_x), dBIC=254.0264 |

## Failures / Misses (Reported Without Post-Hoc Tuning)

- **`h11_neg_06_rw_corr_3ch_irreg`** (`NEG-MV`): expected _Single NOT A/B, Multi k=0, MV rejected_, obtained **Grade D** (`volatility_shift`, `d=+0.94`, `p_adj=0.0020`) — MR k=1, MV=rejected_autocorrelated_null (p_surr=0.7611940298507462)
- **`h11_probe_12_weak_slope_ar1_030_irreg`** (`POS-BOUNDARY`): expected _Grade A/B, slope_break (hard irregular modest slope + AR(1)=0.30 probe; miss kept transparently)_, obtained **Grade C** (`level_shift`, `d=+3.69`, `p_adj=0.0020`) — err=96.00/70.9, phi_sb=0.457 (two_lines_x), dBIC=254.0264
