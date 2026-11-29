# Comparaison Avant / Après : `v7.9.0` (`stage3_v790`) → `v7.9.1` (`stage4_v791`)

- **Portée :** 910 trajectoires appariées (430 univariées + 240 multi-régimes + 240 multivariées) + 90 essais de régression d'audit + sonde de renommage CSV.
- **Modification méthodologique isolée :** sélection causale par préfixe du détecteur et de la fenêtre dans `walk_forward()` + gel pré-holdout des limites et paires candidates `L7`.

## 1. Synthèse globale

| Volet | `v7.9.0` | `v7.9.1` | Δ |
|---|---|---|---|
| Uni Nuls A/B (210) | `3/210` | `3/210` | +0 |
| Uni Signaux A/B (220) | `129/220` | `127/220` | -2 |
| MR Nuls ≥1 / ≥2 (160) | `6/160` / `1/160` | `6/160` / `1/160` | +0 |
| MR Exact-k (80) | `77/80` | `77/80` | +0 |
| MV Nuls / Signaux (180 / 60) | `6/180` / `60/60` | `6/180` / `60/60` | +0 |
| Audit 90 (régulière / cadence / parabole) | `0/30` / `0/30` / `0/30` | `0/30` / `0/30` / `0/30` | +0 |
| Invariance renommage CSV | `PASS` | `PASS` | = |

## 2. Par famille univariée (430 trajectoires)

| Famille | Groupe | N | `v7.9.0` A/B | `v7.9.1` A/B | Δ A/B | `A/B → C/D` | `C/D → A/B` | Lettres changées |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `null_white` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `null_ar1_050` | `NULL` | 30 | 1 (3.3%) | 1 (3.3%) | +0 | 0 | 0 | 0 |
| `null_ar1_085` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `null_ar1_095` | `NULL` | 30 | 1 (3.3%) | 1 (3.3%) | +0 | 0 | 0 | 1 |
| `null_rw_arima010` | `NULL` | 30 | 1 (3.3%) | 1 (3.3%) | +0 | 0 | 0 | 3 |
| `null_arima110` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `null_pure_sine` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr05` | `POWER_SNR` | 20 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr10` | `POWER_SNR` | 20 | 1 (5.0%) | 1 (5.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr15` | `POWER_SNR` | 20 | 9 (45.0%) | 9 (45.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr20` | `POWER_SNR` | 20 | 18 (90.0%) | 18 (90.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr30` | `POWER_SNR` | 20 | 20 (100.0%) | 20 (100.0%) | +0 | 0 | 0 | 0 |
| `power_step_n080` | `POWER_N` | 20 | 6 (30.0%) | 6 (30.0%) | +0 | 0 | 0 | 0 |
| `power_step_n120` | `POWER_N` | 20 | 10 (50.0%) | 10 (50.0%) | +0 | 0 | 0 | 0 |
| `power_step_n400` | `POWER_N` | 20 | 20 (100.0%) | 20 (100.0%) | +0 | 0 | 0 | 0 |
| `power_seasonal_step` | `POWER_CHAN` | 20 | 19 (95.0%) | 19 (95.0%) | +0 | 0 | 0 | 0 |
| `power_vol_jump` | `POWER_CHAN` | 20 | 6 (30.0%) | 4 (20.0%) | -2 | 2 | 0 | 2 |
| `power_slope_break` | `POWER_CHAN` | 20 | 20 (100.0%) | 20 (100.0%) | +0 | 0 | 0 | 0 |

## 3. Détail des bascules binaires `A/B ↔ C/D` (2 total)

| Trajectoire | Groupe | `v7.9.0` | `v7.9.1` |
|---|---|---|---|
| `uni::power_vol_jump::4` | `POWER_CHAN` | `A (volatility_shift)` | `C (volatility_shift)` |
| `uni::power_vol_jump::14` | `POWER_CHAN` | `A (volatility_shift)` | `C (volatility_shift)` |

## 4. Changements intra-bande `C ↔ D` ou `A ↔ B` (4 total)

| Trajectoire | Groupe | `v7.9.0` | `v7.9.1` |
|---|---|---|---|
| `uni::null_ar1_095::25` | `NULL` | `D (volatility_shift)` | `C (volatility_shift)` |
| `uni::null_rw_arima010::5` | `NULL` | `D (volatility_shift)` | `C (volatility_shift)` |
| `uni::null_rw_arima010::7` | `NULL` | `D (volatility_shift)` | `C (volatility_shift)` |
| `uni::null_rw_arima010::21` | `NULL` | `D (volatility_shift)` | `C (volatility_shift)` |
