# Project Summary — UNIVERSAL_LOG (v7.4.0)

> **Vue globale & monolithe documentaire vivant :** voir [`LIVRE_BLANC.md`](LIVRE_BLANC.md) à la racine du dépôt (couvre les **3 Voies** dans [`tracks/`](tracks/), la théorie `T_log`, les benchmarks comparatifs et le journal vivant).

## Architectural & Scientific Upgrades (v7.3.2 / v7.3.3 → v7.4.0)

### v7.4.0 — Compound Grade D Hardening, ARIMA(1,1,0) Surrogate & Symmetrized Falsification

- **Compound Falsification Downgrade to Grade D (`falsification.py`):** Series failing the autocorrelated surrogate (`AR(1)` / `ARIMA(1,1,0)`) **together with** instability, walk-forward failure, white-noise non-specificity, or opposite split-half drift — as well as series combining multi-window instability (`< 0.60`) and opposite significant split halves — now downgrade to **Grade D** ("no evidence") instead of remaining in Grade C.
- **Integrated ARIMA(1,1,0) Surrogate Null (`falsification.py`):** When within-regime lag-1 autocorrelation $\phi_{\text{within}} \ge 0.75$ **and** first-difference persistence $\phi_{\Delta y} \ge 0.25$ (smooth momentum diffusion such as hourly atmospheric pressure), `ar1_surrogate_null` simulates matched integrated `ARIMA(1,1,0)` surrogates instead of rough white-innovation AR(1).
- **Symmetrized Falsification & Rename Invariance by Active Detector (`falsification.py`, `pipeline.py`):** `white_noise_null`, `shuffled_target_null`, `permuted_control_same_cut`, `split_half`, and `invariance_rename_test` now evaluate the **same active detector statistic** (`slope_break`, `detrended_jump`, `volatility_shift`, `deseasonalized_shift`, or `level_shift`), eliminating apples-to-oranges comparisons against `level_shift`.
- **Active-Series Monotonicity Diagnostic (P0.2, `falsification.py`):** Spearman $\rho$ is computed on the active transformed series (`deseasonalized_shift`, `volatility_shift`), catching smooth trends masked by seasonality (e.g., `real_arctic_seaice` drops honestly **A → B** with $\rho_{\text{active}} = -0.89$).
- **Lean L5 Dimension Contrast & Config Respect (`levels.py`, `pipeline.py`, `config.py`):** Default single-pass L5 contrast evaluates the **13 unique dimension estimators** directly (`apply_dimension_estimators`, still non-voting in `grade_evidence()`). Explicit user overrides on `UniversalConfig` are preserved in `analyze()`, alongside `UniversalConfig.from_mode()`.
- **CLI Limits, Monolith Parity & CI (`cli.py`, `tools/`, `.github/workflows/ci.yml`, `.gitignore`):** `--describe-limits` prints frozen `DEFAULT_ROUTING_GATES`, stubs, and non-claims; `build_monolith.py --check` / `build_notebook.py --check` verify package/monolith parity in CI; `.gitignore` anchored to `/demo_*.csv`.
- **Zero routing gates modified (`DEFAULT_ROUTING_GATES` frozen).**

---

## Pure Instrumental Benchmark: 19 Real Non-Synthetic Datasets (`fast`, v7.4.0)

*Domain context notes are kept strictly outside the instrumental metrics table.*

