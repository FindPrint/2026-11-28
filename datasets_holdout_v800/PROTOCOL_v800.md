# Pre-Committed Protocol — 14th Blind SHA-256 Holdout (`UNIVERSAL_LOG v8.0.0`)

- **Frozen UTC:** `2026-12-01T02:45:25.508995+00:00`
- **Package version at freeze:** `v8.0.0` (`bootstrap_ci_t0()` within-regime residual block-bootstrap CI, spectral `dom_frac >= 0.50` periodic-harmonic immunity in `detect_multi_regime()`, `max_breaks = 6`, `n < 72` MR `seg_min`, and additive `joint_evidence` staircase confirmation)
- **Rule:** Zero edits to `universal_log/`, `pyproject.toml`, or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 14 outcomes will be archived verbatim without post-hoc retuning.
- **Seeds:** `99401..99414` (strictly disjoint from all prior 13 holdouts and dev/test seeds).

## Pre-Registered Acceptance Criteria (14 Unseen Series)

| ID | Role | Seed | Expected Outcome | Description |
|---|---|---:|---|---|
| `h14_neg_01_periodic_diurnal_pure` | `NEG-PERIODIC` | `99401` | Grade C/D (NOT A/B), periodic_deseasonalized=True AND multi_regime n_breaks=0 | Unseen pure multi-harmonic diurnal curve (period=24, n=720) |
| `h14_neg_02_periodic_square_wave` | `NEG-PERIODIC-SQ` | `99402` | Grade C/D (NOT A/B), periodic_deseasonalized=True AND multi_regime n_breaks=0 | Unseen periodic square wave with Gaussian noise (period=36, n=540) |
| `h14_neg_03_cadence5x_line_offset` | `NEG-CADENCE` | `99403` | Grade C/D (NOT A/B), axis_regularity=irregular, multi_regime n_breaks=0 | Unseen 5x cadence-jump constant linear slope + 1e6 offset (n=240) |
| `h14_neg_04_pow15_exp_lownoise` | `NEG-CURVATURE` | `99404` | Grade C/D (NOT A/B) AND multi_regime n_breaks=0 | Unseen exponential-spacing low-noise smooth convex u^1.5 curve (n=240) |
| `h14_neg_05_arima110_irreg` | `NEG-ARIMA` | `99405` | Grade C/D (NOT A/B) AND multi_regime n_breaks=0 | Unseen exponential-spacing integrated ARIMA(1,1,0) phi_dy=0.55 null (n=260) |
| `h14_neg_06_mv3_correlated_ar1` | `NEG-MV-AR1` | `99406` | Grade C/D (NOT A/B), MV rejected_autocorrelated_null, multi_regime n_breaks=0 | Unseen 3-channel correlated AR(1) phi=0.88 (r=0.70) null (n=240) |
| `h14_pos_07_sharp_step_tight_t0_ci` | `POS-T0-CI` | `99407` | Grade A level_shift near 130 with tight T0 CI95% width <= 12 covering T0 | Unseen sharp mean step (+3.5, sd=0.6) at t=130 for T0 CI tightness verification (n=260) |
| `h14_pos_08_noiseless_hinge_offset_t0` | `POS-IEEE-T0-CI` | `99408` | Grade B slope_break at x0=320.0 with t0_ci_width == 0.0 | Unseen noiseless slope hinge at x=320.0 shifted by +1e6 offset (n=240) |
| `h14_pos_09_periodic_plus_step` | `POS-PERIODIC-STEP` | `99409` | Single deseasonalized_shift Grade A/B AND multi_regime k=1 near 240 | Unseen multi-cycle harmonic curve + discrete +5.0 step at t=240 (n=480) |
| `h14_pos_10_staircase_2break_joint` | `POS-STAIRCASE` | `99410` | MR k=2 at [100, 200] AND joint_evidence=staircase_multi_regime_confirmed | Unseen equal-jump 2-break staircase at idx 100 & 200 across 3.5x cadence jump (n=300) |
| `h14_pos_11_boxcar_5break_dense` | `POS-MR-5BREAK` | `99411` | MR exact k=5 near [70, 140, 210, 280, 350] | Unseen 5-break alternating regime stream (n=420) exercising v8.0.0 max_breaks=6 |
| `h14_pos_12_vol_boxcar_irreg` | `POS-VOL-MR` | `99412` | volatility_shift, MR k=2 near [100, 200] using vol_* surrogates | Unseen 2-break RW volatility boxcar [100, 200] on 4x irregular grid (n=300) |
| `h14_pos_13_short_step_n38` | `POS-SHORT-MR` | `99413` | MR k=1 near idx 19 on short n=38 stream | Unseen short n=38 discrete shift (+4.0 at idx 19) exercising v8.0.0 n<72 seg_min |
| `h14_probe_14_weak_step_t0_ci` | `POS-BOUNDARY` | `99414` | t0_ci covers T0 and t0_ci_width > sharp h14_pos_07 width (uncertainty calibration) | Weak SNR=1.4 step probing wider bootstrap T0 localization CI than sharp h14_pos_07 |

## Statistical Power

- On `n = 6` unseen negative controls requiring BOTH single-channel non-A/B AND `multi_regime.n_breaks == 0`, observing `0/6` false positives gives a one-sided 95% Wilson upper bound of **`31.1%`**.
