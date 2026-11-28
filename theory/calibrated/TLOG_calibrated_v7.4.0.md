# T_log — Diagnostic de complexité calibré (v7.4.0 / v7.5.0)

> **Statut :** diagnostic exploratoire. **Jamais une preuve** de seuil, de régime ou de théorie (principe P8).
> Ce document décrit **exactement** ce que calcule la **Voie 3 — Instrument calibré** (`universal_log/estimators.py:compute_tlog`, `universal_log/levels.py:level_universal`).
> Pour la vue unifiée des trois voies du projet (`v6.5.0`/`v6.6.0` holographique, `v7.1.5` socle P1–P8, `v7.5.0` instrument calibré) et le contexte complet, voir le livre blanc racine [`LIVRE_BLANC.md`](../../LIVRE_BLANC.md) et la spécification canonique [`docs/tlog_spec.md`](../../docs/tlog_spec.md).

---

## 1. Définition implémentée (Voie 3 — Canonique)

Pour une série `x` de longueur `n` et les estimateurs de dimension uniques (`is_dim=True`), le code calcule :

```text
d_median      = médiane des estimateurs de dimension (is_dim=True) évalués sur x
d_null_median = médiane des d_median obtenus sur n_perm permutations temporelles de x
t_log         = (d_median − d_null_median) · log(n)
z_score       = (d_median − d_null_median) / max(std(d_null), 1e-6)
p_permutation = (1 + #{ |d_null_i − d_null_median| >= |d_median − d_null_median| }) / (n_perm + 1)
```

- `d_median` et `d_null_median` sont des **médianes** (robustes aux valeurs extrêmes), pas des moyennes.
- La permutation temporelle détruit l'ordre séquentiel **en préservant exactement la distribution marginale** : c'est le modèle nul.
- `t_log` n'est **pas** `(d − 4)·log(n)` : la référence fixe `d_crit = 4` est remplacée par un **nul empirique** appris sur la série elle-même. Le signe de `t_log` indique si la complexité dimensionnelle mesurée dépasse (`> 0`) ou reste inférieure (`< 0`) à ce que le hasard permutationnel produit.

**Référence code :** `universal_log/estimators.py:799-895`.

---

## 2. Les 13 estimateurs de dimension utilisés (`is_dim=True`)

Sur les 29 entrées de `ESTIMATORS` (`universal_log/estimators.py:708-738`), seuls les **13 estimateurs uniques marqués `is_dim=True`** entrent dans `d_median` et dans le contraste L5 par défaut (`apply_dimension_estimators`, `estimators.py:785-796`) :

| Famille | Estimateurs (`is_dim=True`, total = 13) |
|---|---|
| Fractale 1D (bornée 1–2) | `Higuchi`, `Katz`, `Petrosian`, `Sevcik`, `BoxCounting`, `DFA` |
| Corrélation / chaos | `CorrelationD2`, `GrassbergerProcaccia`, `InformationD1` |
| Dimension intrinsèque | `LevinaBickel`, `TwoNN`, `PCA_Participation`, `LocalPCA` |

**Remarques d'exactitude (corrigées en v7.4.0) :**
- `MFA` et `MFDFASpectrum` sont bien présents dans `ESTIMATORS` (`estimators.py:733-734`), mais avec **`is_dim=False`** (indices multifractals descriptifs, hors `d_median`).
- `Danco` est un stub explicite qui retourne toujours `NaN` (`is_dim=False`).
- `PersistentHomology` (`is_dim=False`) utilise `ripser` s'il est installé, ou bascule automatiquement depuis `v7.5.0` sur le calcul autonome $H_0$ par union-find (`est_h0_union_find`, zéro dépendance, jamais `NaN` sur série valide).

---

## 3. Où T_log et L5 apparaissent dans le pipeline `v7.4.0 / v7.5.0`

- **Chemin par défaut (`analyze()`) :** un **contraste de rugosité en simple passe** autour du seuil $T_0$ (`universal_log/levels.py:411-445`) évalue les 13 estimateurs de dimension à gauche et à droite de $T_0$ (`value_left`, `value_right`, `delta`). Strictement descriptif — **ne vote jamais** dans `grade_evidence()`.
- **Mode exploratoire opt-in (`--complexity-diagnostics` / `run_complexity_diagnostics=True`) :** calcule les 29 estimateurs sur chaque flux, `T_log` calibré complet (`levels.py:478`, `compute_tlog`), les interactions par fenêtres glissantes `L7`, et déverrouille l'examen dans `predict_universal()`.

---

## 4. Garde-fous et limites de résolution

- **`n_perm = 25` par défaut :** plancher de *p*-valeur à `1/26 ≈ 0.0385`. **C'est une limite de résolution, pas une preuve.**
- `calibrated = True` uniquement si `n_perm >= 1` et `>= 3` permutations valides ; sinon `t_log = NaN`.
- Une alerte `t_log_deviates_from_permutation_null` est levée si `|z_score| > 2` **et** `p_permutation <= 0.10` (`levels.py:490-493`).
- `T_log` et `L5` ne modifient **jamais** la lettre de grade A–D.

---

## 5. Correspondance entre les 3 Voies et la théorie originale

Le projet conserve volontairement **trois implémentations distinctes** selon la voie choisie :

| Voie / Fichier | Formulation de `T_log` | Agrégation | Statut |
|---|---|---|---|
| Théorie originale (`theory/original/TLog_original.txt`) | `T_log_concept = (d − 4)·log(n)` | 3 ancres (`sat / crit / div`) + `null` (vecteur de tension) | **Cadre conceptuel** |
| **Voie 1** (`tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py`) | `(d − 4)·log(n)` par estimateur & par classe (`DIMENSION_FOR_TLOG`) | Lecture holographique bicouche (`D_vector`, `Delta = d_div − d_sat`, trio triangulation + couche relative z-score / Cohen-d) | **Voie exploratoire heuristique** (non falsifiée contre nul de permutation) |
| **Voie 2** (`tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py`) | `(d_median − 4)·log(n)` | Médiane unique des estimateurs de dimension | **Socle historique P1–P8** (constante `4` non calibrée) |
| **Voie 3** (`universal_log/estimators.py`, v7.5.0) | `(d_median − d_null_median)·log(n)` | Médiane des 13 `is_dim=True` calibrée par permutations temporelles | **CANONIQUE (falsifiable, reproductible)** |

---

## 6. Reproduction (Voie 3)

```bash
# Contraste de rugosité L5 (13 dimensions, chemin par défaut)
python -m universal_log --input datasets_real/real_nile_flow.csv --control year --target flow

# T_log calibré + 29 estimateurs + L7 (opt-in exploratoire)
python -m universal_log --input datasets_real/real_nile_flow.csv --control year --target flow --complexity-diagnostics
```

Sortie : `results.json` $\to$ `t_log_target` (`t_log`, `d_median`, `d_null_median`, `z_score`, `p_permutation`, `calibrated`) et `levels.L5_complexity.contrast`. Graine fixe (`seed=42`), reproductible à l'identique (P7).