| Dataset | n | Detector | stat_kind | Threshold | *d* | m | p_screen | p_refined | p_adjusted | WF F1 | Stab | Grade | Time |
|---------|---|----------|-----------|-----------|-----|---|----------|-----------|------------|-------|------|-------|------|
| `real_nile_flow` | 100 | `level_shift` | `mean` | `1899.0` | `-2.96` | 4 | `0.0050` | `0.0015` | `0.0060` | `1.00` | `0.88` | **A** | `3.04s` |
| `real_uk_driver_deaths` | 192 | `level_shift` | `mean` | `1983.08` | `-2.20` | 5 | `0.0050` | `0.0005` | `0.0025` | `0.75` | `0.00` | **C** | `2.46s` |
| `real_airline_flights` | 144 | `deseasonalized_shift` | `deseasonalized_mean` | `1955.75` | `3.93` | 5 | `0.0050` | `0.0005` | `0.0025` | `1.00` | `0.95` | **B** | `2.31s` |
| `real_sunspots` | 289 | `level_shift` | `mean` | `1795.0` | `-1.60` | 5 | `0.0050` | `0.0005` | `0.0025` | `0.25` | `0.03` | **D** | `2.61s` |
| `real_dowjones` | 649 | `level_shift` | `mean` | `1954.92` | `4.02` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.83` | **C** | `7.29s` |
| `real_arctic_seaice` | 480 | `deseasonalized_shift` | `deseasonalized_mean` | `2005.0` | `-1.99` | 5 | `0.0050` | `0.0005` | `0.0025` | `1.00` | `1.00` | **B** | `3.19s` |
| `real_arctic_seaice_sep` | 40 | `level_shift` | `mean` | `2007.0` | `-2.78` | 4 | `0.0149` | `0.0060` | `0.0240` | `1.00` | `0.87` | **C** | `1.83s` |
| `real_healthexp_us_jp` | 51 | `level_shift` | `mean` | `1996.0` | `4.19` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.55` | **D** | `2.46s` |
| `real_cancer_breast` | 569 | `slope_break` | `slope_per_step` | `14.76` | `1.10` | 4 | `0.0050` | `0.0005` | `0.0020` | `0.75` | `0.49` | **C** | `4.93s` |
| `real_cancer_melanoma` | 205 | `level_shift` | `mean` | `1510.0` | `-1.04` | 4 | `0.0448` | `0.0625` | `0.1874` | `1.00` | `0.93` | **D** | `2.46s` |
| `real_molecule_esol` | 564 | `level_shift` | `mean` | `314.52` | `-0.76` | 4 | `0.0299` | `0.0090` | `0.0360` | `1.00` | `0.45` | **C** | `2.44s` |
| `real_plant_treering` | 600 | `level_shift` | `mean` | `1652.0` | `-0.91` | 4 | `0.0050` | `0.0005` | `0.0020` | `0.00` | `0.78` | **C** | `1.80s` |
| `real_fungi_yeast` | 742 | `level_shift` | `mean` | `442.0` | `0.41` | 4 | `0.5174` | — | `1.0000` | `0.00` | `0.72` | **D** | `1.17s` |
| `real_animal_lynx` | 114 | `deseasonalized_shift` | `deseasonalized_mean` | `1850.0` | `1.87` | 5 | `0.0149` | `0.0040` | `0.0200` | `0.25` | `0.16` | **D** | `1.85s` |
| `real_animal_beaver` | 100 | `level_shift` | `mean` | `38.0` | `5.10` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.95` | **C** | `2.74s` |
| `real_ecology_lakehuron` | 98 | `level_shift` | `mean` | `1890.0` | `-3.32` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.55` | **D** | `2.39s` |
| `real_ecology_airquality` | 111 | `level_shift` | `mean` | `129.0` | `-2.93` | 4 | `0.0050` | `0.0005` | `0.0020` | `0.50` | `0.03` | **C** | `2.44s` |
| `real_tools_cpu_transistors` | 90 | `level_shift` | `mean` | `2002.88` | `3.44` | 4 | `0.0050` | `0.0010` | `0.0040` | `0.75` | `0.91` | **C** | `2.15s` |
| `real_gpu_sgemm_kernel` | 504 | `volatility_shift` | `volatility_deviation_mean` | `212.0` | `0.72` | 4 | `0.0050` | `0.0005` | `0.0020` | `1.00` | `0.99` | **A** | `4.38s` |

