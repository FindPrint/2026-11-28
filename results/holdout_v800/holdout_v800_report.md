# 14th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v8.0.0`)

- **SHA-256 Manifest verified before single-look evaluation:** `30/30` files intact (`pyproject.toml` + 13 `universal_log/*.py` modules + `PROTOCOL_v800.md` + `holdout_v800_metadata.json` + 14 unseen CSVs)
- **Negative Controls (`n = 6`):** **`0/6`** false Grade A/B and **`0/6`** false multi-regime breaks (`6/6` full criteria passed; one-sided 95% Wilson upper bound = `31.1%`)
- **Core Positive Controls (`n = 7`):** **`6/7`** passed
- **Boundary Stress Probe (`n = 1`):** **`1/1`** passed
- **Overall Pre-Registered Criteria:** **`13/14`** passed (**1 failure(s) reported transparently below**)

| ID | Role | Detector | T0 (`95% CI`) | $d$ | Grade | MR `k` | Verdict | Details |
|---|---|---|---:|---:|---:|---:|---|---|
| `h14_neg_01_periodic_diurnal_pure` | `NEG-PERIODIC` | `level_shift` | `168.0` [`82.85`, `640.0`] | `+0.01` | **D** | `0` | **PASS** | periodic_des=True, MR_k=0, p_surr=1.0000 |
| `h14_neg_02_periodic_square_wave` | `NEG-PERIODIC-SQ` | `level_shift` | `198.0` [`60.0`, `483.0`] | `-0.72` | **D** | `0` | **PASS** | periodic_des=True, MR_k=0, p_surr=1.0000 |
| `h14_neg_03_cadence5x_line_offset` | `NEG-CADENCE` | `level_shift` | `145.0` [`47.4`, `575.75`] | `+3.80` | **C** | `0` | **PASS** | axis=irregular, MR_k=0 |
| `h14_neg_04_pow15_exp_lownoise` | `NEG-CURVATURE` | `volatility_shift` | `175.39` [`144.18`, `177.42`] | `-0.56` | **C** | `0` | **PASS** | MR_k=0, surr=vol_arima_0_1_0, p_surr=0.6219 |
| `h14_neg_05_arima110_irreg` | `NEG-ARIMA` | `level_shift` | `201.32` [`26.68`, `233.55`] | `+4.44` | **D** | `0` | **PASS** | MR_k=0, surr=arima_1_1_0, p_surr=0.7662 |
| `h14_neg_06_mv3_correlated_ar1` | `NEG-MV-AR1` | `level_shift` | `107.0` [`28.0`, `206.62`] | `-2.13` | **D** | `0` | **PASS** | MV=rejected_autocorrelated_null (p_surr=1.0), MR_k=0 |
| `h14_pos_07_sharp_step_tight_t0_ci` | `POS-T0-CI` | `level_shift` | `130.0` [`130.0`, `130.0`] | `+6.29` | **A** | `1` | **PASS** | err=0.0, t0_ci=[130.0, 130.0], width=0.0 |
| `h14_pos_08_noiseless_hinge_offset_t0` | `POS-IEEE-T0-CI` | `slope_break` | `320.0` [`320.0`, `320.0`] | `+6344881.00` | **B** | `0` | **PASS** | err=0.0, t0_ci_width=0.0 |
| `h14_pos_09_periodic_plus_step` | `POS-PERIODIC-STEP` | `deseasonalized_shift` | `240.0` [`240.0`, `240.0`] | `+9.23` | **A** | `1` | **PASS** | err=0.0, MR_k=1 idxs=[240] |
| `h14_pos_10_staircase_2break_joint` | `POS-STAIRCASE` | `level_shift` | `400.0` [`65.47`, `400.0`] | `+4.03` | **C** | `2` | **PASS** | MR_k=2 idxs=[100, 200], joint=staircase_multi_regime_confirmed |
| `h14_pos_11_boxcar_5break_dense` | `POS-MR-5BREAK` | `level_shift` | `210.0` [`55.38`, `376.05`] | `+5.76` | **A** | `0` | **FAIL** | MR_k=0, idxs=[] |
| `h14_pos_12_vol_boxcar_irreg` | `POS-VOL-MR` | `volatility_shift` | `451.0` [`238.2`, `455.0`] | `-1.72` | **C** | `2` | **PASS** | MR_k=2, idxs=[100, 197], models=['vol_arima_0_1_0', 'vol_arima_0_1_0'] |
| `h14_pos_13_short_step_n38` | `POS-SHORT-MR` | `level_shift` | `19.0` [`19.0`, `19.0`] | `+7.96` | **A** | `1` | **PASS** | MR_k=1, idxs=[19] |
| `h14_probe_14_weak_step_t0_ci` | `POS-BOUNDARY` | `level_shift` | `131.0` [`126.47`, `136.52`] | `+1.72` | **A** | `1` | **PASS** | t0_ci=[126.475, 136.52499999999998], width=10.049999999999983 vs sharp=0.0 |

## Failures / Misses (Reported Without Post-Hoc Tuning)

- **`h14_pos_11_boxcar_5break_dense`** (`POS-MR-5BREAK`): expected _MR exact k=5 near [70, 140, 210, 280, 350]_, obtained **Grade A** (`level_shift`, `MR_k=0`, `d=+5.76`) — MR_k=0, idxs=[]
