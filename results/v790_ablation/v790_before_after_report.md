# Tableau Avant / Après — Ablation Étape par Étape (`v7.8.1` → `v7.9.0`)

- **Stages comparés :** `stage0_v781 -> stage1_p3 -> stage2_axis -> stage3_v790`

## 1. Synthèse globale par étape (910 trajectoires + 90 essais d'audit + invariance renommage)

| Étape | Uni Nuls A/B (210) | Uni Signaux A/B (220) | MR Nuls ≥1 / ≥2 (160) | MR Exact-k (80) | MV Nuls (180) | MV Signaux (60) | Audit Cadence (30) | Audit Parabole (30) | Invariance CSV |
|---|---|---|---|---|---|---|---|---|---|
| `stage0_v781` | `3/210` | `112/220` | `6/160` / `1/160` | `77/80` | `6/180` | `60/60` | `30/30` | `10/30` | `FAIL (A vs C)` |
| `stage1_p3` | `3/210` | `129/220` | `6/160` / `1/160` | `77/80` | `6/180` | `60/60` | `30/30` | `10/30` | `PASS` |
| `stage2_axis` | `3/210` | `129/220` | `6/160` / `1/160` | `77/80` | `6/180` | `60/60` | `0/30` | `0/30` | `PASS` |
| `stage3_v790` | `3/210` | `129/220` | `6/160` / `1/160` | `77/80` | `6/180` | `60/60` | `0/30` | `0/30` | `PASS` |

## 2. Gains, pertes et bascules A/B ↔ C/D par famille univariée (430 trajectoires)

| Famille / Scénario | Groupe | N | `v7.8.1` A/B | `v7.9.0` A/B | Δ A/B | Bascules `A/B → C/D` | Bascules `C/D → A/B` | Lettres changées |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `null_white` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `null_ar1_050` | `NULL` | 30 | 1 (3.3%) | 1 (3.3%) | +0 | 0 | 0 | 0 |
| `null_ar1_085` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 1 |
| `null_ar1_095` | `NULL` | 30 | 1 (3.3%) | 1 (3.3%) | +0 | 0 | 0 | 0 |
| `null_rw_arima010` | `NULL` | 30 | 1 (3.3%) | 1 (3.3%) | +0 | 0 | 0 | 4 |
| `null_arima110` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 1 |
| `null_pure_sine` | `NULL` | 30 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr05` | `POWER_SNR` | 20 | 0 (0.0%) | 0 (0.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr10` | `POWER_SNR` | 20 | 1 (5.0%) | 1 (5.0%) | +0 | 0 | 0 | 0 |
| `power_step_snr15` | `POWER_SNR` | 20 | 5 (25.0%) | 9 (45.0%) | +4 | 1 | 5 | 7 |
| `power_step_snr20` | `POWER_SNR` | 20 | 13 (65.0%) | 18 (90.0%) | +5 | 0 | 5 | 5 |
| `power_step_snr30` | `POWER_SNR` | 20 | 19 (95.0%) | 20 (100.0%) | +1 | 0 | 1 | 1 |
| `power_step_n080` | `POWER_N` | 20 | 2 (10.0%) | 6 (30.0%) | +4 | 0 | 4 | 4 |
| `power_step_n120` | `POWER_N` | 20 | 8 (40.0%) | 10 (50.0%) | +2 | 0 | 2 | 2 |
| `power_step_n400` | `POWER_N` | 20 | 19 (95.0%) | 20 (100.0%) | +1 | 0 | 1 | 1 |
| `power_seasonal_step` | `POWER_CHAN` | 20 | 19 (95.0%) | 19 (95.0%) | +0 | 0 | 0 | 0 |
| `power_vol_jump` | `POWER_CHAN` | 20 | 6 (30.0%) | 6 (30.0%) | +0 | 0 | 0 | 0 |
| `power_slope_break` | `POWER_CHAN` | 20 | 20 (100.0%) | 20 (100.0%) | +0 | 0 | 0 | 0 |

## 3. Attribution exacte des bascules binaires `A/B ↔ C/D` par étape intermédiaire

- Total bascules `A/B → C/D` : **1**
- Total bascules `C/D → A/B` : **18**

