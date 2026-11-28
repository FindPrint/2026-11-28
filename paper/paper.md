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
  - name: FindPrint (TagPrint)
    affiliation: 1
affiliations:
  - name: Independent Research Project, Repository FindPrint/2026-11-28
    index: 1
date: 28 November 2026
bibliography: paper.bib
---

# Summary

Detecting structural regime shifts in empirical time series is notoriously prone to false positives whenever observations exhibit strong serial autocorrelation, integrated diffusion, seasonality, or smooth secular trends. Classical change-point detectors—including penalized likelihood segmentation (`PELT`) [@killick2012; @truong2020], non-parametric rank tests (`Pettitt`) [@pettitt1979], Brownian-bridge `CUSUM`, and `Sup-F` structural-break tests [@andrews1993; @bai1998]—implicitly rely on independence or stationarity assumptions that routinely break down on geophysical, physiological, climatic, and economic records, producing 40%–100% false-positive rates on pure autoregressive or random-walk controls.

`UNIVERSAL_LOG` (`v7.5.0`) is an open-source, domain-agnostic Python package (accompanied by byte-verified standalone `.py` and `.ipynb` monoliths and a living whitepaper) engineered around **falsification-first threshold detection**. Rather than optimizing sensitivity alone or tuning domain-specific heuristics, `UNIVERSAL_LOG` evaluates five domain-free structural channels (`level_shift`, `detrended_jump`, `slope_break`, `volatility_shift`, `deseasonalized_shift`) routed through 13 frozen gates (`DEFAULT_ROUTING_GATES`), controls cross-channel multiplicity via two-stage permutation refinement (`200 → 2 000` draws) and Holm–Bonferroni correction [@holm1979], and subjects every candidate threshold to a channel-matched falsification battery—including stationary `AR(1)`, integrated `ARIMA(1,1,0)`, and pipeline-matched raw-to-volatility (`vol_arima_0_1_0`) surrogates, walk-forward out-of-sample validation, split-half consistency, and multi-window stability—before assigning a conservative evidence grade (`A` through `D`).

# Statement of Need

In applied sciences (climate monitoring, neuroscience fMRI, hydrology, systems telemetry, and econometrics), practitioners frequently apply off-the-shelf change-point algorithms to non-stationary series and interpret any low $p$-value or BIC breakpoint as a physical regime transition. Existing libraries such as `ruptures` [@truong2020] excel at fast segmentation under specified cost models but leave autocorrelation control, cross-detector multiplicity, out-of-sample stability, and non-stationarity auditing to the user.

`UNIVERSAL_LOG` fills this gap by bundling multi-channel detection with a deterministic, zero-prior falsification contract (Principles **P1–P8**):

- **P1–P4 (Domain neutrality & invariance):** No domain lexicon, no hand-tuned weights, direction strictly equal to empirical Cohen's *d* (verified live via column-rename invariance), and uniform/permutation nulls only.
- **P5–P7 (Falsification-first & reproducibility):** Effect size + 95% bootstrap CI + scan- and Holm-adjusted $p$-value; deterministic `SeedSequence` streams; SHA-256 provenance manifests (`MANIFEST.sha256`, `HOLDOUT_MANIFEST.sha256`).
- **P8 (Calibrated non-voting complexity diagnostics):** Twenty-nine complexity and topological estimators—including a permutation-calibrated $T_{\log}$ diagnostic across 13 dimension estimators [@higuchi1988; @peng1994; @levina2004; @facco2017] and a zero-dependency 0D persistent-homology scaling dimension (`est_h0_union_find`)—provide exploratory roughness context while **never** voting in the `A–D` evidence grade.

Alongside the canonical instrument (**Track 3**, `universal_log/` `v7.5.0`), the repository preserves two complementary analytical tracks under `tracks/`: an exploratory calibrated holographic multi-scale track (**Track 1 / 1.1**, `v6.5.0` & `v6.6.0`, featuring double-null triangulation, critical slowing down [@scheffer2009], and estimator redundancy matrices) and a minimalist single-channel P1–P8 baseline (**Track 2**, `v7.1.5`) used as a historical ablation control.

