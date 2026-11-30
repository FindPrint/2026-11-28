# Paired Before/After Comparison: `UNIVERSAL_LOG v7.9.2` vs `v7.9.3` (910 Trajectories + 90 Audit Trials)

- **Source snapshots:** `stage5_v792.json` (`v7.9.2`) vs `stage6_v793.json` (`v7.9.3`, hardened `detect_multi_regime()`: physical-axis `_local_linear_at_cut` + competing span `H0_quad` + pipeline-matched `vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1` raw-to-volatility surrogates when `volatility_shift` is selected).
- **Single-channel / Multivariate guarantees:** Zero regression (`0/430` univariate diffs, `0/240` multivariate diffs, `0/90` audit diffs).

## 1. Aggregate Scorecard

| Suite | Metric | `v7.9.2` | `v7.9.3` | Delta | Individual Diffs |
|---|---|---:|---:|---:|---:|
| Univariate Nulls (210) | Grade A/B (FPR) | `3/210` | `3/210` | `0` | `0` |
| Univariate Signals (220) | Grade A/B (TPR) | `127/220` | `127/220` | `0` | `0` |
| Multi-Regime Nulls (160) | `>= 1` break FP | `6/160` | `5/160` | `-1` | `1` (`mr::random_walk::13`: `2 -> 0`) |
| Multi-Regime Nulls (160) | `>= 2` breaks FP | `1/160` | `0/160` | `-1` | `1` (`0.0%` multi-break FPR) |
| Multi-Regime Signals (80) | Exact-`k` TP | `77/80` | `77/80` | `0` | `0` |
| Multivariate Nulls (180) | Confirmed FP | `6/180` | `6/180` | `0` | `0` |
| Multivariate Signals (60) | Confirmed TP | `60/60` | `60/60` | `0` | `0` |
| Audit 90 — Regular lines (30) | Grade A/B | `0/30` | `0/30` | `0` | `0` |
| Audit 90 — 4× Cadence-jump lines (30) | Grade A/B | `0/30` | `0/30` | `0` | `0` |
| Audit 90 — Smooth parabolas (30) | Grade A/B | `0/30` | `0/30` | `0` | `0` |
| Rename invariance probe | All 3 identical | `True` | `True` | `—` | `0` |

**Total individual trajectory flips across all 910 paired trajectories:** **`1 / 910`** (`mr::random_walk::13` false 2-break detection cleanly eliminated `2 -> 0`, reducing 160-null multi-break FPR from `0.6%` to **`0.0%`** and overall >=1-break FPR from `3.8%` to **`3.1%`**, with zero effect on true multi-regime signals).
