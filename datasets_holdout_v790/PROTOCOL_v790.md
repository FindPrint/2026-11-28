# Pre-Registered Protocol — 9th Blind Holdout (`UNIVERSAL_LOG v7.9.0`)

- **Prepared UTC:** `2026-11-29T16:59:04.341467+00:00`
- **Two-Commit Guarantee:** This protocol, all frozen `universal_log/` modules, all 13 unseen CSVs (12 scenarios including 1 rename pair), and `HOLDOUT_MANIFEST_v790.sha256` are committed in **Commit 1** BEFORE running `--evaluate` in **Commit 2**. Zero edits to `universal_log/` are permitted between Commit 1 and Commit 2.
- **Disjoint Seeds:** `99001..99012` (completely disjoint from development tests and the 90 audit regression trials `9000..9029`).
- **Analysis Config (fixed before look):** `UniversalConfig(mode='fast', seed=42, verbose=False)`.

## Pre-Registered Success Criteria

1. **Negative Controls (`n = 6`: regular line, 5× cadence jump line, random Exp spacing line, unseen smooth exponential curve, unseen smooth cubic on 3× cadence jump, 3-ch correlated AR(1) φ=0.92):**
   - Target: **0/6** false Grade A/B (noting honestly that 0/6 still corresponds to a one-sided 95% Wilson upper bound of `31.1%` on `n=6`, complementing the `3/210` Monte Carlo calibration).
   - All irregular-cadence series must report `axis_regularity == 'irregular'`.
   - Correlated 3-ch AR(1) must also yield `multi_n_breaks == 0` and `mv_verdict != 'multivariate_break_confirmed'`.
2. **True Irregular-Cadence Slope Breaks (`n = 2`: 4× steepening under 4× cadence jump; 4× flattening under random Uniform spacing):**
   - Target: **2/2** Grade A or B, `detector == 'slope_break'`, `stat_kind == 'slope_per_control_unit'`, and `|T0 - true_t0| <= 15%` of physical span.
3. **Causal Seasonal Step & Irregular NaN Step (`n = 2`):**
   - `h9_pos_09_seasonal_step_causal_wf`: Grade A or B, `detector == 'deseasonalized_shift'`, `causal_prefix_preprocessing == True`.
   - `h9_pos_10_step_with_nans_irreg`: Grade A or B, `dropped_rows == 18`, `|T0 - true_t0| <= 15%` of span.
4. **Power-Boundary Stress Probe (`n = 1`, `h9_probe_11_weak_step_snr14`, SNR=1.4):**
   - Evaluated strictly against `Grade A or B`; because `power_step_snr15` empirical power at `n=200` is ~45%, a miss (`Grade C/D`) is expected to be possible and **must be reported openly as a failure/miss** without tuning.
5. **P3 Exact Column-Rename Invariance Pair (`h9_inv_12a` vs `h9_inv_12b`):**
   - File `data_hash_sha256` MUST differ, while `values_hash_sha256`, `detector`, `idx`, `control_value`, `cohen_d`, `p_channel_adjusted`, `grade`, and `reasons` MUST be **100% bit-for-bit identical**.

## Frozen Scenario Table

| ID | Role | Seed | Rows | Pre-Registered Expectation |
|---|---|---:|---:|---|
| `h9_neg_01_smooth_linear_regular` | `NEG-SMOOTH` | `99001` | 220 | Grade C or D (NOT A/B) |
| `h9_neg_02_cadence_jump_5x_line` | `NEG-CADENCE` | `99002` | 220 | Grade C or D (NOT A/B) & axis_regularity=irregular |
| `h9_neg_03_random_exp_spacing_line` | `NEG-CADENCE` | `99003` | 220 | Grade C or D (NOT A/B) & axis_regularity=irregular |
| `h9_neg_04_smooth_exponential_curve` | `NEG-CURVATURE` | `99004` | 220 | Grade C or D (NOT A/B) |
| `h9_neg_05_smooth_cubic_irregular` | `NEG-CURVATURE` | `99005` | 220 | Grade C or D (NOT A/B) & axis_regularity=irregular |
| `h9_neg_06_corr_ar1_092_3ch` | `NEG-MV` | `99006` | 240 | Single NOT A/B, Multi k=0, MV rejected |
| `h9_pos_07_true_slope_steepen_irreg` | `POS-SLOPE-IRREG` | `99007` | 220 | Grade A or B, detector=slope_break, |T0 - 55.0| <= 40.0 |
| `h9_pos_08_true_slope_flatten_rand_spacing` | `POS-SLOPE-IRREG` | `99008` | 220 | Grade A or B, detector=slope_break, |T0 - 149.7| <= 42.7 |
| `h9_pos_09_seasonal_step_causal_wf` | `POS-SEASONAL` | `99009` | 240 | Grade A or B, detector=deseasonalized_shift, causal WF active |
| `h9_pos_10_step_with_nans_irreg` | `POS-NAN-IRREG` | `99010` | 220 | Grade A or B, dropped_rows=18, |T0 - 122.2| <= 37.3 |
| `h9_probe_11_weak_step_snr14` | `POS-BOUNDARY` | `99011` | 200 | Grade A or B (strict power-boundary probe SNR=1.4; miss reported transparently) |
| `h9_inv_12a_headers_t_y` | `INVARIANCE-PAIR` | `99012` | 200 | Bit-for-bit identical grade/detector/idx/d/p_adj vs h9_inv_12b (file SHA differs, values SHA identical) |
| `h9_inv_12b_headers_renamed` | `INVARIANCE-PAIR` | `99012` | 200 | Bit-for-bit identical grade/detector/idx/d/p_adj vs h9_inv_12a (file SHA differs, values SHA identical) |