**v7.4.0 Grade Distribution:** **A=2, B=2, C=9, D=6** (from v7.3.2's `A=3, B=1, C=11, D=4`: `real_arctic_seaice` A→B via active-series Spearman P0.2; `real_healthexp_us_jp` and `real_ecology_lakehuron` C→D under compound falsification failure; zero routing gates adjusted).

---

## Frozen Gate Sensitivity Ablation (±10% / ±20% across 28 seen datasets = 1,456 evaluations, v7.4.0)

Full table: `results/ablation/gate_ablation_summary.csv`.
- **42 / 52 perturbations** caused **zero switches, zero threshold shifts, and zero grade changes**.
- **Zero grade rises (`n_grade_rose = 0`) across all 52 perturbations.**
- **Observed sensitive boundaries (reported verbatim without post-hoc re-tuning):**
  - `slope_min_abs_rho` (-20%): `demo_step` A→C, `medical_biomarker` A→C; (-10%): `medical_biomarker` A→C; (+20%): `trend_break` `slope_break(C)→level_shift(C)` and `real_cancer_breast` `slope_break(C)→level_shift(C)` (grade unchanged).
  - `slope_max_phi_within` (+20%): `demo_logistic` `level_shift(C)→slope_break(C)` (same grade C).
  - `vol_min_phi_raw` (+10%/+20%): `real_gpu_sgemm_kernel` `volatility_shift(A)→level_shift(C)`.
  - `vol_max_abs_phi_dy` (-10%/-20%): `real_gpu_sgemm_kernel` `volatility_shift(A)→level_shift(C)`.
  - `deseas_min_dom_frac` (+10%/+20%): `real_animal_lynx` `deseasonalized_shift(D)→level_shift(D)`.

---

## Blind Pre-Committed SHA-256 Holdout v7.4.0 (6 Fresh Unseen Series, Evaluated Once)

Frozen `v7.4.0` core code & CSV hashes committed in `datasets_holdout_v740/HOLDOUT_MANIFEST.sha256` before any evaluation (`results/holdout_v740/holdout_blind_results.csv`). Code freeze integrity: **VERIFIED** (7/7 core files match).

| Holdout Dataset | Type | n | Detector | Surrogate | Threshold | *d* | p_adjusted | WF F1 | Stab | Grade |
|-----------------|------|---|----------|-----------|-----------|-----|------------|-------|------|-------|
| `holdout_v740_south_atlantic_pressure` | **NEG-CTRL** | 336 | `level_shift` | `arima_1_1_0` | `174.0` | `-4.27` | `0.0020` | `0.75` | `0.67` | **D** |
| `holdout_v740_indian_ocean_temp` | **NEG-CTRL** | 336 | `level_shift` | `ar1` | `85.0` | `-3.73` | `0.0020` | `0.50` | `0.06` | **D** |
| `holdout_v740_brain_net2_rh` | **NEG-CTRL** | 920 | `level_shift` | `ar1` | `112.0` | `0.43` | `0.7910` | `0.00` | `0.00` | **D** |
| `holdout_v740_tokyo_solar_2021` | TEST | 365 | `level_shift` | `ar1` | `224.0` | `-1.24` | `0.0060` | `0.75` | `0.00` | **D** |
| `holdout_v740_nairobi_rain_2021` | TEST | 365 | `level_shift` | `ar1` | `133.0` | `-1.33` | `0.0020` | `0.50` | `0.87` | **C** |
| `holdout_v740_usgs_eq_m45_2022` | TEST | 365 | `level_shift` | `ar1` | `110.0` | `-1.17` | `0.0020` | `0.50` | `0.91` | **A** |

**Negative control evaluation:** **3 / 3 negative controls rejected to Grade D** (hourly South Atlantic sea-level pressure caught by `ARIMA(1,1,0)` with `p = 0.811` + opposite split-half; hourly Indian Ocean temperature caught by `AR(1)` + instability; cortical BOLD rejected by `p_adj = 0.791`).

*(Prior archived single-look holdouts remain preserved unmodified under `datasets_holdout_v731/` & `results/holdout_v731/`, and `datasets_holdout_v732/` & `results/holdout_v732/`, where negative controls had previously revealed the partial-failure Grade C gaps fixed in v7.4.0.)*

---

## Verified Empirical `predict_universal()` Check (v7.4.0)

`predict_universal()` remains behind `--complexity-diagnostics` (`run_complexity_diagnostics=True`). All 4 empirical cohorts return **`status = refused`** (`motifs = 0`):

- **`fmri_14_subjects` (14 subjects, `n=76`, exploratory L7 enabled):** `status = refused` (13 Grade D, 1 Grade C).
- **`occupancy_light_without_exploratory_flag` (7 days, default `analyze()`):** `status = refused` (grades `6 C, 1 B`).
- **`occupancy_temperature` (7 days, exploratory L7 enabled):** `status = refused` (grades `5 C, 2 D`).
- **`occupancy_light` (7 days, exploratory L7 enabled):** `status = refused` (grades `6 C, 1 B`).

---

## Verified Test, Monolith & Coverage Summary (v7.4.0)

- `flake8` (E9/F63/F7/F82): **0** critical errors
- `pytest -v --cov=universal_log`: **33/33 passed** in `245.89s`, **90% coverage** (`2936` statements, `285` missed)
- `--self-test` (package & monolith `UNIVERSAL_LOG_v7.4.0_universal.py`): **20/20 ALL PASSED**
- `--describe-limits` (package & monolith): **exit 0**
- `build_monolith.py --check` & `build_notebook.py --check`: **OK** (zero drift)
- `tests/run_tests.py` (9 synthetic datasets, `fast`): **9/9 passed** in `44.67s` (`4 A, 3 C, 2 D` — `sensor_temperature` downgraded C→D after matched `detrended_jump` white-noise null)
- `notebooks/exploration.ipynb`: executed cleanly (**0 errors**)
