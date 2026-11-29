# 12th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.2` Final Post-Fix)

- **SHA-256 Manifest verified before single-look evaluation:** `26/26` files intact (11 core code files + `PROTOCOL_v792b.md` + `holdout_v792b_metadata.json` + 13 unseen CSVs)
- **Negative Controls (`n = 6`):** **`0/6`** false Grade A/B (`6/6` full criteria passed; one-sided 95% Wilson upper bound = `31.1%`)
- **Core Positive Controls (`n = 6`):** **`6/6`** passed
- **Boundary Stress Probe (`n = 1`):** **`1/1`** passed
- **Overall Pre-Registered Criteria:** **`13/13`** passed (**0 failure(s) reported transparently below**)

| ID | Role | Axis | Detector | T0 (err) | $d$ | $p_{\text{adj}}$ | $\phi_{\text{sb}}$ | Grade | Verdict | Détails |
|---|---|---|---|---|---:|---:|---:|---:|---|---|
| `h12_neg_01_cadence_5x_offset_line` | `NEG-CADENCE` | `irregular` | `level_shift` | `160.0` | `+3.60` | `0.0020` | `0.057` | **C** | **PASS** | axis=irregular, phi_sb=0.057, dBIC=-5.5817, MR_k=0 |
| `h12_neg_02_noiseless_parabola_offset` | `NEG-CURVATURE` | `regular` | `level_shift` | `10.79` | `+3.38` | `0.0020` | `0.980` | **D** | **PASS** | phi_sb=0.980, dBIC=-10281.7659, p_quad=0.7910447761194029, MR_k=0 |
| `h12_neg_03_parabola_irreg5x` | `NEG-CURVATURE` | `irregular` | `level_shift` | `385.0` | `+3.56` | `0.0020` | `0.707` | **C** | **PASS** | phi_sb=0.706, dBIC=-300.9283, p_quad=0.373134328358209, MR_k=0 |
| `h12_neg_04_exp_irreg_spacing` | `NEG-CURVATURE` | `irregular` | `level_shift` | `166.21` | `+3.91` | `0.0020` | `0.880` | **C** | **PASS** | phi_sb=0.880, dBIC=-90.6306, p_quad=0.009950248756218905, MR_k=0 |
| `h12_neg_05_ar1_085_tiny_scale` | `NEG-AUTOCORR` | `irregular` | `volatility_shift` | `223.0` | `-0.76` | `0.0020` | `0.792` | **D** | **PASS** | phi_sb=0.792, dBIC=6.4039, p_quad=0.014925373134328358, MR_k=0 |
| `h12_neg_06_arima110_corr_3ch_irreg` | `NEG-MV` | `irregular` | `level_shift` | `93.0` | `+4.55` | `0.0020` | `0.975` | **C** | **PASS** | MV=rejected_autocorrelated_null (p_surr=0.6766169154228856), MR_k=0 (logged; v7.9.3 scope) |
| `h12_pos_07_noiseless_hinge_offset1e6` | `POS-NOISELESS` | `regular` | `slope_break` | `365.0` (Δ=0.0) | `+8935033.10` | `0.0050` | `0.000` | **B** | **PASS** | err=0/1e-06, phi_sb=0.0000 (two_lines_x), dBIC=12575.4958 |
| `h12_pos_08_noiseless_irreg4x_hinge` | `POS-NOISELESS` | `irregular` | `slope_break` | `224.0` (Δ=4.0) | `-3625568910.55` | `0.0050` | `0.000` | **B** | **PASS** | err=4/4, phi_sb=0.0000 (two_lines_x), dBIC=1219.0155 |
| `h12_pos_09_slope_flatten_irreg5x` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `245.0` (Δ=10.0) | `-24.00` | `0.0100` | `0.000` | **B** | **PASS** | err=10.00/75.5, phi_sb=0.000 (two_lines_x), dBIC=797.3969 |
| `h12_pos_10_slope_ar1_020_irreg4x` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `183.0` (Δ=8.0) | `+15.04` | `0.0100` | `0.164` | **B** | **PASS** | err=8.00/59.1, phi_sb=0.164 (two_lines_x), dBIC=675.0405 |
| `h12_pos_11_slope_exp_grid_offset` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `114.87` (Δ=0.127) | `+8.22` | `0.0149` | `0.024` | **B** | **PASS** | err=0.13/23.0, phi_sb=0.024 (two_lines_x), dBIC=344.5471 |
| `h12_pos_12_sync_3ch_step_irreg` | `POS-MV` | `irregular` | `level_shift` | `225.0` (Δ=0.0) | `+2.10` | `0.0020` | `0.174` | **A** | **PASS** | err=0.00/70.1, MR k=1, MV=multivariate_break_confirmed (p_surr=0.004975124378109453) |
| `h12_probe_13_modest_slope_ar1_025_exp` | `POS-BOUNDARY` | `irregular` | `slope_break` | `121.28` (Δ=8.437) | `+3.16` | `0.0100` | `0.193` | **B** | **PASS** | err=8.44/30.1, phi_sb=0.193 (two_lines_x), dBIC=72.882 |

## Failures / Misses (Reported Without Post-Hoc Tuning)

- None (`13/13` pre-registered criteria passed on single-look evaluation).