# Architecture and Statistical Methodology

## Multi-Channel Detection and Frozen Routing

Given an ordered series $(x_i, y_i)_{i=1}^n$, `analyze()` evaluates up to five structural statistics using $O(n)$ vectorized sliding-window prefix sums and local OLS windowing:

1. `level_shift`: local symmetric Cohen's *d* across $[i-w, i)$ vs $[i, i+w)$.
2. `detrended_jump`: extrapolated boundary discontinuity under residual block-permutation nulls.
3. `slope_break`: local slope change $t$-statistic under residual block-permutation nulls.
4. `volatility_shift`: Cohen's *d* on relative first-difference magnitude $\tilde{v}_i = |y_i - y_{i-1}| / \max(|y_i|, \sigma_y)$.
5. `deseasonalized_shift`: FFT dominant-cycle subtraction when a single harmonic captures $\ge 50\%$ of spectral power.

Selection among channels follows 13 frozen thresholds (`DEFAULT_ROUTING_GATES`, inspectable via `universal-log --describe-limits`) that were never retuned post-hoc across four subsequent blind holdout generations. A 52-perturbation sensitivity ablation ($\pm 10\%, \pm 20\%$ across 28 seen datasets = 1 456 evaluations) confirmed zero change on 42/52 perturbations and **zero upward grade shifts (`n_grade_rose = 0`)**.

## Multi-Null Falsification and Pipeline-Matched Volatility Surrogates

Every candidate break is tested by: (i) two-stage permutation refinement (`200` screen draws; independent `2 000`-draw confirmation if $p_{\text{screen}} \le 0.10$) with Holm–Bonferroni correction across $m \in \{4,5\}$ channels; (ii) active-detector-matched white-noise, shuffled-target, permuted-control, and split-half tests; (iii) active-series Spearman monotonicity checking ($|\rho_{\text{active}}| \ge 0.85$); (iv) multi-window localization stability ($\ge 0.60$) and expanding-window walk-forward validation ($\text{F1} \ge 0.50$ across $\ge 2$ voted splits); and (v) an autocorrelated surrogate test (`ar1_surrogate_null`) adapting automatically between:

- Stationary `AR(1)` surrogates;
- Integrated `ARIMA(1,1,0)` surrogates when $\phi_{\text{within}} \ge 0.75$ and first-difference persistence $\phi_{\Delta y} \ge 0.25$ (guarding against smooth atmospheric/physical momentum diffusion);
- **Pipeline-matched raw-to-volatility surrogates (`v7.5.0`)** on `volatility_shift` (`vol_arima_0_1_0` for random walks $\phi_{\text{within}} \ge 0.90, |\phi_{\Delta y}| < 0.25$; `vol_arima_1_1_0`; or `vol_ar1`), passing each simulated raw process through `_volatility_deviation_series()` prior to scanning.

Series failing `p_channel_adjusted > 0.05` or exhibiting **compound falsification failure** (surrogate failure combined with instability, walk-forward failure, white-noise non-specificity, or opposite split-half drift) are downgraded strictly to **Grade D** ("no evidence").

# Empirical Validation

## 1. External State-of-the-Art Benchmark (20 Series)

On a balanced 20-series benchmark (10 negative controls spanning white noise, `AR(1)`, unit-root random walk, yeast, cortical fMRI BOLD, and hourly/daily weather; 10 known transitions spanning synthetic steps, slope break, Nile River flow, GPU SGEMM kernel latency, Arctic sea ice, 2D Ising `L=24`, Kuramoto, and logistic bifurcation), `UNIVERSAL_LOG v7.5.0` achieves **0/10 (0.0%) FPR** (`9 Grade D, 1 Grade C`) and **6/10 (60.0%) TPR** in Grade A/B (plus 3 accurately localized transitions conservatively capped at Grade C), compared with 40%–90% FPR for textbook baselines (**Figure 1**).

