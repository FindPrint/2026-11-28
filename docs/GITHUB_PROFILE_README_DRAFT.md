# Zackary Drasse-Ménard (`FindPrint` / `ZivotPrint`)

> **Falsification-first statistical tooling for structural threshold detection, non-stationary time series, and open-data biomedical reproducibility.**

[![PyPI version](https://img.shields.io/pypi/v/universal-log-ts.svg)](https://pypi.org/project/universal-log-ts/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24637051.svg)](https://doi.org/10.5281/zenodo.24637051)
[![CI/CD Pipeline](https://github.com/FindPrint/2026-11-28/actions/workflows/ci.yml/badge.svg)](https://github.com/FindPrint/2026-11-28/actions/workflows/ci.yml)
[![Live Showcase](https://img.shields.io/badge/showcase-GitHub%20Pages-0b6e4f.svg)](https://findprint.github.io/2026-11-28/)

```bash
pip install universal-log-ts   # Python import: universal_log
```

---

## Flagship Active Repositories

| Project | Role | Status & Links |
|---|---|---|
| **[`UNIVERSAL_LOG` (`2026-11-28`)](https://github.com/FindPrint/2026-11-28)** | **Canonical statistical instrument (`v7.9.3`)** — Hardened `detect_multi_regime()` (`3.1%` null FPR `>=1` & **`0.0%` `>=2`** vs `45–87%` `ruptures`; physical-axis smooth-curve & `H0_quad` guard + pipeline-matched `vol_arima_0_1_0`/`vol_arima_1_1_0`/`vol_ar1` raw-to-volatility surrogates), physical-axis `two_lines_x` `within_regime_ar1()` (with IEEE-754 zero-residual safeguard), strictly past-only causal `walk_forward()` (fixed retained observations), pre-holdout L7 motif selection, P3 canonical `values_hash` + `B=100` nulls, physical-axis OLS `slope_break` + quadratic guard ($H_{0,\text{quad}}$), 5 structural channels, Holm–Bonferroni, Kendall/Marriott–Pope AR(1)/ARIMA/volatility surrogates, Cholesky multivariate surrogate (78.3% → 3.3% FPR), **0/51 false A/B across 12 post-v7.3.1 SHA-256 blind holdout cohorts**, 3 one-click Colab notebooks, autonomous `H0_UnionFind`, 3 analytical tracks + living whitepaper | [PyPI](https://pypi.org/project/universal-log-ts/) · [Zenodo DOI](https://doi.org/10.5281/zenodo.24637051) · [Live Showcase](https://findprint.github.io/2026-11-28/) · [Preprint PDF](https://github.com/FindPrint/2026-11-28/blob/main/paper/UNIVERSAL_LOG_v7.9.3_preprint.pdf) |
| **[`tlogNext-pdac-phase2`](https://github.com/FindPrint/tlogNext-pdac-phase2)** | Focused non-clinical PDAC open-data research (`KRAS Q4 → CEA` across TCGA-PAAD / GSE71729 / GSE62452, `MTAP/PRMT5`) | Active Phase 2 · Cross-audited with `v7.6.0` |
| **[`tlogNext-cancer-pdac`](https://github.com/FindPrint/tlogNext-cancer-pdac)** | Consolidated PDAC archive (merged `pancreatic-cancer-open-data-reproducibility` & `tlogNext-pipeline-actions`, `v6.2.1` runs, bilingual whitepaper) | Consolidated archive (`v6.2`) · 4-cohort immune replication (`v7.6.0`) |

---

## Complete Repository Map (4 Chronological Generations)

1. **Generation 1 — Genesis & Theoretical Foundations (`T_log`, Jun–Oct 2026):**
   [`BTC_Tlog`](https://github.com/FindPrint/BTC_Tlog) · [`TLOG`](https://github.com/FindPrint/TLOG) · [`T_log-`](https://github.com/FindPrint/T_log-) · [`Simulation-tlog`](https://github.com/FindPrint/Simulation-tlog) · [`Dissertation-`](https://github.com/FindPrint/Dissertation-) · [`Canvas`](https://github.com/FindPrint/Canvas)
2. **Generation 2 — `UNIVERSAL_LOG v6` Pipeline & Multi-Domain Audits (Oct–Nov 2026):**
   [`Code`](https://github.com/FindPrint/Code) · [`universal-log-research`](https://github.com/FindPrint/universal-log-research)
3. **Generation 3 — Open-Data Preclinical PDAC Research (Aug–Nov 2026):**
   [`tlogNext-pdac-phase2`](https://github.com/FindPrint/tlogNext-pdac-phase2) · [`tlogNext-cancer-pdac`](https://github.com/FindPrint/tlogNext-cancer-pdac) · [`pdac-systems-evidence-preclinical`](https://github.com/FindPrint/pdac-systems-evidence-preclinical) *(plus archived [`pancreatic-cancer-open-data-reproducibility`](https://github.com/FindPrint/pancreatic-cancer-open-data-reproducibility) & [`tlogNext-pipeline-actions`](https://github.com/FindPrint/tlogNext-pipeline-actions))*
4. **Generation 4 — Calibrated `UNIVERSAL_LOG v7.9.3` Instrument (Nov 2026):**
   [`2026-11-28`](https://github.com/FindPrint/2026-11-28) — **0% SOTA FPR**, **1.4% Monte Carlo null FPR** across 7 stochastic processes (`N=210`), **12 post-v7.3.1 pre-committed SHA-256 blind holdouts (`0/51` false A/B)**, external **Alan Turing Institute TCPD** benchmark (`32` human-annotated series: `0.974` Precision, `0.721` Mean F1 > PELT-RBF `0.701`, `0/2` zero-change FP), published on [PyPI (`universal-log-ts`)](https://pypi.org/project/universal-log-ts/) and archived on [Zenodo (`10.5281/zenodo.24702881` · Concept `10.5281/zenodo.24637051`)](https://doi.org/10.5281/zenodo.24702881), with 3 tracks unified under [`LIVRE_BLANC.md`](https://github.com/FindPrint/2026-11-28/blob/main/LIVRE_BLANC.md).

---

*Research & educational software only. Never commercialized; no clinical diagnostic or financial claims.*
