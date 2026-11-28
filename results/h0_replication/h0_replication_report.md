# Réplication Aveugle de `H0_UnionFind` contre Permutation, AR(1) et IAAFT (26 séries inédites)

Protocole pré-enregistré sur **26 séries inédites** (13 contrôles linéaires/stochastiques + 13 systèmes dynamiques non-linéaires), `n_null = 39` tirages par modèle nul (plancher `p = 1/40 = 0.025`, durée `12.09 s`).

## Synthèse globale (FPR sur 13 contrôles vs TPR sur 13 non-linéaires, `p <= 0.05`)

| Modèle nul | Faux positifs (13 contrôles) | **FPR** | Détections (13 non-linéaires) | **TPR** |
|---|---:|---:|---:|---:|
| Permutation temporelle | 1/13 | **7.7 %** | 9/13 | **69.2 %** |
| Substitut AR(1) apparié | 2/13 | **15.4 %** | 9/13 | **69.2 %** |
| **Substitut IAAFT (spectre complet + distribution)** | **0/13** | **0.0 %** | **3/13** | **23.1 %** |

## Résultats détaillés

| Série | Famille | $\phi_1$ | `H0_obs` | `p_perm` | `p_AR1` | `IAAFT med` | $\Delta_{\text{IAAFT}}$ | `p_IAAFT` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `lin_white_gauss` | LINEAR_CTRL | 0.106 | 2.279 | 0.975 | 0.875 | 2.091 | 0.188 | **0.7** |
| `lin_white_uniform` | LINEAR_CTRL | -0.098 | 2.441 | 0.5 | 0.25 | 2.87 | -0.429 | **0.325** |
| `lin_white_lognormal` | LINEAR_CTRL | -0.009 | 1.124 | 0.375 | 0.075 | 1.361 | -0.236 | **0.425** |
| `lin_ar2_osc` | LINEAR_CTRL | 0.77 | 2.553 | 0.475 | 0.225 | 2.071 | 0.482 | **0.2** |
| `lin_arma11` | LINEAR_CTRL | 0.813 | 2.276 | 0.625 | 0.625 | 2.048 | 0.229 | **0.375** |
| `lin_pink_1f` | LINEAR_CTRL | 0.706 | 2.057 | 0.9 | 0.75 | 1.952 | 0.105 | **0.675** |
| `lin_brown_rw` | LINEAR_CTRL | 0.997 | 1.55 | 0.1 | 0.5 | 1.443 | 0.107 | **0.625** |
| `lin_garch11` | LINEAR_CTRL | -0.0 | 1.365 | 0.4 | 0.125 | 1.613 | -0.249 | **0.325** |
| `lin_multi_sine` | LINEAR_CTRL | 0.986 | 1.631 | 0.025 | 0.525 | 2.123 | -0.492 | **0.125** |
| `real_neg_brain_lh` | REAL_CTRL | 0.695 | 1.374 | 0.2 | 0.175 | 1.729 | -0.356 | **0.35** |
| `real_neg_pac_press` | REAL_CTRL | 0.87 | 1.957 | 0.925 | 0.85 | 2.199 | -0.242 | **0.525** |
| `real_neg_midatl_p` | REAL_CTRL | 0.998 | 1.088 | 0.1 | 0.05 | 1.021 | 0.066 | **0.6** |
| `real_neg_indian_t` | REAL_CTRL | 0.866 | 1.162 | 0.1 | 0.025 | 1.517 | -0.355 | **0.275** |
| `nl_rossler_x` | NONLINEAR | 0.994 | 1.84 | 0.075 | 0.45 | 1.874 | -0.034 | **0.95** |
| `nl_henon_x` | NONLINEAR | -0.266 | 0.911 | 0.05 | 0.025 | 2.274 | -1.363 | **0.025** |
| `nl_ikeda_x` | NONLINEAR | -0.041 | 1.75 | 0.025 | 0.25 | 2.724 | -0.974 | **0.1** |
| `nl_tent_map` | NONLINEAR | -0.23 | 0.854 | 0.025 | 0.025 | 2.566 | -1.712 | **0.025** |
| `nl_mackey_glass` | NONLINEAR | 0.989 | 1.412 | 0.025 | 0.05 | 1.763 | -0.351 | **0.225** |
| `nl_van_der_pol` | NONLINEAR | 0.995 | 0.508 | 0.025 | 0.025 | 0.908 | -0.4 | **0.025** |
| `nl_duffing_chaos` | NONLINEAR | 0.999 | 1.117 | 0.025 | 0.025 | 1.157 | -0.04 | **0.75** |
| `nl_double_well` | NONLINEAR | 0.904 | 1.379 | 0.175 | 0.1 | 1.49 | -0.111 | **0.65** |
| `nl_fitzhugh_nagumo` | NONLINEAR | 0.999 | 0.931 | 0.025 | 0.025 | 1.115 | -0.184 | **0.175** |
| `nl_lotka_volterra` | NONLINEAR | 0.998 | 0.813 | 0.025 | 0.025 | 1.073 | -0.26 | **0.175** |
| `nl_chirikov_std` | NONLINEAR | -0.159 | 2.246 | 0.875 | 0.75 | 2.316 | -0.07 | **0.85** |
| `real_nl_sunspots` | REAL_NL | 0.818 | 1.046 | 0.1 | 0.025 | 1.212 | -0.166 | **0.45** |
| `real_nl_lynx` | REAL_NL | 0.717 | 0.512 | 0.05 | 0.025 | 0.68 | -0.168 | **0.275** |
