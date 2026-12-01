---
title: 'UNIVERSAL_LOG: A Domain-Agnostic Statistical Instrument for Structural Threshold Detection and Multi-Null Falsification in Time Series'
tags:
  - Python
  - time series
  - change-point detection
  - statistical falsification
  - surrogate testing
  - persistent homology
authors:
  - name: Zackary Drasse-Ménard
    orcid: 0009-0001-0166-6264
    corresponding: true
    affiliation: 1
affiliations:
  - name: Independent Researcher (FindPrint / ZivotPrint), Repository FindPrint/2026-11-28
    index: 1
date: 29 November 2026
bibliography: paper.bib
---

# Summary

Detecting structural regime shifts in empirical time series is notoriously prone to false positives whenever observations exhibit strong serial autocorrelation, integrated diffusion, seasonality, or smooth secular trends. Classical change-point detectors—including penalized likelihood segmentation (`PELT`) [@killick2012; @truong2020], non-parametric rank tests (`Pettitt`) [@pettitt1979], Brownian-bridge `CUSUM`, and `Sup-F` structural-break tests [@andrews1993; @bai1998]—implicitly rely on independence or stationarity assumptions that routinely break down on geophysical, physiological, climatic, and biomedical records, producing 40%–100% false-positive rates on pure autoregressive or random-walk controls.

`UNIVERSAL_LOG` (`v7.9.3`, distributed on PyPI as `universal-log-ts`) is an open-source, domain-agnostic Python package (accompanied by byte-verified standalone `.py` and `.ipynb` monoliths, three one-click Google Colab notebooks, a living whitepaper, and an interactive showcase) engineered around **falsification-first threshold, multi-regime, and multivariate break detection**. Rather than optimizing sensitivity alone or tuning domain-specific heuristics, `UNIVERSAL_LOG` evaluates five domain-free structural channels (`level_shift`, `detrended_jump`, `slope_break` via physical-axis OLS with physical-axis `two_lines_x` within-regime autocorrelation detrending and a smooth quadratic curvature null $H_{0,\text{quad}}$, `volatility_shift`, `deseasonalized_shift`) routed through 13 frozen gates (`DEFAULT_ROUTING_GATES`), controls cross-channel multiplicity via two-stage NumPy batch-vectorized permutation refinement (`200 → 2 000` draws) and Holm–Bonferroni correction [@holm1979], and subjects every candidate threshold to a channel-matched falsification battery—including canonical numeric `values_hash` seeding (strict P3 column-rename invariance), `B=100` vectorized white-noise and shuffled-target nulls, **Kendall/Marriott–Pope finite-sample bias-corrected** `AR(1)` [@kendall1954; @marriott1954], integrated `ARIMA(1,1,0)`, and pipeline-matched raw-to-volatility (`vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1`) surrogates, strictly past-only expanding-window walk-forward validation (for fixed retained observations and split boundaries), split-half consistency, and multi-window stability—before assigning a conservative evidence grade (`A` through `D`). Versions `7.7.0`–`7.9.3` pair this single-threshold engine with a calibrated two-pass **falsified multi-regime detector** (`detect_multi_regime`, hardened in `v7.9.3` with physical-axis continuity, span $H_{0,\text{quad}}$, and volatility-matched surrogates), a **Cholesky-coupled multivariate surrogate null** (`scan_multivariate_channels`), pre-holdout L7 motif selection, interactive HTML5/SVG multi-regime visual rendering, and $O(n)$ prefix-sum / NumPy vectorized batch kernels.

# Statement of Need

In applied sciences (climate monitoring, neuroscience fMRI, hydrology, systems telemetry, and open-data oncology), practitioners frequently apply off-the-shelf change-point algorithms to non-stationary series and interpret any low $p$-value or BIC breakpoint as a physical regime transition. Existing libraries such as `ruptures` [@truong2020] excel at fast segmentation under specified cost models but leave autocorrelation control, cross-detector multiplicity, out-of-sample stability, and non-stationarity auditing to the user.

`UNIVERSAL_LOG` fills this gap by bundling multi-channel detection with a deterministic, zero-prior falsification contract (Principles **P1–P8**):

- **P1–P4 (Domain neutrality & invariance):** No domain lexicon, no hand-tuned weights, direction strictly equal to empirical Cohen's *d* (verified live via column-rename invariance), and uniform/permutation nulls only.
- **P5–P7 (Falsification-first & reproducibility):** Effect size + 95% bootstrap CI + scan- and Holm-adjusted $p$-value; deterministic `SeedSequence` streams; SHA-256 provenance manifests (`MANIFEST.sha256`, `HOLDOUT_MANIFEST.sha256`).
- **P8 (Calibrated non-voting complexity diagnostics):** Twenty-nine complexity and topological estimators—including a permutation-calibrated $T_{\log}$ diagnostic across 13 dimension estimators [@higuchi1988; @peng1994; @levina2004; @facco2017] and a zero-dependency 0D persistent-homology scaling dimension (`est_h0_union_find`)—provide exploratory roughness context while **never** voting in the `A–D` evidence grade.

