# Les Trois Voies d'Analyse — Projet UNIVERSAL_LOG (`11-27-2026`)

Ce dépôt ne contient pas une suite de versions « obsolètes » empilées dans un grenier : il regroupe **trois voies analytiques distinctes**, correspondant à trois usages scientifiques différents, accompagnées de leurs bases théoriques ([`theory/`](../theory/)) et synthétisées dans le livre blanc racine ([`LIVRE_BLANC.md`](../LIVRE_BLANC.md)).

---

## Vue d'ensemble comparative des 3 Voies

| Voie | Emplacement | Taille / Format | Paradigme & forces | Limites assumées |
|---|---|---|---|---|
| **Voie 1 — Exploration holographique & dynamique multi-niveaux** (`v6.5.0`) | [`voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py`](voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py) | 13 101 lignes, 1 fichier autonome | Paysage des 29 estimateurs, lecture holographique bicouche (`D_vector`, `Delta = d_div − d_sat`, triangulation 3 ancres), CSD multi-indicateurs, redondance d'estimateurs, L1–L7a/L7b, générateurs physiques réels (Ising Metropolis, Lorenz RK4, Kuramoto, logistique), graphiques & tableau de bord | Contient des prieurs exploratoires (`d_crit = 4`, poids par domaine, MC harmonique `P=0.45`), pas de contrôle de multiplicité Holm ni de substituts AR(1)/ARIMA(1,1,0), exécution lourde (~2 min/série) |
| **Voie 2 — Socle minimaliste P1–P8 mono-canal** (`v7.1.5`) | [`voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py`](voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py) | 1 789 lignes, 1 fichier autonome | Refonte « table rase » sans prieur de domaine (principes P1–P8), scan Cohen-d mono-canal (`level_shift`), 29 estimateurs + L7 toujours actifs, suite MC uniforme 3 cohortes + 4 tests de bruit Step 1–4, auto-test de non-régression intégré | Mono-détecteur uniquement (pas de `slope_break`, `detrended_jump`, `volatility_shift`, `deseasonalized_shift`), `T_log = (d_med − 4)·log(n)` non calibré contre nul de permutation, pas de Holm ni de substitut AR(1)/ARIMA |
| **Voie 3 — Instrument statistique conservateur calibré** (`v7.4.0`, **canonique**) | [`universal_log/`](../universal_log/) + [`monoliths/UNIVERSAL_LOG_v7.4.0_universal.py`](../monoliths/UNIVERSAL_LOG_v7.4.0_universal.py) + [`.ipynb`](../monoliths/UNIVERSAL_LOG_v7.4.0_universal.ipynb) | 15 modules (6 134 lignes) + monolithes générés | 5 canaux structurels avec portes gelées (`DEFAULT_ROUTING_GATES`), raffinement 2 phases (200 $\to$ 2 000 perm) + Holm–Bonferroni, falsification symétrisée par canal + substituts `AR(1)` / `ARIMA(1,1,0)`, contrôle monotone sur série active, grade A–D composé, L5 contraste 13 dimensions + `T_log` calibré contre nul permutationnel, rapports HTML5/SVG hors ligne, rapide (~1–7 s/série) | Volontairement conservateur (préfère C ou D plutôt qu'un faux positif) ; `predict_universal()` verrouillé derrière `--complexity-diagnostics` ; `Danco` est un stub `NaN` et `PersistentHomology` nécessite `ripser` |

---

## Quand utiliser quelle Voie ?

- **Vous voulez décider si une rupture de seuil survit à une falsification statistique rigoureuse (grade A–D, contrôle des faux positifs sur séries autocorrélées) :** utilisez la **Voie 3** (`python -m universal_log ...`).
- **Vous voulez explorer la géométrie multi-échelles d'un système complexe (spectre `d_sat / d_crit / d_div`, triangulation 3 ancres, CSD, matrice de redondance, L7a vs L7b) ou générer des séries physiques (Ising, Kuramoto, Lorenz, logistique) :** utilisez la **Voie 1** (`python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py ...`).
- **Vous voulez auditer ou comparer un socle mono-canal minimaliste P1–P8 sans canaux structurels ni portes de routage :** utilisez la **Voie 2** (`python tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py ...`).

---

## Exemples d'exécution

```bash
# Voie 1 — Exploration holographique & dynamique multi-niveaux (v6.5.0)
python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py \
  --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast --output results/voie1_nile

# Voie 1 — Générer les exemples physiques (Ising, Lorenz, Kuramoto, logistique)
python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py \
  --generate-example all --example-output-dir results/physics_examples

# Voie 2 — Socle minimaliste P1–P8 mono-canal (v7.1.5)
python tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py \
  --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast --output results/voie2_nile

# Voie 3 — Instrument statistique calibré canonique (v7.4.0)
python -m universal_log \
  --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast --output results/voie3_nile
```
