# Pre-Committed Protocol — 11th Blind SHA-256 Holdout (`UNIVERSAL_LOG v7.9.2`)

- **Frozen UTC:** `2026-11-29T20:32:04.559713+00:00`
- **Package version at freeze:** `v7.9.2` (`within_regime_ar1` physical-axis `two_lines_x`)
- **Rule:** Zero edits to `universal_log/` or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 12 outcomes—including any failure on core positives or the hard boundary probe—will be archived verbatim without post-hoc retuning.
- **Seeds:** `99201..99212` (strictly disjoint from all prior holdouts and development/comparison seeds).

## Pre-Registered Acceptance Criteria (12 Unseen Series)

| ID | Role | Seed | Expected Outcome | Description |
|---|---|---:|---|---|
| `h11_neg_01_cadence_5x_line` | `NEG-CADENCE` | `99201` | Grade C or D (NOT A/B) & axis_regularity=irregular | Unseen constant-slope line with 5x cadence jump at idx=100 (n=220) |
| `h11_neg_02_parabola_irreg4x` | `NEG-CURVATURE` | `99202` | Grade C or D (NOT A/B) | Unseen 4x irregular-cadence smooth parabola (n=220) |
| `h11_neg_03_power15_exp_grid` | `NEG-CURVATURE` | `99203` | Grade C or D (NOT A/B) | Unseen random exponential-spacing smooth u^1.5 curve (n=220) |
| `h11_neg_04_log_irreg4x` | `NEG-CURVATURE` | `99204` | Grade C or D (NOT A/B) | Unseen 4x irregular-cadence smooth concave log(x) curve (n=220) |
| `h11_neg_05_ar1_085_drift_irreg` | `NEG-AUTOCORR` | `99205` | Grade C or D (NOT A/B) | Unseen 4x irregular-cadence linear drift + stationary AR(1) phi=0.85 (n=220) |
| `h11_neg_06_rw_corr_3ch_irreg` | `NEG-MV` | `99206` | Single NOT A/B, Multi k=0, MV rejected | Unseen 4x irregular-cadence 3-channel correlated random walk r=0.70 (n=240) |
| `h11_pos_07_slope_flatten_irreg4x` | `POS-SLOPE-IRREG` | `99207` | Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - 220.0| <= 63.6 | Unseen 4x irregular-cadence flattening slope break 0.15->0.04 (jump=80, knot=115, n=220) |
| `h11_pos_08_slope_steepen_irreg6x` | `POS-SLOPE-IRREG` | `99208` | Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - 240.0| <= 86.4 | Unseen 6x irregular-cadence steepening slope break 0.03->0.11 (jump=90, knot=115, n=220) |
| `h11_pos_09_slope_ar1_025_irreg4x` | `POS-SLOPE-IRREG` | `99209` | Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - 175.0| <= 59.1 | Unseen 4x irregular-cadence slope break 0.04->0.13 + mild AR(1) phi=0.25 noise (n=220) |
| `h11_pos_10_slope_exp_grid` | `POS-SLOPE-IRREG` | `99210` | Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - 125.7| <= 24.7 | Unseen random exponential-spacing true slope break 0.05->0.16 (n=220) |
| `h11_pos_11_sync_3ch_step_irreg` | `POS-MV` | `99211` | Single Grade A/B, Multi k=1, MV multivariate_break_confirmed | Unseen 3x irregular-cadence 3-channel synchronized step +2.6 sigma at idx=120 (n=240) |
| `h11_probe_12_weak_slope_ar1_030_irreg` | `POS-BOUNDARY` | `99212` | Grade A/B, slope_break (hard irregular modest slope + AR(1)=0.30 probe; miss kept transparently) | Hard boundary probe: 4x irregular modest slope 0.04->0.08 + AR(1) phi=0.30 noise (n=220) |

## Statistical Power Disclosure

- On `n = 6` unseen negative controls, observing `0/6` false Grade A/B gives a one-sided 95% Wilson upper bound of **`31.1%`** (extending cumulative post-v7.3.1 holdout negative controls from `0/33` to `0/39` across 10 cohorts if all 6 pass).
- `h11_probe_12_weak_slope_ar1_030_irreg` is an intentionally tough boundary stress test near the `phi_within < 0.45` gate; any miss will be reported openly without parameter tuning.