Alongside the canonical instrument (**Track 3**, `universal_log/` `v7.6.0`), the repository preserves two complementary analytical tracks under `tracks/`: an exploratory calibrated holographic multi-scale track (**Track 1 / 1.1**, `v6.5.0` & `v6.6.0`, featuring double-null triangulation, critical slowing down [@scheffer2009], and estimator redundancy matrices) and a minimalist single-channel P1–P8 baseline (**Track 2**, `v7.1.5`) used as a historical ablation control.

# Architecture and Statistical Methodology

## Multi-Channel Detection and Frozen Routing

Given an ordered series $(x_i, y_i)_{i=1}^n$, `analyze()` evaluates up to five structural statistics using $O(n)$ vectorized sliding-window prefix sums and local OLS windowing:

1. `level_shift`: local symmetric Cohen's *d* across $[i-w, i)$ vs $[i, i+w)$.
2. `detrended_jump`: extrapolated boundary discontinuity under residual block-permutation nulls.
3. `slope_break`: physical-axis local OLS slope change $t$-statistic (units `per_unit_<control>`, invariant to sampling cadence jumps) paired with a smooth quadratic curvature competing null $H_{0,\text{quad}}$ ($\Delta\text{BIC}_{\text{hinge vs quad}}$ and intersection-union $p_{\text{raw}} = \max(p_{\text{block-perm}}, p_{\text{quad}})$) so smooth curves and cadence changes are not misread as discrete hinges.
4. `volatility_shift`: Cohen's *d* on relative first-difference magnitude $\tilde{v}_i = |y_i - y_{i-1}| / \max(|y_i|, \sigma_y)$.
5. `deseasonalized_shift`: FFT dominant-cycle subtraction when a single harmonic captures $\ge 50\%$ of spectral power.

Selection among channels follows 13 frozen thresholds (`DEFAULT_ROUTING_GATES`, inspectable via `universal-log --describe-limits`) that were never retuned post-hoc across five subsequent blind holdout generations. A 52-perturbation sensitivity ablation ($\pm 10\%, \pm 20\%$ across 28 seen datasets = 1 456 evaluations) confirmed zero change on 42/52 perturbations and **zero upward grade shifts (`n_grade_rose = 0`)**.

## Multi-Null Falsification, Bias-Corrected Surrogates, and Causal Validation (`v7.6.0`–`v7.9.3`)

Every candidate break is tested by: (i) two-stage permutation refinement (`200` screen draws; independent `2 000`-draw confirmation if $p_{\text{screen}} \le 0.10$) with Holm–Bonferroni correction across $m \in \{4,5\}$ channels; (ii) active-detector-matched `B=100` vectorized white-noise and shuffled-target nulls seeded from a canonical IEEE-754 numeric `values_hash_sha256` (guaranteeing bit-for-bit P3 grade and statistic invariance to CSV header renaming or DataFrame input, including Pandas `< 3.1` round-trip CSV parsing), alongside permuted-control and split-half tests; (iii) active-series Spearman monotonicity checking ($|\rho_{\text{active}}| \ge 0.85$); (iv) multi-window localization stability ($\ge 0.60$) and strictly past-only expanding-window walk-forward validation (`persistence_rate >= 0.50` across $\ge 2$ voted splits, with `mean_f1` retained as a backward-compatible alias; within each split, window sizing, detector channel selection via `DEFAULT_ROUTING_GATES`, preprocessing, and threshold estimation fit strictly on the past prefix `[:train_end]` for a fixed retained-observation count and split grid—see *Scope and Limitations*); and (v) an autocorrelated surrogate test (`ar1_surrogate_null`).

Because demeaning finite-length halves around an in-sample split biases positive lag-1 autocorrelation downward by roughly $-(1 + 3\phi)/m$ [@kendall1954; @marriott1954], `v7.6.0` applies first-order Kendall/Marriott–Pope bias correction $\hat{\phi}_{\text{corr}} = \min(0.99, (m\,\hat{\phi}_{\text{within}} + 1)/(m - 3))$ prior to selecting between:

- Stationary `AR(1)` surrogates (with unit-root guard when $\hat{\phi}_{\text{corr}} \ge 0.80, |\phi_{\Delta y}| < 0.25$);
- Integrated `ARIMA(1,1,0)` surrogates when $\hat{\phi}_{\text{corr}} \ge 0.75$ and first-difference persistence $\phi_{\Delta y} \ge 0.25$;
- **Pipeline-matched raw-to-volatility surrogates** on `volatility_shift` (`vol_arima_0_1_0` when $(\hat{\phi}_{\text{corr}} \ge 0.85 \text{ or } \hat{\phi}_{\text{global}} \ge 0.95)$ and $|\phi_{\Delta y}| < 0.25$; `vol_arima_1_1_0`; or `vol_ar1`), passing each simulated raw process through `_volatility_deviation_series()` prior to scanning.

Series failing `p_channel_adjusted > 0.05` or exhibiting **compound falsification failure** (surrogate failure combined with instability, walk-forward failure, white-noise non-specificity, or opposite split-half drift) downgrade strictly to **Grade D** ("no evidence").

# Empirical Validation

## 1. External State-of-the-Art Benchmark (20 Series)

On a balanced 20-series benchmark (10 negative controls spanning white noise, `AR(1)`, unit-root random walk, yeast, cortical fMRI BOLD, and hourly/daily weather; 10 known transitions spanning synthetic steps, slope break, Nile River flow, GPU SGEMM kernel latency, Arctic sea ice, 2D Ising `L=24`, Kuramoto, and logistic bifurcation), `UNIVERSAL_LOG v7.6.0` achieves **0/10 (0.0%) FPR** (`9 Grade D, 1 Grade C`) and **6/10 (60.0%) TPR** in Grade A/B (plus 2 accurately localized transitions conservatively capped at Grade C: `trend_break` and 2D Ising), compared with 40%–90% FPR for textbook baselines (**Figure 1**).

![External SOTA Change-Point Benchmark (20 Series).](figures/fig1_sota_benchmark.png)

## 2. Large-Scale Monte Carlo Operating Characteristics (430 Trajectories)

We evaluated the frozen `v7.6.0` core across **430 independent stochastic trajectories** (`tests/run_mc_calibration.py`): 210 null runs spanning 7 stochastic processes (`N = 30` replicates each, $n = 200$) and 220 signal runs across SNR, sample size, and structural channels (`N = 20` replicates each), with Wilson 95% confidence intervals [@wilson1927] (**Figure 2**).

| Null Regime ($n=200$, $N=30$) | `UL v7.6.0` FPR (A/B) | Wilson 95% CI | `PELT-RBF` | `Pettitt` | `CUSUM` | `Sup-F` | `PELT-L2` |
|---|---:|---|---:|---:|---:|---:|---:|
| White noise $\mathcal{N}(0,1)$ | **0.0%** | [0.0%, 11.3%] | 0% | 3% | 3% | 7% | 3% |
| AR(1) $\phi = 0.50$ | **3.3%** | [0.6%, 16.7%] | 0% | 40% | 37% | 47% | 67% |
| AR(1) $\phi = 0.85$ | **0.0%** | [0.0%, 11.3%] | 7% | 90% | 93% | 97% | 100% |
| AR(1) $\phi = 0.95$ | **3.3%** | [0.6%, 16.7%] | 67% | 100% | 100% | 100% | 100% |
| Random walk `ARIMA(0,1,0)` | **3.3%** | [0.6%, 16.7%] | 90% | 100% | 100% | 100% | 100% |
| Integrated `ARIMA(1,1,0)` ($\phi_{\Delta y}=0.65$) | **0.0%** | [0.0%, 11.3%] | 100% | 100% | 100% | 100% | 100% |
| Pure sine ($T=24$, $\sigma=0.05$) | **0.0%** | [0.0%, 11.3%] | 0% | 0% | 0% | 0% | 0% |
| **Aggregate Null (`N = 210`)** | **1.4% (3/210)** | **[0.5%, 4.1%]** | **37.6%** | **61.9%** | **61.9%** | **64.3%** | **67.1%** |

Every single one of the 7 null regimes stays strictly below the nominal 5% rate, reducing aggregate false alarms by **27× to 48×** relative to classical detectors (`1.4%` vs `37.6%–67.1%`). Replacing single-draw (`B=1`) white-noise/shuffled nulls with `B=100` vectorized draws and canonical `values_hash` seeding in `v7.9.0` preserves the exact `3/210` (`1.4%`) aggregate null FPR across all 7 regimes while increasing true signal Grade A/B recovery across the 220 paired signal trajectories from **`112/220` to `129/220` (+17 net true detections)**, reaching **`100%` Grade A** at $\Delta/\sigma = 3.0$ or $n = 400$, **`90%`** at $\Delta/\sigma = 2.0$ (up from `65%`), **`95%`** on `deseasonalized_shift`, and **`100%` Grade B** on `slope_break` (`results/v790_ablation/v790_before_after_report.md`). On the 90 audit regression trials (30 regular lines, 30 constant-slope lines with a 4× cadence jump, and 30 smooth parabolas), physical-axis OLS plus $H_{0,\text{quad}}$ eliminates false Grade B alarms from **`30/30` to `0/30`** (cadence jump) and **`10/30` to `0/30`** (smooth parabola). Tightening `walk_forward()` to strict past-only detector/window selection in `v7.9.1` preserves every null metric across the full 910-trajectory suite (`3/210` univariate nulls, `6/160` multi-regime nulls, `6/180` multivariate nulls, `0/90` audit lines/parabolas, `77/80` exact-$k$, `60/60` multivariate TP) while shifting only 2/220 signal replicates (`129/220 → 127/220`, both `power_vol_jump` moving `A → C`, zero `C/D → A/B` upgrades; `results/v790_ablation/v791_before_after_report.md`).

