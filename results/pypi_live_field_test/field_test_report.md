# Live PyPI Field Test — `universal-log-ts==7.6.0` on 7 Unseen Multi-Domain External Datasets

- **Generated (UTC):** `2026-11-28T22:21:34.890056+00:00`
- **Installed Package:** `universal-log-ts==7.6.0` (imported from `C:\Users\citys\.gemini\antigravity\brain\34cacfcd-b7c2-44d6-bb26-7e5079e15965\scratch\pypi-site-packages\universal_log\__init__.py`)
- **Mode / Seed:** `fast` / `42` · **Zero local repo imports**
- **Grade Distribution:** `A=0, B=0, C=2, D=5`

| Domain | Dataset (Unseen Live Feed) | $n$ | Span | Detector & $T_0$ | Cohen's $d$ | $p_{\text{adj}}$ | Surrogate ($p$) | Stability | Grade |
|---|---|---:|---|---|---:|---:|---|---:|---|
| Finance | US Federal Funds Effective Rate (FRED FEDFUNDS, monthly 2000–2026) | 322 | 2000.0–2026.8 | `level_shift` @ `2022.792` | `+7.01` | `0.0025` | `arima_1_1_0` (`0.0199`) | `0.00` | **D** |
| Finance | CBOE Equity Volatility Index VIX (FRED VIXCLS, monthly mean 1990–2026) | 443 | 1990.0–2026.9 | `level_shift` @ `1996.958` | `+3.03` | `0.0025` | `ar1` (`0.9353`) | `0.04` | **D** |
| Industry / Macro | US Industrial Production Index (FRED INDPRO, monthly 1990–2026) | 442 | 1990.0–2026.8 | `level_shift` @ `2004.958` | `+4.27` | `0.0020` | `ar1` (`0.5572`) | `0.57` | **D** |
| Industry / Macro | US Unemployment Rate (FRED UNRATE, monthly 1990–2026) | 441 | 1990.0–2026.8 | `level_shift` @ `2008.958` | `+6.75` | `0.0020` | `ar1` (`0.005`) | `0.63` | **C** |
| Climate | NOAA Atlantic Multidecadal Oscillation Index (PSL AMO, monthly 1950–2023) | 877 | 1950.0–2023.0 | `level_shift` @ `1970.458` | `-2.10` | `0.0020` | `ar1` (`0.9851`) | `0.09` | **D** |
| Climate | NOAA Oceanic Nino Index ENSO (PSL ONI, monthly 1950–2026) | 921 | 1950.0–2026.7 | `level_shift` @ `2012.792` | `+0.92` | `0.0020` | `arima_1_1_0` (`1.0`) | `0.55` | **D** |
| Biology / Public Health | Global Life Expectancy at Birth (OWID World, annual 1950–2023) | 81 | 1770.0–2023.0 | `volatility_shift` @ `1977.0` | `-0.88` | `0.0030` | `vol_arima_0_1_0` (`0.1592`) | `0.81` | **C** |

## Key Diagnostic Notes

