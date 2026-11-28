# Project Summary — UNIVERSAL_LOG (v7.6.0)

> **Vue globale & monolithe documentaire vivant :** voir [`LIVRE_BLANC.md`](LIVRE_BLANC.md) à la racine du dépôt (couvre les **3 Voies + Voie 1.1** dans [`tracks/`](tracks/), la théorie `T_log`, le benchmark SOTA 0 % FPR, la réplication aveugle `H0_UnionFind` IAAFT, la vitrine NOAA Mauna Loa CO2 et le journal vivant).

## Architectural & Scientific Upgrades (v7.4.0 → v7.5.0)

### v7.6.0 — Kendall/Marriott–Pope Bias Correction, 1.4% Monte Carlo Null FPR, 6th Holdout (4/4 Strict D), PDAC Audit & Preprint PDF

- **Kendall / Marriott–Pope Finite-Sample Bias Correction (`falsification.py`):** Corrects the $-(1+3\phi)/m$ downward bias of in-sample within-regime $\hat{\phi}$ and adds a global unit-root guard on `volatility_shift` (`ZERO` changes to `DEFAULT_ROUTING_GATES`).
- **Monte Carlo Calibration (`430` trajectories, `results/mc_calibration/`):** Aggregate null FPR cut in half from `2.9%` to **`1.4%` (`3/210`, Wilson 95% CI `[0.5%, 4.1%]`)** with **all 7 null regimes strictly `< 5%`** (pure random walk `10.0% → 3.3%`, AR(1) `0.95`: `6.7% → 3.3%`) vs `37.6%–67.1%` for PELT/Pettitt/CUSUM/Sup-F, with zero loss of power on steps (`95%`), seasonal steps (`95%`), and slope breaks (`100%`).
- **6th SHA-256 Blind Holdout (`datasets_holdout_v760/`, 7/7 frozen core verified):** **`4/4` (100%) negative controls rejected strictly to Grade D** (Norwegian Sea pressure, Tasman Sea temp via `vol_arima_0_1_0`, cortical BOLD net4, finite-sample random walk `n=200`), bringing cumulative out-of-sample negative-control false A/B rate to **`0/15`** across 5 holdout generations.
- **Read-Only PDAC & HP35 Cross-Audit (`results/pdac_v760_audit/`, 10 series):** `2/2` paired null controls and `5/5` legacy local `KRAS`/`MTAP` threshold scans rejected to Grade D (`p_adj = 0.69–1.00`); `ESTIMATE ImmuneScore → CD8A` highlighted as `ROBUSTE` by Voie 1.1 (`p_adj = 0.102`, Grade D under Holm); `HP35 Native Q` at Grade C.
- **Publication & Packaging:** Preprint PDF (`paper/UNIVERSAL_LOG_v7.6.0_preprint.pdf`), `CITATION.cff`, `.zenodo.json`, `.gitattributes` (Python Linguist classification), PyPI `.whl`/`.tar.gz` verified by `twine check PASSED`, and live GitHub Pages showcase (`https://findprint.github.io/2026-11-28/`).

### v7.5.0 — 0% SOTA FPR via Pipeline-Matched Volatility Surrogate & Autonomous H0 Persistent Homology