![Monte Carlo Null FPR Calibration and Detection Power Curves (430 Trajectories).](figures/fig2_mc_calibration.png)

## 3. Blind `H0_UnionFind` IAAFT Replication and Pre-Committed Holdout Chronology

To audit the autonomous 0D persistent-homology estimator `est_h0_union_find` without optimism bias, we ran a blind 26-series replication (13 linear/real controls vs 13 nonlinear dynamical systems) against permutation, `AR(1)`, and Iterative Amplitude Adjusted Fourier Transform (**IAAFT**) surrogates [@schreiber1996] (**Figure 3a**). Against IAAFT, `H0_UnionFind` achieves **0/13 (0.0%) FPR** and **3/13 (23.1%) TPR** (isolating strongly folding/relaxation attractors: Hénon, Tent map, Van der Pol, all $p = 0.025$), confirming it is a clean zero-dependency topological descriptor (`ripser`-free fallback in `est_persistent_homology`) rather than a universal chaos detector.

Across **twelve post-v7.3.1 out-of-sample SHA-256 pre-committed negative-control holdout generations** (`v7.3.1` through `v7.9.3`, **51 unseen negative controls** locked by code and CSV hash prior to single-look evaluation), `UNIVERSAL_LOG` recorded **0/51 false Grade A/B alarms** (**Figure 3b**), including **4/4 (100%) strict Grade D rejections** on `datasets_holdout_v760/`, **0/4 false Grade A/B + 0/4 false multi-regime breaks** alongside **2/2 exact-$k$ recoveries** (`[90.0, 190.0]` and `[70.0, 140.0, 210.0]`, error `0.0000`) on `datasets_holdout_v770/`, **0/4 false single + 0/4 false multi-regime + 0/4 false multivariate confirmations** alongside **2/2 confirmed multivariate breaks and 2/2 exact-$k$ recoveries** on `datasets_holdout_v780/`, **12/13** criteria on the 9th blind holdout `datasets_holdout_v790/` (`2abec87` → `6c532ea`, `25/25` SHA-256: **0/6** false Grade A/B, **2/2** irregular-cadence slope breaks, weak `SNR = 1.4` probe transparently kept as Grade C), **13/14** on the 10th blind holdout `datasets_holdout_v791/` (`9cfa945` → `2fb1517`, `27/27` SHA-256: **2/2** causal walk-forward pairs, **1/1** pre-holdout L7 pair, **0/4** false Grade A/B, **2/3** core positives, **1/1** boundary probe, with `h10_pos_08_true_slope_irreg` diagnosing row-index detrending in `within_regime_ar1()`), **10/12** on the 11th blind holdout `datasets_holdout_v792/` (`8ceec6d` → `4471df0`, `25/25` SHA-256, testing `v7.9.2` physical-axis `two_lines_x`: **5/5** core positives vs `3/5` in `v7.9.1`, **0/6** false Grade A/B), **13/13** on the **12th blind holdout `datasets_holdout_v792b/`** (`2da6e2c` → `477eaa4`, `26/26` SHA-256 intact through release, validating the IEEE-754 zero-residual and centering safeguard: **0/6** false Grade A/B and `0/6` `multi_regime` breaks, **6/6** core positives, **1/1** probe), and **12/13** on the **13th blind holdout `datasets_holdout_v793/`** (`4e3cdac` → `f701187`, `28/28` SHA-256, validating `v7.9.3` hardened `detect_multi_regime()`): **0/6** false Grade A/B and **0/6** false `multi_regime` breaks (across irregular cadence lines, low-noise `u^1.5` & `log` curves, exponential random walk, irregular `AR(1)+drift`, and 3-ch `ARIMA(1,1,0)`; one-sided 95% Wilson upper bound `31.1%`), **5/6** core positives (irregular boxcar `[100, 200]`, 2-break RW volatility boxcar `[101, 199]` via `vol_arima_0_1_0`, 1-break RW volatility jump Grade A `[139]`, 5x irregular slope break Grade B `two_lines_x`, 3-ch sync step Grade A `MV+MR`), **1/1** steep sigmoid boundary probe (`MR_k=1 [110]`), and **1 openly reported miss** (`h13_pos_08_staircase_2break_exp`: `multi_regime` confirmed both jumps `[100, 200]`, while global single-threshold `level_shift` graded C due to equal-jump bimodal window instability `0.15 < 0.6` and global trend $\rho = 0.87$). In a dedicated `v7.9.2` 3-model comparison (`results/v792_phi_study/v792_phi_model_comparison.md`: `600` direct evaluations + `200×3` full `analyze()` runs + `70×2` irregular smooth-curve stress runs), `two_lines_x` outperformed both `continuous_hinge_x` and `row_index` (**`70/70` vs `64/70` vs `45/70`** on true slope breaks, identical `1/130` negative rate), while in the paired `v7.9.2 → v7.9.3` 910-trajectory calibration ablation (`results/v790_ablation/v793_before_after_report.md`) `v793` produced **`1/910` individual flip** (eliminating `mr::random_walk::13` from `2` breaks to `0`) with zero regressions (`0/430` uni, `0/240` MV, `0/90` audit).

