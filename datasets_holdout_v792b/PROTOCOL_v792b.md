# Pre-Committed Protocol — 12th Blind SHA-256 Holdout (`UNIVERSAL_LOG v7.9.2` Post-Fix Validation)

- **Frozen UTC:** `2026-11-29T21:18:48.650614+00:00`
- **Package version at freeze:** `v7.9.2` (`within_regime_ar1` physical-axis `two_lines_x` + IEEE-754 relative roundoff floor & centering safeguard)
- **Prior candidate archive preserved:** `datasets_holdout_v792/` and `results/holdout_v792/` (`10/12` credited to frozen commit `8ceec6d`) remain untouched.
- **Rule:** Zero edits to `universal_log/` or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 13 outcomes will be archived verbatim without post-hoc retuning.
- **Seeds:** `99251..99263` (strictly disjoint from all prior holdouts and dev/test seeds).

## Pre-Registered Acceptance Criteria (13 Unseen Series)

| ID | Role | Seed | Expected Outcome | Description |
|---|---|---:|---|---|
| `h12_neg_01_cadence_5x_offset_line` | `NEG-CADENCE` | `99251` | Grade C or D (NOT A/B) & axis_regularity=irregular | Unseen 5x cadence-jump constant-slope line + 1e5 offset (n=220) |
| `h12_neg_02_noiseless_parabola_offset` | `NEG-CURVATURE` | `99252` | Grade C or D (NOT A/B) | Unseen noiseless smooth parabola + 1e6 constant offset (n=220) |
| `h12_neg_03_parabola_irreg5x` | `NEG-CURVATURE` | `99253` | Grade C or D (NOT A/B) | Unseen 5x irregular-cadence noisy smooth parabola (n=220) |
| `h12_neg_04_exp_irreg_spacing` | `NEG-CURVATURE` | `99254` | Grade C or D (NOT A/B) | Unseen random exponential-spacing smooth exponential curve (n=220) |
| `h12_neg_05_ar1_085_tiny_scale` | `NEG-AUTOCORR` | `99255` | Grade C or D (NOT A/B) & phi_sb > 0.50 (tiny-scale noise preserved) | Unseen tiny-scale (1e-5) 4x irregular linear drift + AR(1) phi=0.85 (n=220) |
| `h12_neg_06_arima110_corr_3ch_irreg` | `NEG-MV` | `99256` | Single NOT A/B & MV rejected (multi_regime logged; volatility/curve MR reserved for v7.9.3) | Unseen 4x irregular 3-channel correlated ARIMA(1,1,0) r=0.70 (n=240) |
| `h12_pos_07_noiseless_hinge_offset1e6` | `POS-NOISELESS` | `99257` | Grade A/B, detector=slope_break, exact T0=365.0, phi_sb=0.0 | Unseen noiseless regular hinge at T0=365.0 + 1e6 constant offset (n=240) |
| `h12_pos_08_noiseless_irreg4x_hinge` | `POS-NOISELESS` | `99258` | Grade A/B, detector=slope_break, |T0 - 220.0| <= 4.0 (1 step), phi_sb=0.0 | Unseen noiseless 4x irregular flattening hinge + -5e4 constant offset (n=220) |
| `h12_pos_09_slope_flatten_irreg5x` | `POS-SLOPE-IRREG` | `99259` | Grade A/B, detector=slope_break, two_lines_x, |T0 - 235.0| <= 75.5 | Unseen 5x irregular noisy flattening slope break 0.16->0.04 (n=220) |
| `h12_pos_10_slope_ar1_020_irreg4x` | `POS-SLOPE-IRREG` | `99260` | Grade A/B, detector=slope_break, two_lines_x, |T0 - 175.0| <= 59.1 | Unseen 4x irregular slope break 0.04->0.13 + mild AR(1) phi=0.20 noise (n=220) |
| `h12_pos_11_slope_exp_grid_offset` | `POS-SLOPE-IRREG` | `99261` | Grade A/B, detector=slope_break, two_lines_x, |T0 - 114.7| <= 23.0 | Unseen random exponential-spacing noisy slope break 0.05->0.17 + 2.5e5 offset (n=220) |
| `h12_pos_12_sync_3ch_step_irreg` | `POS-MV` | `99262` | Single Grade A/B, Multi k=1, MV multivariate_break_confirmed | Unseen 4x irregular 3-channel synchronized step +2.6 sigma at idx=120 (n=240) |
| `h12_probe_13_modest_slope_ar1_025_exp` | `POS-BOUNDARY` | `99263` | Grade A/B, slope_break (hard exp-spacing modest slope + AR(1)=0.25 probe; miss kept transparently) | Hard boundary probe: exp-spacing modest slope 0.04->0.085 + AR(1) phi=0.25 (n=220) |

## Statistical Power & Scope Disclosure

- On `n = 6` unseen negative controls, observing `0/6` false Grade A/B gives a one-sided 95% Wilson upper bound of **`31.1%`** (extending cumulative post-v7.3.1 holdout negative controls to `0/45` across 11 post-v7.3.1 cohorts if all 6 pass).
- Multi-regime falsification on `volatility_shift`-transformed series and smooth curves is explicitly reserved for `v7.9.3` (logged transparently in `results/holdout_v792b/`).
