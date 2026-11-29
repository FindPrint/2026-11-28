# 10th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.1`)

- **SHA-256 Manifest verified before single-look evaluation:** `27/27` files intact (code + `PROTOCOL_v791.md` + `holdout_v791_metadata.json` + 14 unseen CSVs)
- **Strictly Causal `analyze()` Walk-Forward Pairs (`n = 2`):** **`2/2`** passed (`seasonal`: True; `volatility`: True)
- **Pre-Holdout L7 Segment & Motif Pair (`n = 1`):** **`PASS`** (segs=4, ho_start=200, pairs=10 (0 leaks))
- **Negative Controls (`n = 4`):** **`0/4`** false Grade A/B (`4/4` full criteria passed; one-sided 95% Wilson upper bound = `40.3%`)
- **Core Positive Controls (`n = 3`):** **`2/3`** passed
- **Boundary Stress Probe (`n = 1`):** **`1/1`** passed
- **Overall Pre-Registered Criteria:** **`13/14`** passed (**1 failure(s) reported transparently below**)

| ID | Role | Axis | Detector | T0 (err) | $d$ | $p_{\text{adj}}$ | Grade | Verdict | Détails |
|---|---|---|---|---|---:|---:|---:|---|---|
| `h10_causal_01a_seasonal_orig` | `CAUSAL-WF-PAIR` | `regular` | `deseasonalized_shift` | `105.0` | `+6.10` | `0.0025` | **A** | **PASS** | det_ok=True, finished_identical=3, boundary_train_identical=1 |
| `h10_causal_01b_seasonal_future_mut` | `CAUSAL-WF-PAIR` | `regular` | `level_shift` | `192.0` | `+2086.10` | `0.0020` | **C** | **PASS** | finished_identical=3, boundary_train_identical=1 |
| `h10_causal_02a_vol_orig` | `CAUSAL-WF-PAIR` | `regular` | `volatility_shift` | `105.0` | `+1.53` | `0.0020` | **C** | **PASS** | finished_identical=3, boundary_train_identical=1 |
| `h10_causal_02b_vol_future_mut` | `CAUSAL-WF-PAIR` | `regular` | `volatility_shift` | `105.0` | `+1.78` | `0.0020` | **A** | **PASS** | finished_identical=3, boundary_train_identical=1 |
| `h10_l7_03a_orig` | `L7-PREHOLDOUT-PAIR` | `regular` | `level_shift` | `115.0` | `+3.39` | `0.0025` | **A** | **PASS** | segs=4, ho_start=200, pairs=10 (0 leaks) |
| `h10_l7_03b_last_seg_mut` | `L7-PREHOLDOUT-PAIR` | `regular` | `level_shift` | `200.0` | `+21.28` | `0.0020` | **C** | **PASS** | segs=4, ho_start=200, pairs=10 (0 leaks) |
| `h10_neg_04_cadence_6x_line` | `NEG-CADENCE` | `irregular` | `level_shift` | `14.0` | `+3.84` | `0.0020` | **C** | **PASS** | axis=irregular, dt_cv=0.72, dBIC=-5.259 |
| `h10_neg_05_smooth_log_curve` | `NEG-CURVATURE` | `regular` | `level_shift` | `74.0` | `+3.50` | `0.0020` | **D** | **PASS** | dBIC=-51.1998, p_quad=0.009950248756218905, wf_causal=True |
| `h10_neg_06_pure_sine_noise` | `NEG-SINE` | `regular` | `level_shift` | `63.0` | `-0.57` | `1.0000` | **D** | **PASS** | dBIC=-5.6476, p_quad=1.0, wf_causal=True |
| `h10_neg_07_arima110_corr_3ch` | `NEG-MV` | `regular` | `level_shift` | `190.0` | `-4.66` | `0.0020` | **C** | **PASS** | MR k=0, MV=rejected_autocorrelated_null (p_surr=0.21890547263681592) |
| `h10_pos_08_true_slope_irreg` | `POS-SLOPE-IRREG` | `irregular` | `volatility_shift` | `183.96` (Δ=47.099) | `-0.84` | `0.0020` | **D** | **FAIL** | err=47.10/41.2, pre=0.0140, post=0.0065, wf_pers=1.0 |
| `h10_pos_09_step_snr25` | `POS-STEP` | `regular` | `level_shift` | `110.0` (Δ=0.0) | `+2.51` | `0.0020` | **A** | **PASS** | err=0.0/22.0, wf_pers=0.6666666666666666, causal=True |
| `h10_pos_10_sync_3ch_step` | `POS-MV` | `regular` | `level_shift` | `119.0` (Δ=1.0) | `+2.51` | `0.0020` | **A** | **PASS** | MR k=1, MV=multivariate_break_confirmed (p_surr=0.004975124378109453) |
| `h10_probe_11_modest_slope_irreg` | `POS-BOUNDARY` | `irregular` | `slope_break` | `58.0` (Δ=3.0) | `+2.10` | `0.0299` | **B** | **PASS** | boundary 0.04->0.07 sigma=0.15: det=slope_break, d=2.10, p_adj=0.0299, dBIC=192.617 |

## Failures / Misses (Reported Without Post-Hoc Tuning)

- **`h10_pos_08_true_slope_irreg`** (`POS-SLOPE-IRREG`): expected _Grade A/B, detector=slope_break, |T0 - 136.9| <= 41.2_, obtained **Grade D** (`volatility_shift`, `d=-0.84`, `p_adj=0.0020`) — err=47.10/41.2, pre=0.0140, post=0.0065, wf_pers=1.0