![Blind H0_UnionFind IAAFT Replication (26 Series) and Pre-Committed Holdout Chronology.](figures/fig3_h0_iaaft_and_holdouts.png)

## 4. Calibrated Multi-Regime SOTA vs `ruptures` and Cholesky Multivariate Falsification (`v7.7.0`–`v7.9.3`)

To handle series undergoing multiple or reversible regime transitions without compromising the strict single-threshold grader, `detect_multi_regime()` (`v7.7.0`, hardened in `v7.9.3`) combines top-down binary segmentation with iterative backward pruning on isolated adjacent two-regime spans using **Marriott–Pope (1954) linearly detrended bias-corrected** `AR(1)` / `ARIMA(1,1,0)` surrogates ($\hat{\phi}_{\text{MP}} = (m\hat{\phi} + 2)/(m - 4)$), pipeline-matched raw-to-volatility surrogates (`vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1`) when `volatility_shift` is active, Holm–Bonferroni multiplicity control, and a physical-axis smooth-trend continuity & quadratic curvature guard ($H_{0,\text{quad}}$ on `x_span`). Across the head-to-head **240-run multi-regime SOTA benchmark** against `ruptures` [@truong2020] (`tests/run_sota_multi_regime.py`: 160 nulls across 8 processes + 80 1–3 break signals), `UNIVERSAL_LOG v7.9.3` achieves **3.1% null FPR (`5/160`, $\ge 1$ break)** and **0.0% multi-break FPR (`0/160`, $\ge 2$ breaks)** while delivering **96.2% exact-$k$ recovery** and **0.992 mean F1**, cutting null false alarms by **14× to 28×** relative to `ruptures` (**Figure 5a**):

| Multi-Regime Method (`N=160` Nulls, `N=80` Signals) | Null FPR ($\ge 1$) | Null FPR ($\ge 2$) | Signal Exact-$k$ | Signal Mean F1 |
|---|---:|---:|---:|---:|
| **`UNIVERSAL_LOG v7.9.3`** | **3.1% (5/160)** | **0.0% (0/160)** | **96.2%** | **0.992** |
| `PELT-RBF` (`ruptures`) | 45.0% (72/160) | 34.4% (55/160) | 100.0% | 1.000 |
| `Window-L2` (`ruptures`) | 72.5% (116/160) | 65.0% (104/160) | 92.5% | 0.935 |
| `Binseg-L2` (`ruptures`) | 86.2% (138/160) | 83.8% (134/160) | 95.0% | 0.989 |
| `PELT-L2` (`ruptures`) | 86.9% (139/160) | 85.0% (136/160) | 95.0% | 0.989 |

Version `7.8.0` extends autocorrelation-aware falsification to multi-channel streams via `scan_multivariate_channels()`: instead of relying solely on joint-time i.i.d. permutation (which fails on **78.3%** of correlated autocorrelated/integrated nulls), `v7.8.0` fits per-channel Marriott–Pope `AR(1)` / unit-root `ARIMA(0,1,0)` / integrated `ARIMA(1,1,0)` dynamics, estimates the regularized $K \times K$ instantaneous cross-channel innovation covariance matrix $\hat{\Sigma}_e = L L^\top$ via Cholesky factorization, and evaluates exact dynamically stability-weighted composite sliding Cohen's *d* across coupled surrogate trajectories alongside a smooth monotone-trend guard. Across **240 multivariate Monte Carlo trajectories** (`tests/run_mc_multivariate.py`: 180 correlated `K=3, r=0.70` nulls + 60 true synchronized/partial breaks), `v7.8.0` reduces aggregate correlated null FPR from **78.3% (141/180) to 3.3% (6/180; 95% CI `[1.5%, 7.1%]`, 23.7× reduction)** while maintaining **100.0% (60/60) true-break TPR** with **0.0 median localization error** (**Figure 5b**).

