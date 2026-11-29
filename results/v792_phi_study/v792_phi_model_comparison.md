# v7.9.2 Head-to-Head Comparison: Physical-Axis Residual Models for `within_regime_ar1()`

- **Elapsed:** `335.07s`
- **Direct `phi_within` audit:** `30` replicates × `20` regimes = `600` series per model
- **Full end-to-end `analyze()` audit:** `10` replicates × `20` regimes = `200` series + `6` historical checkpoints per model

## 1. Aggregate End-to-End Summary (`analyze()` Grade A/B)

| Model | POS True Slope Breaks A/B (`n=70`) | POS Routed `slope_break` | NEG Smooth Curves False A/B (`n=60`) | NEG Noise/Cadence False A/B (`n=70`) | Total NEG False A/B (`n=130`) |
|---|---:|---:|---:|---:|---:|
| **`row_index`** | **45/70** (64.3%) | 45/70 | **1/60** (1.7%) | **0/70** (0.0%) | **1/130** (0.8%) |
| **`two_lines_x`** | **70/70** (100.0%) | 70/70 | **1/60** (1.7%) | **0/70** (0.0%) | **1/130** (0.8%) |
| **`continuous_hinge_x`** | **64/70** (91.4%) | 64/70 | **1/60** (1.7%) | **0/70** (0.0%) | **1/130** (0.8%) |

## 2. Per-Regime Direct `phi_within` (N=30) & End-to-End `analyze()` (N=10)

