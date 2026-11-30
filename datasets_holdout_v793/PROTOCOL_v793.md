# Pre-Committed Protocol — 13th Blind SHA-256 Holdout (`UNIVERSAL_LOG v7.9.3`)

- **Frozen UTC:** `2026-11-30T10:48:02.692332+00:00`
- **Package version at freeze:** `v7.9.3` (`detect_multi_regime()` hardened with physical-axis `_local_linear_at_cut` + span `H0_quad` + pipeline-matched `vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1` raw-to-volatility surrogates)
- **Rule:** Zero edits to `universal_log/` or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 13 outcomes will be archived verbatim without post-hoc retuning.
- **Seeds:** `99301..99313` (strictly disjoint from all prior holdouts and dev/test seeds).

## Pre-Registered Acceptance Criteria (13 Unseen Series)

| ID | Role | Seed | Expected Outcome | Description |
|---|---|---:|---|---|
| `h13_neg_01_cadence5x_line` | `NEG-CADENCE` | `99301` | Grade C/D (NOT A/B), axis_regularity=irregular, multi_regime n_breaks=0 | Unseen 5x cadence-jump constant-slope line + 1e5 offset (n=220) |
| `h13_neg_02_pow15_exp_lownoise` | `NEG-CURVATURE` | `99302` | Grade C/D (NOT A/B) AND multi_regime n_breaks=0 | Unseen exponential-spacing low-noise u^1.5 convex curve (n=220) |
| `h13_neg_03_log_irreg4x_lownoise` | `NEG-CURVATURE` | `99303` | Grade C/D (NOT A/B) AND multi_regime n_breaks=0 | Unseen 4x irregular low-noise 8*log(x) smooth concave curve (n=220) |
| `h13_neg_04_rw_exp_irreg` | `NEG-VOL-RW` | `99304` | Grade C/D (NOT A/B) AND multi_regime n_breaks=0 | Unseen exponential-spacing pure integrated random walk (n=240) |
| `h13_neg_05_ar1_085_drift_irreg` | `NEG-VOL-AR1` | `99305` | Grade C/D (NOT A/B) AND multi_regime n_breaks=0 | Unseen 4x irregular linear drift + AR(1) phi=0.85 (n=240) |
| `h13_neg_06_arima110_corr_3ch_irreg` | `NEG-MV-MR` | `99306` | Single NOT A/B, MV rejected, AND multi_regime n_breaks=0 | Unseen 4x irregular 3-channel correlated ARIMA(1,1,0) r=0.70 (n=240) |
| `h13_pos_07_boxcar_2break_irreg` | `POS-MR` | `99307` | multi_regime n_breaks=2 near indices [100, 200] | Unseen 4x irregular 2-break +3.0 sigma boxcar on [100, 200) (n=300) |
| `h13_pos_08_staircase_2break_exp` | `POS-MR` | `99308` | Grade A/B AND multi_regime n_breaks=2 near indices [100, 200] | Unseen exponential-spacing 2-break +3/+3 sigma staircase (n=300) |
| `h13_pos_09_vol_boxcar_2break_rw_irreg` | `POS-VOL-MR` | `99309` | detector=volatility_shift, multi_regime n_breaks=2 near [100, 200] (vol_ surrogates) | Unseen 4x irregular RW 2-break volatility boxcar sigma 0.4->2.8->0.4 (n=300) |
| `h13_pos_10_vol_1break_rw_irreg` | `POS-VOL-1BRK` | `99310` | Grade A/B, detector=volatility_shift, multi_regime n_breaks=1 near idx=140 | Unseen exponential-spacing RW 1-break volatility jump sigma 0.35->2.8 at 140 (n=260) |
| `h13_pos_11_slope_irreg5x` | `POS-SLOPE-IRREG` | `99311` | Grade A/B, detector=slope_break, two_lines_x, |T0 - 235.0| <= 75.5 | Unseen 5x irregular noisy slope break 0.03->0.14 (n=220) |
| `h13_pos_12_sync_3ch_step_irreg` | `POS-MV` | `99312` | Single Grade A/B, Multi k=1, MV multivariate_break_confirmed | Unseen 4x irregular 3-channel synchronized step +2.6 sigma at idx=120 (n=240) |
| `h13_probe_13_steep_sigmoid_vs_smooth` | `POS-BOUNDARY` | `99313` | multi_regime n_breaks=1 near idx=110 (sharp transition preserved under H0_quad) | Hard boundary probe: steep sigmoid 6/(1+exp(-2.5x)) vs smooth quadratic guard (n=220) |

## Statistical Power

- On `n = 6` unseen negative controls requiring BOTH single-channel non-A/B AND `multi_regime.n_breaks == 0`, observing `0/6` false positives gives a one-sided 95% Wilson upper bound of **`31.1%`**.