![Head-to-Head Multi-Regime SOTA Benchmark (`v7.9.3`) vs ruptures and Multivariate Cholesky Surrogate Calibration.](figures/fig5_multi_regime_and_multivariate.png)

## 5. External Multi-Domain Case Studies, Live PyPI Field Test & PDAC Replication

Five unseen institutional geophysical/climatic records were evaluated jointly by Voie 3 and Voie 1.1 (**Figure 4**), alongside a read-only methodological cross-audit of 10 public PDAC oncology and HP35 protein-folding series (`results/pdac_v760_audit/`) and an end-to-end live PyPI field test (`tests/run_pypi_live_field_test.py`) on 7 unseen institutional feeds across Finance (`FRED FEDFUNDS`, `VIXCLS`), Industry/Macro (`FRED INDPRO`, `UNRATE`), Climate (`NOAA AMO`, `ONI`), and Public Health (`OWID Life Expectancy`): **0/7 false Grade A/B alarms** (`2 Grade C` on the reversible Dec 2008 `UNRATE` shock and post-1977 `OWID` demographic volatility drop; `5 Grade D` on integrated/oscillatory controls).

| External Institutional Series | $n$ | Voie 3 Detector & $T_0$ | Surrogate ($p$) | Voie 3 Grade | $T_{\log}$ ($z$) | Voie 1.1 `L7b` | `H0_UnionFind` |
|---|---:|---|---|---|---:|---|---:|
| NOAA Mauna Loa CO2 (1958–2026) | 824 | `level_shift` (`2016.1`) | `arima_1_1_0` (`0.995`) | **D** | `-4.72` (`-31.84`) | `REJETE_NUL` | `1.397` |
| NASA GISTEMP v4 Temp [@lenssen2019] (1880–2025) | 146 | `level_shift` (`2001.0`) | `ar1` (`0.010`) | **C** | `-2.38` (`-4.95`) | `MODERE_EXPLOR.` | `1.948` |
| NOAA Global CH4 (1983–2026) | 518 | `level_shift` (`2021.7`) | `arima_1_1_0` (`0.846`) | **D** | `-4.70` (`-16.81`) | `REJETE_NUL` | `0.977` |
| USGS Global Earthquakes $M \ge 6.0$ (2000–2025) | 312 | `level_shift` (`2022.5`) | `ar1` (`0.975`) | **D** | `+0.02` (`+0.20`) | `REJETE_NUL` | `1.540` |
| OWID World CO2 / Capita (1850–2025) | 176 | `volatility_shift` (`1957.0`) | `vol_ar1` (`0.005`) | **C** | `-3.50` (`-9.22`) | `FRAGILE` | `1.586` |

In the read-only open-data PDAC cross-audit (TCGA-PAAD $n=179$, GEO GSE71729 $n=145$, TCGA ESTIMATE $n=178$, paired shuffled nulls, and HP35 folding $n=1000$), `v7.6.0` rejected **2/2 paired negative controls** to Grade D and showed that five local `KRAS`/`MTAP` single-threshold breaks previously scanned under legacy `v6.2` do not survive scan-corrected permutation + Holm falsification (`p_adj = 0.69–1.00`, Grade D)—distinguishing weak global rank correlation from a sharp discrete threshold—while highlighting `ESTIMATE ImmuneScore → CD8A` as `ROBUSTE` on Voie 1.1 (`d = +1.39`, `ar1 p = 0.025`, conservatively Grade D at `p_adj = 0.102` under Holm) and `HP35 Native Q` at Grade C (`T0 = 106`, `p_adj = 0.002`). A follow-up read-only **4-cohort PDAC immune replication** (70 series across TCGA-PAAD $n=178$, GEO GSE71729 $n=145$, GEO GSE62452 $n=69$, and ICGC PACA-AU $n=70$; `results/pdac_immune_replication/`, corrected in `v7.9.0` with **40 pre-committed patient-level `CD8A` permutations** across all 4 cohorts on fixed seeds `7901..7910` with **zero $|\rho|$ filtering**) confirmed **0/40 false Grade A/B (`40/40` Grade D)** across the entire unfiltered permutation distribution ($\rho \in [-0.313, +0.271]$, including all 4 draws with $|\rho| \ge 0.20$) and **0/2** on archived TCGA nulls, while real immune gradients (`microenv_LOFO`, `ESTIMATE_pub`, `leuko_methyl`) showed monotone association across all 4 cohorts (Spearman $\rho \in [+0.254, +0.799]$) without a discrete Grade A/B threshold under this protocol (`0/24` Grade A/B, `1 C`, `23 D`, `predict_universal() = refused` with 18 explicit reasons).

