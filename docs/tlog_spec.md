# Spécification canonique de T_log (v7.4.0)

> **Source de vérité unique** reliant la théorie (`theory/`), le code (`universal_log/`, `tracks/`) et le livre blanc racine ([`LIVRE_BLANC.md`](../LIVRE_BLANC.md)).
> Toute mention de « T_log » dans un document officiel doit renvoyer à cette spécification.

## 0. Décision

**Définition canonique = T_log calibré v7.4.0** (`universal_log/estimators.py:compute_tlog`, Voie 3).
C'est la **seule** implémentation calibrée contre un modèle nul permutationnel. Les autres formulations correspondent à d'autres voies du projet et **ne font pas foi pour la falsification instrumentale** :

| Formulation | Fichier | Voie / Statut |
|---|---|---|
| `(d − 4)·log(n)`, `d_crit=4`, 3 ancres | `theory/original/TLog_original.txt` | **Concept théorique** (`T_log_concept`) |
| `(d − 4)·log(n)` bicouche + triangulation 3 ancres | `tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py` | **Voie 1** — Exploration holographique heuristique |
| `(d_median − 4)·log(n)` (médiane unique) | `tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py` | **Voie 2** — Socle minimaliste P1–P8 (non calibré) |
| `(d_median − d_null_median)·log(n)`, nul de permutation | `universal_log/estimators.py` | **Voie 3 — CANONIQUE (implémentée & calibrée)** |

Pour éviter toute ambiguïté, deux noms distincts sont réservés :
- **`T_log`** = la version calibrée ci-dessus (celle du code).
- **`T_log_concept`** = la formule `(d−4)·log(n)` de la théorie, **jamais** produite par l'instrument.

## 1. Définition implémentée

Pour une série `x` de longueur `n` :

```
d_median      = médiane des estimateurs de dimension (is_dim=True) évalués sur x
d_null_median = médiane des d_median sur n_perm permutations temporelles de x
t_log         = (d_median − d_null_median) · log(n)
z_score       = (d_median − d_null_median) / max(std(d_null), 1e-6)
p_permutation = (1 + #{ |d_null_i − d_null_median| >= |d_median − d_null_median| }) / (n_perm + 1)
```

- La permutation **préserve la distribution marginale** et détruit l'ordre temporel : c'est le nul.
- Agrégation = **médiane** (robuste), pas une triangulation.
- Estimateurs de dimension (`is_dim=True`, 13 uniques) : Higuchi, Katz, Petrosian, Sevcik,
  BoxCounting, DFA, CorrelationD2, GrassbergerProcaccia, InformationD1, LevinaBickel, TwoNN,
  PCA_Participation, LocalPCA. (`MFA` et `MFDFASpectrum` sont dans `ESTIMATORS` avec
  `is_dim=False`, et `Danco` est un stub `NaN` qui n'intervient pas.)

## 2. Paramètres et limites de résolution

- **`n_perm = 25`** → plancher de p-value `1/26 ≈ 0.0385`. **C'est une limite de résolution,
  pas une preuve.** Un `p = 0.038` observé signifie « au plancher », pas « significatif ».
- `calibrated = True` seulement si `n_perm >= 1` et `>= 3` permutations valides ; sinon `t_log = NaN`.
- Alerte `t_log_deviates_from_permutation_null` si `|z_score| > 2` **et** `p_permutation <= 0.10`.

## 3. Rôle dans le grade

**T_log ne modifie jamais la lettre de grade A→D.** Il est strictement exploratoire (P8).
- Chemin par défaut : contraste de rugosité L5 en simple passe (`value_left`/`value_right`/`delta`),
  descriptif, ne vote pas.
- Opt-in (`--complexity-diagnostics`) : T_log calibré complet + L7 + `predict_universal()`.

## 4. Ce que T_log n'est pas

- Pas une preuve de régime, de seuil ou de théorie.
- Pas `(d−4)·log(n)` : la référence fixe `4` est remplacée par un nul empirique appris sur la série.
- Pas une triangulation à trois ancres (saturation/criticité/divergence) : non implémentée.

## 5. Reproduction

```bash
python -m universal_log --input data.csv --control X --target Y --complexity-diagnostics
# -> results.json : t_log_target {t_log, d_median, d_null_median, z_score, p_permutation, calibrated}
#                  levels.L5_complexity.contrast
```

Graine fixe `seed=42` ; reproductible à l'identique (P7). Voir `theory/calibrated/TLOG_calibrated_v7.4.0.md`
pour la version longue, `theory/original/TLog_original.txt` pour le cadre conceptuel et `LIVRE_BLANC.md` pour la synthèse unifiée des trois voies.