![External SOTA Change-Point Benchmark (20 Series).](figures/fig1_sota_benchmark.png)

## 2. Large-Scale Monte Carlo Operating Characteristics (430 Trajectories)

To move beyond small benchmark panels, we evaluated the frozen `v7.5.0` core across **430 independent stochastic trajectories** (`tests/run_mc_calibration.py`): 210 null runs spanning 7 stochastic processes (`N = 30` replicates each, $n = 200$) and 220 signal runs across SNR, sample size, and structural channels (`N = 20` replicates each), reporting binomial Wilson 95% confidence intervals [@wilson1927] (**Figure 2**).

| Null Regime ($n=200$, $N=30$) | `UL v7.5.0` FPR (A/B) | Wilson 95% CI | `PELT-RBF` | `Pettitt` | `CUSUM` | `Sup-F` | `PELT-L2` |
|---|---:|---|---:|---:|---:|---:|---:|
| White noise $\mathcal{N}(0,1)$ | **0.0%** | [0.0%, 11.3%] | 0% | 3% | 3% | 7% | 3% |
| AR(1) $\phi = 0.50$ | **3.3%** | [0.6%, 16.7%] | 0% | 40% | 37% | 47% | 67% |
| AR(1) $\phi = 0.85$ | **0.0%** | [0.0%, 11.3%] | 7% | 90% | 93% | 97% | 100% |
| AR(1) $\phi = 0.95$ | **6.7%** | [1.8%, 21.3%] | 67% | 100% | 100% | 100% | 100% |
| Random walk `ARIMA(0,1,0)` | **10.0%** | [3.5%, 25.6%] | 90% | 100% | 100% | 100% | 100% |
| Integrated `ARIMA(1,1,0)` ($\phi_{\Delta y}=0.65$) | **0.0%** | [0.0%, 11.3%] | 100% | 100% | 100% | 100% | 100% |
| Pure sine ($T=24$, $\sigma=0.05$) | **0.0%** | [0.0%, 11.3%] | 0% | 0% | 0% | 0% | 0% |
| **Aggregate Null (`N = 210`)** | **2.9% (6/210)** | **[1.3%, 6.1%]** | **37.6%** | **61.9%** | **61.9%** | **64.3%** | **67.1%** |

Across all 210 null realizations, `UNIVERSAL_LOG v7.5.0` cuts false alarms by **13× to 23×** relative to classical detectors while achieving **95% Grade A power** on clear steps ($\Delta/\sigma = 3.0$ or $n = 400$, median localization error `0.0000`), **95% Grade A power** on seasonal-masked steps (`deseasonalized_shift`), and **100% Grade B power** on piecewise slope breaks (`slope_break`, median error `0.0104`). The honest residual false-positive tail on pure unit-root random walks (`10.0%` vs `90%–100%` for SOTA) and conservative grading on moderate volatility jumps (`35%` A/B, `60%` A/B/C) are documented verbatim.

![Monte Carlo Null FPR Calibration and Detection Power Curves (430 Trajectories).](figures/fig2_mc_calibration.png)

## 3. Blind `H0_UnionFind` IAAFT Replication and SHA-256 Holdout Chronology

To audit the autonomous 0D persistent-homology estimator `est_h0_union_find` without optimism bias, we ran a blind 26-series replication (13 linear/real controls vs 13 nonlinear dynamical systems) against permutation, `AR(1)`, and Iterative Amplitude Adjusted Fourier Transform (**IAAFT**) surrogates [@schreiber1996] preserving both exact power spectrum and marginal distribution (**Figure 3a**). Against IAAFT, `H0_UnionFind` achieves **0/13 (0.0%) FPR** and **3/13 (23.1%) TPR** (isolating strongly folding/relaxation attractors: Hénon, Tent map, Van der Pol, all $p = 0.025$), confirming it is not a universal chaos detector but a clean zero-dependency topological descriptor integrated as the `ripser`-free fallback in `est_persistent_homology`.