![Multi-Domain External Unseen Case Studies Evaluated by Voie 3 and Voie 1.1.](figures/fig4_real_case_studies.png)

### External Human-Annotated TCPD Benchmark (`N = 32` Official Series, Zero Retuning)

To measure out-of-sample generalization on independently curated real-world time series without post-hoc tuning, we evaluated unmodified `UNIVERSAL_LOG v7.9.3` (`mode="fast"`) against `ruptures` (`BIC = 3 d \log n` on standardized series) and **Bayesian Online Changepoint Detection** (`BOCPD`; exact conjugate Normal-Inverse-Gamma with MAP backtracking, hazard $\lambda=100$) [@adams2007] across all **32 datasets bundled in the Alan Turing Institute TCPD benchmark** (`tests/run_tcpd_benchmark.py`: 31 univariate series plus `run_log` dim=2, 5 human annotators per series) using the exact official `f_measure` ($\text{margin} = 5$) and `covering` metrics [@vandenburg2020]:

| Method (`N = 32` TCPD Series) | Mean F1 | Mean Precision | Mean Recall | Covering | `n >= 30` F1 (29) | Zero-Change FP (`bank`, `qc5`) | Mean $k$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`UNIVERSAL_LOG v7.9.3` (Multi-Regime)** | **0.721** | **0.974** | 0.607 | **0.658** | 0.724 | **0/2** | 0.41 |
| **`UNIVERSAL_LOG v7.9.3` (Single A/B only)** | 0.684 | **1.000** | 0.559 | 0.601 | 0.684 | **0/2** | 0.12 |
| `PELT-RBF` (`ruptures`, BIC) | 0.701 | 0.853 | 0.649 | 0.663 | 0.703 | 0/2 | 1.22 |
| `Window-L2` (`ruptures`, BIC) | 0.729 | 0.860 | 0.698 | 0.665 | 0.712 | 1/2 | 1.56 |
| `Binseg-L2` (`ruptures`, BIC) | 0.752 | 0.843 | 0.733 | 0.677 | 0.738 | 1/2 | 1.84 |
| `PELT-L2` (`ruptures`, BIC) | 0.736 | 0.830 | 0.724 | 0.680 | 0.721 | 1/2 | 1.84 |
| `BOCPD` (Adams & MacKay 2007) | 0.701 | 0.675 | 0.808 | 0.638 | 0.696 | 1/2 | 5.22 |

`UNIVERSAL_LOG v7.9.3` achieves the **highest mean precision (`0.974` Multi-Regime; `1.000` Single A/B)** and **0/2 false alarms** on unanimous zero-change series (`bank`, `quality_control_5`, where all three L2 baselines and `BOCPD` trigger `1/2` false positive), while beating both `PELT-RBF` (`0.701`) and `BOCPD` (`0.701`, `mean k = 5.22`) in mean F1 (`0.721`, **Figure 6**). Consistent with its falsification-first design, recall is more conservative (`0.607` vs `0.649–0.808`) on high-frequency or gradual shifts (`well_log`, `run_log`, `co2_canada`, and very short series $n \le 24$).

![External Alan Turing Institute TCPD Benchmark (32 Human-Annotated Real Series) vs ruptures and BOCPD.](figures/fig6_tcpd_benchmark.png)

### Second External Streaming Benchmark: `numenta/NAB` (`N = 18` Official Streams, Zero Retuning)

To evaluate robustness on raw uncompressed telemetry streams (`n = 1,882` to `22,695`), we benchmarked unmodified `v7.9.3` alongside `ruptures` (`Window-L2`, `Binseg-L2`, `PELT-L2`) and `BOCPD` across all **18 streams** spanning three complete `numenta/NAB` categories (`artificialNoAnomaly` [5], `artificialWithAnomaly` [6], `realKnownCause` [7], total `25` labeled anomaly windows) [@lavin2015] via `tests/run_nab_benchmark.py`: single-threshold **Grade A/B (`v7.9.3`) achieved `0/5` (0.0%) null false alarms** and **`1/1` (100.0%) break precision** (confirming `realKnownCause/rogue_agent_key_hold.csv`, while brief point spikes yielded conservative `1/25` window recall). Meanwhile, `detect_multi_regime()` (`v7.9.3`) recorded `10` false breaks (`3/5`) on purely periodic diurnal curves (`art_daily_no_noise`, `art_daily_small_noise`, `art_daily_perfect_square_wave`) versus **`84` (`Binseg-L2`/`PELT-L2`)** and **`110` (`BOCPD`)** false null breaks (`5/25` window recall vs `7/25` `Window-L2`), transparently exposing periodic diurnal harmonics in `detect_multi_regime()` as an explicit target for `v8.0.0`.