- **Pipeline-Matched Raw-to-Volatility Surrogate (`falsification.py`):** When `detector == "volatility_shift"`, `ar1_surrogate_null()` now simulates a matched raw stochastic process (`vol_arima_0_1_0` pure random walk when $\phi_{\text{within}} \ge 0.90, |\phi_{\Delta y}| < 0.25$; `vol_arima_1_1_0` when $\phi_{\text{within}} \ge 0.75, \phi_{\Delta y} \ge 0.25$; else `vol_ar1`) and passes each surrogate through `_volatility_deviation_series()` before scanning. This eliminates the single `v7.4.0` SOTA false positive (`syn_random_walk` Grade A → C, reaching **`0/10 = 0.0%` SOTA FPR**) while preserving `real_gpu_sgemm_kernel` at **Grade A (`T0 = 212.0`)**.
- **Autonomous `H0_UnionFind` Fallback in `PersistentHomology` (`estimators.py`):** Zero-dependency 0D persistent-homology scaling dimension (`est_h0_union_find`, `is_dim=False`, non-voting) replaces `NaN` whenever optional `ripser` is not installed, leaving only 1 permanent stub (`Danco`). Independently evaluated on 26 unseen series against full-spectrum IAAFT surrogates (`results/h0_replication/`): **`0/13 (0.0%)` FPR**, `3/13 (23.1%)` TPR on strongly folding nonlinear attractors (Hénon, Tent, Van der Pol).
- **Zero routing gates modified (`DEFAULT_ROUTING_GATES` completely frozen).**

### Prior v7.4.0 Foundation Retained

- Compound falsification downgrade to Grade D, integrated `ARIMA(1,1,0)` surrogate for smooth momentum diffusion, symmetrized falsification & rename invariance by active detector, active-series Spearman monotonicity diagnostic (P0.2), lean 13-dimension single-pass L5 contrast, `--describe-limits`, and CI parity checks.

---

## Pure Instrumental Benchmark: 19 Real Non-Synthetic Datasets (`fast`, v7.5.0)

*Identical grade distribution to `v7.4.0`: **A=2, B=2, C=9, D=6** (zero regressions on real signals).*

