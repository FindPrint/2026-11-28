# Multi-Cohort PDAC Immune Replication (`UNIVERSAL_LOG v7.9.0` + `Voie 1.1 v6.6.0`)

> **Audit méthodologique non clinique en lecture seule** sur les données ouvertes de `FindPrint/tlogNext-cancer-pdac/data_flux/` (aucune modification du dépôt source).

> **Conclusion de protocole :** Association monotone observée sur 4 cohortes indépendantes, sans seuil discret Grade A/B détecté selon ce protocole.

## 1. Synthèse globale (correctif contrôles nuls v7.9.0)

- **Total exécuté :** `70` séries en `247.78s` (`24` gradients immuns réels sur 4 cohortes + `2` contrôles nuls TCGA archivés + `40` permutations patient-level pré-enregistrées `microenv_LOFO` + `4` axes `KRAS`).
- **Gradients immuns réels (`ESTIMATE_pub`, `leuko_methyl`, `microenv_LOFO` sur 4 cohortes) :** Voie 3 `0/24` A/B, `1` C, `23` D ; Voie 1.1 **`2/24` `ROBUSTE`**.
- **Contrôles nuls TCGA archivés (`ESTIMATE_pub`, `leuko_methyl`) :** **`0/2` A/B** (`2/2` Grade D, appariements vérifiés distincts des données réelles).
- **Contrôles nuls patient-level `microenv_LOFO` (40 permutations pré-fixées, graines `7901..7910`, AUCUN filtrage sur `|ρ|`) :** **`0/40` A/B** (A=0, B=0, C=0, D=40), Voie 1.1 `1/40` `ROBUSTE`.
- **Distribution empirique des corrélations résiduelles (40 permutations) :** `ρ ∈ [-0.3128, +0.2709]`, médiane `-0.0312`, écart-type `0.1235`, `4/40` tirages avec `|ρ| ≥ 0.20` (tous conservés).
- **Verrou `predict_universal()` (6 réplications `CD8A`, `prediction_metadata` renseigné) :** `status = refused` | `n_motifs = 0` | `reasons` = `18` motifs de refus explicites (`analysis 0: grade is D (requires A or B); analysis 0: adjusted scan p=0.10194902548725637 (requires <= 0.05); analysis 1: grade is D (requires A or B)...`).

> **Note méthodologique (audit v7.8.0) :** Les fichiers archivés `pdac_immune_*_fluxes_nul_s1.csv` ne permutent que la colonne `step` en laissant les colonnes d'expression alignées par patient ; ils constituent un témoin pour `KRAS_step`, mais pas pour l'axe `microenv_LOFO` reconstruit à partir des marqueurs immunitaires. Les 40 permutations ci-dessous permutent explicitement `CD8A` entre patients face à `microenv_z` fixé, vérifient que l'appariement et le `values_hash_sha256` changent sur 100 % des tirages, et publient toute la distribution sans écarter aucun tirage.

## 2. Distribution complète des 40 permutations patient-level `microenv_LOFO` (`CD8A` permuté, sans filtrage)

| Cohorte | Permutations | Appariement modifié (min) | Hash ≠ réel | Spearman ρ `[min, méd, max]` | `|ρ| ≥ 0.20` | Grades Voie 3 (A / B / C / D) | Voie 3 A/B | Voie 1.1 `ROBUSTE` |
|---|---:|---:|---:|---|---:|---|---:|---:|
| `TCGA-PAAD` | 10 | 98.9% | OUI (100%) | `[-0.124, +0.008, +0.211]` | 1/10 | `0 / 0 / 0 / 10` | **0/10** | `1/10` |
| `GSE71729` | 10 | 98.6% | OUI (100%) | `[-0.180, -0.055, +0.112]` | 0/10 | `0 / 0 / 0 / 10` | **0/10** | `0/10` |
| `GSE62452` | 10 | 97.1% | OUI (100%) | `[-0.163, +0.029, +0.271]` | 2/10 | `0 / 0 / 0 / 10` | **0/10** | `0/10` |
| `ICGC-AU` | 10 | 97.1% | OUI (100%) | `[-0.313, -0.062, +0.153]` | 1/10 | `0 / 0 / 0 / 10` | **0/10** | `0/10` |

## 3. Séries réelles, contrôles archivés TCGA et axe KRAS

