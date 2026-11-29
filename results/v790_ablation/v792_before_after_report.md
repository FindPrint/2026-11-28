# Paired Before/After Comparison: `UNIVERSAL_LOG v7.9.1` vs `v7.9.2` (910 Trajectories + 90 Audit Trials)

- **Source snapshots:** `stage4_v791.json` (`v7.9.1`) vs `stage5_v792.json` (`v7.9.2`, physical-axis `two_lines_x` in `within_regime_ar1()`)
- **Key mathematical guarantee:** On every regularly spaced series, per-side OLS detrending against physical `x` is affinely invariant and mathematically identical to row-index detrending.

## 1. Aggregate Scorecard

| Suite | Metric | `v7.9.1` | `v7.9.2` | Delta | Individual Diffs |
|---|---|---:|---:|---:|---:|
| Univariate Nulls (210) | Grade A/B (FPR) | `3/210` | `3/210` | `0` | `0` |
| Univariate Signals (220) | Grade A/B (TPR) | `127/220` | `127/220` | `0` | `0` |
| Multi-Regime Nulls (160) | >=1 break FP | `6/160` | `6/160` | `0` | `0` |
| Multi-Regime Signals (80) | Exact-k TP | `77/80` | `77/80` | `0` | `0` |
| Multivariate Nulls (180) | Confirmed FP | `6/180` | `6/180` | `0` | `0` |
| Multivariate Signals (60) | Confirmed TP | `60/60` | `60/60` | `0` | `0` |
| Audit 90 — Regular lines (30) | Grade A/B | `0/30` | `0/30` | `0` | `0` |
| Audit 90 — 4× Cadence-jump lines (30) | Grade A/B | `0/30` | `0/30` | `0` | `0` |
| Audit 90 — Smooth parabolas (30) | Grade A/B | `0/30` | `0/30` | `0` | `0` |
| Rename invariance probe | All 3 identical | `True` | `True` | `—` | `0` |

**Total individual trajectory flips across all 910 paired trajectories:** **`0 / 910`**.
