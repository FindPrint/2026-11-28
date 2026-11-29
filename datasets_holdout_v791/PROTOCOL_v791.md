# Pre-Registered Protocol — 10th Blind Holdout (`UNIVERSAL_LOG v7.9.1`)

- **Prepared UTC:** `2026-11-29T19:10:27.814486+00:00`
- **Two-Commit Guarantee:** This protocol, `holdout_v791_metadata.json` (tracked in Git!), all 11 frozen `universal_log/` modules, all 14 unseen CSVs (11 scenarios), and `HOLDOUT_MANIFEST_v791.sha256` are committed in **Commit 1** BEFORE running `--evaluate` in **Commit 2**. Zero edits to `universal_log/` are permitted between Commit 1 and Commit 2.
- **Disjoint Seeds:** `99101..99111` (disjoint from all prior holdouts `v731..v790` and audit seeds `9000..9029`).
- **Config:** `UniversalConfig(mode='fast', seed=42, verbose=False)` (plus `run_complexity_diagnostics=True` for the L7 pre-holdout pair `h10_l7_03a/b`).

## Pre-Registered Success Criteria

1. **Strictly Causal Walk-Forward Pairs (`h10_causal_01a/b` seasonal, `h10_causal_02a/b` volatility):**
   - Through `analyze()`, mutating ONLY `t >= 192` must leave `detector_train`, `window_train`, `abstained`, `d_train`, and `success` **100% bit-for-bit identical** on every split finished before `192` (and training fit identical on the boundary split).
   - `h10_causal_01a` must detect Grade A/B (`deseasonalized_shift`).
2. **Pre-Holdout L7 Pair (`h10_l7_03a/b`):**
   - Through `analyze(run_complexity_diagnostics=True)`, mutating ONLY the held-out last segment (`[200:250]`) must leave `segments`, `holdout_start_idx`, `train_t0_idx`, all `train_only_informativeness`, and `complementary_pairs` (with every `peak_segment_b < last`) **100% bit-for-bit identical**, while `heldout_segment_informativeness` reacts to the mutated last segment.
3. **Negative Controls (`n = 4`: 6× cadence jump line, unseen smooth concave logarithmic curve, pure sine + noise, 3-ch correlated `ARIMA(1,1,0)`):**
   - Target: **0/4** false Grade A/B (with 95% Wilson upper bound reported openly); 3-ch `ARIMA(1,1,0)` also `multi_n_breaks == 0` and MV rejected.
4. **Core Positive Controls (`n = 3`: irregular true slope break, SNR 2.5 step, synchronized 3-ch step):**
   - Target: **3/3** Grade A/B with localization within 15% span (and MV confirmed + Multi `k=1` on `h10_pos_10`).
5. **Boundary Stress Probe (`h10_probe_11_modest_slope_irreg`, slope `0.04 -> 0.07`, `sigma=0.15`, 3× cadence jump):**
   - Evaluated strictly against Grade A/B `slope_break`; any miss is recorded transparently without post-hoc tuning.

## Frozen Scenario Table

| ID | Role | Seed | Rows | Pre-Registered Expectation |
|---|---|---:|---:|---|
| `h10_causal_01a_seasonal_orig` | `CAUSAL-WF-PAIR` | `99101` | 240 | Grade A/B (deseasonalized_shift), strictly_causal=True, finished splits identical vs 01b |
| `h10_causal_01b_seasonal_future_mut` | `CAUSAL-WF-PAIR` | `99101` | 240 | Splits finished <= 192 bit-for-bit identical (detector, window, decisions) to 01a |
| `h10_causal_02a_vol_orig` | `CAUSAL-WF-PAIR` | `99102` | 240 | strictly_causal=True, finished splits <= 192 bit-for-bit identical vs 02b |
| `h10_causal_02b_vol_future_mut` | `CAUSAL-WF-PAIR` | `99102` | 240 | Splits finished <= 192 bit-for-bit identical (detector, window, decisions) to 02a |
| `h10_l7_03a_orig` | `L7-PREHOLDOUT-PAIR` | `99103` | 250 | L7 segments, train_t0_idx, train_only_infos, and candidate pairs identical vs 03b; peaks < last |
| `h10_l7_03b_last_seg_mut` | `L7-PREHOLDOUT-PAIR` | `99103` | 250 | Exact same L7 segment boundaries & candidate pairs as 03a; held-out scores differ |
| `h10_neg_04_cadence_6x_line` | `NEG-CADENCE` | `99104` | 220 | Grade C or D (NOT A/B) & axis_regularity=irregular |
| `h10_neg_05_smooth_log_curve` | `NEG-CURVATURE` | `99105` | 220 | Grade C or D (NOT A/B) |
| `h10_neg_06_pure_sine_noise` | `NEG-SINE` | `99106` | 240 | Grade C or D (NOT A/B) |
| `h10_neg_07_arima110_corr_3ch` | `NEG-MV` | `99107` | 240 | Single NOT A/B, Multi k=0, MV rejected |
| `h10_pos_08_true_slope_irreg` | `POS-SLOPE-IRREG` | `99108` | 220 | Grade A/B, detector=slope_break, |T0 - 136.9| <= 41.2 |
| `h10_pos_09_step_snr25` | `POS-STEP` | `99109` | 220 | Grade A/B, strictly_causal=True, |T0 - 110| <= 22 |
| `h10_pos_10_sync_3ch_step` | `POS-MV` | `99110` | 240 | Single Grade A/B, Multi k=1, MV multivariate_break_confirmed |
| `h10_probe_11_modest_slope_irreg` | `POS-BOUNDARY` | `99111` | 220 | Grade A/B, slope_break (hard low-SNR irregular slope boundary probe; miss kept transparently) |