| Cohorte | Axe | Cible | Nul | n | Spearman ρ | Voie 3 Détecteur | $d$ | $p_{\text{adj}}$ | Substitut ($p$) | **Grade V3** | Voie 1.1 `L7b` |
|---|---|---|---:|---:|---:|---|---:|---:|---|---:|---|
| `TCGA-EST` | `ESTIMATE_pub` | `CD8A` | non | 178 | `+0.790` | `level_shift` | `+1.39` | `0.1019` | `ar1` (`0.020`) | **D** | `ROBUSTE` |
| `TCGA-EST` | `ESTIMATE_pub` | `CD8B` | non | 178 | `+0.703` | `level_shift` | `+1.48` | `0.0345` | `ar1` (`0.015`) | **C** | `ROBUSTE` |
| `TCGA-EST` | `ESTIMATE_pub` | `GZMB` | non | 178 | `+0.665` | `level_shift` | `+1.11` | `0.6368` | `ar1` (`0.497`) | **D** | `REJETE_NUL` |
| `TCGA-EST` | `ESTIMATE_pub` | `IFNG` | non | 178 | `+0.511` | `level_shift` | `+0.98` | `1.0000` | `ar1` (`0.333`) | **D** | `REJETE_NUL` |
| `TCGA-EST` | `ESTIMATE_pub` | `CD8A` | OUI | 178 | `-0.073` | `level_shift` | `-0.88` | `1.0000` | `ar1` (`0.592`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `CD8A` | non | 150 | `+0.641` | `level_shift` | `+0.95` | `1.0000` | `ar1` (`0.428`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `CD8B` | non | 150 | `+0.552` | `level_shift` | `+1.39` | `0.2779` | `ar1` (`0.065`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `GZMB` | non | 150 | `+0.556` | `level_shift` | `+0.93` | `1.0000` | `ar1` (`0.642`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `IFNG` | non | 150 | `+0.348` | `level_shift` | `+1.38` | `0.1779` | `ar1` (`0.065`) | **D** | `MODERE_EXPLORATOIRE` |
| `TCGA-LEU` | `leuko_methyl` | `CD8A` | OUI | 150 | `+0.019` | `level_shift` | `+1.21` | `0.8557` | `ar1` (`0.264`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `CD8A` | non | 178 | `+0.799` | `level_shift` | `+1.48` | `0.0640` | `ar1` (`0.010`) | **D** | `FRAGILE` |
| `TCGA-PAAD` | `microenv_LOFO` | `CD8B` | non | 178 | `+0.699` | `level_shift` | `+1.29` | `0.1844` | `ar1` (`0.035`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `GZMB` | non | 178 | `+0.661` | `level_shift` | `+1.16` | `0.3793` | `ar1` (`0.124`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `IFNG` | non | 178 | `+0.492` | `level_shift` | `+1.01` | `1.0000` | `ar1` (`0.284`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `CD8A` | non | 145 | `+0.648` | `level_shift` | `+1.48` | `0.4776` | `ar1` (`0.050`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `CD8B` | non | 145 | `+0.416` | `level_shift` | `+0.98` | `1.0000` | `ar1` (`0.602`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `GZMB` | non | 145 | `+0.503` | `level_shift` | `+1.22` | `0.9353` | `ar1` (`0.249`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `IFNG` | non | 145 | `+0.254` | `level_shift` | `+1.09` | `0.5174` | `ar1` (`0.303`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `CD8A` | non | 69 | `+0.424` | `level_shift` | `+1.44` | `0.7612` | `ar1` (`0.353`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `CD8B` | non | 69 | `+0.287` | `level_shift` | `+1.28` | `0.9453` | `ar1` (`0.492`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `GZMB` | non | 69 | `+0.578` | `level_shift` | `+1.91` | `0.0900` | `ar1` (`0.199`) | **D** | `MODERE_EXPLORATOIRE` |
| `GSE62452` | `microenv_LOFO` | `IFNG` | non | 69 | `+0.313` | `level_shift` | `-1.42` | `0.9154` | `ar1` (`0.348`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `CD8A` | non | 70 | `+0.610` | `level_shift` | `+1.69` | `0.1844` | `ar1` (`0.209`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `CD8B` | non | 70 | `+0.459` | `level_shift` | `+1.64` | `0.6716` | `ar1` (`0.219`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `GZMB` | non | 70 | `+0.529` | `level_shift` | `+1.69` | `0.3134` | `ar1` (`0.189`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `PRF1` | non | 70 | `+0.543` | `level_shift` | `+1.62` | `0.6965` | `ar1` (`0.194`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `KRAS_step` | `CD8A` | non | 178 | `-0.193` | `level_shift` | `-1.25` | `0.2399` | `ar1` (`0.040`) | **D** | `REJETE_NUL` |
| `GSE71729` | `KRAS_step` | `CD8A` | non | 145 | `-0.154` | `level_shift` | `-0.82` | `1.0000` | `ar1` (`0.771`) | **D** | `REJETE_NUL` |
| `GSE62452` | `KRAS_step` | `CD8A` | non | 69 | `-0.348` | `level_shift` | `-1.40` | `0.6269` | `ar1` (`0.403`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `KRAS_step` | `CD8A` | non | 70 | `-0.145` | `level_shift` | `+1.41` | `0.8856` | `ar1` (`0.726`) | **D** | `REJETE_NUL` |

## 4. Détail des 40 permutations individuelles (`pdac_microenv_null_permutations.csv`)

| Cohorte | Graine | Appariement modifié | Spearman ρ | Voie 3 Détecteur | $d$ | $p_{\text{adj}}$ | **Grade V3** | Voie 1.1 `L7b` |
|---|---:|---:|---:|---|---:|---:|---:|---|
| `TCGA-PAAD` | `7901` | 100.0% | `+0.0349` | `level_shift` | `-1.32` | `0.1439` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7902` | 100.0% | `-0.0480` | `level_shift` | `-1.33` | `0.1999` | **D** | `ROBUSTE` |
| `TCGA-PAAD` | `7903` | 100.0% | `+0.2107` | `level_shift` | `+0.91` | `0.9851` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7904` | 100.0% | `+0.1416` | `level_shift` | `+1.15` | `0.4030` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7905` | 100.0% | `-0.0418` | `level_shift` | `+0.59` | `0.9851` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7906` | 98.9% | `+0.0301` | `level_shift` | `-1.10` | `0.5522` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7907` | 98.9% | `+0.0139` | `level_shift` | `+0.70` | `1.0000` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7908` | 100.0% | `-0.0737` | `level_shift` | `+1.02` | `0.5075` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7909` | 99.4% | `-0.1241` | `level_shift` | `+0.97` | `0.7015` | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `7910` | 100.0% | `+0.0028` | `level_shift` | `-1.16` | `0.5970` | **D** | `REJETE_NUL` |
| `GSE71729` | `7901` | 98.6% | `+0.0298` | `level_shift` | `-0.98` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7902` | 100.0% | `-0.0572` | `level_shift` | `-0.68` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7903` | 99.3% | `-0.0523` | `level_shift` | `-0.88` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7904` | 99.3% | `-0.0314` | `level_shift` | `-1.21` | `0.9353` | **D** | `REJETE_NUL` |
| `GSE71729` | `7905` | 100.0% | `-0.0832` | `level_shift` | `-0.66` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7906` | 98.6% | `-0.1225` | `level_shift` | `-1.04` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7907` | 98.6% | `+0.0718` | `level_shift` | `-0.95` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7908` | 100.0% | `+0.1118` | `level_shift` | `+1.14` | `0.7910` | **D** | `REJETE_NUL` |
| `GSE71729` | `7909` | 100.0% | `-0.1800` | `level_shift` | `-0.80` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE71729` | `7910` | 99.3% | `-0.0767` | `level_shift` | `-0.78` | `0.8259` | **D** | `REJETE_NUL` |
| `GSE62452` | `7901` | 97.1% | `+0.1388` | `level_shift` | `+1.30` | `0.9055` | **D** | `REJETE_NUL` |
| `GSE62452` | `7902` | 100.0% | `-0.1203` | `level_shift` | `-1.11` | `0.6816` | **D** | `REJETE_NUL` |
| `GSE62452` | `7903` | 100.0% | `+0.0590` | `level_shift` | `+1.37` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE62452` | `7904` | 100.0% | `-0.0457` | `level_shift` | `-0.96` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE62452` | `7905` | 100.0% | `-0.1627` | `level_shift` | `-1.09` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE62452` | `7906` | 100.0% | `+0.2709` | `level_shift` | `+2.11` | `0.1679` | **D** | `MODERE_EXPLORATOIRE` |
| `GSE62452` | `7907` | 98.6% | `-0.0008` | `level_shift` | `-0.78` | `1.0000` | **D** | `REJETE_NUL` |
| `GSE62452` | `7908` | 97.1% | `+0.2228` | `level_shift` | `+1.46` | `0.9552` | **D** | `REJETE_NUL` |
| `GSE62452` | `7909` | 100.0% | `-0.1448` | `level_shift` | `-1.86` | `0.3582` | **D** | `REJETE_NUL` |
| `GSE62452` | `7910` | 100.0% | `+0.0804` | `level_shift` | `-1.31` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7901` | 98.6% | `-0.1073` | `level_shift` | `+1.58` | `0.5821` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7902` | 98.6% | `+0.0161` | `level_shift` | `+0.87` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7903` | 97.1% | `+0.0513` | `level_shift` | `+1.15` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7904` | 98.6% | `-0.1845` | `level_shift` | `-0.88` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7905` | 100.0% | `-0.0310` | `level_shift` | `+1.13` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7906` | 98.6% | `-0.1572` | `level_shift` | `-1.39` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7907` | 100.0% | `+0.1352` | `level_shift` | `-1.36` | `1.0000` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7908` | 97.1% | `+0.1532` | `level_shift` | `+1.51` | `0.5174` | **D** | `REJETE_NUL` |
| `ICGC-AU` | `7909` | 98.6% | `-0.0935` | `level_shift` | `-2.23` | `0.0860` | **D** | `MODERE_EXPLORATOIRE` |
| `ICGC-AU` | `7910` | 100.0% | `-0.3128` | `level_shift` | `-1.03` | `0.7761` | **D** | `REJETE_NUL` |