# Software Availability, Citation, Testing, and Non-Claims

`UNIVERSAL_LOG v7.9.3` is distributed under the MIT License (SPDX `license = "MIT"`) on **PyPI** as `universal-log-ts` (`pip install universal-log-ts`, Python import `import universal_log`, optional `[bench]` extra for `ruptures`/`pyarrow`, `https://pypi.org/project/universal-log-ts/`, published via GitHub Actions OIDC Trusted Publishing with digital attestations) and on **GitHub** at `https://github.com/FindPrint/2026-11-28` (interactive showcase: `https://findprint.github.io/2026-11-28/`, three one-click Google Colab notebooks in `notebooks/`, quickstart: `docs/quickstart.md`, archived external audit: `docs/audits/2026-11-29_audit_v7.8.0_d02275d.md`, community guidelines: `CONTRIBUTING.md` & `CODE_OF_CONDUCT.md`, standalone `.py`/`.ipynb` monoliths, `CITATION.cff`, and `.zenodo.json`). Permanent archival snapshots are preserved on **Zenodo** under **Concept DOI `10.5281/zenodo.24637051`** (latest `v7.9.3` Version DOI: `10.5281/zenodo.24702881`). Continuous integration (Node 24 GitHub Actions) executes 65 `pytest` tests, 32 built-in `--self-test` checks, a dedicated `pandas 3.0.0` CSV/DataFrame round-trip verification job, installed `universal-log` CLI smoke verification, `--describe-limits`, monolith/whitepaper/doc-link/SHA-256 manifest drift checks (`make_manifest.py --check` and `sha256sum -c MANIFEST.sha256`), synthetic integration tests, `flake8` linting, and package build validation across Python 3.10–3.12.

**Explicit Scientific Non-Claims and Known Scope (`v7.9.3`):** `UNIVERSAL_LOG` is strictly a threshold-detection and falsification instrument. It does not establish causal mechanisms, medical diagnoses, or financial forecasts; every detected threshold—including Grade A—requires independent domain replication prior to operational decisions. Known methodological scope in `v7.9.3` includes: (1) **Walk-forward missing-data condition:** because non-finite rows are dropped upfront and `walk_forward()` builds expanding splits by retained observation count (`edges = np.linspace(0, n, n_splits + 1)`), strict past-only causality (`detector_selection_scope = "past_prefix_only"`) holds **for a fixed retained-observation count and fixed split boundaries**—mutating future finite values leaves finished splits bit-for-bit identical, whereas converting future observations into dropped `NaN` values shrinks $n$ and shifts earlier split boundaries; (2) **Single-threshold vs multi-regime staircase behavior:** in `v7.9.3`, `detect_multi_regime()` confirms multi-break staircases (`h13_pos_08`), boxcars, and volatility shifts while eliminating volatility-transformed integrated nulls (`0/6` in the 13th holdout, `0/22` on replay of prior holdouts), whereas global single-threshold `level_shift` remains intentionally Grade C on equal-jump staircases due to bimodal window instability; and (3) **Physical-axis & L7 invariants:** `within_regime_ar1()` detrends each regime separately on the physical control axis (`residual_model = "two_lines_x"`) with centering and an IEEE-754 relative roundoff floor (`1000 * eps * scale`), and `L7` complementary motifs (`motif_selection_scope = "pre_holdout_segments_only"`, `segment_boundary_scope = "pre_holdout_prefix_only"`) freeze segment boundaries and candidate pairs strictly on pre-holdout segments before evaluating the last segment.

# AI Usage Disclosure

In accordance with 2026 open-science transparency standards (including the JOSS AI Usage Policy), generative AI coding and research assistants (Google Antigravity / Gemini models) were used during software engineering, modular refactoring, NumPy batch vectorization, unit and Monte Carlo test scaffolding, reproducible build automation (monoliths, HTML5/SVG showcase, PDF compilation), and manuscript copy-editing. All numerical metrics reported in this paper were generated deterministically by executing the open-source scripts in `tests/` and `tools/` on real and synthetic datasets. The human author (Zackary Drasse-Ménard, ORCID `0009-0001-0166-6264`) originated the `T_log` and `UNIVERSAL_LOG` conceptual framework, directed all scientific and architectural decisions, reviewed and validated all AI-assisted outputs and release artifacts, and takes full responsibility for the accuracy, originality, licensing, and ethical compliance of the software and manuscript.

# References