Across **four out-of-sample SHA-256 pre-committed negative-control holdout generations** (`v7.3.1` through `v7.5.0`, 11 unseen negative controls locked by code and CSV hash prior to single-look evaluation), `UNIVERSAL_LOG` recorded **0/11 false Grade A/B alarms** (**Figure 3b**), including 3/4 strict Grade D rejections on `holdout_v750` (catching unseen random walk `seed=999` and Southern Ocean hourly temperature via `vol_arima_0_1_0`) and one transparently reported partial-failure Grade C on persistent North Pacific pressure (`arima_1_1_0 p = 0.085`).

![Blind H0_UnionFind IAAFT Replication (26 Series) and Pre-Committed Holdout Chronology.](figures/fig3_h0_iaaft_and_holdouts.png)

## 4. Multi-Domain External Real-World Case Studies

Five unseen institutional records spanning climatology, atmospheric chemistry, seismology, and macro-energy were evaluated jointly by Voie 3 (`v7.5.0`) and Voie 1.1 (`v6.6.0`) (**Figure 4**):

| External Institutional Series | $n$ | Voie 3 Detector & $T_0$ | Surrogate ($p$) | Voie 3 Grade | $T_{\log}$ ($z$) | Voie 1.1 `L7b` | `H0_UnionFind` |
|---|---:|---|---|---|---:|---|---:|
| NOAA Mauna Loa CO2 (1958–2026) | 824 | `level_shift` (`2016.1`) | `arima_1_1_0` (`0.995`) | **D** | `-4.72` (`-31.84`) | `REJETE_NUL` | `1.397` |
| NASA GISTEMP v4 Temp [@lenssen2019] (1880–2025) | 146 | `level_shift` (`2001.0`) | `ar1` (`0.010`) | **C** | `-2.38` (`-4.95`) | `MODERE_EXPLOR.` | `1.948` |
| NOAA Global CH4 (1983–2026) | 518 | `level_shift` (`2021.7`) | `arima_1_1_0` (`0.846`) | **D** | `-4.70` (`-16.81`) | `REJETE_NUL` | `0.977` |
| USGS Global Earthquakes $M \ge 6.0$ (2000–2025) | 312 | `level_shift` (`2022.5`) | `ar1` (`0.975`) | **D** | `+0.02` (`+0.20`) | `REJETE_NUL` | `1.540` |
| OWID World CO2 / Capita (1850–2025) | 176 | `volatility_shift` (`1957.0`) | `vol_ar1` (`0.005`) | **C** | `-3.50` (`-9.22`) | `FRAGILE` | `1.586` |

Rather than hallucinating discrete step changes on continuous climate ramps (CO2, CH4, GISTEMP) or stationary Poisson seismicity (USGS $M \ge 6.0$, where calibrated $T_{\log} = +0.02$ confirms white-noise-like complexity), `UNIVERSAL_LOG v7.5.0` rejects secular artifacts cleanly while pinpointing post-WWII relative-volatility stabilization (`1957.0`) on world per-capita CO2 emissions.

![Multi-Domain External Unseen Case Studies Evaluated by Voie 3 v7.5.0 and Voie 1.1 v6.6.0.](figures/fig4_real_case_studies.png)

# Software Availability, Testing, and Non-Claims

`UNIVERSAL_LOG v7.5.0` is distributed under the MIT License at `https://github.com/FindPrint/2026-11-28` (interactive showcase: `https://findprint.github.io/2026-11-28/`, Release `v7.5.0` with standalone `.py` and `.ipynb` monoliths). Continuous integration executes 37 `pytest` tests, 20 built-in `--self-test` regression checks, `--describe-limits`, monolith/whitepaper drift checks, synthetic integration tests, `flake8` linting, and package build validation across Python 3.10–3.12.

**Explicit Scientific Non-Claims:** `UNIVERSAL_LOG` is strictly a threshold-detection and falsification instrument. It does not establish causal mechanisms, medical diagnoses, or financial forecasts; every detected threshold—including Grade A—requires independent domain replication prior to operational decisions.

# References
