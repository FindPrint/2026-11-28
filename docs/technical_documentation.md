# Technical Documentation — UNIVERSAL_LOG (v8.0.0)

## Table of Contents

1. [Modular Architecture](#modular-architecture)
2. [Design Principles (v7)](#design-principles-v7)
3. [Data Ingestion & Universal Contract](#data-ingestion--universal-contract)
4. [Threshold Detection & Multi-Channel Scans](#threshold-detection--multi-channel-scans)
5. [Two-Stage Permutation Refinement](#two-stage-permutation-refinement)
6. [The 29 Complexity Estimators & Calibrated T_log](#the-29-complexity-estimators--calibrated-t_log)
7. [Falsification Suite & Evidence Grading](#falsification-suite--evidence-grading)
8. [Walk-Forward Validation](#walk-forward-validation)
9. [Levels L1–L7 & Locked Prediction](#levels-l1l7--locked-prediction)
10. [Reproducibility & Measured Performance](#reproducibility--measured-performance)

---

## Modular Architecture

```text
universal_log/
├── config.py        -> UniversalConfig, MODE_PRESETS, mathematical constants
├── data.py          -> UniversalDataset, load_universal_dataset, synthetic demos
├── stats.py         -> cohen_d, bootstrap_ci_cohen_d, permutation_p_value, stability_weight
├── estimators.py    -> 29 complexity/statistical estimators + permutation-calibrated compute_tlog
├── detection.py     -> Vectorized sliding scans, structural channels, two-stage permutation refinement, cascade
├── falsification.py -> falsification_suite, walk_forward, grade_evidence (monotonic level_shift cap to C)
├── diagnostics.py   -> Optional 3-cohort MC & Step 1-4 trajectory diagnostics
├── levels.py        -> L1..L4 structural summary, L5 single-pass roughness contrast (default), L7 segment interactions (opt-in)
├── prediction.py    -> Locked cross-study predict_universal() (behind --complexity-diagnostics)
├── pipeline.py      -> analyze() orchestrator + JSON/CSV/TXT/HTML serialization
├── report_html.py   -> Self-contained HTML5/SVG report generator (offline, zero CDN)
├── regression.py    -> run_regression_tests() (--self-test)
└── cli.py           -> Command-line interface
```

---

## Design Principles (v7)

- **P1 (Zero domain priors):** No column name triggers domain behavior; `control`, `target`, and `fluxes` are handled uniformly.
- **P2 (Stability weighting):** `stability_weight = 1 / (1 + CV)` (with `len(v) >= 2`).
- **P3 (Empirical direction):** Sign comes strictly from empirical Cohen's *d* `(mean_post - mean_pre) / pooled_std`. A live column-rename invariance check verifies numerical identity on every `analyze()` call.
- **P4 (No harmonic prior):** All Monte Carlo nulls are uniform/permutation/AR(1). Harmonic jitter (`--harmonic-ablation`) is strictly an optional perturbation test.
- **P5 (Falsification first):** Multi-null falsification gates grading.
- **P6 (Effect + CI + *p*):** Reported metrics always bundle effect magnitude, bootstrap 95% confidence interval, and scan-corrected *p*-value.
- **P7 (Reproducibility):** All RNG streams are derived deterministically via `np.random.default_rng` and `SeedSequence`.
- **P8 (Calibrated $T_{\log}$):** $T_{\log}$ is calibrated against temporal permutations of the target series (`d_median - d_null_median`).

---

## Data Ingestion & Universal Contract

`load_universal_dataset(df, control=None, target=None, fluxes=None)` performs:

1. Numeric column discovery (`select_dtypes(include=[np.number])`).
2. Control inference: explicit column, else first strictly monotonic numeric column, else `__index__`.
3. Target inference: explicit column, else first numeric column distinct from control.
4. Flux identification: all numeric columns distinct from control (normalized alphanumeric match excluded).
5. Stable sort by control and explicit drop of rows with non-finite control/target (logged, never silently imputed).

---

## Threshold Detection & Multi-Channel Scans

### 1. Vectorized Level-Shift Scan (`scan_threshold`)

Evaluates every interior index $i \in [w, n - w)$ using symmetric local windows $[i - w, i)$ vs $[i, i + w)$, where $w = \min(\text{window}, \max(\text{min\_group}, \lfloor n/3 \rfloor))$.

Using $O(n)$ cumulative prefix sums (`_sliding_cohen_d_vec`), all interior candidate positions are evaluated exactly without subsampling bias.

### 2. Scan-Corrected *p*-Value (`scan_corrected_p`)

Each of `n_scan_permutations` full permutations of `target` is re-scanned from scratch across all candidate positions to obtain the empirical null distribution of $\max_i |d_i|$:

$$p_{\text{scan-corr}} = \frac{1 + \sum_{k=1}^{M} \mathbf{1}(\max |d_k^{\text{perm}}| \ge |d_{\text{obs}}|)}{M + 1}$$

### 3. Complementary Structural Channels & Multiplicity (`scan_structural_channels`)

In `detection_mode="auto"`, `analyze()` evaluates up to five domain-free candidate detectors (`level_shift`, `detrended_jump`, `slope_break`, `volatility_shift`, and `deseasonalized_shift`):

- **`level_shift` / `volatility_shift` / `deseasonalized_shift`**: Evaluated against full-scan target permutations (`null_model = "target_permutation_scan"`).
- **`detrended_jump` / `slope_break`**: Evaluated against contiguous block permutations of baseline-detrended residuals (`null_model = "residual_block_permutation_scan"`), with `y_null = base_j + block_permuted_residuals` matching observed-series structure for `detrended_jump`. Bootstrap CIs are computed on the exact same OLS jump/slope estimator with explicit `stat_kind` (`"slope_per_step"`, `"extrapolated_boundary_level"`), `pre_stat`, and `post_stat` fields.
- **Cross-Channel Multiplicity Control:** In `auto` mode, Holm–Bonferroni correction (`p_channel_adjusted`, family size `m = n_channels_family`) is applied across all finite candidate channels (`m = 4` or `5`), and `grade_evidence()` gates strictly on `p_channel_adjusted <= 0.05`.

### 4. 5-Point Cascade (`cascade_5_thresholds`)

Around $T_0$, Gaussian-smoothed derivatives $F_1 = \nabla_x y_{\text{smooth}}$ and $F_2 = \nabla_x F_1$ identify:
- $T_{-2}$: pre-$T_0$ extremum of $|F_2|$
- $T_{-1}$: pre-$T_0$ extremum of $|F_1|$
- $T_0$: primary detected threshold
- $T_{+1}$: post-$T_0$ extremum of $|F_1|$
- $T_{+2}$: post-$T_0$ extremum of $|F_2|$

---

## Two-Stage Permutation Refinement (v7.3.1+)

In `fast` mode, Stage-1 screens with `n_scan_permutations = 200`, giving a *p*-value floor of `1/201 ≈ 0.005`. For every channel whose `p_screen <= 0.10`, an independent Stage-2 test of `n_scan_refined_permutations = 2000` runs on a fresh `SeedSequence([seed, salt, 2000])` — never pooled with Stage-1, never stopped early.

This yields `p_refined` with resolution `1/2001 ≈ 0.0005`. Holm–Bonferroni then corrects across the refined *p*-values. The report shows `p_screen`, `p_refined`, and `p_channel_adjusted`.

**Observed effect:** The melanoma series screens at `p_screen = 0.045` but refines to `p_refined = 0.062`, then Holm-corrects to `p_adjusted = 0.187`, falling honestly to Grade D. Series with `p_screen > 0.10` (e.g. yeast at 0.52) skip refinement entirely — the 2 000-perm cost is paid only on borderline cases.

---

## The 29 Complexity Estimators & Calibrated $T_{\log}$

`ESTIMATORS` contains **29 distinct functions** (28 active + `est_danco` returning explicit `NaN`; since `v7.5.0`, `PersistentHomology` uses optional `ripser` when installed and automatically falls back to the zero-dependency autonomous $H_0$ union-find scaling dimension `est_h0_union_find`, `is_dim=False`, never voting in grading):

- **Fractal & Scaling:** `Higuchi`, `DFA`, `Katz`, `Hurst`, `Petrosian`, `Sevcik`, `BoxCounting` (true 2D curve box counting), `MFA`, `MFDFASpectrum`.
- **Entropy & Spectral:** `SampleEn` (cKDTree Chebyshev), `PermutationEntropy`, `SpectralBeta`, `KolmogorovLZ` (Kaspar-Schuster LZ76), `FisherDimension`, `Autocorr1`, `Skewness`, `Kurtosis`.
- **Intrinsic & Correlation Dimension:** `CorrelationD2`, `GrassbergerProcaccia`, `InformationD1`, `LevinaBickel`, `TwoNN`, `PCA_Participation`, `LocalPCA`, `Danco` (`NaN`).
- **Dynamical & Topological:** `LyapunovRosenstein` (with Theiler window), `VisibilityGraph`, `GraphCluster`, `PersistentHomology` (`ripser` or autonomous `H0_UnionFind`).

### Calibrated $T_{\log}$ (P8)

`compute_tlog(est, n, series=ds.target, n_perm=25, seed=...)` computes the median across valid dimension estimators $d_{\text{median}}$, then compares it against `n_perm` temporal permutations of `series`:

$$T_{\log} = (d_{\text{median}} - d_{\text{null,median}}) \ln(n), \qquad z = \frac{d_{\text{median}} - d_{\text{null,median}}}{\max(\sigma_{\text{null}}, 10^{-6})}$$

Pure white noise produces $T_{\log} \approx 0$ and high permutation $p$, preventing spurious complexity alerts.

---

## Falsification Suite & Evidence Grading

`falsification_suite()` evaluates:

1. **Permuted control / target at fixed split** (`permuted_control_same_cut`), matched to the active detector statistic (`cohen_d`, `slope_break` $t/\sqrt{w}$, or `detrended_jump` boundary jump).
2. **Spearman monotonic trend diagnostic** (`trend_spearman`) computed on the **active detector series** (deseasonalized/volatility signal when applicable, P0.2 fix) as well as raw target.
3. **White-noise null** matched in length, variance, **exact primary window**, and **active detector statistic** (hash-salted seed).
4. **Shuffled-target null** matched in **exact primary window** and **active detector statistic**.
5. **Autocorrelated surrogate null** (`ar1_surrogate_null`) guarding against random walks, smooth periodic curves, and integrated momentum diffusion — uses stationary **AR(1)**, **integrated ARIMA(1,1,0)** whenever $\phi_{\text{within}} \ge 0.75$ and $\phi_{\Delta y} \ge 0.25$ (smooth weather/pressure diffusion), and since **`v7.5.0`** a **pipeline-matched raw-to-volatility surrogate** (`vol_arima_0_1_0` for random walks $\phi_{\text{within}} \ge 0.90, |\phi_{\Delta y}| < 0.25$, `vol_arima_1_1_0` for smooth momentum, else `vol_ar1`) passed through `_volatility_deviation_series()` whenever `detector == "volatility_shift"`.
6. **Split-half consistency** (`split_half`) matched to the active detector, flagging significant opposite-direction half splits.
7. **Multi-window stability** (`1 - std(thresholds) / (0.20 * span(control))`).
8. **Multi-seed permutation stability** (`multi_seed_p`).
9. **Optional harmonic ablation** (`--harmonic-ablation`).

### Conservative Grading (`grade_evidence`) — v7.4.0 / v7.5.0

- **Grade A:** All 5 core checks pass (`|d| >= 0.5`, `p_channel_adjusted <= 0.05`, `stability >= 0.60`, `walk_forward F1 >= 0.50` with `>= 2` voted splits, white-noise `|d| < 0.5 * |d_obs|`) and no falsification flags trigger.
- **Grade B:** 4+/5 core checks pass with secondary reasons, or monotonic trend cap (`|rho_active| >= 0.85`) on non-`level_shift` detectors (e.g. `slope_break`, `deseasonalized_shift`).
- **Grade C:** 3/5 core checks pass, **or** single hard cap applies:
  - `level_shift` on a monotonic axis (`|rho_active| >= 0.85`) → cap at C
  - Multi-window stability < 0.60 or walk-forward insufficient → cap at C
  - Single AR(1)/ARIMA(1,1,0)/`vol_arima_0_1_0` surrogate, split-half, or null-specificity failure → cap at C
- **Grade D:** `< 3` core checks pass, `p_channel_adjusted > 0.05` (hard floor), **or compound falsification failure (v7.4.0+)**:
  - Failing the autocorrelated `AR(1)` / `ARIMA(1,1,0)` / `vol_arima_*` surrogate **and** failing any of stability, walk-forward, white-noise specificity, or split-half consistency → **Grade D**
  - Failing multi-window stability (`< 0.60`) **and** producing opposite significant split halves (non-stationary wandering drift) → **Grade D**

**Key v7.5.0 / v7.6.0 hardening impact: First-order Kendall/Marriott–Pope finite-sample bias correction (v7.6.0) slashes aggregate Monte Carlo null FPR from 2.9% to 1.4% (3/210, all 7 null regimes < 5%, vs 37.6%–67.1% SOTA) and achieves 4/4 strict Grade D negative-control rejection on `datasets_holdout_v760/`. Prior v7.5.0 impact:** Without modifying any frozen routing gate (`DEFAULT_ROUTING_GATES`), the pipeline-matched `vol_arima_0_1_0` surrogate eliminates the single SOTA benchmark false positive (`syn_random_walk` A→C, achieving **0/10 = 0.0% FPR** vs 40%–90% for PELT/Pettitt/CUSUM/Sup-F), rejects both unseen random-walk and Southern Ocean hourly temperature negative controls to **Grade D** on `datasets_holdout_v750/`, and preserves `real_gpu_sgemm_kernel` at **Grade A** (`T0=212.0`).

---

## Walk-Forward Validation (`v7.9.1` Strictly Past-Only Scope)

`walk_forward(ds, best_scan, cfg, n_splits=5)` performs **strictly past-only** expanding-window validation (`detector_selection_scope = "past_prefix_only"`, `strictly_causal = True`). Within each expanding split `[:train_end]`, prefix window sizing (`_select_prefix_window`), structural channel selection via frozen `DEFAULT_ROUTING_GATES` (`_select_prefix_detector`), channel preprocessing (harmonic deseasonalization, volatility scaling), and threshold fitting run strictly on the past prefix before evaluating the future slice `[edges[s+1]:edges[s+2]]` (ignoring the full-series detector and full-series window). **Missing-data boundary condition:** because `load_universal_dataset()` drops non-finite rows upfront and `walk_forward()` partitions the retained observations via `edges = np.linspace(0, n, n_splits + 1)`, strict past-only causality holds **for a fixed retained-observation count and fixed split boundaries**—mutating future finite values leaves all finished splits bit-for-bit identical, whereas turning future observations into dropped `NaN`s shrinks `n` and shifts earlier split edges. Reports `persistence_rate` (with `mean_f1` retained as a backward-compatible alias; not event-matched breakpoint F1) and tracks abstentions explicitly in `persistence_rate_conservative = successes / (trials + abstentions)`.

### Physical-Axis `within_regime_ar1()`, Hardened `detect_multi_regime()`, & Numerical Safeguards (`v7.9.2`–`v7.9.3`)

Since `v7.9.2`, `within_regime_ar1(y, idx, control=x, residual_model="two_lines_x")` detrends each side of a candidate split separately against the physical control coordinate `x` (selected over `continuous_hinge_x` and `row_index` in `results/v792_phi_study/v792_phi_model_comparison.md`: `70/70` vs `64/70` vs `45/70` on regular/irregular true slope breaks with identical `1/130` negative rate and `0/910` diffs vs `v7.9.1`). Each segment is centered prior to OLS detrending, and residuals with standard deviation `<= 1000 * eps * scale` (relative to segment/signal IEEE-754 float64 scale) are treated as exact zero-noise (`0.0`) so noiseless piecewise-linear hinges (with or without large constant offsets) never trigger spurious roundoff autocorrelation while genuine small-amplitude noisy signals remain intact.

In `v7.9.3`, `detect_multi_regime()` extends physical-axis and pipeline-matched falsification to the multi-regime pruning loop: (1) `_local_linear_at_cut(..., "detrended_jump", control=x_span)` evaluates local jump continuity against the physical control coordinate rather than row indices; (2) on strongly monotonic spans (`|rho| >= 0.80`), a centered physical-axis smooth quadratic null ($H_{0,\text{quad}}$) competes directly against the discrete 2-mean step (`sse_q <= sse_s` or block-permuted `p_q > alpha` rejects curved ramps to `smooth_trend_artifact = True`); and (3) when `best.get("detector") == "volatility_shift"`, `pipeline.py` supplies `raw_target_for_volatility` and `raw_control_for_volatility` so `detect_multi_regime()` runs span-matched raw-to-volatility `vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1` surrogates (`3.1%` null FPR `>=1` and `0.0%` `>=2` on 160 SOTA nulls; `0/6` false A/B & `0/6` false MR breaks on the 13th blind holdout).

### Threshold-Location Confidence Interval (`bootstrap_ci_t0`), Spectral Multi-Cycle Immunity & `joint_evidence` (`v8.0.0`)

In `v8.0.0` (branch `develop`), three domain-agnostic upgrades harden location uncertainty, periodic robustness, and multi-regime synthesis without altering `DEFAULT_ROUTING_GATES` or `grade_evidence()` gates:

1. **Threshold-Location Block-Bootstrap 95% CI (`bootstrap_ci_t0`):** Resamples centered within-regime residuals in blocks around the detected split (`n_resamples=200` on the fast path, `n_resamples=400` in full mode) seeded canonically from `values_hash_sha256 ^ cfg.seed` (strict P3 rename invariance) with the IEEE-754 relative zero-residual floor (`1000 * eps * y_ref_scale`). Sharp steps (`h14_pos_07`) and noiseless offset hinges (`h14_pos_08`) collapse to exact zero CI width (`t0_ci_width = 0.0`), while weak steps (`h14_probe_14`, width `10.05`) quantify boundary uncertainty directly in JSON/CSV/TXT and visually in the HTML5/SVG chart.
2. **Spectral Periodic Immunity & Short-Series Multi-Regime Support (`detect_multi_regime` `v8.0.0`):** Increases `max_breaks` to `6`, supports short series down to `n >= 28` via adaptive `seg_min`, and on regular grids (when `raw_target_for_volatility is None`) applies `_deseasonalize_fft_dominant(y, min_dom_frac=0.50)`. On the 18-stream `numenta/NAB` external benchmark (`results/nab_benchmark/nab_report.md`), this eliminates diurnal false breaks (`3/5` = `60.0%`, `10` breaks in `v7.9.3` → **`0/5` = `0.0%`, `0` breaks** in `v8.0.0` vs `84–110` for `Binseg-L2`/`PELT-L2`/`BOCPD`) and increases NAB window recall (`5/25 → 7/25`, precision `42.9%`) with zero regression on `TCPD` (`0.721` F1, `0.974` precision, `0/2` zero-change FP), `SOTA` (`0/10` FPR, `7/10` TPR), `MC` (`3/210 = 1.4%` FPR, `127/220`), or `MC MR` (`6/240 = 2.5%` >=1, `1/240 = 0.4%` >=2, `77/80` exact-`k`). **Explicit spectral caveat:** an equally-spaced `>= 3`-cycle alternating square wave matches a stationary periodic harmonic in the global power spectrum (`periodic_deseasonalized = True`), transparently documented on `h14_pos_11_boxcar_5break_dense` (`13/14` passed on the 14th blind holdout, `0/6` NEG → `0/57` cumulative post-v7.3.1).
3. **Additive `joint_evidence` Synthesis:** Reports a combined verdict (`discrete_threshold_confirmed`, `staircase_multi_regime_confirmed`, `multi_regime_confirmed`, `no_confirmed_break`) so confirmed monotonic multi-break staircases (`h14_pos_10`: `MR k=2 [100, 200]`) are surfaced explicitly alongside conservative single-threshold Grade `C`.

---

## Levels L1–L7 & Locked Prediction

### Default Path (no `--complexity-diagnostics`)

- **L1 Direction:** Empirical sign + multi-horizon stability (`horizons = 1..12`).
- **L2 Magnitude:** Absolute standardized effect + mean pre/post levels + multi-horizon confidence.
- **L3 Regime:** Relative series position (`pre`, `transition`, `post`) + multi-window confidence.
- **L4 Signal:** Signal strength (`strong`, `moderate`, `weak`) + multiplicity-adjusted *p*.
- **L5 Roughness Contrast (v7.4.0):** Single-pass computation of the 13 unique dimension estimators (`apply_dimension_estimators`) on the left and right segments around $T_0$. Reports `value_left`, `value_right`, and `delta` in `results.json`, `report.txt`, and `report.html`. Strictly descriptive — does **not** vote in `grade_evidence()`.
- **L6 Prediction:** Intentionally disabled in `analyze()`.
- **L7 Interactions:** Disabled on default path (`status = "disabled_by_default"`).

### Exploratory Path (`--complexity-diagnostics`)

Adds calibrated $T_{\log}$ (25 permutations), L7 sliding-window segment interactions (the expensive part: ~8s on yeast), and unlocks `predict_universal()` examination. The L5 roughness contrast is also present and merged with the full estimator output.

`predict_universal(analyses, question)` stays **refused** unless `>= 5` distinct analyses (strictly deduplicated by object ID, canonical `values_hash_sha256`, and `replication_id`) share an explicit `question_id` and `protocol_id`, all achieve Grade A or B, share a complementary estimator pair across `>= 3` replications, and pass held-out segment checks. **Pre-holdout selection (`v7.9.1`):** `compute_interactions()` plans segment boundaries (`_plan_pre_holdout_segments`) using only the training-prefix threshold `train_t0_idx` (`segment_boundary_scope = "pre_holdout_prefix_only"`, `motif_selection_scope = "pre_holdout_segments_only"`), freezes all candidate complementary pairs strictly from peak positions on pre-holdout segments (`peak_idx < last_seg`), and evaluates the held-out last segment strictly afterwards with zero leakage from the tail; `predict_universal()` enforces `motif_selection_scope == "pre_holdout_segments_only"` and continues to refuse cohorts with insufficient independent replications. The refusal on fMRI and occupancy temperature is the solid part. The 3 motifs on occupancy light do not constitute a validation of the method.

---

## Reproducibility & Measured Performance

Vectorized sliding-window prefix sums (`_sliding_cohen_d_vec`), vectorized OLS windowing (`_local_linear_stats_vec`), vectorized MFDFA/DFA/LocalPCA/PermutationEntropy, `cKDTree`-backed Sample Entropy, and shared visibility-graph construction.

### Actually measured `fast`-mode runtimes (v7.4.0, Windows, Python 3.11)

Evaluating only the 13 dimension estimators in default L5 contrast cuts runtime while keeping full two-stage permutation refinement (200 + 2 000 draws). Observed `v7.4.0` benchmark runtimes:

| Dataset | n | Time |
|---------|---|------|
| `real_fungi_yeast` | 742 | 1.17s (p_screen > 0.10, Stage-2 skipped) |
| `real_plant_treering` | 600 | 1.80s |
| `real_arctic_seaice_sep` | 40 | 1.83s |
| `real_animal_lynx` | 114 | 1.85s |
| `real_tools_cpu_transistors` | 90 | 2.15s |
| `real_airline_flights` | 144 | 2.31s |
| `real_molecule_esol` | 564 | 2.44s |
| `real_uk_driver_deaths` | 192 | 2.46s |
| `real_nile_flow` | 100 | 3.04s |
| `real_arctic_seaice` | 480 | 3.19s |
| `real_gpu_sgemm_kernel` | 504 | 4.38s |
| `real_cancer_breast` | 569 | 4.93s |
| `real_dowjones` | 649 | 7.29s |
| 9 synthetic datasets (`run_tests.py`) | 180–365 | 44.67s total |

The heavy 3-cohort MC + trajectory validation suite (`estimator_validation_suite`) is opt-in via `--full-validation` (`run_estimator_validation=True`).