| Dataset | n | Detector | stat_kind | Threshold | *d* | m | p_screen | p_refined | p_adjusted | WF F1 | Stab | Grade | Time |
|---------|---|----------|-----------|-----------|-----|---|----------|-----------|------------|-------|------|-------|------|
| `real_nile_flow` | 100 | `level_shift` | `mean` | `1899.0` | `-2.96` | 4 | `0.0050` | `0.0015` | `0.0060` | `1.00` | `0.88` | **A** | `3.02s` |
| `real_uk_driver_deaths` | 192 | `level_shift` | `mean` | `1983.08` | `-2.20` | 5 | `0.0050` | `0.0005` | `0.0025` | `0.75` | `0.00` | **C** | `3.03s` |
| `real_airline_flights` | 144 | `deseasonalized_shift` | `deseasonalized_mean` | `1955.75` | `3.93` | 5 | `0.0050` | `0.0005` | `0.0025` | `1.00` | `0.95` | **B** | `3.13s` |
| `real_sunspots` | 289 | `level_shift` | `mean` | `1795.0` | `-1.60` | 5 | `0.0050` | `0.0005` | `0.0025` | `0.25` | `0.03` | **D** | `3.44s` |
| `real_dowjones` | 649 | `level_shift` | `mean` | `1954.92` | `4.02` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.83` | **C** | `9.34s` |
| `real_arctic_seaice` | 480 | `deseasonalized_shift` | `deseasonalized_mean` | `2005.0` | `-1.99` | 5 | `0.0050` | `0.0005` | `0.0025` | `1.00` | `1.00` | **B** | `3.17s` |
| `real_arctic_seaice_sep` | 40 | `level_shift` | `mean` | `2007.0` | `-2.78` | 4 | `0.0149` | `0.0060` | `0.0240` | `1.00` | `0.87` | **C** | `1.39s` |
| `real_healthexp_us_jp` | 51 | `level_shift` | `mean` | `1996.0` | `4.19` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.55` | **D** | `2.81s` |
| `real_cancer_breast` | 569 | `slope_break` | `slope_per_step` | `14.76` | `1.10` | 4 | `0.0050` | `0.0005` | `0.0020` | `0.75` | `0.49` | **C** | `5.43s` |
| `real_cancer_melanoma` | 205 | `level_shift` | `mean` | `1510.0` | `-1.04` | 4 | `0.0448` | `0.0625` | `0.1874` | `1.00` | `0.93` | **D** | `2.39s` |
| `real_molecule_esol` | 564 | `level_shift` | `mean` | `314.52` | `-0.76` | 4 | `0.0299` | `0.0090` | `0.0360` | `1.00` | `0.45` | **C** | `3.23s` |
| `real_plant_treering` | 600 | `level_shift` | `mean` | `1652.0` | `-0.91` | 4 | `0.0050` | `0.0005` | `0.0020` | `0.00` | `0.78` | **C** | `2.34s` |
| `real_fungi_yeast` | 742 | `level_shift` | `mean` | `442.0` | `0.41` | 4 | `0.5174` | — | `1.0000` | `0.00` | `0.72` | **D** | `2.11s` |
| `real_animal_lynx` | 114 | `deseasonalized_shift` | `deseasonalized_mean` | `1850.0` | `1.87` | 5 | `0.0149` | `0.0040` | `0.0200` | `0.25` | `0.16` | **D** | `2.35s` |
| `real_animal_beaver` | 100 | `level_shift` | `mean` | `38.0` | `5.10` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.95` | **C** | `3.07s` |
| `real_ecology_lakehuron` | 98 | `level_shift` | `mean` | `1890.0` | `-3.32` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.55` | **D** | `2.68s` |
| `real_ecology_airquality` | 111 | `level_shift` | `mean` | `129.0` | `-2.93` | 4 | `0.0050` | `0.0005` | `0.0020` | `0.50` | `0.03` | **C** | `2.80s` |
| `real_tools_cpu_transistors` | 90 | `level_shift` | `mean` | `2002.88` | `3.44` | 4 | `0.0050` | `0.0010` | `0.0040` | `0.75` | `0.91` | **C** | `2.42s` |
| `real_gpu_sgemm_kernel` | 504 | `volatility_shift` | `volatility_deviation_mean` | `212.0` | `0.72` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.99` | **A** | `5.11s` |

---

## External SOTA Benchmark Comparison (20 Series: 10 NEG-CTRL, 10 POSITIVE, v7.5.0)

Full report: `results/sota_benchmark/sota_comparison_report.md`.

| Method | False Positives (10 NEG-CTRL) | **FPR** | Detections (10 POSITIVE) | **TPR** |
|---|---:|---:|---:|---:|
| **`UNIVERSAL_LOG v7.5.0` (Grade A/B)** | **0 / 10** | **0.0%** | 6 / 10 *(+ 3 localized at Grade C)* | 60.0% |
| `ruptures` PELT-RBF (`3 log n`) | 4 / 10 | 40.0% | 8 / 10 | 80.0% |
| Pettitt rank test (`α = 0.05`) | 7 / 10 | 70.0% | 10 / 10 | 100.0% |
| CUSUM Brownian bridge (`α = 0.05`) | 7 / 10 | 70.0% | 10 / 10 | 100.0% |
| Andrews Sup-F / Bai–Perron (`α = 0.05`) | 7 / 10 | 70.0% | 10 / 10 | 100.0% |
| `ruptures` PELT-L2 (BIC) | 9 / 10 | 90.0% | 10 / 10 | 100.0% |

---

## Blind Pre-Committed SHA-256 Holdout v7.5.0 (7 Fresh Unseen Series, Evaluated Once)

Frozen `v7.5.0` core code & CSV hashes committed in `datasets_holdout_v750/HOLDOUT_MANIFEST.sha256` before any evaluation (`results/holdout_v750/holdout_blind_results.csv`). Code freeze integrity: **VERIFIED** (7/7 core files match).

| Holdout Dataset | Type | n | Detector | Surrogate | p_surrogate | Threshold | *d* | WF F1 | Stab | Grade |
|-----------------|------|---|----------|-----------|-------------|-----------|-----|-------|------|-------|
| `holdout_v750_pure_random_walk_s999` | **NEG-CTRL** | 300 | `volatility_shift` | `vol_arima_0_1_0` | `0.557` | `106.0` | `-0.64` | `0.00` | `1.00` | **D** |
| `holdout_v750_southern_ocean_temp` | **NEG-CTRL** | 336 | `volatility_shift` | `vol_arima_0_1_0` | `0.164` | `133.0` | `+0.66` | `0.25` | `0.51` | **D** |
| `holdout_v750_brain_net3_lh` | **NEG-CTRL** | 920 | `level_shift` | `ar1` | `0.995` | `815.0` | `+0.50` | `0.00` | `0.06` | **D** |
| `holdout_v750_north_pacific_pressure` | **NEG-CTRL** | 336 | `level_shift` | `arima_1_1_0` | `0.085` | `73.0` | `-6.27` | `0.75` | `0.73` | **C** |
| `holdout_v750_sydney_solar_2022` | TEST | 365 | `level_shift` | `ar1` | `0.005` | `298.0` | `+2.53` | `0.75` | `0.66` | **C** |
| `holdout_v750_lima_temp_2022` | TEST | 365 | `level_shift` | `ar1` | `0.692` | `323.0` | `+3.87` | `0.75` | `0.00` | **D** |
| `holdout_v750_usgs_eq_m45_2024` | TEST | 366 | `level_shift` | `ar1` | `0.612` | `93.0` | `+0.66` | `0.00` | `0.63` | **D** |

**Negative control evaluation:** **0 / 4 false Grade A/B** (`3 / 4` rejected directly to **Grade D**, including both `volatility_shift` traps caught by `vol_arima_0_1_0`; `1 / 4` honest partial-failure Grade C on North Pacific pressure where `arima_1_1_0` flags `p = 0.085 > 0.05` but stability/WF remained high).

---

## External Showcase: NOAA GML Mauna Loa Monthly CO2 (1958–2026, n=824)

Full outputs: `results/showcase_mauna_loa_co2/showcase_summary.json`.
- **Voie 3 (`v7.5.0`):** **Grade D** (`ARIMA(1,1,0) p = 0.995`, `stability = 0.00`, Spearman $\rho = +1.00$, compound falsification — correctly rejects secular continuous rise as non-discrete), `T_log = -4.72` (`z = -31.84`), `PersistentHomology (H0_UnionFind) = 1.397`.
- **Voie 1.1 (`v6.6.0`, `8.77s`):** `L7b = REJETE_NUL`, `regime = linear_autocorrelated`, `H0_UnionFind = 1.3974`, `csd_detected = true`.

---

## Verified Empirical `predict_universal()` Check (v7.5.0)

All 4 empirical cohorts return **`status = refused`** (`motifs = 0`):
- `fmri_14_subjects` (14 subjects): `13 D, 1 C` → `refused`
- `occupancy_light_without_exploratory_flag` (7 days): `6 C, 1 B` → `refused`
- `occupancy_temperature` (7 days): `5 C, 2 D` → `refused`
- `occupancy_light` (7 days): `6 C, 1 B` → `refused`

---

## Verified Test, Monolith & Lint Summary (v7.5.0)

- `flake8` (`E9,F63,F7,F82`): **0** critical errors
- `pytest -v`: **37/37 passed** in `262.85s` (incl. `test_volatility_shift_random_walk_surrogate_rejects_pure_rw` and `test_voie1_calibrated.py`)
- `--self-test` (package & monolith `UNIVERSAL_LOG_v7.5.0_universal.py`): **20/20 ALL PASSED**
- `--describe-limits` (package & monolith): **exit 0**
- `build_monolith.py --check`, `build_notebook.py --check`, `sync_whitepaper.py --check`: **OK** (zero drift)
- `tests/run_tests.py` (9 synthetic datasets, `fast`): **9/9 passed** in `58.37s` (`4 A, 2 C, 3 D` — `finance_stock` honestly C→D under `vol_arima_0_1_0` + WF)
- `tests/run_h0_replication_study.py` (26 unseen series vs Permutation / AR(1) / IAAFT): **0/13 (0.0%) IAAFT FPR**, `3/13 (23.1%)` IAAFT TPR in `12.09s`