- **fin_fred_fedfunds_2000 (`Grade D` — no evidence — do not announce a threshold):** Monetary policy regimes (2008 ZIRP, 2022–2023 rapid rate hikes). *Grading reasons:* multi-window stability=0.00 < 0.6; split-half produced opposite significant effects — non-stationary drift suspected; compound falsification failure (autocorrelated/wandering non-stationary drift) — downgraded to Grade D.
- **fin_fred_vix_monthly (`Grade D` — no evidence — do not announce a threshold):** Market stress clustering & volatility regime shifts (2008 GFC, 2020 COVID). *Grading reasons:* multi-window stability=0.04 < 0.6; AR1 surrogate null failed (level_shift, phi=0.98, p_ar1=0.935 > 0.05) — break may be autocorrelation/random-walk artifact; compound falsification failure (autocorrelated/wandering non-stationary drift) — downgraded to Grade D.
- **ind_fred_indpro_1990 (`Grade D` — no evidence — do not announce a threshold):** Integrated secular industrial growth + 2008 GFC & 2020 COVID dips. *Grading reasons:* multi-window stability=0.57 < 0.6; AR1 surrogate null failed (level_shift, phi=0.99, p_ar1=0.557 > 0.05) — break may be autocorrelation/random-walk artifact; strong monotonic trend Spearman rho=0.88 (detector=level_shift) — break threshold may reflect smooth trend rather than discrete shift; compound falsification failure (autocorrelated/wandering non-stationary drift) — downgraded to Grade D.
- **ind_fred_unrate_1990 (`Grade C` — weak evidence — do not base decisions on this threshold):** Cyclical labor market waves + abrupt 2008 & April 2020 shocks. *Grading reasons:* walk-forward F1=0.25 < 0.5; split-half produced opposite significant effects — non-stationary drift suspected.
- **clim_noaa_amo_monthly (`Grade D` — no evidence — do not announce a threshold):** Known ~1995 North Atlantic multidecadal warm-phase regime shift. *Grading reasons:* multi-window stability=0.09 < 0.6; AR1 surrogate null failed (level_shift, phi=0.98, p_ar1=0.985 > 0.05) — break may be autocorrelation/random-walk artifact; split-half produced opposite significant effects — non-stationary drift suspected; compound falsification failure (autocorrelated/wandering non-stationary drift) — downgraded to Grade D.
- **clim_noaa_oni_monthly (`Grade D` — no evidence — do not announce a threshold):** Quasi-periodic oscillatory ENSO control (expected non-permanent break). *Grading reasons:* multi-window stability=0.55 < 0.6; walk-forward F1=0.00 < 0.5; ARIMA_1_1_0 surrogate null failed (level_shift, phi=0.78, p_ar1=1.000 > 0.05) — break may be autocorrelation/random-walk artifact; compound falsification failure (autocorrelated/wandering non-stationary drift) — downgraded to Grade D.
- **bio_owid_life_expectancy (`Grade C` — weak evidence — do not base decisions on this threshold):** Smooth biological/demographic trend + 2020–2021 pandemic dip. *Grading reasons:* shuffled-target null produced comparable |d|; VOL_ARIMA_0_1_0 surrogate null failed (volatility_shift, phi=1.00, p_ar1=0.159 > 0.05) — break may be autocorrelation/random-walk artifact.

## Provenance (SHA-256 of Downloaded CSV Snapshots)

- `fin_fred_fedfunds_2000.csv`: `bd9a29a76d009b70376200fd53a487219898d6a3a2d8375671941efa6243bdad` ([source](https://fred.stlouisfed.org/graph/fredgraph.csv?id=FEDFUNDS))
- `fin_fred_vix_monthly.csv`: `eab704bf838ad52e6c4b026ccccabaf7e3c1deeb97457cf3bd42b32bda244101` ([source](https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS))
- `ind_fred_indpro_1990.csv`: `a6f8c8517a953f83347ca75dc6fc1e671d74db619bd16046248559a753e0f1e9` ([source](https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO))
- `ind_fred_unrate_1990.csv`: `5935ca46e0d7047c11d2340c63a59bea6ff609351afaa7493f02e4091618c9e6` ([source](https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE))
- `clim_noaa_amo_monthly.csv`: `8afc054e1a920453b55a717ee4d035c995412feb13c5b98d339c633a0b3313c6` ([source](https://psl.noaa.gov/data/correlation/amon.us.data))
- `clim_noaa_oni_monthly.csv`: `f51132f90b8c457265c581dbff69a04392e84b894788662a0eb35839d1b4d876` ([source](https://psl.noaa.gov/data/correlation/oni.data))
- `bio_owid_life_expectancy.csv`: `e4fa0b3730a23b2b38f29f4c5a4029933d20e0febdc10d11247195a28eaf79e8` ([source](https://ourworldindata.org/grapher/life-expectancy.csv?v=1&csvType=full&useColumnShortNames=true))
