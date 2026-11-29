# 9th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.0`)

- **SHA-256 Manifest verified before single-look evaluation:** `25/25` files intact (code + `PROTOCOL_v790.md` + 13 unseen CSVs)
- **Negative Controls (`n = 6`):** **`0/6`** false Grade A/B (`6/6` full criteria passed; one-sided 95% Wilson upper bound = `31.1%`)
- **Core Positive Controls (`n = 4`, incl. 2 irregular-cadence true slope breaks + causal seasonal + irregular NaN step):** **`4/4`** passed
- **Power-Boundary Stress Probe (`SNR = 1.4`, `n = 1`):** **`0/1`** passed
- **P3 Rename-Invariance Pair (`h9_inv_12a` vs `h9_inv_12b`):** **`EXACT MATCH`**
- **Overall Pre-Registered Criteria:** **`12/13`** passed (**1 failure(s) reported transparently below**)

| ID | Role | Axis | Detector | T0 (err) | $d$ | $p_{\text{adj}}$ | Grade | Verdict | Détails |
|---|---|---|---|---|---:|---:|---:|---|---|
| `h9_neg_01_smooth_linear_regular` | `NEG-SMOOTH` | `regular` | `level_shift` | `63.0` | `+3.63` | `0.0020` | **C** | **PASS** | dBIC=-5.9271, p_quad=0.7711442786069652 |
| `h9_neg_02_cadence_jump_5x_line` | `NEG-CADENCE` | `irregular` | `level_shift` | `35.6` | `+3.69` | `0.0020` | **C** | **PASS** | axis=irregular, dt_cv=0.67, dBIC=-5.3556 |
| `h9_neg_03_random_exp_spacing_line` | `NEG-CADENCE` | `irregular` | `level_shift` | `145.226` | `+3.91` | `0.0025` | **C** | **PASS** | axis=irregular, dt_cv=0.99, dBIC=-5.1038 |
| `h9_neg_04_smooth_exponential_curve` | `NEG-CURVATURE` | `regular` | `level_shift` | `91.0` | `+3.52` | `0.0020` | **C** | **PASS** | dBIC=-198.5254, p_quad=0.009950248756218905 |
| `h9_neg_05_smooth_cubic_irregular` | `NEG-CURVATURE` | `irregular` | `level_shift` | `222.6` | `+3.36` | `0.0020` | **D** | **PASS** | axis=irregular, dt_cv=0.50, dBIC=-173.7344 |
| `h9_neg_06_corr_ar1_092_3ch` | `NEG-MV` | `regular` | `level_shift` | `99.0` | `-5.15` | `0.0025` | **C** | **PASS** | MR k=0, MV=rejected_autocorrelated_null (p_surr=0.43283582089552236) |
| `h9_pos_07_true_slope_steepen_irreg` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `54.5` (Δ=0.5) | `+10.75` | `0.0100` | **B** | **PASS** | err=0.50/40.9, pre=0.0194, post=0.0801, dBIC=890.0952 |
| `h9_pos_08_true_slope_flatten_rand_spacing` | `POS-SLOPE-IRREG` | `irregular` | `slope_break` | `151.569` (Δ=1.887) | `-18.40` | `0.0100` | **B** | **PASS** | err=1.89/42.7, pre=0.1000, post=0.0252, dBIC=670.6654 |
| `h9_pos_09_seasonal_step_causal_wf` | `POS-SEASONAL` | `regular` | `deseasonalized_shift` | `120.0` (Δ=0.0) | `+6.67` | `0.0025` | **A** | **PASS** | err=0.0/24.0, wf_pers=1.0, causal=True |
| `h9_pos_10_step_with_nans_irreg` | `POS-NAN-IRREG` | `irregular` | `level_shift` | `122.21` (Δ=0.0) | `+3.73` | `0.0020` | **A** | **PASS** | dropped=18, axis=irregular, err=0.00/37.3 |
| `h9_probe_11_weak_step_snr14` | `POS-BOUNDARY` | `regular` | `level_shift` | `100.0` (Δ=0.0) | `+1.35` | `0.0230` | **C** | **FAIL** | boundary SNR=1.4: d=1.35, p_adj=0.0230, reasons=['white-noise null achieved comparable |d| — non-specific detector', 'shuffled-target null produced comparable |d|'] |
| `h9_inv_12a_headers_t_y` | `INVARIANCE-PAIR` | `regular` | `level_shift` | `100.0` | `+1.36` | `0.0300` | **C** | **PASS** | file_sha=1a294c863611, val_sha=0126d41195db, pair_exact_match=True |
| `h9_inv_12b_headers_renamed` | `INVARIANCE-PAIR` | `regular` | `level_shift` | `100.0` | `+1.36` | `0.0300` | **C** | **PASS** | file_sha=11338573f259, val_sha=0126d41195db, pair_exact_match=True |

## Failures / Misses (Reported Without Post-Hoc Tuning)

- **`h9_probe_11_weak_step_snr14`** (`POS-BOUNDARY`): expected _Grade A or B (strict power-boundary probe SNR=1.4; miss reported transparently)_, obtained **Grade C** (`level_shift`, `d=+1.35`, `p_adj=0.0230`) — boundary SNR=1.4: d=1.35, p_adj=0.0230, reasons=['white-noise null achieved comparable |d| — non-specific detector', 'shuffled-target null produced comparable |d|']
