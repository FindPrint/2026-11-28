# Benchmark Externe vs État de l'Art — UNIVERSAL_LOG v7.4.0

Comparaison en boîte noire (cœur `v7.4.0` gelé, zéro retouche) sur **10 contrôles négatifs** (bruit blanc, AR(1), marche aléatoire, levure, BOLD cortical, météo horaire/journalière) et **10 transitions connues** (synthétiques, réelles et physiques haute résolution : Ising 2D `L=24`, Kuramoto `N=120`, logistique).

## Synthèse globale (FPR vs TPR)

| Méthode | Faux positifs (10 NEG-CTRL) | FPR | Détections (10 POSITIVE) | TPR |
|---|---|---|---|---|
| UNIVERSAL_LOG v7.4.0 (Grade A/B) | 1/10 | **10 %** | 6/10 | **60 %** |
| ruptures PELT-L2 (BIC) | 9/10 | **90 %** | 10/10 | **100 %** |
| ruptures PELT-RBF (3 log n) | 4/10 | **40 %** | 8/10 | **80 %** |
| Pettitt rank test (alpha=0.05) | 7/10 | **70 %** | 10/10 | **100 %** |
| CUSUM Brownian bridge (alpha=0.05) | 7/10 | **70 %** | 10/10 | **100 %** |
| Andrews Sup-F / Bai-Perron (alpha=0.05) | 7/10 | **70 %** | 10/10 | **100 %** |

## Détail par série

| Série | Type | n | Vrai T0 | UL v7.4.0 (Grade / T0) | PELT-L2 | PELT-RBF | Pettitt | CUSUM | Sup-F |
|---|---|---|---:|---|---|---|---|---|---|
| `null_data` | NEG-CTRL | 200 | — | **D** (`level_shift`, `167.0`) | non | non | non | non | non |
| `syn_ar1_phi085` | NEG-CTRL | 300 | — | **D** (`level_shift`, `177.0`) | OUI (7) | non | OUI | OUI | OUI |
| `syn_random_walk` | NEG-CTRL | 300 | — | **A** (`volatility_shift`, `111.0`) | OUI (6) | OUI (1) | OUI | OUI | OUI |
| `real_fungi_yeast` | NEG-CTRL | 742 | — | **D** (`level_shift`, `442.0`) | OUI (1) | non | OUI | OUI | OUI |
| `holdout_brain_bold_lh` | NEG-CTRL | 920 | — | **D** (`level_shift`, `474.0`) | OUI (15) | non | non | non | non |
| `holdout_v740_brain_rh` | NEG-CTRL | 920 | — | **D** (`level_shift`, `112.0`) | OUI (7) | non | non | non | non |
| `holdout_pacific_pressure` | NEG-CTRL | 365 | — | **D** (`level_shift`, `304.0`) | OUI (10) | non | OUI | OUI | OUI |
| `holdout_midatlantic_press` | NEG-CTRL | 336 | — | **D** (`level_shift`, `124.0`) | OUI (3) | OUI (3) | OUI | OUI | OUI |
| `holdout_v740_satl_press` | NEG-CTRL | 336 | — | **D** (`level_shift`, `174.0`) | OUI (3) | OUI (2) | OUI | OUI | OUI |
| `holdout_v740_indian_temp` | NEG-CTRL | 336 | — | **D** (`level_shift`, `85.0`) | OUI (5) | OUI (1) | OUI | OUI | OUI |
| `demo_step` | POSITIVE | 200 | 100.0 | **A** (`level_shift`, `100.0`) | OUI (1) | OUI (1) | OUI | OUI | OUI |
| `medical_biomarker` | POSITIVE | 250 | 120.0 | **A** (`level_shift`, `120.0`) | OUI (1) | OUI (1) | OUI | OUI | OUI |
| `web_traffic` | POSITIVE | 180 | 90.0 | **A** (`level_shift`, `90.0`) | OUI (1) | OUI (1) | OUI | OUI | OUI |
| `trend_break` | POSITIVE | 250 | 150.0 | **C** (`slope_break`, `154.0`) | OUI (3) | OUI (3) | OUI | OUI | OUI |
| `real_nile_flow` | POSITIVE | 100 | 1898.5 | **A** (`level_shift`, `1899.0`) | OUI (1) | non | OUI | OUI | OUI |
| `real_gpu_sgemm_kernel` | POSITIVE | 504 | 212.0 | **A** (`volatility_shift`, `212.0`) | OUI (8) | OUI (1) | OUI | OUI | OUI |
| `real_arctic_seaice` | POSITIVE | 480 | 2005.0 | **B** (`deseasonalized_shift`, `2005.0`) | OUI (1) | non | OUI | OUI | OUI |
| `ising_2d_L24_n100` | POSITIVE | 100 | 2.2692 | **C** (`level_shift`, `2.3788`) | OUI (1) | OUI (1) | OUI | OUI | OUI |
| `kuramoto_n80` | POSITIVE | 80 | 1.5958 | **D** (`level_shift`, `2.3924`) | OUI (1) | OUI (1) | OUI | OUI | OUI |
| `logistic_n120` | POSITIVE | 120 | 3.0 | **C** (`volatility_shift`, `3.037`) | OUI (2) | OUI (1) | OUI | OUI | OUI |