| Regime | Role | `row_index` med φ (<0.45) / A-B | `two_lines_x` med φ (<0.45) / A-B | `continuous_hinge_x` med φ (<0.45) / A-B |
|---|---|---|---|---|
| `pos_slope_reg` | `POS_SLOPE` | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.010` (30/30) · A/B `10/10` (sb `10`) |
| `pos_slope_irreg4x_steep` | `POS_SLOPE` | `0.377` (26/30) · A/B `7/10` (sb `7`) | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.235` (28/30) · A/B `10/10` (sb `10`) |
| `pos_slope_irreg4x_flat` | `POS_SLOPE` | `0.488` (9/30) · A/B `2/10` (sb `2`) | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.123` (30/30) · A/B `10/10` (sb `10`) |
| `pos_slope_irreg6x` | `POS_SLOPE` | `0.417` (17/30) · A/B `6/10` (sb `6`) | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.274` (28/30) · A/B `10/10` (sb `10`) |
| `pos_slope_irreg_exp` | `POS_SLOPE` | `0.410` (23/30) · A/B `9/10` (sb `9`) | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.002` (30/30) · A/B `10/10` (sb `10`) |
| `pos_slope_modest_3x` | `POS_SLOPE` | `0.286` (30/30) · A/B `10/10` (sb `10`) | `0.000` (30/30) · A/B `10/10` (sb `10`) | `0.206` (30/30) · A/B `10/10` (sb `10`) |
| `pos_slope_ar1_025_4x` | `POS_SLOPE` | `0.546` (1/30) · A/B `1/10` (sb `1`) | `0.244` (30/30) · A/B `10/10` (sb `10`) | `0.371` (21/30) · A/B `4/10` (sb `4`) |
| `neg_quad_reg` | `NEG_SMOOTH` | `0.573` (0/30) · A/B `0/10` (sb `0`) | `0.573` (0/30) · A/B `0/10` (sb `0`) | `0.868` (0/30) · A/B `0/10` (sb `0`) |
| `neg_quad_irreg4x` | `NEG_SMOOTH` | `0.744` (0/30) · A/B `0/10` (sb `0`) | `0.691` (0/30) · A/B `0/10` (sb `0`) | `0.824` (0/30) · A/B `0/10` (sb `0`) |
| `neg_exp_reg` | `NEG_SMOOTH` | `0.960` (0/30) · A/B `1/10` (sb `0`) | `0.960` (0/30) · A/B `1/10` (sb `0`) | `0.980` (0/30) · A/B `1/10` (sb `0`) |
| `neg_exp_irreg4x` | `NEG_SMOOTH` | `0.973` (0/30) · A/B `0/10` (sb `0`) | `0.937` (0/30) · A/B `0/10` (sb `0`) | `0.948` (0/30) · A/B `0/10` (sb `0`) |
| `neg_log_reg` | `NEG_SMOOTH` | `0.894` (0/30) · A/B `0/10` (sb `0`) | `0.894` (0/30) · A/B `0/10` (sb `0`) | `0.926` (0/30) · A/B `0/10` (sb `0`) |
| `neg_cubic_irreg_exp` | `NEG_SMOOTH` | `0.758` (0/30) · A/B `0/10` (sb `0`) | `0.584` (2/30) · A/B `0/10` (sb `0`) | `0.879` (0/30) · A/B `0/10` (sb `0`) |
| `neg_cadence4x_line` | `NEG_NOISE` | `0.465` (11/30) · A/B `0/10` (sb `0`) | `0.000` (30/30) · A/B `0/10` (sb `0`) | `0.000` (30/30) · A/B `0/10` (sb `0`) |
| `neg_cadence6x_line` | `NEG_NOISE` | `0.434` (16/30) · A/B `0/10` (sb `0`) | `0.000` (30/30) · A/B `0/10` (sb `0`) | `0.000` (30/30) · A/B `0/10` (sb `0`) |
| `neg_ar1_050_drift_irreg` | `NEG_NOISE` | `0.527` (2/30) · A/B `0/10` (sb `0`) | `0.476` (11/30) · A/B `0/10` (sb `0`) | `0.481` (10/30) · A/B `0/10` (sb `0`) |
| `neg_ar1_085_drift_irreg` | `NEG_NOISE` | `0.812` (0/30) · A/B `0/10` (sb `0`) | `0.797` (0/30) · A/B `0/10` (sb `0`) | `0.821` (0/30) · A/B `0/10` (sb `0`) |
| `neg_ar1_095_irreg` | `NEG_NOISE` | `0.875` (0/30) · A/B `0/10` (sb `0`) | `0.871` (0/30) · A/B `0/10` (sb `0`) | `0.899` (0/30) · A/B `0/10` (sb `0`) |
| `neg_rw_irreg` | `NEG_NOISE` | `0.892` (0/30) · A/B `0/10` (sb `0`) | `0.896` (0/30) · A/B `0/10` (sb `0`) | `0.908` (0/30) · A/B `0/10` (sb `0`) |
| `neg_arima110_irreg` | `NEG_NOISE` | `0.969` (0/30) · A/B `0/10` (sb `0`) | `0.969` (0/30) · A/B `0/10` (sb `0`) | `0.975` (0/30) · A/B `0/10` (sb `0`) |

## 3. Historical Checkpoints (`h10_pos_08`, `h10_probe_11`, `h9_pos_07/08`, `trend_break`, `cpu_transistors`)

| Checkpoint | `row_index` (v7.9.1) | `two_lines_x` (Model A) | `continuous_hinge_x` (Model B) |
|---|---|---|---|
| `h10_pos_08_true_slope_irreg` | **D** `volatility_shift` @ `183.96` (φ_sb=`0.488`, φ_surr=`0.879`, p_surr=`0.259`) | **B** `slope_break` @ `137.97` (φ_sb=`0.077`, φ_surr=`0.077`, p_surr=`0.005`) | **B** `slope_break` @ `137.97` (φ_sb=`0.221`, φ_surr=`0.221`, p_surr=`0.005`) |
| `h10_probe_11_modest_slope_irreg` | **B** `slope_break` @ `58.0` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **B** `slope_break` @ `58.0` (φ_sb=`0.001`, φ_surr=`0.001`, p_surr=`0.005`) | **B** `slope_break` @ `58.0` (φ_sb=`0.013`, φ_surr=`0.013`, p_surr=`0.005`) |
| `h10_neg_04_cadence_6x_line` | **C** `level_shift` @ `14.0` (φ_sb=`0.415`, φ_surr=`0.463`, p_surr=`0.005`) | **C** `level_shift` @ `14.0` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **C** `level_shift` @ `14.0` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) |
| `h10_neg_05_smooth_log_curve` | **D** `level_shift` @ `74.0` (φ_sb=`0.731`, φ_surr=`0.854`, p_surr=`0.413`) | **D** `level_shift` @ `74.0` (φ_sb=`0.731`, φ_surr=`0.854`, p_surr=`0.413`) | **D** `level_shift` @ `74.0` (φ_sb=`0.895`, φ_surr=`0.854`, p_surr=`0.413`) |
| `h9_pos_07_true_slope_steepen_irreg` | **B** `slope_break` @ `54.5` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **B** `slope_break` @ `54.5` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **B** `slope_break` @ `54.5` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) |
| `h9_pos_08_true_slope_flatten_rand_spacing` | **B** `slope_break` @ `151.57` (φ_sb=`0.389`, φ_surr=`0.389`, p_surr=`0.005`) | **B** `slope_break` @ `151.57` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **B** `slope_break` @ `151.57` (φ_sb=`0.074`, φ_surr=`0.074`, p_surr=`0.005`) |
| `h9_neg_02_cadence_jump_5x_line` | **C** `level_shift` @ `35.6` (φ_sb=`0.273`, φ_surr=`0.480`, p_surr=`0.005`) | **C** `level_shift` @ `35.6` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **C** `level_shift` @ `35.6` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) |
| `h9_neg_04_smooth_exponential_curve` | **C** `level_shift` @ `91.0` (φ_sb=`0.810`, φ_surr=`0.676`, p_surr=`0.005`) | **C** `level_shift` @ `91.0` (φ_sb=`0.810`, φ_surr=`0.676`, p_surr=`0.005`) | **C** `level_shift` @ `91.0` (φ_sb=`0.950`, φ_surr=`0.676`, p_surr=`0.005`) |
| `h9_neg_05_smooth_cubic_irregular` | **D** `level_shift` @ `222.6` (φ_sb=`0.969`, φ_surr=`0.779`, p_surr=`0.915`) | **D** `level_shift` @ `222.6` (φ_sb=`0.935`, φ_surr=`0.777`, p_surr=`0.915`) | **D** `level_shift` @ `222.6` (φ_sb=`0.948`, φ_surr=`0.777`, p_surr=`0.915`) |
| `syn_trend_break` | **B** `slope_break` @ `154.0` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **B** `slope_break` @ `154.0` (φ_sb=`0.000`, φ_surr=`0.000`, p_surr=`0.005`) | **B** `slope_break` @ `154.0` (φ_sb=`0.011`, φ_surr=`0.011`, p_surr=`0.005`) |
| `real_cpu_transistors` | **D** `level_shift` @ `29.0` (φ_sb=`0.885`, φ_surr=`0.867`, p_surr=`0.900`) | **D** `level_shift` @ `29.0` (φ_sb=`0.885`, φ_surr=`0.867`, p_surr=`0.900`) | **D** `level_shift` @ `29.0` (φ_sb=`0.942`, φ_surr=`0.867`, p_surr=`0.900`) |

## 4. Stress Test on Hard Irregular Smooth Curves & Step-With-Trend (`N = 10` per regime)

| Stress Regime | `two_lines_x` A/B (`sb` A/B / any) | `continuous_hinge_x` A/B (`sb` A/B / any) |
|---|---:|---:|
| `pow15_irreg4x` (4× irreg $u^{1.5}$) | **0/10** (0/10, 0/10) | **0/10** (0/10, 0/10) |
| `pow15_irreg_exp` (exp-spaced $u^{1.5}$) | **0/10** (0/10, 0/10) | **0/10** (0/10, 0/10) |
| `cubic_irreg_exp_noisy` (exp-spaced noisy cubic) | **0/10** (0/10, 3/10 → D) | **0/10** (0/10, 3/10 → D) |
| `quad_irreg4x_noisy` (4× irreg noisy parabola) | **0/10** (0/10, 0/10) | **0/10** (0/10, 0/10) |
| `log_irreg4x` (4× irreg concave log) | **0/10** (0/10, 0/10) | **0/10** (0/10, 0/10) |
| `sigmoid_irreg4x` (4× irreg steep plateau transition) | 8/10 (8/10, 10/10) | 8/10 (8/10, 10/10) |
| `true_step_with_trend_irreg` (4× irreg step + linear drift) | 10/10 (10/10, 10/10) | 10/10 (10/10, 10/10) |

## 5. Model Selection Decision for `v7.9.2`

**Selected model: `two_lines_x` (Model A — per-regime linear OLS detrending against physical control coordinate `x`).**

1. **Superior recall on irregular-cadence true slope breaks:** `70/70 (100.0%)` vs `64/70 (91.4%)` for `continuous_hinge_x` and `45/70 (64.3%)` for `row_index` (`v7.9.1`). On mild `AR(1)=0.25` irregular breaks (`pos_slope_ar1_025_4x`), `two_lines_x` recovers the true innovation autocorrelation (`0.244`) and achieves `10/10`, whereas a 1–2 index knot offset under 4×/6× spacing forces a deterministic bias wave in `continuous_hinge_x` (`0.371`, dropping recall to `4/10`).
2. **Zero false-positive cost on smooth curves and autocorrelated nulls:** identical `1/130 (0.8%)` NEG Grade A/B (`0/130` via `slope_break`) on the main 130-control benchmark and identical `0/50 (0.0%)` false A/B across the 5 non-transition irregular smooth-curve stress regimes.
3. **Exact regular-grid invariance & single universal implementation:** mathematically identical to `row_index` on every regularly spaced series (up to floating-point rounding), preserving all 910 regular calibration trajectories and requiring no channel-specific special cases or changes to `DEFAULT_ROUTING_GATES`.
