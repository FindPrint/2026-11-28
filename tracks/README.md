# Les Trois Voies d'Analyse — Projet UNIVERSAL_LOG (`11-27-2026`)

Ce dépôt ne contient pas une suite de versions « obsolètes » empilées dans un grenier : il regroupe **trois voies analytiques distinctes**, correspondant à trois usages scientifiques différents, accompagnées de leurs bases théoriques ([`theory/`](../theory/)) et synthétisées dans le livre blanc racine ([`LIVRE_BLANC.md`](../LIVRE_BLANC.md)).

---

## Vue d'ensemble comparative des 3 Voies

| Voie | Emplacement | Taille / Format | Paradigme & forces | Limites assumées |
|---|---|---|---|---|
| **Voie 1 — Exploration holographique origine** (`v6.5.0`) | [`voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py`](voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py) | 13 101 lignes, 1 fichier autonome | Paysage des 29 estimateurs, lecture holographique bicouche (`D_vector`, `Delta = d_div − d_sat`, triangulation 3 ancres), CSD multi-indicateurs, redondance d'estimateurs, L1–L7a/L7b, générateurs physiques réels (Ising Metropolis, Lorenz RK4, Kuramoto, logistique), graphiques & tableau de bord | Contient des prieurs exploratoires (`d_crit = 4`, poids par domaine, MC harmonique `P=0.45`), classe le bruit blanc en `criticality`, `L7b-light` sort `FRAGILE` sur 7/7 séries, exécution lourde (~2–3,5 min/série) |
| **Voie 1.1 — Exploration holographique calibrée** (`v6.6.0`, **recommandée pour l'exploration**) | [`voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py`](voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py) | ~480 lignes, vectorisé (~3–8 s/série) | Conserve l'esprit holographique de la Voie 1 (4 classes d'ancres, `Delta`, trio triangulation, `H0_UnionFind` autonome sans `ripser`, CSD calibré, matrice de redondance) en corrigeant ses 3 défauts : calibration de `Delta` & Trio contre **permutations + AR(1)** (`null_indistinguishable` sur bruit blanc), `L7b` discriminant (`ROBUSTE` sur saut franc & Nil, `REJETE_NUL` sur bruit/pression météo), **30× plus rapide** | Voie exploratoire dynamique ; ne remplace pas le protocole complet de falsification multi-canaux / Holm de la Voie 3 pour la délivrance des grades A–D |
| **Voie 2 — Socle minimaliste P1–P8 mono-canal** (`v7.1.5`) | [`voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py`](voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py) | 1 789 lignes, 1 fichier autonome | Refonte « table rase » sans prieur de domaine (principes P1–P8), scan Cohen-d mono-canal (`level_shift`), 29 estimateurs + L7 toujours actifs, suite MC uniforme 3 cohortes + 4 tests de bruit Step 1–4, auto-test de non-régression intégré | Mono-détecteur uniquement (pas de `slope_break`, `detrended_jump`, `volatility_shift`, `deseasonalized_shift`), `T_log = (d_med − 4)·log(n)` non calibré contre nul de permutation, pas de Holm ni de substitut AR(1)/ARIMA |
| **Voie 3 — Instrument statistique conservateur calibré** (`v7.9.2`, **canonique**) | [`universal_log/`](../universal_log/) + [`monoliths/UNIVERSAL_LOG_v7.9.2_universal.py`](../monoliths/UNIVERSAL_LOG_v7.9.2_universal.py) + [`.ipynb`](../monoliths/UNIVERSAL_LOG_v7.9.2_universal.ipynb) | 15 modules + monolithes générés | 5 canaux structurels (OLS axe physique + `within_regime_ar1` `two_lines_x` centré avec seuil relatif IEEE-754 + garde quadratique $H_{0,\text{quad}}$) avec portes gelées (`DEFAULT_ROUTING_GATES`), invariance P3 par `values_hash_sha256` + nuls `B=100`, walk-forward causal par préfixe (à observations retenues fixes) et L7 pré-holdout, raffinement 2 phases (200 $\to$ 2 000 perm) + Holm–Bonferroni, falsification symétrisée par canal + substituts Marriott–Pope `AR(1)` / `ARIMA(1,1,0)` / `vol_arima_0_1_0`, **segmentation multi-régimes falsifiée (`detect_multi_regime`, 3,8 % FPR vs 45–87 % `ruptures`)**, **falsification multivariée Cholesky (`scan_multivariate_channels`, 78,3 % $\to$ 3,3 % FPR)**, grade A–D composé, L5 contraste 13 dimensions + `T_log` calibré + `H0_UnionFind`, rapports HTML5/SVG hors ligne | Volontairement conservateur (préfère C ou D plutôt qu'un faux positif) ; garantie causale walk-forward à effectif retenu fixe après filtrage des `NaN` ; durcissement de `detect_multi_regime()` sur séries `volatility_shift` et courbes lisses prévu en `v7.9.3` ; seul `Danco` reste un stub `NaN` |

---

## Quand utiliser quelle Voie ?

- **Vous voulez décider si une rupture de seuil survit à une falsification statistique rigoureuse (grade A–D, contrôle des faux positifs sur séries autocorrélées) :** utilisez la **Voie 3** (`python -m universal_log ...`).
- **Vous voulez explorer la géométrie multi-échelles d'un système complexe (spectre `d_sat / d_crit / d_div`, triangulation 3 ancres, CSD, matrice de redondance, L7a vs L7b) ou générer des séries physiques (Ising, Kuramoto, Lorenz, logistique) :** utilisez la **Voie 1** (`python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py ...`).
- **Vous voulez auditer ou comparer un socle mono-canal minimaliste P1–P8 sans canaux structurels ni portes de routage :** utilisez la **Voie 2** (`python tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py ...`).

---

## Exemples d'exécution

```bash
# Voie 1.1 — Exploration holographique calibrée (v6.6.0, ~3-8s, recommandée)
python tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py \
  --input datasets_real/real_nile_flow.csv --control year --target flow --output results/voie1_1_nile

# Voie 1 — Exploration holographique origine (v6.5.0)
python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py \
  --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast --output results/voie1_nile

# Voie 1 — Générer les exemples physiques (Ising, Lorenz, Kuramoto, logistique)
python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py \
  --generate-example all --example-output-dir results/physics_examples

# Voie 2 — Socle minimaliste P1–P8 mono-canal (v7.1.5)
python tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py \
  --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast --output results/voie2_nile

# Voie 3 — Instrument statistique calibré canonique (v7.9.2)
python -m universal_log \
  --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast --output results/voie3_nile
```