| Trajectoire | Groupe | Chaîne des grades par étape | Étape de bascule |
|---|---|---|---|
| `uni::power_step_snr15::4` | `POWER_SNR` | `A (level_shift) -> C (level_shift) -> C (level_shift) -> C (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr15::0` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr15::12` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr15::13` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr15::15` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr15::18` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr20::1` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr20::4` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr20::5` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr20::9` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr20::14` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr30::11` | `POWER_SNR` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n080::3` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n080::9` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n080::13` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n080::19` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n120::3` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n120::13` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_n400::13` | `POWER_N` | `C (level_shift) -> A (level_shift) -> A (level_shift) -> A (level_shift)` | `stage0_v781 -> stage1_p3` |

## 3b. Changements de lettre intra-bande (`C ↔ D` ou `A ↔ B`, sans bascule binaire)

- Total changements intra-bande : **7**

| Trajectoire | Groupe | Chaîne des grades par étape | Étape du changement |
|---|---|---|---|
| `uni::null_ar1_085::20` | `NULL` | `D (level_shift) -> C (level_shift) -> C (level_shift) -> C (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::null_rw_arima010::5` | `NULL` | `C (volatility_shift) -> C (volatility_shift) -> C (volatility_shift) -> D (volatility_shift)` | `stage2_axis -> stage3_v790` |
| `uni::null_rw_arima010::19` | `NULL` | `C (volatility_shift) -> D (volatility_shift) -> D (volatility_shift) -> D (volatility_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::null_rw_arima010::24` | `NULL` | `C (level_shift) -> D (level_shift) -> D (level_shift) -> D (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::null_rw_arima010::25` | `NULL` | `D (volatility_shift) -> D (volatility_shift) -> D (volatility_shift) -> C (volatility_shift)` | `stage2_axis -> stage3_v790` |
| `uni::null_arima110::6` | `NULL` | `D (level_shift) -> C (level_shift) -> C (level_shift) -> C (level_shift)` | `stage0_v781 -> stage1_p3` |
| `uni::power_step_snr15::14` | `POWER_SNR` | `C (level_shift) -> C (level_shift) -> D (level_shift) -> D (level_shift)` | `stage1_p3 -> stage2_axis` |

## 4. Familles Multi-Régimes (240 trajectoires) et Multivariées (240 trajectoires)

| Volet | Famille / Scénario | Groupe | N | `v7.8.1` | `v7.9.0` | Δ |
|---|---|---|---:|---:|---:|---:|
| MR (≥1 break FP) | `white_noise` | `NULL` | 20 | 0 | 0 | +0 |
| MR (≥1 break FP) | `ar1_0.50` | `NULL` | 20 | 2 | 2 | +0 |
| MR (≥1 break FP) | `ar1_0.85` | `NULL` | 20 | 1 | 1 | +0 |
| MR (≥1 break FP) | `ar1_0.95` | `NULL` | 20 | 0 | 0 | +0 |
| MR (≥1 break FP) | `random_walk` | `NULL` | 20 | 2 | 2 | +0 |
| MR (≥1 break FP) | `arima_110_0.65` | `NULL` | 20 | 1 | 1 | +0 |
| MR (≥1 break FP) | `pure_sine_T24` | `NULL` | 20 | 0 | 0 | +0 |
| MR (≥1 break FP) | `smooth_linear_ramp` | `NULL` | 20 | 0 | 0 | +0 |
| MR (exact k TP) | `boxcar_2break` | `SIGNAL` | 20 | 19 | 19 | +0 |
| MR (exact k TP) | `staircase_2break` | `SIGNAL` | 20 | 20 | 20 | +0 |
| MR (exact k TP) | `alternating_3break` | `SIGNAL` | 20 | 19 | 19 | +0 |
| MR (exact k TP) | `single_step_1break` | `SIGNAL` | 20 | 19 | 19 | +0 |
| MV (confirmed FP) | `white_corr_K3_r0.7` | `NULL` | 30 | 0 | 0 | +0 |
| MV (confirmed FP) | `ar1_0.50_corr_K3` | `NULL` | 30 | 2 | 2 | +0 |
| MV (confirmed FP) | `ar1_0.85_corr_K3` | `NULL` | 30 | 0 | 0 | +0 |
| MV (confirmed FP) | `ar1_0.95_corr_K3` | `NULL` | 30 | 1 | 1 | +0 |
| MV (confirmed FP) | `random_walk_corr_K3` | `NULL` | 30 | 3 | 3 | +0 |
| MV (confirmed FP) | `smooth_ramp_corr_K3` | `NULL` | 30 | 0 | 0 | +0 |
| MV (confirmed TP) | `sync_3ch_step_2.5s` | `SIGNAL` | 20 | 20 | 20 | +0 |
| MV (confirmed TP) | `partial_2of4_step_3.0s` | `SIGNAL` | 20 | 20 | 20 | +0 |
| MV (confirmed TP) | `ar1_0.50_sync_step_3.5s` | `SIGNAL` | 20 | 20 | 20 | +0 |

## 5. Tests de régression sur les 90 essais d'audit (graines 9000–9029)

| Famille (30 essais) | `stage0_v781` | `stage1_p3` | `stage2_axis` | `stage3_v790` |
|---|---|---|---|---|
| `regular_line` | `0/30` (A=0, B=0, C=30, D=0) | `0/30` (A=0, B=0, C=30, D=0) | `0/30` (A=0, B=0, C=30, D=0) | `0/30` (A=0, B=0, C=30, D=0) |
| `cadence_jump_line` | `30/30` (A=0, B=30, C=0, D=0) | `30/30` (A=0, B=30, C=0, D=0) | `0/30` (A=0, B=0, C=30, D=0) | `0/30` (A=0, B=0, C=30, D=0) |
| `smooth_parabola` | `10/30` (A=0, B=10, C=20, D=0) | `10/30` (A=0, B=10, C=20, D=0) | `0/30` (A=0, B=0, C=30, D=0) | `0/30` (A=0, B=0, C=30, D=0) |
