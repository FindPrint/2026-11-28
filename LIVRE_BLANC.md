# LIVRE BLANC — Projet `UNIVERSAL_LOG` (`11-27-2026`)

> **Monolithe documentaire vivant de l'ensemble du projet — Racine unique de référence.**
> Ce document unifie la théorie `T_log`, les **trois voies analytiques** (`tracks/` et `universal_log/`), l'architecture logicielle, les résultats empiriques vérifiés, la chronologie honnête des 6 holdouts aveugles et le **journal vivant** des modifications et tests.
>
> **Statut scientifique :** instrument statistique de détection de seuils et de falsification (**Voie 3**, canonique) accompagné d'une voie exploratoire holographique multi-échelles (**Voie 1**) et d'un socle minimaliste P1–P8 (**Voie 2**).
> **Non-revendications absolues :** ce projet **ne prouve aucune loi universelle**, **ne constitue pas une preuve causale**, **ni un diagnostic médical**, **ni un conseil financier**. Tout seuil détecté (même de Grade **A**) exige une réplication indépendante avant décision.

---

## Table des matières

1. [État instantané auto-synchronisé du projet](#1-état-instantané-auto-synchronisé-du-projet)
2. [Vision d'ensemble : trois Voies complémentaires, pas des versions jetables](#2-vision-densemble--trois-voies-complémentaires-pas-des-versions-jetables)
3. [Comparaison empirique mesurée des trois Voies (panel commun de 7 séries)](#3-comparaison-empirique-mesurée-des-trois-voies-panel-commun-de-7-séries)
4. [Cadre théorique complet sur `T_log` : du concept original à la calibration](#4-cadre-théorique-complet-sur-t_log--du-concept-original-à-la-calibration)
5. [Spécification détaillée de la Voie 1 — Exploration holographique (`v6.5.0`)](#5-spécification-détaillée-de-la-voie-1--exploration-holographique-v650)
6. [Spécification détaillée de la Voie 2 — Socle minimaliste P1–P8 (`v7.1.5`)](#6-spécification-détaillée-de-la-voie-2--socle-minimaliste-p1p8-v715)
7. [Spécification détaillée de la Voie 3 — Instrument calibré (`v7.6.0`, canonique)](#7-spécification-détaillée-de-la-voie-3--instrument-calibré-v760-canonique)
8. [Corpus de validation, Ablation gelée, 6 Holdouts, SOTA 0 % FPR, Monte Carlo 1,4 % FPR & Audit PDAC](#8-corpus-de-validation-ablation-gelée-6-holdouts-sota-0--fpr-monte-carlo-14--fpr--audit-pdac)
9. [Cartographie complète du dépôt et des artefacts](#9-cartographie-complète-du-dépôt-et-des-artefacts)
10. [Guide opérationnel, Reproductibilité et Maintenance vivante du Livre Blanc](#10-guide-opérationnel-reproductibilité-et-maintenance-vivante-du-livre-blanc)
11. [Journal vivant des modifications, tests et vérifications](#11-journal-vivant-des-modifications-tests-et-vérifications)

---

## 1. État instantané auto-synchronisé du projet

<!-- AUTO-SYNC:START -->
> *Bloc généré automatiquement par `python tools/sync_whitepaper.py` — vérifié par `--check` (zéro dérive).*

| Composant | Quantité / Métrique | Détail / Empreinte SHA-256 (12 hex) |
|---|---|---|
| **Version canonique (Voie 3)** | `v8.0.0` | `universal_log/` (15 modules, 8492 lignes) |
| **Voie 1 (`v6.5.0` holographique origine)** | 13 101 lignes (612.9 Ko) | `tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py` · `983ec65dc607` |
| **Voie 1.1 (`v6.6.0` holographique calibrée)** | 699 lignes (29.0 Ko) | `tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py` · `08f880d76563` |
| **Voie 2 (`v7.1.5` socle P1–P8)** | 1 789 lignes (111.0 Ko) | `tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py` · `525d625eb707` |
| **Voie 3 — Monolithe `.py`** | 8 438 lignes (353.3 Ko) | `monoliths/UNIVERSAL_LOG_v8.0.0_universal.py` · `f7ab9007e807` |
| **Voie 3 — Monolithe `.ipynb`** | notebook JSON (435.3 Ko) | `monoliths/UNIVERSAL_LOG_v8.0.0_universal.ipynb` · `28da5562ed0c` |
| **Suite de tests & benchmarks** | 43 scripts (13 fichiers `pytest`) | `tests/` |
| **Outils de build & audit** | 9 scripts | `build_docs_site.py, build_monolith.py, build_notebook.py, build_preprint_pdf.py, check_docs_links.py, compare_tracks.py, generate_paper_figures.py, make_manifest.py, sync_whitepaper.py` |
| **Jeux synthétiques (`datasets/`)** | 9 CSV | Benchmark synthétique contrôlé |
| **Jeux réels (`datasets_real/`)** | 20 CSV | Corpus empirique multi-domaines (+ occupancy) |
| **Holdouts archivés & actif** | 8 + 8 + 4 + 6 + 7 + 7 + 6 + 6 + 13 + 14 + 12 + 13 + 13 + 14 CSV | `holdout` (8), `v731` (8), `v732` (4), `v740` (6), `v750` (7), `v760` (7), `v770` (6), `v780` (6), `v790` (13), `v791` (14), `v792` (12), `v792b` (13), `v793` (13), `v800` (14) |
| **Intégrité gel cœur `datasets_holdout_v800`** | **VERIFIED** (14/14 fichiers cœur) | `datasets_holdout_v800/HOLDOUT_MANIFEST.sha256` |
| **Documents théoriques (`theory/`)** | 7 fichiers | `theory/calibrated/TLOG_calibrated_v7.4.0.md, theory/historical_archive/README.md, theory/historical_archive/TLOG_InverseTlog_n_d_d4log_n.txt, theory/historical_archive/TLOG_Tlog_n_d_d4log_n.txt, theory/historical_archive/ULR_CONTRAT_D_TLOG_ET_CALIBRATION.md, theory/historical_archive/ULR_D_KIND_TAXONOMIE_V5_8.md, theory/original/TLog_original.txt` |
| **Documentation (`docs/`)** | 6 fichiers | `docs/GITHUB_PROFILE_README_DRAFT.md, docs/quickstart.md, docs/real_datasets_guide.md, docs/technical_documentation.md, docs/testing_guide.md, docs/tlog_spec.md` |
<!-- AUTO-SYNC:END -->

---

## 2. Vision d'ensemble : trois Voies complémentaires, pas des versions jetables

Une erreur fréquente consiste à réduire le dépôt `11-27-2026` à son seul package `universal_log/` (`v7.6.0`) en reléguant le reste dans un dossier « legacy » obsolète. L'audit complet du code et les tests empiriques montrent au contraire que le projet réunit **trois voies analytiques distinctes**, répondant à des questions scientifiques différentes :

| Dimension | **Voie 1 — Exploration holographique & dynamique multi-niveaux** (`v6.5.0` / `v6.6.0`) | **Voie 2 — Socle minimaliste P1–P8 mono-canal** (`v7.1.5`) | **Voie 3 — Instrument statistique conservateur calibré** (`v7.6.0`, **canonique**) |
|---|---|---|---|
| **Emplacement** | `tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py` | `tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py` | `universal_log/` (15 modules) + `monoliths/UNIVERSAL_LOG_v7.6.0_universal.{py,ipynb}` |
| **Format & taille** | Monolithe autonome (13 101 lignes, 196 fonctions) | Monolithe autonome (1 789 lignes, 71 fonctions) | Package Python installable (~6 290 lignes, 13 symboles publics) + monolithes `.py`/`.ipynb` générés |
| **Question principale posée aux données** | *« Quelle est la géométrie multi-échelles du système (3 ancres, CSD, redondance, cascade, horizons L1–L7a/b) ? »* | *« Que détecte un scan Cohen-d pur sans prieur de domaine, avec MC uniforme 3 cohortes systématique ? »* | *« Une rupture de seuil (niveau, pente, saut détrendé, volatilité ou désaisonnalisé) survit-elle à une falsification rigoureuse (Holm, AR(1)/ARIMA(1,1,0), walk-forward) ? »* |
| **Prieurs de domaine / harmoniques** | Présents (`DOMAIN_LEVEL_WEIGHTS`, `HARMONIC_PROB=0.45`, `φ/π/e/√2/√3`, `d_crit=4`) | **Supprimés** (principes P1–P8 ; `d_crit=4` encore présent dans `T_log`) | **Aucun** (P1–P8 stricts, invariance au renommage P3 vérifiée en direct sur le canal actif) |
| **Détecteurs de rupture** | Scan Cohen-d glissant + axe MC harmonique + cascade 5 seuils | Mono-canal (`level_shift` uniquement) | **5 canaux structurels** (`level_shift`, `detrended_jump`, `slope_break`, `volatility_shift`, `deseasonalized_shift`) routés par portes gelées |
| **Formulation de `T_log`** | Bicouche : `(d − 4)·log(n)` par classe (`sat/crit/div/null`) + `Delta = d_div − d_sat` + trio triangulation + z-score croisé | `(d_median − 4)·log(n)` non calibré | **Calibré contre nul permutationnel** : `(d_median − d_null_median)·log(n)` + `z_score` + `p_permutation` (non-votant) |
| **Falsification & contrôle faux positifs** | `L7b-ROBUSTESSE` (audit fragile/robuste) + comparaison géométrique vs `SpectralDimension` (pas de Holm ni AR(1)/ARIMA) | Permutation scan (`50` tirages), bruit blanc, walk-forward, multi-fenêtres (pas de plancher `p>0.05 -> D`, pas d'AR(1)/ARIMA) | Raffinement 2 phases (`200 -> 2000` perm), Holm–Bonferroni, bruit blanc/cible mélangée/contrôle permuté/split-half **symétrisés par canal**, `AR(1)` / `ARIMA(1,1,0)` / **`vol_arima_0_1_0`** (sur `volatility_shift`), plafond monotone actif, **grade composé D** |
| **Coût d'exécution typique (`fast`)** | `~120–215 s` / série (+ 10+ PNG et JSON riches) | `~115–210 s` / série (MC 3 cohortes forcé à chaque appel) | **`~0,8–7,3 s` / série** (vectorisé + L5 13 dimensions par défaut + rapport HTML5/SVG hors ligne) |
| **Atouts uniques** | Lecture holographique 3 ancres, CSD calibré, matrice de redondance des 29 estimateurs, H0 union-find autonome, **générateurs physiques réels** (Ising Metropolis, Lorenz RK4, Kuramoto, logistique) | Témoin d'ablation historique pur entre v6 et v7.4 ; valide l'apport exact des durcissements v7.2–v7.4 | **Seule voie habilitée à délivrer un grade probatoire A–D** ; **`0/10` (0 % FPR)** SOTA, **`3/210` (1,4 % FPR)** Monte Carlo (7 régimes tous `< 5 %`), **`0/15` faux A/B** sur 5 générations de holdouts SHA-256 (`4/4` D sur `v7.6.0`) |

### Matrice décisionnelle : quand utiliser quelle Voie ?

- **Décider / auditer l'existence statistique d'une rupture (avec maîtrise des faux positifs sur séries autocorrélées ou monotones) :** **Voie 3** (`python -m universal_log ...`).
- **Explorer la structure multi-échelles d'un signal complexe (spectre `d_sat / d_crit / d_div`, triangulation 3 ancres, CSD, matrice de redondance, `L7a` vs `L7b`) ou générer des jeux de transition de phase physiques :** **Voie 1** (`python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py ...`).
- **Comparer l'impact des canaux structurels, de Holm et d'AR(1)/ARIMA par rapport à un socle mono-canal P1–P8 :** **Voie 2** (`python tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py ...`) ou via l'outil unifié `python tools/compare_tracks.py --tracks 1,2,3 ...`.

---

## 3. Comparaison empirique mesurée des trois Voies (panel commun de 7 séries)

Les trois voies ont été exécutées réellement (`mode="fast"`, `seed=42`, Python 3.11) sur un **panel de 7 séries** couvrant chaque cas critique : un saut franc positif, un bruit blanc pur (contrôle négatif), une rupture de pente pure, un classique réel (Nil), une croissance monotone lisse (transistors CPU), un contrôle négatif météo autocorrélé du holdout aveugle `v7.4.0` (pression horaire Atlantique Sud) et une transition de phase physique (Kuramoto) générée par la Voie 1 elle-même.

### 3.1 Tableau comparatif complet (résultats mesurés)

| Série (type & vérité terrain) | **Voie 1 (`v6.5.0` Holographique)** | **Voie 2 (`v7.1.5` Socle P1–P8)** | **Voie 3 (`v7.4.0` Instrument Calibré)** |
|---|---|---|---|
| **`demo_step`** ($n=200$, saut franc à $x=100$) | `T0=99.0` (49,9 %) · `criticality` (`Δ=2.97`, `trio=2.99`) · `L7b=FRAGILE` · `c65=4.46` · `173.3 s` | `T0=100.0` · `d=+25.71` · `p=0.0196` · **Grade A** · `T_log=-14.00` (`d_med=1.36`) · `133.1 s` | `level_shift` · `T0=100.0` · `d=+25.71` · `p_adj=0.0020` · **Grade A** · `T_log=-2.74` (`z=-7.35`, `p=0.0385`) · `5.1–6.1 s` |
| **`null_data`** ($n=200$, bruit blanc pur — **NEG-CTRL**) | `T0=114.0` (58,3 %) · **`criticality`** (`Δ=1.55`, `trio=2.28`, `fals_nonlin=True`) · `L7b=FRAGILE` · `c65=1.13` · `175.6 s` | `T0=167.0` · `d=+0.73` · `p=0.6078` · **Grade C** *(faux C)* · `T_log=-11.65` (`d_med=1.80`) · `116.6 s` | `level_shift` · `T0=167.0` · `d=+0.73` · `p_adj=1.0000` · **Grade D ✓** · `T_log=-0.94` (`p=0.0769`, NS) · `0.8–3.0 s` |
| **`trend_break`** ($n=250$, rupture de pente à $x=150$) | `T0=185.0` (75,2 %) · `divergence` (`Δ=3.19`, `trio=3.35`) · `L7b=FRAGILE` · `c65=3.88` · `209.6 s` | `T0=160.0` *(level_shift)* · `d=+3.70` · `p=0.0196` · **Grade B** · `T_log=-14.72` (`d_med=1.33`) · `173.1 s` | **`slope_break`** · `T0=154.0` · `d=+3.28` · `p_adj=0.0020` · **Grade C** · `T_log=-3.47` (`z=-26.13`) · `3.5–4.9 s` |
| **`real_nile_flow`** ($n=100$, barrage d'Assouan ~1898/1899) | **`T0=1898.0`** (26,9 %) · `criticality` (`Δ=2.13`, `trio=3.12`, `fals_nonlin=False`) · `L7b=FRAGILE` · `c65=1.68` · `124.0 s` | **`T0=1899.0`** · `d=-2.96` · `p=0.0196` · **Grade A** · `T_log=-9.56` (`d_med=1.92`) · `173.1 s` | `level_shift` · **`T0=1899.0`** · `d=-2.96` · `p_adj=0.0060` · **Grade A** · `T_log=-0.31` (`z=-0.60`, `p=0.3846`, NS) · `2.5–3.0 s` |
| **`real_tools_cpu_transistors`** ($n=90$, croissance monotone lisse) | `T0=1982.3` (4,4 %, bord) · `criticality` (`Δ=1.60`, `trio=4.08`) · `L7b=FRAGILE` · `c65=2.21` · `210.6 s` | `T0=2002.88` · `d=+3.44` · `p=0.0196` · **Grade B** *(faux B monotone)* · `T_log=-12.23` (`d_med=1.28`) · `173.1 s` | `level_shift` · `T0=2002.88` · `d=+3.44` · `p_adj=0.0040` · **Grade C ✓** *(plafond monotone)* · `T_log=-2.84` (`z=-6.64`) · `2.2–2.4 s` |
| **`holdout_v740_south_atlantic_pressure`** ($n=336$, pression météo horaire — **NEG-CTRL**) | `T0=319.0` (96,0 %, bord) · **`saturation`** (`Δ=1.14`, `trio=0.68`) · `L7b=FRAGILE` · `c65=3.59` · `188.0 s` | `T0=174.0` · `d=-4.27` · `p=0.0196` · **Grade A** *(FAUX A MAJEUR !)* · `T_log=-16.53` (`d_med=1.16`) · `208.6 s` | `level_shift` · `T0=174.0` · `d=-4.27` · `ARIMA(1,1,0) p=0.811` · **Grade D ✓** · `T_log=-4.14` (`z=-19.07`) · `4.8 s` |
| **`kuramoto_exemple`** ($n=41$, transition de synchronisation générée par Voie 1) | `T0=1.80` (60,8 %) · `criticality` (`Δ=2.02`, **`trio=4.93`**) · `L7b=FRAGILE` · `c65=2.00` · `211.6 s` | `T0=2.25` · `d=+5.79` · `p=0.0196` · **Grade A** · `T_log=-9.79` (`d_med=1.36`) · `208.6 s` | `level_shift` · `T0=2.25` · `d=+5.79` · `p_adj=0.0020` · **Grade A** · `T_log=-1.44` (`z=-5.70`) · `2.5 s` |

### 3.2 Tests complémentaires sur les générateurs physiques de la Voie 1

La commande `python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py --generate-example all` génère en ~11 s quatre séries physiques réelles (Metropolis Ising 2D, Lorenz RK4, Kuramoto, carte logistique stochastique). Soumises à la **Voie 3 (`v7.4.0`, `fast`)** :

- **`kuramoto_exemple.csv`** ($n=41$, `Coupling -> OrderParameter`) : détecté `level_shift` à `K = 2.25`, `d = +5.79`, `p_adj = 0.0020`, **Grade A** (`1.60 s`).
- **`logistic_exemple.csv`** ($n=80$, `R -> WindowVar`) : détecté `volatility_shift` à **`R = 3.03`** (première bifurcation théorique à $r_1 = 3.00$), `d = +0.78`, `p_adj = 0.0195`, **Grade C** (stabilité multi-fenêtres `0.41` sur $n=80$).
- **`ising_exemple.csv`** ($n=33$ en mode batch réduit `L=12`, `Temperature -> Magnetization`) : `slope_break` à `T = 2.65`, `p_adj = 0.069`, **Grade D** (série trop courte et arrondie par effet de taille finie $L=12$, $\rho = -0.98$).

### 3.3 Cinq enseignements scientifiques majeurs de cette comparaison

1. **Pourquoi la Voie 3 est indispensable pour juger une rupture :** sur la pression océanique horaire (`south_atlantic_pressure`, contrôle négatif), la Voie 2 délivre un **faux Grade A** (`d=-4.27`, `stab=0.93`, `wf=0.75`) et le score composite `c65` de la Voie 1 monte à `3.59` (plus haut que le Nil `1.68`). Seule la Voie 3 (`ARIMA(1,1,0)` + grade composé) rejette proprement ce faux positif en **Grade D**. De même, sur le bruit blanc pur (`null_data`), la Voie 2 renvoie un faux **C**, la Voie 1 classe quand même `criticality`, et seule la Voie 3 tranche en **Grade D** (`p_adj = 1.0`).
2. **Pourquoi `T_log = (d − 4)·log(n)` non calibré induit en erreur :** sur du bruit blanc pur (`null_data`), la Voie 2 affiche `T_log = -11.65` (donnant l'illusion d'une forte saturation) simplement parce que les estimateurs 1D valent `~1.8` et que la référence est fixée à `4`. Dans la Voie 3, le `T_log` calibré contre nul de permutation donne `-0.94` (`p = 0.077`, non significatif), et sur le Nil il donne `-0.31` (`p = 0.385`), prouvant que la rupture du Nil (1899) est un **saut de niveau**, pas un changement de rugosité fractale.
3. **Ce que la Voie 1 voit vraiment différemment :** la Voie 1 localise le Nil à **`1898.0`** (exact début du barrage d'Assouan), identifie correctement la pression océanique comme la **seule série en `saturation`** (`Δ = 1.14`, `trio_E = 0.68`, en accord avec le `T_log = -4.14` très lisse de la Voie 3), et révèle sur Kuramoto le plus fort écart de triangulation du panel (`trio_E = 4.93`).
4. **Limites empiriques confirmées de la Voie 1 :** ses seuils fixes (`d_crit ∈ [3.5, 4.5]`, `Δ ∈ [1.2, 3.0]`) classent le bruit blanc pur en `criticality` ; sa comparaison `falsification_vs_null` (`|d_crit − SpectralDimension| > 0.5`) s'allume sur le bruit blanc (`1.06`) et s'éteint sur le Nil (`0.11`) ; son audit `L7b-light` rend `FRAGILE` sur **7/7** jeux (à cause d'une variance élevée de `T0` en walk-forward roulant).
5. **Gain de vitesse massif entre Voies 1–2 et Voie 3 :** `0,8–6,1 s` en Voie 3 contre `117–212 s` en Voie 1 et Voie 2 (**35× à 100× plus rapide**), car la Voie 2 force un Monte Carlo de 200 trajectoires non vectorisées sur chaque flux à chaque appel (ce qui rend même son `--self-test` supérieur à 8 minutes sur `n=1000`, contre ~5 s pour la Voie 3).

### 3.4 Évolution mesurée : Voie 1.1 (`v6.6.0` holographique calibrée) vs Voie 1 (`v6.5.0`)

La **Voie 1.1** ([`tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py`](tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py)) conserve l'esprit exploratoire de la Voie 1 (4 classes d'ancres, `Delta`, triangulation, `H0_UnionFind` autonome, CSD, redondance) tout en corrigeant ses trois défauts mesurés (`3/3` tests unitaires dans `tests/test_voie1_calibrated.py`, résultats dans `results/voie1_v660_panel/`) :

| Série | Temps `v6.5.0` $\to$ **`v6.6.0`** | `L7b` `v6.5.0` $\to$ **`v6.6.0`** | Régime `v6.5.0` $\to$ **`v6.6.0` calibré** | `Delta` (`p_perm` / `p_ar1`) | `H0_UnionFind` |
|---|---|---|---|---|---|
| `demo_step` | `173 s` $\to$ **`4.00 s`** (43×) | `FRAGILE` $\to$ **`ROBUSTE`** (`T0=100.0`) | `criticality` $\to$ `linear_autocorrelated` | `0.335` (`0.025` / `0.675`) | `1.726` |
| `null_data` (bruit blanc) | `176 s` $\to$ **`3.69 s`** (48×) | `FRAGILE` $\to$ **`REJETE_NUL ✓`** | `criticality` $\to$ **`null_indistinguishable ✓`** | `0.328` (`0.575` / `0.675`) | `2.054` |
| `trend_break` | `210 s` $\to$ **`5.67 s`** (37×) | `FRAGILE` $\to$ `MODERE_EXPLORATOIRE` | `divergence` $\to$ `null_indistinguishable` | `0.580` (`0.225` / `0.300`) | `1.968` |
| `real_nile_flow` | `124 s` $\to$ **`2.77 s`** (45×) | `FRAGILE` $\to$ **`ROBUSTE`** (`T0=1899.0`) | `criticality` $\to$ `null_indistinguishable` | `0.511` (`0.975` / `0.850`) | `2.070` |
| `real_tools_cpu_transistors` | `211 s` $\to$ **`3.41 s`** (62×) | `FRAGILE` $\to$ `MODERE_EXPLORATOIRE` | `criticality` $\to$ `null_indistinguishable` | `0.218` (`0.400` / `0.425`) | `1.982` |
| `south_atlantic_pressure` | `188 s` $\to$ **`6.29 s`** (30×) | `FRAGILE` $\to$ **`REJETE_NUL ✓`** | `saturation` $\to$ `null_indistinguishable` | `0.051` (`0.350` / `0.125`) | `1.390` |

---

## 4. Cadre théorique complet sur `T_log` : du concept original à la calibration

Le corpus théorique `T_log` du dépôt compte **3 fichiers dédiés** (plus ce Livre Blanc, qui fait office de 4e document de synthèse unifiant l'ensemble) :

1. **[`theory/original/TLog_original.txt`](theory/original/TLog_original.txt)** *(407 lignes, 17,7 Ko)* — rassemble **3 textes fondateurs** en un seul document :
   - **Taxonomie des 4 classes d'estimateurs (L1–L154) :** Classe 1 *Saturation* ($d < 4$ : Higuchi, Katz, Petrosian, Sevcik, Box-Counting, DFA, Entropie permutée), Classe 2 *Criticité* ($d \approx 4$ : $D_2$, Grassberger–Procaccia, $D_1$, Visibility Graph, TwoNN, DANCo, Fisher), Classe 3 *Divergence* ($d > 4$ : Levina–Bickel, PCA intrinsèque, Local PCA, Graphe cluster-growing, Homologie persistante, MFA, Kolmogorov LZ), Classe 4 *Null* (référence spectrale : $\beta$, Hurst, SampleEn, Lyapunov, $\Delta\alpha$, spectre de singularités).
   - **Manifeste fondateur (L160–L264, auteur TagPrint) :** introduit la formule conceptuelle $T_{\log,\text{concept}}(n, d) = (d - 4)\ln(n)$ avec trois régimes qualitatifs : *Saturation* ($T_{\log} < 0$, confinement), *Criticité* ($T_{\log} \approx 0$, transition), *Divergence* ($T_{\log} > 0$, instabilité), en reconnaissant explicitement dès l'origine son statut **heuristique** et le fait que la pertinence de $d_{\text{crit}} = 4$ reste à prouver empiriquement.
   - **Voie 1 (Dimension fixe / Loupe de surface) vs Voie 2 (Triangulation d'Échelle / Phase Holographique / Vecteur de Tension, L268–L404) :** rejette la moyenne unique comme écrasement de l'information, défend la **non-convergence entre ancres comme signal** et propose de lire l'écart entre basses et hautes dimensions comme champ de tension.
2. **[`theory/calibrated/TLOG_calibrated_v7.4.0.md`](theory/calibrated/TLOG_calibrated_v7.4.0.md)** — spécification longue et exacte de l'implémentation calibrée de la Voie 3 (corrigée en `v7.4.0` : liste exacte des 13 estimateurs `is_dim=True`, hors `MFA` et `MFDFASpectrum`).
3. **[`docs/tlog_spec.md`](docs/tlog_spec.md)** — source de vérité canonique distinguant strictement :
   - **`T_log`** (canonique, Voie 3) :
     $$T_{\log} = (d_{\text{median}} - d_{\text{null,median}}) \ln(n), \qquad z = \frac{d_{\text{median}} - d_{\text{null,median}}}{\max(\sigma_{\text{null}}, 10^{-6})}$$
     avec `n_perm = 25` (plancher de *p*-valeur `1/26 ≈ 0.0385` = limite de résolution, jamais une preuve), non-votant dans `grade_evidence()`.
   - **`T_log_concept`** (théorique, `TLog_original.txt` & Voie 1) : $(d - 4)\ln(n)$ avec référence fixe $d_{\text{crit}} = 4$.

*Note de traçabilité archivistique :* le code source de la Voie 1 (`universal_v6.5.0_cohen.py`) cite également un document historique externe `PROTOCOL_composite_v65_895.md` (formule en lecture seule $C_{\text{run}} = \text{maxsep} + 0.50\,\text{MC} + 0.50\,\text{robustness} + 0.25\,L7a_{\text{signé}}$, lignes 3392 et 11966) qui n'a jamais été déposé dans ce dépôt ; la formule exacte reste toutefois documentée et exécutable directement dans le code de la Voie 1.

---

## 5. Spécification détaillée de la Voie 1 — Exploration holographique (`v6.5.0`)

- **Fichier :** [`tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py`](tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py) (`VERSION_MASTER = "v6.5.0-L7aL7b-CohenD-short"`).
- **Architecture interne (13 101 lignes, 196 fonctions) :**
  - **Noyau hérité `v3.5.4-H1` + bascule Cohen-d (`v6.0.0`) :** questions `Q1–Q6`, fenêtre de Theiler ($1/\varphi \approx 0.618$), Monte Carlo harmonique guidé (`HARMONIC_PROB = 0.45`, constantes `φ, π, e, √2, √3`), optimisation MC des paramètres de scan, cascade 5 seuils (escalier du diable $T_{-2}, T_{-1}, T_0, T_{+1}, T_{+2}$) avec conversion en unités brutes du contrôle (`thresholds_in_control_units`) et alerte de non-monotonie.
  - **Lecture holographique bicouche (`compute_holographic_tension_state`, L7967–8300) :**
    - *Couche géométrique :* partition formelle `ESTIMATOR_CLASSES` (29 noms) et `DIMENSION_FOR_TLOG` ; calcule `D_vector = (d_sat, d_crit, d_div, d_null)`, `Delta = d_div - d_sat`, `T_log` par estimateur et par classe, diagnostic d'aveuglement Voie 1 (`voie1_blind_risk`), et **triangulation 3 ancres** configurable (`--triangulation default|robust|noise_robust|fast|...`).
    - *Couche relative :* z-score croisé des 29 médianes + Cohen's *d* entre classes (incluant `KolmogorovLZ` et `PermutationEntropy` hors `T_log`).
    - Statut assumé dans le code lui-même (L7963) : *« heuristique, triangulation seulement, pas une preuve »*.
  - **Modules d'analyse dynamique spécifiques à la Voie 1 :**
    - **CSD (*Critical Slowing Down*)** multi-indicateurs avec calibration synthétique (`compute_csd_consensus_diagnostics`, `compute_csd_estimator_consensus`).
    - **Redondance des 29 estimateurs** (`compute_estimator_redundancy` $\to$ matrice Spearman + clustermap).
    - **Homologie persistante $H_0$ autonome (union-find)** sans `ripser` (`persistent_homology_dimension`, L2753) et variante angulaire heuristique `danco_dimension` (L2590, distincte du DANCo KL de Ceruti et al.).
    - **Multi-horizons `L1–L6` (horizons `1..12`) + `L7a-COHERENCE` / `L7b-ROBUSTESSE` (`off|light|full`)** avec `semantic_split` (signale les désaccords entre cible et régime) et `adaptive_walk_forward_validation`.
    - **Validation harmonique intégrée** (ancien `harmonic_progress.py` fusionné verbatim, opt-in via `--harmonic-validation`).
    - **Générateurs physiques hors cœur (`--generate-example ising|lorenz|kuramoto|logistic|all`)** : Ising 2D Metropolis, Lorenz RK4, Kuramoto, carte logistique stochastique.
    - **Exports complets :** `master_results.json`, `reading_synthesis.json`, `universal_master_report.txt`, `df_feat.csv`, `estimator_redundancy.*`, `csd_consensus.*`, plus 10+ graphiques PNG et un `dashboard.html` optionnel.

### 5.1 Voie 1.1 — Exploration holographique calibrée (`v6.6.0`)

- **Fichier :** [`tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py`](tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py) (`VERSION_V11 = "v6.6.0-holographic-calibrated"`), laissant `v6.5.0` intacte comme référence d'origine.
- **Améliorations apportées :**
  1. **Calibration double-nul (`Delta` & Trio)** contre permutations temporelles **et** substituts `AR(1)` appariés (`n_null = 39`) : le bruit blanc est désormais classé `null_indistinguishable` au lieu de `criticality`.
  2. **Audit `L7b-ROBUSTESSE-v6.6.0` discriminant :** s'appuie sur `p_scan`, stabilité multi-fenêtres (`>= 0.60`), substitut `AR(1)`/`ARIMA(1,1,0)`, split-half et monotonie (`ROBUSTE` sur saut franc & Nil, `REJETE_NUL` sur bruit blanc et pression météo).
  3. **Intégration de `H0_UnionFind`** (homologie persistante $H_0$ autonome sans `ripser`), CSD vectorisé et matrice de redondance rapide (**30–60× plus rapide** que `v6.5.0`).

---

## 6. Spécification détaillée de la Voie 2 — Socle minimaliste P1–P8 (`v7.1.5`)

- **Fichier :** [`tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py`](tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py) (`VERSION = "v7.1.5-universal-audit"`).
- **Rôle dans le projet :** première implémentation « table rase » supprimant les 5 prieurs de domaine de la Voie 1 (`DOMAIN_LEVEL_WEIGHTS`, `DOMAIN_LEXICON`, signe par nom de colonne, prieur harmonique MC, défauts Ising/Close) et instaurant les **8 principes P1–P8**.
- **Ce qu'elle contient :**
  - Contrat universel neutre (`load_universal_dataset`), test d'invariance au renommage (P3), fenêtres relatives à $n$ (`n/10, n/5, n/3`).
  - Scan Cohen-d mono-canal (`level_shift`) + permutation scan (`50` tirages en `fast`), cascade 5 seuils, 29 estimateurs + `L7_interactions` toujours exécutés.
  - Suite `estimator_validation_suite()` (MC uniforme sur 3 cohortes *initial / pre / post* avec `>= 200` chemins + 4 tests historiques Step 1–4 + $F_1/F_2$ bruts) exécutée **systématiquement** sur chaque flux dans `analyze()`.
  - Verrou `predict_universal()` exigeant `>= 5` réplications de grade A/B.
- **Limites connues (prouvées au §3) :** mono-canal uniquement, `T_log = (d_med − 4)·log(n)` non calibré, pas de correction de Holm, pas de substitut `AR(1)` / `ARIMA(1,1,0)`, pas de plancher `p > 0.05 -> Grade D`, et lenteur due au MC 3 cohortes non vectorisé imposé à chaque appel.

---

## 7. Spécification détaillée de la Voie 3 — Instrument calibré (`v7.6.0`, canonique)

### 7.1 Principes fondateurs (P1–P8) et architecture modulaire

La Voie 3 réside dans `universal_log/` (15 modules, ~6 320 lignes, 13 symboles publics dans `universal_log/__init__.py`) et est compilée à l'identique dans `monoliths/UNIVERSAL_LOG_v7.6.0_universal.py` et `.ipynb` :

- **P1 :** Zéro prieur ou lexique de domaine.
- **P2 :** Zéro poids ajusté à la main (`stability_weight = 1 / (1 + CV)` ou poids égaux).
- **P3 :** Direction = signe empirique de Cohen's *d*, vérifiée à l'exécution par `invariance_rename_test` sur le **canal structurel actif**.
- **P4 :** Zéro prieur harmonique (`--harmonic-ablation` uniquement comme perturbation comparative).
- **P5 :** Falsification d'abord (contrôle des faux positifs prioritaire sur la sensibilité).
- **P6 :** Effet + IC95% bootstrap + *p*-valeur corrigée scan et Holm.
- **P7 :** Reproductibilité déterministe (`SeedSequence`, SHA-256, `MANIFEST.sha256`).
- **P8 :** `T_log` calibré contre nul permutationnel, strictement diagnostique (jamais votant dans le grade).

### 7.2 Les 5 canaux structurels et les portes de routage gelées (`DEFAULT_ROUTING_GATES`)

En `detection_mode="auto"`, `scan_structural_channels()` évalue jusqu'à 5 canaux sans prieur de domaine : `level_shift`, `detrended_jump`, `slope_break`, `volatility_shift`, et `deseasonalized_shift` (si une fréquence FFT dominante existe). Le sélecteur `_auto_select_primary_scan()` s'appuie sur **13 constantes gelées** (`DEFAULT_ROUTING_GATES`, vérifiables par `python -m universal_log --describe-limits`), **jamais retouchées post-hoc** :

| Canal | Portes gelées (`DEFAULT_ROUTING_GATES`) | Modèle nul de scan |
|---|---|---|
| `slope_break` | `slope_min_abs_rho = 0.85`, `slope_max_phi_within = 0.45`, `slope_min_abs_t = 4.0` | `residual_block_permutation_scan` |
| `detrended_jump` | `jump_min_phi_raw = 0.55`, `jump_max_phi_dy = -0.15`, `jump_min_abs_d = 2.0`, `jump_min_t = 4.0` | `residual_block_permutation_scan` (`base + résidus permutés`) |
| `volatility_shift` | `vol_min_phi_raw = 0.70`, `vol_max_abs_phi_dy = 0.25`, `vol_min_abs_d = 0.50` | `target_permutation_scan` |
| `deseasonalized_shift` | `deseas_min_dom_frac = 0.50`, `deseas_min_abs_d = 0.80`, `deseas_min_ratio = 1.50` | `target_permutation_scan` |
| `level_shift` | Canal par défaut (`mean`) | `target_permutation_scan` |

### 7.3 Raffinement 2 phases, Holm–Bonferroni, Falsification symétrisée & Grade A–D

1. **Raffinement en 2 phases :** écran Stage-1 (`200` permutations, plancher `1/201 ≈ 0.005`), suivi d'un tirage Stage-2 indépendant (`2 000` permutations, plancher `1/2001 ≈ 0.0005`, graine fraîche `SeedSequence`) uniquement si `p_screen <= 0.10`.
2. **Correction de multiplicité Holm–Bonferroni :** appliquée sur la famille des $m \in \{4, 5\}$ canaux évalués $\to$ `p_channel_adjusted`.
3. **Suite de falsification symétrisée par canal actif (`falsification.py`) :**
   - `white_noise_null`, `shuffled_target_null`, `permuted_control_same_cut`, `split_half` évaluent exactement la **même statistique que le détecteur actif**.
   - **Substitut autocorrélé (`ar1_surrogate_null`, durci en `v7.6.0`) :** applique la **correction de biais fini de Kendall / Marriott–Pope** ($\hat{\phi}_{\text{corr}} = \min(0.99, (m\,\hat{\phi}_{\text{within}} + 1)/(m - 3))$) avant de sélectionner entre `AR(1)` stationnaire, `ARIMA(1,1,0)` intégré ($\hat{\phi}_{\text{corr}} \ge 0.75, \phi_{\Delta y} \ge 0.25$), et substituts **appariés brut-vers-volatilité** sur `volatility_shift` (`vol_arima_0_1_0` dès que $\hat{\phi}_{\text{corr}} \ge 0.85$ ou $\hat{\phi}_{\text{global}} \ge 0.95$ avec $|\phi_{\Delta y}| < 0.25$, `vol_arima_1_1_0`, ou `vol_ar1`) passés par `_volatility_deviation_series()`.
   - **Contrôle monotone sur série active (P0.2) :** Spearman $|\rho_{\text{active}}| \ge 0.85$ calculé sur la série transformée active (`deseasonalized_shift`, `volatility_shift`) et brute.
   - **Stabilité multi-fenêtres** (`>= 0.60`) et **Walk-Forward** (`mean_f1 >= 0.50` sur `>= 2` splits votants).
4. **Règles de grade conservatrices (`grade_evidence`, `v7.4.0`) :**
   - **A :** 5/5 vérifications principales OK, aucun drapeau de falsification.
   - **B :** $\ge 4/5$ vérifications ou plafond monotone (`|rho_active| >= 0.85`) sur détecteur hors `level_shift` (ex. `deseasonalized_shift`, `slope_break`).
   - **C :** 3/5 vérifications, ou plafond unique (`level_shift` monotone $|\rho| \ge 0.85$, stabilité $< 0.60$, walk-forward insuffisant, échec isolé AR(1)/ARIMA ou split-half).
   - **D (pas de preuve) :** $< 3/5$ vérifications, `p_channel_adjusted > 0.05` (plancher strict), **ou échec composé de falsification (`v7.4.0`)** : échec `AR(1)/ARIMA(1,1,0)` combiné à instabilité / walk-forward / bruit blanc / split-half opposé, ou instabilité (`< 0.60`) combinée à split-half opposé significatif.

### 7.4 Inventaire exact des 29 estimateurs, L1–L7 et `predict_universal()`

- **13 estimateurs de dimension uniques (`is_dim=True`)** — évalués en simple passe pré/post-$T_0$ dans `L5` par défaut (`apply_dimension_estimators`) et utilisés par `compute_tlog()` : `Higuchi`, `DFA`, `Katz`, `Petrosian`, `Sevcik`, `BoxCounting`, `CorrelationD2`, `GrassbergerProcaccia`, `InformationD1`, `LevinaBickel`, `TwoNN`, `PCA_Participation`, `LocalPCA`.
- **14 estimateurs descriptifs (`is_dim=False`, opt-in `--complexity-diagnostics`) :** `Hurst`, `SampleEn`, `PermutationEntropy`, `LyapunovRosenstein`, `SpectralBeta`, `KolmogorovLZ`, `VisibilityGraph`, `FisherDimension`, `GraphCluster`, `MFA`, `MFDFASpectrum`, `Autocorr1`, `Skewness`, `Kurtosis`.
- **1 stub permanent + 1 fallback autonome déclarés (`--describe-limits`) :** `Danco` reste un stub permanent renvoyant `NaN` ; depuis **`v7.5.0`**, `PersistentHomology` (`is_dim=False`, non-votant) utilise `ripser` s'il est installé et bascule sinon automatiquement sur le calcul autonome $H_0$ par union-find (`est_h0_union_find`, zéro dépendance).
- **L1–L7 & `predict_universal()` :** `L1–L4` résument direction, magnitude, régime, force du signal ; `L5` fournit le contraste 13 dimensions autour de $T_0$ (non-votant) ; `L6` est volontairement verrouillé dans `analyze()` ; `L7` (fenêtres glissantes) et `predict_universal()` exigent `--complexity-diagnostics` (`>= 5` réplications A/B avec `question_id`/`protocol_id` explicites). Sur les 4 cohortes empiriques testées (`fmri_14_subjects`, `occupancy_temperature`, `occupancy_light` avec/sans drapeau), `predict_universal()` renvoie **`4/4 status = refused`**.

---

## 8. Corpus de validation, Ablation gelée, 6 Holdouts, SOTA 0 % FPR, Monte Carlo 1,4 % FPR & Audit PDAC

### 8.1 Jeux synthétiques (`datasets/`, 9 séries, `v7.5.0`, `fast`, `58.37 s` au total)

Répartition : **4 A, 2 C, 3 D** (`9/9` exécutés sans erreur) :
- **Grade A (4) :** `demo_step` (`100.0`, `d=+25.71`), `medical_biomarker` (`120.0`, `d=+4.77`), `multivariate_system` (`150.0`, `d=+2.07`), `web_traffic` (`90.0`, `d=+4.50`).
- **Grade C (2) :** `demo_logistic` (`102.0`, transition lisse monotone), `trend_break` (`154.0`, `slope_break`).
- **Grade D (3) :** `null_data` (`p_adj=1.0`, contrôle négatif réussi), `sensor_temperature` (`detrended_jump`, rejeté après symétrisation du nul bruit blanc), `finance_stock` (`150.0`, `volatility_shift`, rétrogradé C$\to$D en `v7.5.0` par `vol_arima_0_1_0` `p=0.075` + walk-forward `1/4` split votant).

### 8.2 Jeux réels multi-domaines (`datasets_real/`, 19 séries, `v7.6.0`, `fast`)

Répartition `v7.6.0` : **2 A, 2 B, 7 C, 8 D** (zéro régression sur les 4 signaux forts A/B : Nil **A**, GPU SGEMM **A**, Airline **B**, Banquise **B** ; `real_uk_driver_deaths` et `real_animal_beaver` resserrés C$\to$D sous correction de Kendall, temps `1.32 s` à `7.61 s` ; table dans [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md)) :
- **Grade A (2) :** `real_nile_flow` (`1899.0`, `level_shift`, `d=-2.96`, `WF=1.00`, `Stab=0.88`, `3.04 s`) et `real_gpu_sgemm_kernel` (`212.0`, `volatility_shift`, `d=+0.72`, `WF=1.00`, `Stab=0.99`, `4.38 s`).
- **Grade B (2) :** `real_airline_flights` (`1955.75`, `deseasonalized_shift`, `d=+3.93`, `2.31 s`) et `real_arctic_seaice` (`2005.0`, `deseasonalized_shift`, `d=-1.99`, rétrogradé A$\to$B par P0.2 Spearman actif $\rho=-0.89$, `3.19 s`).
- **Grade C (9) :** `real_uk_driver_deaths`, `real_dowjones`, `real_arctic_seaice_sep`, `real_cancer_breast` (`slope_break`), `real_molecule_esol`, `real_plant_treering`, `real_animal_beaver`, `real_ecology_airquality`, `real_tools_cpu_transistors` (plafond monotone).
- **Grade D (6) :** `real_sunspots`, `real_healthexp_us_jp`, `real_cancer_melanoma` (`p_screen=0.045 -> p_refined=0.062 -> p_adj=0.187`), `real_fungi_yeast` (`p_screen=0.517`, `1.17 s`), `real_animal_lynx`, `real_ecology_lakehuron`.

### 8.3 Ablation des portes gelées (`tests/run_ablation.py --ablation`, `v7.4.0`)

- **52 perturbations ($\pm 10\%$, $\pm 20\%$) $\times$ 28 séries vues = 1 456 évaluations** (`results/ablation/gate_ablation_summary.csv`).
- **42 / 52 perturbations :** zéro changement de détecteur, de localisation et de grade.
- **0 hausse de grade (`n_grade_rose = 0`)** sur l'ensemble des 1 456 évaluations.
- **Frontières sensibles documentées sans retouche :** `slope_min_abs_rho` (`-10%/-20%` baisse `demo_step`/`medical_biomarker` A$\to$C), `vol_min_phi_raw` (`+10%/+20%`) et `vol_max_abs_phi_dy` (`-10%/-20%`) baissent `real_gpu_sgemm_kernel` A$\to$C.

### 8.4 Chronologie transparente des 6 holdouts aveugles SHA-256 (`0/15` faux A/B)

Chaque cohorte a été verrouillée par empreinte SHA-256 (code + données) **avant** une lecture unique. Les échecs partiels des générations précédentes sont conservés sans retouche comme preuve du processus scientifique :

| Cohorte | Dossier | Nb séries | Résultat mesuré | Leçon scientifique tirée |
|---|---|---|---|---|
| **Génération 1** (`v7.2/v7.3`, R datasets) | `datasets_holdout/` | 8 | `1 A` (`ukgas`), `3 B` (`usaccdeaths`, `austres`, `johnsonjohnson`), `4 D` (`discoveries`, `nottem`, `geyser`, `lh`) | Valide le filtre sur séries R inédites, mais montre que les tendances monotones (`austres`, `johnsonjohnson`) restaient en B. |
| **Génération 2** (`v7.3.1`, hors-R) | `datasets_holdout_v731/` | 8 (2 NEG-CTRL) | `0 A, 0 B, 6 C, 2 D` (`brain_bold` **D**, `pacific_pressure` **C**) | Révèle qu'un contrôle négatif météo autocorrélé s'arrêtait en **C** (échec partiel) au lieu de **D**. |
| **Génération 3** (`v7.3.2`, météo horaire) | `datasets_holdout_v732/` | 4 (2 NEG-CTRL) | `0 A, 0 B, 4 C, 0 D` (`midatlantic_pressure` **C**, `central_pacific_temp` **C**) | Confirme que l'AR(1) stationnaire ne suffit pas contre les diffusions lisses à inertie et qu'un double échec de falsification doit tomber en **D** $\to$ motive `v7.4.0`. |
| **Génération 4** (`v7.4.0`) | `datasets_holdout_v740/` | 6 (3 NEG-CTRL) | **`3/3` NEG-CTRL en D** (`south_atlantic_pressure` via `ARIMA(1,1,0)`, `indian_ocean_temp` via `AR(1)`+instab, `brain_net2_rh` via `p=0.79`) ; tests : `tokyo_solar` **D**, `nairobi_rain` **C**, `usgs_eq_m45_2022` **A** (`day=110`, `d=-1.17`, `Stab=0.91`) | Première génération où **100 % des contrôles négatifs** (météo horaire + BOLD cortical) sont rejetés en **Grade D** sans retoucher aucune porte gelée. |
| **Génération 5** (`v7.5.0`) | `datasets_holdout_v750/` | 7 (4 NEG-CTRL) | **`0/4` faux A/B** (`3/4` NEG-CTRL en **D** : `pure_random_walk_s999` via `vol_arima_0_1_0 p=0.557`, `southern_ocean_temp` via `vol_arima_0_1_0 p=0.164`, `brain_net3_lh` via `p=0.222` ; `1/4` échec partiel **C** : `north_pacific_pressure` via `arima_1_1_0 p=0.085`) ; tests : `sydney_solar_2022` **C**, `lima_temp_2022` **D**, `usgs_eq_m45_2024` **D** | Valide en aveugle le substitut `vol_arima_0_1_0` (`0/4` faux A/B). |
| **Génération 6** (`v7.6.0`, **actuelle**) | `datasets_holdout_v760/` | 7 (4 NEG-CTRL) | **`4/4` (100 %) NEG-CTRL en D** (`norwegian_sea_pressure` via `arima_1_1_0 p=0.920`, `tasman_sea_temp` via `vol_arima_0_1_0 p=0.080`, `brain_net4_rh` via `ar1 p=0.985`, `pure_rw_n200_s2026` via `ar1 p=0.114`) ; tests : `capetown_solar_2023` **C**, `reykjavik_temp_2023` **D**, `usgs_eq_m45_2025` **D** | Valide la correction de biais fini de Kendall/Marriott–Pope sur 4 nouveaux contrôles négatifs (météo horaire + BOLD + marche aléatoire $n=200$) : **100 % rejetés en Grade D**, portant le bilan cumulé hors-échantillon à **`0/15` faux A/B** sur 5 générations. |

### 8.5 Benchmark externe contre l'état de l'art (`tests/run_sota_benchmark.py`, 20 séries, `v7.6.0`)

Comparaison en boîte noire (cœur `v7.5.0` gelé intact, `datasets_holdout_v760/HOLDOUT_MANIFEST.sha256` 7/7 vérifié, zéro porte de routage modifiée) face à 5 détecteurs standards de la littérature sur **10 contrôles négatifs** (bruit blanc, AR(1) $\phi=0.85$, marche aléatoire $\phi=1.0$, levure, 2 séries BOLD corticales, 4 séries météo horaires/journalières) et **10 transitions connues** (synthétiques, réelles et physiques haute résolution : Ising 2D `L=24`, Kuramoto `N=120`, logistique `n=120`). Rapport complet : [`results/sota_benchmark/sota_comparison_report.md`](results/sota_benchmark/sota_comparison_report.md).

| Méthode | Faux positifs (10 NEG-CTRL) | **FPR** | Détections (10 POSITIVE) | **TPR** |
|---|---:|---:|---:|---:|
| **`UNIVERSAL_LOG v7.6.0` (Grade A/B)** | **0 / 10** *(9 Grade D, 1 Grade C sur `syn_random_walk`)* | **0 %** | 6 / 10 *(+ 3 localisées en Grade C : Ising `2.38`, Logistique `3.04`, `trend_break` `154` ; GPU SGEMM préservé **A**)* | 60 % |
| **`ruptures` PELT-RBF (`3 log n`)** | 4 / 10 | 40 % | 8 / 10 *(manque le Nil et la banquise)* | 80 % |
| **Pettitt rank test (`α = 0.05`)** | 7 / 10 | 70 % | 10 / 10 | 100 % |
| **CUSUM Brownian bridge (`α = 0.05`)** | 7 / 10 | 70 % | 10 / 10 | 100 % |
| **Andrews Sup-F / Bai–Perron (`α = 0.05`)** | 7 / 10 | 70 % | 10 / 10 | 100 % |
| **`ruptures` PELT-L2 (BIC)** | **9 / 10** *(jusqu'à 15 ruptures sur BOLD)* | **90 %** | 10 / 10 | 100 % |

- **Gain mesuré `v7.4.0` $\to$ `v7.5.0` :** en remplaçant le substitut AR(1) post-transformation par un **substitut apparié brut-vers-volatilité (`vol_arima_0_1_0`)** qui passe une marche aléatoire brute simulée par `_volatility_deviation_series()`, l'unique faux positif `v7.4.0` (`syn_random_walk` Grade A) est rétrogradé en **Grade C**, portant le taux de faux positifs à **`0 / 10` (0,0 % FPR)** contre `40 %` à `90 %` pour les méthodes SOTA, tout en conservant `real_gpu_sgemm_kernel` en **Grade A (`T0 = 212.0`)**.
- **Compromis conservateur assumé :** sur les transitions physiques continues (`ising_2d_L24_n100` $T_0=2.38$ vs $T_c=2.27$, `logistic_n120` $T_0=3.04$ vs $r_1=3.00$) et les ruptures de pente (`trend_break` $T_0=154$), l'instrument localise avec précision mais plafonne volontairement en **Grade C**.

### 8.6 Étude de falsification : Triangulation (`d_intrinsic − d_fractal`) & `H0_UnionFind` (`tests/run_triangulation_study.py`, 18 séries)

Pour tester rigoureusement l'intuition centrale de `TLog_original.txt` sans toucher au grade A–D, nous avons confronté l'écart `spread = d_intrinsic − d_fractal` et l'homologie persistante autonome **`H0_UnionFind`** (extraite de la Voie 1, zéro dépendance `ripser`) contre **deux modèles nuls** (`n_null = 39` permutations temporelles + `n_null = 39` substituts AR(1) appariés). Rapport complet : [`results/triangulation_study/triangulation_report.md`](results/triangulation_study/triangulation_report.md).

| Famille | Nb séries | `spread` vs Permutation (`p <= 0.05`) | `spread` vs AR(1) (`p <= 0.05`) | `H0_UnionFind` vs Permutation | **`H0_UnionFind` vs AR(1)** |
|---|---:|---:|---:|---:|---:|
| **`LINEAR_NULL`** (bruit blanc, AR(1) 0.5/0.9, marche aléatoire, sinus, droite) | 6 | 2 / 6 | 2 / 6 *(sinus, droite)* | **0 / 6** | **0 / 6 (0 % FPR)** |
| **`REAL_NEG`** (BOLD cortical `brain_net2_rh`, pression Atlantique Sud) | 2 | 0 / 2 | 1 / 2 *(pression)* | 1 / 2 | **0 / 2 (0 % FPR)** |
| **`PHYSICS_NL`** (Lorenz-63, Logistique chaos, Ising 2D `L=24`, Kuramoto, Bifurcation log.) | 5 | 2 / 5 | **5 / 5** *(décalage négatif)* | 4 / 5 | **5 / 5 (100 % TPR)** |
| **`REAL`** (Nil, GPU SGEMM, banquise, Dow Jones, levure) | 5 | 3 / 5 | 4 / 5 | 1 / 5 | 2 / 5 *(GPU, Dow Jones)* |

- **Verdict honnête sur la triangulation (`spread`) :** sur les 5 systèmes physiques non-linéaires, `spread` diffère bien du nul AR(1) (`5/5`), **mais avec un signe négatif** (l'attracteur déterministe bas-dimensionnel effondre `d_intrinsic` vers `~1.0–1.3`, à l'inverse d'une « divergence > 4 ») et déclenche aussi sur des courbes déterministes linéaires (`pure_sine`, `linear_trend` : `2/6`).
- **Résultat exploratoire initial sur `H0_UnionFind` (18 séries) :** `0/8` faux positifs et `5/5` détections physiques contre un nul `AR(1)` simple — résultat immédiatement soumis ci-dessous à une **réplication aveugle indépendante contre substituts IAAFT**.

#### 8.6.1 Étude de réplication aveugle `H0_UnionFind` vs Permutation, AR(1) et IAAFT (`tests/run_h0_replication_study.py`, 26 séries inédites)

Pour éviter tout biais d'optimisme sur le résultat initial de 18 séries, `est_h0_union_find` a été évalué en aveugle sur **26 nouvelles séries** (9 contrôles linéaires/stochastiques inédits : gaussien, uniforme, log-normal, AR(2), ARMA(1,1), bruit rose $1/f$, mouvement brownien, GARCH(1,1), multi-sinus ; 4 contrôles négatifs réels : BOLD cortical `lh`, pression Pacifique, pression Atlantique Moyen, température océan Indien ; 11 systèmes dynamiques non-linéaires inédits : Rössler, Hénon, Ikeda, carte tente, Mackey–Glass, Van der Pol, Duffing chaotique, double puits stochastique, FitzHugh–Nagumo, Lotka–Volterra, carte standard de Chirikov ; 2 cycles réels : taches solaires, lynx) contre **3 modèles nuls** (`n_null = 39`, `12.09 s`) dont les **substituts IAAFT** (Schreiber & Schmitz 1996, 50 itérations : spectre de puissance **et** distribution marginale exacts). Rapport complet : [`results/h0_replication/h0_replication_report.md`](results/h0_replication/h0_replication_report.md).

| Modèle nul (`n_null = 39`, $\alpha = 0.05$) | Faux positifs (13 contrôles linéaires + réels) | **FPR** | Vrais positifs (13 systèmes non-linéaires) | **TPR** |
|---|---:|---:|---:|---:|
| **Permutation temporelle** | 1 / 13 (`lin_multi_sine`) | 7,7 % | 9 / 13 | 69,2 % |
| **AR(1) gaussien apparié** | 2 / 13 (`midatl_p`, `indian_t`) | 15,4 % | 9 / 13 | 69,2 % |
| **IAAFT (spectre complet + marginale)** | **0 / 13** | **0,0 %** | **3 / 13** (`nl_henon_x`, `nl_tent_map`, `nl_van_der_pol`, tous `p = 0.025`) | **23,1 %** |

- **Verdict scientifique honnête :** face à des substituts AR(1) simples, `H0_UnionFind` capte surtout la non-gaussianité et la corrélation multi-lags (d'où `2/13` faux positifs sur séries météo réelles). Face au test **IAAFT** (le vrai standard pour tester la non-linéarité au-delà du spectre linéaire et de la marginale), `H0_UnionFind` maintient un **FPR strictement nul (`0/13 = 0,0 %`)** et isole nettement les attracteurs à fort repliement/relaxation (`Hénon`, `Tent`, `Van der Pol`, `z = -3.3` à `-4.3`), avec un rappel modéré (`23,1 %`). Ce n'est donc **pas un détecteur universel de chaos**, mais un **descripteur topologique autonome propre, rapide et à 0 % FPR IAAFT**, intégré en `v7.5.0` comme fallback sans dépendance `ripser` dans `est_persistent_homology` (`is_dim=False`, non-votant).

### 8.7 Vitrine externe inédite : NOAA GML Mauna Loa CO2 mensuel (`1958–2026`, $n = 824$)

Pour illustrer la complémentarité des Voies sur un jeu externe iconique jamais présent dans le dépôt, la courbe de Keeling officielle de la NOAA (`co2_mm_mlo.csv`, mars 1958 – octobre 2026, 824 mois, [`results/showcase_mauna_loa_co2/showcase_summary.json`](results/showcase_mauna_loa_co2/showcase_summary.json)) a été analysée simultanément par la **Voie 3 (`v7.5.0`)** et la **Voie 1.1 (`v6.6.0`)** :

| Voie | Verdict / Grade | Détails mesurés | Interprétation scientifique |
|---|---|---|---|
| **Voie 3 (`v7.5.0`)** | **Grade D** *(rejet propre de rupture discrète)* | `level_shift` (`T0 = 2016.125`, `d = +3.40`, `p_adj = 0.0020`), mais **`ARIMA(1,1,0) p = 0.995`**, `stability = 0.00`, Spearman $\rho = +1.00$ $\to$ échec composé **D** ; `T_log = -4.72` (`z = -31.84`) ; `PersistentHomology (H0_UnionFind) = 1.397` | **Comportement exemplaire :** la courbe de Keeling est une accélération séculaire continue + cycle saisonnier, **pas** une rupture discrète de régime à une date unique. Un détecteur naïf aurait déclaré une fausse rupture ; la Voie 3 rejette l'artefact en **D** tout en mesurant la très forte organisation globale via `T_log = -4.72`. |
| **Voie 1.1 (`v6.6.0`, `8.77 s`)** | **`L7b = REJETE_NUL`** | `regime = linear_autocorrelated`, `Delta = 0.0809` (`p_perm = 0.05`, `p_ar1 = 0.10`), **`H0_UnionFind = 1.3974`**, `csd_detected = true` | Confirme l'absence de bascule discrète (`REJETE_NUL`), identifie une dynamique fortement autocorrélée avec persistance accrue (`csd_detected = true`) et donne exactement le même `H0_UnionFind = 1.3974` que la Voie 3. |

### 8.8 Calibration Monte Carlo grande échelle (`tests/run_mc_calibration.py`, 430 trajectoires, Option A)

Sans modifier aucune porte gelée (`DEFAULT_ROUTING_GATES`), **430 trajectoires stochastiques indépendantes** ont été évaluées sur **`v7.6.0`** (`237.61 s`, 6 cœurs) : **210 simulations nulles** sur 7 régimes (`N = 30` chacune, $n = 200$) confrontées aux 5 détecteurs SOTA, et **220 simulations avec signal** (`N = 20` par point). La correction de biais fini de Kendall/Marriott–Pope (`v7.6.0`) **divise par deux le FPR nul agrégé (`2,9 % → 1,4 %`)** et ramène **tous les 7 régimes nuls sous la barre des `5 %`** (marche aléatoire pure : `10,0 % → 3,3 %`, AR(1) $\phi=0.95$ : `6,7 % → 3,3 %`). Rapport : [`results/mc_calibration/mc_calibration_report.md`](results/mc_calibration/mc_calibration_report.md) · Figure : [`paper/figures/fig2_mc_calibration.png`](paper/figures/fig2_mc_calibration.png).

| Régime nul ($n = 200$, $N = 30$) | `UNIVERSAL_LOG v7.6.0` FPR (A/B) | IC 95 % Wilson | `PELT-RBF` | `Pettitt` | `CUSUM` | `Sup-F` | `PELT-L2` |
|---|---:|---|---:|---:|---:|---:|---:|
| Bruit blanc $\mathcal{N}(0,1)$ | **0,0 %** (`30/30 D`) | [0,0 %, 11,3 %] | 0 % | 3 % | 3 % | 7 % | 3 % |
| AR(1) $\phi = 0.50$ | **3,3 %** (`1 A, 8 C, 21 D`) | [0,6 %, 16,7 %] | 0 % | 40 % | 37 % | 47 % | 67 % |
| AR(1) $\phi = 0.85$ | **0,0 %** (`4 C, 26 D`) | [0,0 %, 11,3 %] | 7 % | 90 % | 93 % | 97 % | 100 % |
| AR(1) $\phi = 0.95$ | **3,3 %** (`1 A, 3 C, 26 D`) | [0,6 %, 16,7 %] | 67 % | 100 % | 100 % | 100 % | 100 % |
| Marche aléatoire `ARIMA(0,1,0)` | **3,3 %** (`1 A, 11 C, 18 D`) | [0,6 %, 16,7 %] | 90 % | 100 % | 100 % | 100 % | 100 % |
| Diffusion `ARIMA(1,1,0)` ($\phi_{\Delta y}=0.65$) | **0,0 %** (`5 C, 25 D`) | [0,0 %, 11,3 %] | 100 % | 100 % | 100 % | 100 % | 100 % |
| Sinusoïde pure ($T=24, \sigma=0.05$) | **0,0 %** (`30/30 D`) | [0,0 %, 11,3 %] | 0 % | 0 % | 0 % | 0 % | 0 % |
| **Agrégé nul (`N = 210`)** | **1,4 % (`3/210`)** | **[0,5 %, 4,1 %]** | **37,6 %** | **61,9 %** | **61,9 %** | **64,3 %** | **67,1 %** |

- **Réduction des faux positifs : 27× à 48×** par rapport aux méthodes SOTA (`1,4 %` contre `37,6 %–67,1 %`), avec **zéro perte de puissance** sur les sauts nets (`95 %`), saisonniers (`95 %`) et ruptures de pente (`100 %`).
- **Courbes de puissance (`N = 220`) :** saut franc ($n=200$) : `0 %` (`SNR=0.5`) $\to$ `5 %` (`1.0`) $\to$ `25 %` A/B / `85 %` A/B/C (`1.5`) $\to$ **`65 %` A/B / `100 %` A/B/C** (`2.0`, erreur médiane `0.0000`) $\to$ **`95 %` A/B** (`3.0`) ; taille ($\text{SNR}=2.0$) : `10 %` ($n=80$) $\to$ `40 %` ($n=120$) $\to$ `65 %` ($n=200$) $\to$ **`95 %`** ($n=400$) ; canaux structurels ($n=240$) : **`95 %` Grade A** (`deseasonalized_shift`), **`100 %` Grade B** (`slope_break`), `35 %` A/B / `60 %` A/B/C (saut de volatilité 3,5× sur AR(1)).

### 8.9 Études de cas externes multi-domaines (`tests/run_real_case_studies.py`, Option D)

Quatre nouvelles séries institutionnelles publiques jamais vues dans le dépôt (en plus de NOAA Mauna Loa CO2 au §8.7) ont été évaluées conjointement par **Voie 3 (`v7.5.0`)** et **Voie 1.1 (`v6.6.0`)** ([`results/real_case_studies/case_studies_report.md`](results/real_case_studies/case_studies_report.md) · [`paper/figures/fig4_real_case_studies.png`](paper/figures/fig4_real_case_studies.png)) :

| Série institutionnelle inédite | Domaine | $n$ | Voie 3 Détecteur & $T_0$ | Substitut ($p$) | **Grade Voie 3** | $T_{\log}$ ($z$) | Voie 1.1 `L7b` | `H0_UnionFind` |
|---|---|---:|---|---|---|---:|---|---:|
| **NASA GISTEMP v4 Température globale (1880–2025)** | Climatologie | 146 | `level_shift` (`2001.0`) | `ar1` (`0.010`) | **C** *(plafond monotone $\rho=0.89$)* | `-2.38` (`-4.95`) | `MODERE_EXPLOR.` | `1.948` |
| **NOAA GML Méthane atmosphérique CH4 (1983–2026)** | Chimie atm. | 518 | `level_shift` (`2021.7`) | `arima_1_1_0` (`0.846`) | **D** *(dérive continue rejetée)* | `-4.70` (`-16.81`) | `REJETE_NUL` | `0.977` |
| **USGS Séismes majeurs $M \ge 6.0$ mensuels (2000–2025)** | Sismologie | 312 | `level_shift` (`2022.5`) | `ar1` (`0.975`) | **D** *(processus quasi-Poisson)* | **`+0.02`** (`+0.20`) | `REJETE_NUL` | `1.540` |
| **OWID CO2 mondial / habitant (1850–2025)** | Macro-énergie | 176 | `volatility_shift` (`1957.0`) | `vol_ar1` (`0.005`) | **C** *(stabilisation post-1945)* | `-3.50` (`-9.22`) | `FRAGILE` | `1.586` |

### 8.10 Diffusion scientifique & Vitrine interactive (Options B & C)

- **Preprint autonome (format JOSS / arXiv) :** [`paper/paper.md`](paper/paper.md), [`paper/paper.bib`](paper/paper.bib) (14 références académiques vérifiées) et 4 figures 300 DPI générées par [`tools/generate_paper_figures.py`](tools/generate_paper_figures.py) (`paper/figures/fig1..fig4.png`).
- **Vitrine GitHub Pages interactive :** [`docs/index.html`](docs/index.html) (générée par [`tools/build_docs_site.py`](tools/build_docs_site.py), publiée sur https://findprint.github.io/2026-11-28/), regroupant les 4 figures 300 DPI et un explorateur embarqué de **10 rapports HTML5/SVG hors ligne** (`docs/reports/*.html`), ainsi que les badges CI / Release / **Open in Colab** dans [`README.md`](README.md).

### 8.11 Audit croisé en lecture seule des données PDAC & HP35 (`tests/run_pdac_v760_audit.py`, Proposition 1)

Sans modifier aucun fichier dans `FindPrint/tlogNext-pdac-phase2` ni `FindPrint/tlogNext-cancer-pdac`, les 10 jeux ouverts prioritaires (TCGA-PAAD `tcga_enriched_p2.csv` vérifié par SHA-256, `joined_kras_allele_survival.csv`, GEO GSE71729 Moffitt, TCGA ESTIMATE ImmuneScore, 2 contrôles nuls appariés `_nul.csv`, et trajectoire biophysique HP35 `n=1000`) ont été ré-évalués par **Voie 3 (`v7.6.0`)** et **Voie 1.1 (`v6.6.0`)** ([`results/pdac_v760_audit/pdac_audit_report.md`](results/pdac_v760_audit/pdac_audit_report.md)) :

- **Contrôles nuls appariés (`2/2` rejetés en D par les deux voies) :** `geo71729_g1_kras_tff1_NUL` (`p_adj=0.856`, **D**) et `tcga_estimate_immunescore_cd8a_NUL` (`p_adj=1.000`, **D**).
- **Candidats seuils locaux `KRAS`/`MTAP` (`5/5` rejetés en D) :** `kras_rank → cea_resid_class` (`p_adj=1.0`), `kras_rank → CEACAM5_log2` (`p_adj=0.692`), `kras_rank → MUC16_log2` (`p_adj=1.0`), `MTAP_log2 → PRMT5_log2` (`p_adj=1.0`), `GEO GSE71729 TFF1` (`p_adj=1.0`) — prouvant qu'une faible corrélation globale de rang (testée par quartiles dans Phase 2) ne correspond **pas** à une rupture de seuil locale discrète `T0` de type transition de phase.
- **Gradient immunitaire `ESTIMATE ImmuneScore → CD8A` (`n=178`) :** signal le plus marqué de l'audit (`d=+1.391`, `ar1 p=0.025`, **Voie 1.1 = `ROBUSTE`** vs nul `REJETE_NUL`), restant prudemment **Grade D** après correction Holm multi-canaux (`p_adj=0.102`).
- **Biophysique HP35 (`n=1000`) :** `Fraction_Native_Contacts_Q` (**Grade C**, `T0=106.0`, `p_adj=0.002`) et `RMSD` (`p_adj=0.002`, seul signal de l'audit classé `nonlinear_criticality` par Voie 1.1).

#### 8.11.1 Réplication multi-cohortes du gradient immunitaire PDAC (`tests/run_pdac_immune_replication.py`, 33 séries, 4 cohortes)

Pour vérifier si le signal `ESTIMATE → CD8A` se comporte comme une rupture discrète réplicable hors-TCGA, **33 analyses en lecture seule** (`CD8A`, `CD8B`, `GZMB`, `IFNG`/`PRF1`) ont été exécutées sur **4 cohortes PDAC indépendantes** (`TCGA-PAAD n=178`, `GEO GSE71729 n=145`, `GEO GSE62452 n=69`, `ICGC PACA-AU n=70`) selon 4 axes (`ESTIMATE_pub`, `leuko_methyl`, axe microenvironnemental non circulaire `microenv_LOFO` excluant les gènes cytotoxiques, et ordre `KRAS_step`) + contrôles nuls appariés + `predict_universal()` ([`results/pdac_immune_replication/pdac_immune_report.md`](results/pdac_immune_replication/pdac_immune_report.md)) :

- **Gradient biologique continu répliqué sur 4/4 cohortes :** forte co-expression monotone Spearman $\rho$ entre microenvironnement immun et `CD8A` (`TCGA +0.799`, `GSE71729 +0.648`, `ICGC +0.610`, `GSE62452 +0.424`) ; anti-corrélation systématique `KRAS → CD8A` (`-0.15` à `-0.35`).
- **Absence de seuil discret de transition de phase :** **`0/24` Grade A/B** en Voie 3 (`1` Grade C : `TCGA ESTIMATE → CD8B` `d=+1.48`, `p_adj=0.0345` ; `23` Grade D), `ROBUSTE` sur Voie 1.1 uniquement sur `TCGA ESTIMATE CD8A/CD8B` (`0/16` sur `leuko_methyl` et les 3 cohortes externes), contrôles nuls `ESTIMATE`/`leuko` rejetés en **D** (`ρ ≈ 0`), et verrou **`predict_universal()` = `refused`** (`motifs = 0`) sur les 6 réplications `CD8A`.
- **Conclusion méthodologique claire :** l'infiltration cytotoxique CD8 dans le PDAC est un **gradient continu**, pas une bascule discrète `T0` — validant l'usage de modèles continus plutôt que d'un détecteur de seuil unique.


### 8.12 Écosystème complet des 14 dépôts GitHub `FindPrint` & Archives théoriques (Propositions 2 & 3)

- **Archive historique en lecture seule (`theory/historical_archive/`) :** rassemble localement les textes fondateurs `TLOG_Tlog_n_d_d4log_n.txt`, `TLOG_InverseTlog_n_d_d4log_n.txt`, `ULR_CONTRAT_D_TLOG_ET_CALIBRATION.md` et `ULR_D_KIND_TAXONOMIE_V5_8.md` (avec empreintes SHA-256).
- **Cartographie complète des 14 dépôts `FindPrint` :** Genèse `T_log` (`BTC_Tlog`, `TLOG`, `T_log-`, `Dissertation-`, `Canvas`, `Simulation-tlog`), Maturation v6 (`Code`, `universal-log-research`), Branche PDAC (`tlogNext-pdac-phase2`, `tlogNext-cancer-pdac`, `pdac-systems-evidence-preclinical` + 2 archivés), et **Instrument calibré canonique (`2026-11-28`, `v7.6.0`)**. Brouillon prêt-à-coller du profil GitHub : [`docs/GITHUB_PROFILE_README_DRAFT.md`](docs/GITHUB_PROFILE_README_DRAFT.md).
- **Durcissement fiabilité & invariance `v7.9.0` (suite à l'audit externe `d02275d`) :** empreinte numérique canonique `values_hash_sha256` + nuls vectorisés `B=100` (invariance bit à bit au renommage CSV et Pandas `< 3.1` `round_trip` ; sur 910 trajectoires : nuls univariés inchangés à `3/210`, signaux A/B `112/220 → 129/220`, multi-régimes `6/160` & `77/80`, multivariés `6/180` & `60/60`), régression OLS sur l'axe physique `x` + nul de courbure quadratique $H_{0,\text{quad}}$ (`30/30 → 0/30` sur saut de cadence ×4, `10/30 → 0/30` sur parabole lisse), PDAC corrigé avec **40 permutations patient-level `CD8A` sans filtrage `|ρ|`** (`0/40` A/B, `40/40` D ; association monotone réelle sur 4 cohortes sans seuil discret A/B), et **9ᵉ holdout aveugle en 2 commits (`2abec87` → `6c532ea`, `25/25` SHA-256)** : `0/6` faux A/B sur négatifs, `2/2` vraies cassures de pente à cadence irrégulière retrouvées en Grade B (erreurs `0,5` et `1,9` unité), `2/2` échelons saisonnier/NaN en Grade A, invariance renommage bit à bit, et sonde faible `SNR=1.4` conservée honnêtement en **Grade C** (`12/13` critères).
- **Validation temporelle causale & sélection L7 pré-holdout `v7.9.1` :** `walk_forward()` re-sélectionne désormais fenêtre, canal structurel, prétraitement et seuil uniquement sur chaque préfixe passé (`detector_selection_scope = "past_prefix_only"`, `strictly_causal = True`) — garantie causale stricte **à nombre d'observations conservées et bornes de découpage fixés** (les lignes non finies sont écartées en amont et `edges = np.linspace(0, n, n_splits + 1)` découpe l'effectif retenu : muter des valeurs finies futures laisse les découpages terminés identiques bit à bit, tandis qu'introduire des `NaN` futurs réduit `n` et décale les bornes). `compute_interactions()` fige les bornes de segments et les paires candidates `L7` exclusivement sur les segments pré-holdout avant d'ouvrir le dernier segment (`segment_boundary_scope = "pre_holdout_prefix_only"`, `motif_selection_scope = "pre_holdout_segments_only"`). Sur les **910 trajectoires appariées + 90 essais d'audit** (`v7.9.0 → v7.9.1`, [`results/v790_ablation/v791_before_after_report.md`](results/v790_ablation/v791_before_after_report.md)), tous les nuls restent inchangés (`3/210`, `6/160`, `6/180`, `0/90`) et seuls `2/220` signaux (`power_vol_jump` #4 et #14) passent `A → C` (`129/220 → 127/220`, zéro hausse `C/D → A/B`). Sur le **10ᵉ holdout aveugle en 2 commits (`9cfa945` → `2fb1517`, `27/27` SHA-256)** : **`13/14` critères validés** (`0/4` faux A/B ; unique échec `h10_pos_08_true_slope_irreg` diagnostiqué via `within_regime_ar1()` par indice de ligne).
- **Axe physique dans `within_regime_ar1()` & garde-fou numérique IEEE-754 `v7.9.2` :** étude comparative contrôlée des deux modèles de résidus sur l'axe physique ([`results/v792_phi_study/v792_phi_model_comparison.md`](results/v792_phi_study/v792_phi_model_comparison.md), `600` mesures directes + `200×3` exécutions complètes + stress sur 7 courbes irrégulières) : **`two_lines_x`** (une droite OLS centrée sur `x` par demi-régime) atteint **`70/70` (`100,0 %`)** sur vraies cassures de pente régulières et irrégulières (contre `64/70 = 91,4 %` pour `continuous_hinge_x` et `45/70 = 64,3 %` pour `row_index`) avec le même taux négatif (`1/130`, `0/50` stress courbes lisses, `0/910` divergence sur les 910 trajectoires [`results/v790_ablation/v792_before_after_report.md`](results/v790_ablation/v792_before_after_report.md)). Un seuil relatif IEEE-754 (`1000 * eps * scale`) avec centrage préalable corrige la régression d'arrondi sur charnières sans bruit (localisation exacte à `310,0` et `phi_within = 0,0` même avec constantes `+100` à `+1e9`, tout en préservant les signaux bruités à `1e-5`). Deux holdouts aveugles SHA-256 consécutifs sont archivés sans retouche : **11ᵉ holdout candidat (`8ceec6d` → `4471df0`, `25/25` SHA-256)** = **`10/12`** (`5/5` positifs principaux vs `3/5` en `v7.9.1`, `0/6` faux A/B ; sonde `AR(1)=0,30` à `0,457` et `multi_regime` `k=1` préexistant sur `h11_neg_06` réservé à **`v7.9.3`**) ; **12ᵉ holdout post-correctif (`2da6e2c` → `477eaa4`, `26/26` SHA-256 intacts)** = **`13/13`** (`6/6` négatifs sans faux A/B ni `MR_k`, portant le cumul à **`0/45` sur 11 cohortes post-v7.3.1**, `6/6` positifs principaux incluant les 2 charnières sans bruit décalées, `1/1` sonde frontière).
- **Durcissement multi-régimes `v7.9.3` :** `detect_multi_regime()` passe désormais `control=x_span` dans `_local_linear_at_cut(..., "detrended_jump")`, teste une hypothèse nulle lisse quadratique centrée sur l'axe physique ($H_{0,\text{quad}}$) sur les intervalles monotones ($|\rho| \ge 0.80$) contre la segmentation à 2 moyennes, et reçoit depuis `pipeline.py` les séries brutes lorsque `volatility_shift` est actif pour calibrer des substituts pipeline-appariés (`vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1`). Résultats : **3,1 % (`5/160`)** de faux positifs nuls ($\ge 1$ rupture) et **0,0 % (`0/160`)** de faux positifs multi-ruptures ($\ge 2$ ruptures, `exact_k = 96,2 %`, `F1 = 0,992`), **1/910** bascule individuelle vs `v7.9.2` ([`v793_before_after_report.md`](results/v790_ablation/v793_before_after_report.md) : `mr::random_walk::13` `2 -> 0`), **0/22** faux positifs multi-régimes au rejeu des holdouts antérieurs, et **12/13** au **13ᵉ holdout aveugle SHA-256 (`4e3cdac` → `f701187`, `28/28` empreintes SHA-256)** : **0/6** faux A/B et **0/6** faux positifs `multi_regime` (cumul **`0/51`** sur 12 cohortes post-v7.3.1), **5/6** positifs principaux (dont boxcar et saut de volatilité `RW` sous `vol_arima_0_1_0`, boxcar irrégulier, cassure de pente 5×, saut 3-canaux), **1/1** sonde sigmoïde abrupte (`MR_k=1`), et **1** échec conservé sans ajustement (`h13_pos_08_staircase_2break_exp` : `multi_regime` confirme `[100, 200]` tandis que le détecteur mono-seuil `level_shift` reste prudemment au grade C pour instabilité bimodale).
- **Benchmark externe humain TCPD (`N = 32` séries réelles) & DOI `v7.9.3` (`10.5281/zenodo.24702881`) :** évalué hors échantillon et sans aucun ajustement post-hoc via [`tests/run_tcpd_benchmark.py`](tests/run_tcpd_benchmark.py) avec les métriques officielles [`TCPDBench`](https://github.com/alan-turing-institute/TCPDBench) (`margin = 5`), `UNIVERSAL_LOG v7.9.3` atteint la **meilleure précision moyenne** (`0,974` Multi-Régimes et **`1,000`** Single A/B vs `0,830–0,860` pour `ruptures`), **`0/2` fausse alarme** sur les contrôles unanimes sans rupture (`bank`, `quality_control_5`, vs `1/2` pour `Window-L2`/`Binseg-L2`/`PELT-L2`), et un **`F1 = 0,721 > 0,701` (`PELT-RBF`)** avec `0,658` de couverture ([`results/tcpd_benchmark/tcpd_report.md`](results/tcpd_benchmark/tcpd_report.md)). L'archive permanente `v7.9.3` est publiée sur Zenodo (`10.5281/zenodo.24702881`) et PyPI (`universal-log-ts==7.9.3`).
- **Publication & distribution citable :** [`CITATION.cff`](CITATION.cff), [`.zenodo.json`](.zenodo.json), preprint compilé [`paper/UNIVERSAL_LOG_v8.0.0_preprint.pdf`](paper/UNIVERSAL_LOG_v8.0.0_preprint.pdf), paquet PyPI `universal-log-ts` (`.whl` + `.tar.gz`, validé `twine check PASSED`), audit externe archivé [`docs/audits/2026-11-29_audit_v7.8.0_d02275d.md`](docs/audits/2026-11-29_audit_v7.8.0_d02275d.md), et `.gitattributes` assurant la classification GitHub **Python**.
- **Quantification $T_0$, immunité périodique NAB & escaliers conjoints (`v8.0.0`, branche `develop`) :**
  1. **IC 95 % block-bootstrap sur $T_0$ (`bootstrap_ci_t0`):** rééchantillonne par blocs les résidus intra-régime à graine P3-invariante (`values_hash_sha256`), avec seuil relatif IEEE-754 (`1000 * eps * scale`), bandeau visuel SVG et export JSON/CSV/TXT (`h14_pos_07` & `h14_pos_08` à largeur `0,0`, sonde faible `h14_probe_14` à largeur `10,05`).
  2. **Immunité harmonique périodique dans `detect_multi_regime()` :** sur grille régulière (hors canal `volatility_shift`), désaisonnalisation FFT automatique lorsque `dom_frac >= 0,50`, support des séries courtes (`n >= 28`) et `max_breaks = 6`. Résultat hors échantillon sur les **18 flux réels/synthétiques `numenta/NAB`** (`results/nab_benchmark/nab_report.md`, `25` fenêtres) : les faux positifs nuls sur ondes diurnes tombent de **`3/5` (`60,0 %`, `10` ruptures) en `v7.9.3` à `0/5` (`0,0 %`, `0` rupture) en `v8.0.0`** (face à `84` pour `Binseg-L2`/`PELT-L2` et `110` pour `BOCPD`), tout en portant le rappel fenêtré à **`7/25` (`28,0 %`)** et la précision à **`9/21` (`42,9 %`)** (`0` régression sur `SOTA` `0/10` FPR / `7/10` TPR, `MC` `3/210 = 1,4 %` / `127/220`, `SOTA MR` `3,1 % / 0,0 % ≥2`, `MC MR` `6/240 = 2,5 %` & `77/80`, `MC MV` `6/180 = 3,3 %` & `60/60`, `TCPD` `0,721 F1`).
  3. **Synthèse conjointe `joint_evidence` & 14ᵉ holdout aveugle SHA-256 (`b63cea9`, `30/30` SHA-256, `13/14`) :** expose `staircase_multi_regime_confirmed` sur escaliers monotones (`h14_pos_10`) sans affaiblir le Grade `C` mono-seuil ; **`0/6` faux A/B et `0/6` faux `multi_regime`** portant le cumul à **`0/57` sur 13 cohortes post-v7.3.1**, `6/7` positifs principaux et **1 échec conservé sans retouche (`h14_pos_11_boxcar_5break_dense`)** illustrant explicitement la symétrie spectrale d'une onde carrée alternante équidistante à 3 cycles (`periodic_deseasonalized = True`).


---

## 9. Cartographie complète du dépôt et des artefacts

```text
11-27-2026/
├── LIVRE_BLANC.md                         # CE DOCUMENT — Monolithe documentaire vivant à la racine
├── README.md                              # Présentation générale et démarrage rapide
├── PROJECT_SUMMARY.md                     # Synthèse chiffrée v7.5.0 (19 séries, SOTA 0 % FPR, ablation, holdouts)
├── MANIFEST.sha256                        # Empreintes SHA-256 de l'ensemble du projet (3 Voies + théorie + code)
├── pyproject.toml / requirements.txt / uv.lock / pytest.ini / LICENSE
├── UNIVERSAL_LOG_v7.1.5_universal.py      # Shim de rétrocompatibilité (délègue vers universal_log v7.5.0)
├── universal_log/                         # VOIE 3 (CANONIQUE) — 15 modules Python (v7.5.0)
├── tracks/                                # LES VOIES ANALYTIQUES CLAIREMENT DIFFÉRENCIÉES
│   ├── README.md                          # Guide comparatif et commandes des Voies
│   ├── voie_1_holographique_v6.5.0/       # Voie 1 origine : universal_v6.5.0_cohen.py (13 101 lignes)
│   ├── voie_1_holographique_v6.6.0/       # Voie 1.1 calibrée : universal_v6.6.0_calibrated.py (rapide + double nul + H0_UnionFind)
│   ├── voie_2_socle_p1_p8_v7.1.5/         # Voie 2 : UNIVERSAL_LOG_v7.1.5_universal.py (1 789 lignes)
│   └── voie_3_instrument_calibre_v7.6.0/  # Pointeur vers universal_log/ et monoliths/
├── monoliths/                             # Monolithes Voie 3 générés automatiquement (.py et .ipynb)
├── theory/
│   ├── original/TLog_original.txt         # 3 textes fondateurs T_log (taxonomie, manifeste, Voie 1 vs Voie 2)
│   └── calibrated/TLOG_calibrated_v7.4.0.md # Spécification longue T_log calibré v7.4.0
├── docs/                                  # GitHub Pages showcase (index.html, reports/, assets/) + tlog_spec.md, technical/testing guides
├── paper/                                 # Preprint JOSS/arXiv (paper.md, paper.bib, figures/ 300 DPI)
├── tools/                                 # build_monolith.py, build_notebook.py, make_manifest.py, sync_whitepaper.py, compare_tracks.py
├── tests/                                 # 5 suites pytest (37 tests) + 10 runners benchmarks / SOTA / H0 IAAFT / holdout v7.5.0 / showcase CO2 / ablation / viz
├── results/                               # Archive reproductible complète (rapports HTML/JSON, SOTA 0 % FPR, H0 IAAFT, Mauna Loa CO2, v6.6.0, 5 holdouts)
├── notebooks/exploration.ipynb            # Notebook d'exploration interactif
├── datasets/                              # 9 jeux synthétiques + metadata
├── datasets_real/                         # 19 jeux réels (+ occupancy) + metadata
├── datasets_holdout*/                     # 6 cohortes aveugles SHA-256 (holdout, v731, v732, v740, v750, v760)
└── .github/workflows/ci.yml               # CI : pytest, --self-test, --describe-limits, parité monolithes & Livre Blanc, lint, build
```

---

## 10. Guide opérationnel, Reproductibilité et Maintenance vivante du Livre Blanc

### 10.1 Exécuter chaque Voie

```bash
# Voie 3 (canonique, recommandée pour la falsification et les grades A-D)
python -m universal_log --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast
python -m universal_log --input datasets_real/real_nile_flow.csv --control year --target flow --complexity-diagnostics
python -m universal_log --self-test
python -m universal_log --describe-limits

# Voie 1.1 (exploration holographique calibrée v6.6.0, rapide ~3-6s, double nul + H0_UnionFind)
python tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py --input datasets_real/real_nile_flow.csv --control year --target flow

# Voie 1 (exploration holographique origine v6.5.0 + générateurs physiques)
python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast
python tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py --generate-example all --example-output-dir results/physics_examples

# Voie 2 (socle minimaliste P1-P8 mono-canal)
python tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast

# Comparateur multi-voies unifié + études SOTA / Triangulation / H0 IAAFT / Vitrine CO2
python tools/compare_tracks.py --input datasets_real/real_nile_flow.csv --control year --target flow --tracks 1b,3
python tests/run_sota_benchmark.py
python tests/run_triangulation_study.py
python tests/run_h0_replication_study.py
python tests/run_holdout_v750_and_showcase.py --showcase
```

### 10.2 Protocole de mise à jour continue (à chaque modification ou test)

Pour que `LIVRE_BLANC.md` reste en permanence le **monolithe de référence synchronisé** du dépôt, exécuter cette séquence après toute modification de code, ajout de jeu de données ou campagne de tests :

```bash
# 1. Reconstruire et vérifier les monolithes Voie 3 (si universal_log/ a changé)
python tools/build_monolith.py && python tools/build_notebook.py
python tools/build_monolith.py --check && python tools/build_notebook.py --check

# 2. Mettre à jour le Livre Blanc + enregistrer l'événement dans le Journal vivant
python tools/sync_whitepaper.py --log "Description concise de la modification ou du test vérifié"
python tools/sync_whitepaper.py --check

# 3. Régénérer le manifeste SHA-256 global
python tools/make_manifest.py

# 4. Vérifier la suite complète
pytest -v && python -m universal_log --self-test
```

*Contrôle automatisé :* la CI (`.github/workflows/ci.yml`) exécute `python tools/sync_whitepaper.py --check`, `build_monolith.py --check` et `build_notebook.py --check` à chaque push/PR pour empêcher toute dérive silencieuse entre code, monolithes et Livre Blanc.

---

## 11. Journal vivant des modifications, tests et vérifications

<!-- CHANGELOG:START -->
| Date (UTC) | Version | Événement vérifié |
|---|---|---|
| `2026-12-01 04:28 UTC` | `v8.0.0` | v8.0.0: Commit 2 evaluation, full benchmark suite (SOTA 0/10 FPR & 7/10 TPR, MC 1.4%, NAB 0/5 diurnal FP, TCPD 0.721 F1), 69/69 pytest, figures/preprint/showcase, and 14th SHA-256 holdout (13/14, 0/57 cumulative NEG) |
| `2026-12-01 02:45 UTC` | `v8.0.0` | v8.0.0 Commit 1: Freeze universal_log v8.0.0 and pre-commit 14th blind SHA-256 holdout (seeds 99401..99414) |
| `2026-12-01 02:17 UTC` | `v7.9.3` | Add Figure 6 (TCPD + BOCPD), Numenta NAB 18-stream external benchmark, and verified v7.9.3 Colab notebooks |
| `2026-11-30 10:48 UTC` | `v7.9.3` | Durcissement v7.9.3 de detect_multi_regime() : control=x_span dans _local_linear_at_cut, hypothese nulle quadratique centree H0_quad sur x_span (|rho|>=0.80) et substituts pipeline-apparies vol_arima_0_1_0 / vol_arima_1_1_0 / vol_ar1 lorsque volatility_shift est actif. SOTA 240 runs : 3.1% (>=1) et 0.0% (>=2, 0/160) vs 45-87% ruptures, 910 trajectoires : 1/910 bascule (mr::random_walk::13 2->0), 13e holdout SHA-256 4e3cdac->f701187 (28/28 SHA-256 intacts, 12/13 criteres, 0/6 NEG A/B & 0/6 NEG MR portant le cumul a 0/51 sur 12 cohortes post-v7.3.1, escalier h13_pos_08 conserve Grade C mono-seuil et k=2 en MR). |
| `2026-11-29 21:25 UTC` | `v7.9.2` | Release candidate v7.9.2 : within_regime_ar1() sur axe physique (two_lines_x retenu face a continuous_hinge_x et row_index : 70/70 vs 64/70 vs 45/70, meme 1/130 negatif, 0/910 diff vs v7.9.1) + garde-fou numerique IEEE-754 (centrage et seuil relatif 1000*eps*scale : charniere sans bruit exacte a 310,0 avec constantes 0..+1e9, bruit 1e-5 preserve), 11e holdout candidat 8ceec6d conserve intact (10/12), 12e holdout final 2da6e2c->477eaa4 (26/26 SHA-256 intacts, 13/13, 0/6 NEG portant le cumul a 0/45 sur 11 cohortes post-v7.3.1), durcissement multi_regime sur volatility_shift et courbes lisses reserve a v7.9.3. |
| `2026-11-29 19:29 UTC` | `v7.9.1` | Release candidate v7.9.1 : walk_forward strictement causal sur prefixe passe (a effectif retenu fixe apres filtrage NaN), selection L7 pre-holdout (segment_boundary_scope=pre_holdout_prefix_only, motif_selection_scope=pre_holdout_segments_only), 910 trajectoires (3/210 nuls inchanges, 129->127/220 signaux A/B), 10e holdout 2 commits 9cfa945->2fb1517 (27/27 SHA-256 intacts, 13/14 criteres, 0/4 NEG portant le cumul a 0/33 sur 9 cohortes, echec h10_pos_08 conserve tel quel et diagnostique pour v7.9.2 via detrending par indice de ligne dans within_regime_ar1). |
| `2026-11-29 17:54 UTC` | `v7.9.0` | Release candidate v7.9.0 : invariance P3 canonique values_hash + nuls B=100 (112->129/220 signaux A/B, 3/210 nuls), OLS axe physique + H0_quad (30->0/30 cadence, 10->0/30 parabole), PDAC 40 permutations sans filtrage |rho| (0/40 A/B), 9e holdout 2 commits 2abec87->6c532ea (12/13, 0/6 NEG, 2/2 cassures pente irregulieres, sonde SNR=1.4 conservee en Grade C), perimetre walk-forward (detecteur sur serie complete) et L7 exploratoire documentes. |
| `2026-11-29 15:57 UTC` | `v7.8.1` | Correctif logiciel v7.8.1 : lanceur CLI universal-log (exit 0), code retour strict tests/run_tests.py, exclusion target explicite dans data.py, extra [bench] + uv.lock, Figure 3b dynamique (0/23 sur 7 holdouts), check_docs_links.py en CI et archivage audit externe docs/audits/ |
| `2026-11-29 13:41 UTC` | `v7.8.0` | Release v7.8.0 : falsification multivariée Cholesky (FPR 78,3% -> 3,3%, TPR 100%), SOTA multi-régimes vs ruptures (3,8% vs 45–87% FPR, F1=0,992), 8e holdout aveugle SHA-256 (0/4 faux single/multi/MV, 2/2 confirmés), SVG multi-régimes HTML5, 3 notebooks Colab, CI Node 24 |
| `2026-11-29 13:08 UTC` | `v7.7.0` | Ajout section transparente AI Usage Disclosure (politique JOSS 2026) dans paper/paper.md, paper/JOSS_CHECKLIST.md et preprint PDF v7.7.0. |
| `2026-11-29 12:58 UTC` | `v7.7.0` | Ajout ORCID officiel (0009-0001-0166-6264) dans paper/paper.md (format JOSS), CITATION.cff, .zenodo.json et preprint PDF v7.7.0. |
| `2026-11-29 00:49 UTC` | `v7.7.0` | Release v7.7.0 (Options 1+2+3) : vectorisation par lots NumPy/lfilter (parite <1e-10), packaging SPDX license=MIT, detect_multi_regime() avec surrogates Marriott-Pope (1954) & Holm (0/240 FPR multi-regimes nul, 90-100% exact-k), 7e holdout SHA-256 (0/4 faux A/B, 0/4 faux multi, 2/2 exact-k), kit JOSS/arXiv/OSF complet et vitrine v7.7.0. |
| `2026-11-28 22:22 UTC` | `v7.6.0` | Preprint v7.6.0 (DOI 10.5281/zenodo.24637051 + PyPI universal-log-ts), profil GitHub FindPrint/FindPrint publie, et banc d'essai PyPI en direct sur 7 series externes (Finance FRED FEDFUNDS/VIX, Industrie INDPRO/UNRATE, Climat NOAA AMO/ONI, Bio/Sante OWID Life Expectancy : 0/7 faux Grade A/B, 2 Grade C, 5 Grade D). |
| `2026-11-28 21:53 UTC` | `v7.6.0` | Publication publique PyPI & DOI Zenodo (v7.6.0.post1) : universal-log-ts==7.6.0 publie sur PyPI via OIDC Trusted Publishing (pip install universal-log-ts verifie en venv isole, 20/20 --self-test), archive Zenodo publiee avec Version DOI 10.5281/zenodo.24637052 et Concept DOI 10.5281/zenodo.24637051, badges ajoutes a README.md, CITATION.cff et docs/index.html. |
| `2026-11-28 21:11 UTC` | `v7.6.0` | **Réplication immunitaire PDAC 4 cohortes en lecture seule (33 séries, TCGA/GSE71729/GSE62452/ICGC) :** co-expression monotone CD8A répliquée sur 4/4 cohortes (`ρ=+0.42..+0.80`), mais `0/24` seuil discret A/B en Voie 3 (`1 C` TCGA `ESTIMATE→CD8B`, `23 D`, `predict_universal()=refused`) — confirme un gradient immun continu et non une bascule `T0` ; ajout du workflow OIDC `.github/workflows/publish-pypi.yml`. |
| `2026-11-28 20:41 UTC` | `v7.6.0` | **Release v7.6.0 (Propositions 1–4 complétées dans ce dépôt uniquement) :** (4) Correction de biais fini Kendall/Marriott–Pope sans toucher aux portes gelées : FPR nul Monte Carlo divisé par deux à **`3/210 = 1,4 %`** (7 régimes tous `< 5 %`), 6e holdout aveugle `v7.6.0` **`4/4` strictement D** (`0/15` faux A/B sur 5 générations), `37/37 pytest`, `20/20 --self-test`, SOTA `0/10` FPR ; (1) Audit croisé en lecture seule des 10 séries PDAC/HP35 (`2/2` nuls en D, `5/5` seuils locaux KRAS/MTAP en D, `ESTIMATE CD8A` `ROBUSTE` Voie 1.1) ; (2) Archive historique `theory/historical_archive/`, `.gitattributes` (Python), brouillon profil GitHub ; (3) Preprint PDF `paper/UNIVERSAL_LOG_v7.6.0_preprint.pdf`, `CITATION.cff`, `.zenodo.json`, wheel/sdist PyPI `twine check PASSED`. |
| `2026-11-28 20:00 UTC` | `v7.5.0` | **Options A–D complétées sur cœur `v7.5.0` gelé :** (A) Calibration Monte Carlo 430 trajectoires (`6/210 = 2,9 %` FPR agrégé, IC 95 % `[1,3 %, 6,1 %]` vs `37,6 %–67,1 %` SOTA ; `95–100 %` TPR sur sauts/saisonniers/pentes) ; (B) Vitrine GitHub Pages `docs/index.html` (10 rapports HTML5/SVG embarqués) + badges CI/Release/Colab ; (C) Preprint `paper/paper.md` + `paper/paper.bib` + 4 figures 300 DPI ; (D) 4 études de cas réels externes (NASA GISTEMP C, NOAA CH4 D, USGS M≥6.0 D `T_log=+0.02`, OWID CO2/hab C `1957`). |
| `2026-11-28 19:34 UTC` | `v7.5.0` | **Release v7.5.0 (Options 1–3 complétées) :** (1) Réplication aveugle `H0_UnionFind` sur 26 séries inédites vs IAAFT (`0/13 = 0 % FPR`, `3/13 = 23,1 % TPR` sur Hénon/Tent/Van der Pol) ; (2) Durcissement `v7.5.0` sans toucher aux portes gelées (`vol_arima_0_1_0` brut-vers-volatilité + fallback autonome `H0_UnionFind` dans `PersistentHomology`) : SOTA **`0/10 = 0,0 % FPR`** (vs 40–90 %), `37/37 pytest`, `20/20 --self-test`, 19 réels identiques (`2 A, 2 B, 9 C, 6 D`), 9 synthétiques (`4 A, 2 C, 3 D`), holdout aveugle `v7.5.0` 7/7 SHA-256 (`0/4` faux A/B, `3/4` NEG-CTRL en D) ; (3) Vitrine NOAA Mauna Loa CO2 1958–2026 (`n=824`, Voie 3 Grade D + Voie 1.1 `REJETE_NUL` + `H0=1.397`). |
| `2026-11-28 19:05 UTC` | `v7.4.0` | Correctif CI Linux/Python 3.10-3.12 (LF) + Benchmark SOTA 20 séries (UL FPR 10 % vs PELT-L2 90 %, limite marche aléatoire identifiée) + Étude triangulation 18 séries (H0_UnionFind vs AR(1) : 0/8 FP, 5/5 physique NL) + Voie 1.1 v6.6.0 calibrée (3/3 pytest, 30-60x plus rapide) |
| `2026-11-28 16:59 UTC` | `v7.4.0` | **Réorganisation en 3 Voies + Benchmark empirique croisé + Création du Livre Blanc racine :** remplacement de `legacy/` par `tracks/` (`voie_1_holographique_v6.5.0`, `voie_2_socle_p1_p8_v7.1.5`, `voie_3_instrument_calibre_v7.4.0`), benchmark mesuré sur 7 séries × 3 Voies + générateurs physiques (Ising/Kuramoto/Logistique), sync `TLOG_calibrated_v7.4.0.md` & `docs/tlog_spec.md`, ajout de `tools/sync_whitepaper.py` et `tools/compare_tracks.py`, intégration CI `--check`. |
| `2026-11-28 15:30 UTC` | `v7.4.0` | **Durcissement statistique v7.4.0 vérifié :** `ARIMA(1,1,0)`, falsification symétrisée par canal actif, grade composé D, L5 allégé à 13 dimensions ; `pytest` 33/33 (90 % couv.), `--self-test` 20/20, 19 séries réelles (`2 A, 2 B, 9 C, 6 D`), ablation 1 456 essais (`42/52` inertes, `0` hausse), holdout aveugle `v7.4.0` (`3/3` contrôles négatifs en **D**, `usgs_eq_m45_2022` **A**). |
| `2026-11-27 17:20 UTC` | `v7.3.2–7.3.3` | Contraste L5 simple passe, plafond monotone `level_shift` à C, `--describe-limits`, `TLOG_calibrated` et `docs/tlog_spec.md` ; holdout `v7.3.2` identifie les faux C sur météo horaire. |
| `2026-11-27 15:00 UTC` | `v7.3.1` | Raffinement 2 phases (`200 -> 2000` perm) + Holm–Bonferroni + ablation gelée + holdout hors-R `v7.3.1`. |
<!-- CHANGELOG:END -->
