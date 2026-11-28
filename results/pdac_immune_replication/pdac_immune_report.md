# Multi-Cohort PDAC Immune Replication (`UNIVERSAL_LOG v7.6.0` + `Voie 1.1 v6.6.0`)

> **Audit méthodologique non clinique en lecture seule** sur les données ouvertes de `FindPrint/tlogNext-cancer-pdac/data_flux/` (aucune modification du dépôt source).

- **Total exécuté :** `33` séries en `156.94s` (`24` gradients immuns réels sur 4 cohortes indépendantes + `5` contrôles nuls appariés + `4` tests axe `KRAS`).
- **Contrôles nuls appariés :** **`0/5` faux A/B** (`5/5` strictement **Grade D**).
- **Gradients immuns réels (`ESTIMATE_pub`, `leuko_methyl`, `microenv_LOFO` sur 4 cohortes) :** Voie 3 `0` A/B, `1` C, `23` D ; Voie 1.1 **`2/24` `ROBUSTE`**.
- **Verrou `predict_universal()` sur les 6 réplications `CD8A` :** `status = refused` (`motifs = 0`).

| Cohorte | Axe | Cible | Nul | n | Spearman ρ | Voie 3 Détecteur | $d$ | $p_{\text{adj}}$ | Substitut ($p$) | **Grade V3** | Voie 1.1 `L7b` |
|---|---|---|---:|---:|---:|---|---:|---:|---|---:|---|
| `TCGA-EST` | `ESTIMATE_pub` | `CD8A` | non | 178 | `+0.790` | `level_shift` | `+1.39` | `0.1019` | `ar1` (`0.025`) | **D** | `ROBUSTE` |
| `TCGA-EST` | `ESTIMATE_pub` | `CD8B` | non | 178 | `+0.703` | `level_shift` | `+1.48` | `0.0345` | `ar1` (`0.015`) | **C** | `ROBUSTE` |
| `TCGA-EST` | `ESTIMATE_pub` | `GZMB` | non | 178 | `+0.665` | `level_shift` | `+1.11` | `0.4776` | `ar1` (`0.522`) | **D** | `REJETE_NUL` |
| `TCGA-EST` | `ESTIMATE_pub` | `IFNG` | non | 178 | `+0.511` | `level_shift` | `+0.98` | `0.9701` | `ar1` (`0.348`) | **D** | `REJETE_NUL` |
| `TCGA-EST` | `ESTIMATE_pub` | `CD8A` | OUI | 178 | `-0.073` | `level_shift` | `-0.88` | `1.0000` | `ar1` (`0.517`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `CD8A` | non | 150 | `+0.641` | `level_shift` | `+0.95` | `1.0000` | `ar1` (`0.478`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `CD8B` | non | 150 | `+0.552` | `level_shift` | `+1.39` | `0.2779` | `ar1` (`0.035`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `GZMB` | non | 150 | `+0.556` | `level_shift` | `+0.93` | `1.0000` | `ar1` (`0.642`) | **D** | `REJETE_NUL` |
| `TCGA-LEU` | `leuko_methyl` | `IFNG` | non | 150 | `+0.348` | `level_shift` | `+1.38` | `0.1779` | `ar1` (`0.100`) | **D** | `MODERE_EXPLORATOIRE` |
| `TCGA-LEU` | `leuko_methyl` | `CD8A` | OUI | 150 | `+0.019` | `level_shift` | `+1.21` | `0.8557` | `ar1` (`0.214`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `CD8A` | non | 178 | `+0.799` | `level_shift` | `+1.48` | `0.0640` | `ar1` (`0.030`) | **D** | `FRAGILE` |
| `TCGA-PAAD` | `microenv_LOFO` | `CD8B` | non | 178 | `+0.699` | `level_shift` | `+1.29` | `0.1844` | `ar1` (`0.070`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `GZMB` | non | 178 | `+0.661` | `level_shift` | `+1.16` | `0.3793` | `ar1` (`0.104`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `IFNG` | non | 178 | `+0.492` | `level_shift` | `+1.01` | `1.0000` | `ar1` (`0.284`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `microenv_LOFO` | `CD8A` | OUI | 178 | `+0.799` | `level_shift` | `+1.48` | `0.0640` | `ar1` (`0.020`) | **D** | `FRAGILE` |
| `GSE71729` | `microenv_LOFO` | `CD8A` | non | 145 | `+0.648` | `level_shift` | `+1.48` | `0.4776` | `ar1` (`0.050`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `CD8B` | non | 145 | `+0.416` | `level_shift` | `+0.98` | `1.0000` | `ar1` (`0.547`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `GZMB` | non | 145 | `+0.503` | `level_shift` | `+1.22` | `0.9353` | `ar1` (`0.229`) | **D** | `REJETE_NUL` |
| `GSE71729` | `microenv_LOFO` | `IFNG` | non | 145 | `+0.254` | `level_shift` | `+1.09` | `0.4378` | `ar1` (`0.313`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `CD8A` | non | 69 | `+0.424` | `level_shift` | `+1.44` | `0.7612` | `ar1` (`0.293`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `CD8B` | non | 69 | `+0.287` | `level_shift` | `+1.28` | `0.7861` | `ar1` (`0.517`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `GZMB` | non | 69 | `+0.578` | `level_shift` | `+1.91` | `0.0900` | `ar1` (`0.119`) | **D** | `MODERE_EXPLORATOIRE` |
| `GSE62452` | `microenv_LOFO` | `IFNG` | non | 69 | `+0.313` | `level_shift` | `-1.42` | `0.6269` | `ar1` (`0.348`) | **D** | `REJETE_NUL` |
| `GSE62452` | `microenv_LOFO` | `CD8A` | OUI | 69 | `+0.424` | `level_shift` | `+1.44` | `0.7612` | `ar1` (`0.358`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `CD8A` | non | 70 | `+0.610` | `level_shift` | `+1.69` | `0.3383` | `ar1` (`0.139`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `CD8B` | non | 70 | `+0.459` | `level_shift` | `+1.64` | `0.4627` | `ar1` (`0.149`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `GZMB` | non | 70 | `+0.529` | `level_shift` | `+1.69` | `0.3134` | `ar1` (`0.159`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `PRF1` | non | 70 | `+0.543` | `level_shift` | `+1.62` | `0.5373` | `ar1` (`0.194`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `microenv_LOFO` | `CD8A` | OUI | 70 | `+0.610` | `level_shift` | `+1.69` | `0.3383` | `ar1` (`0.139`) | **D** | `REJETE_NUL` |
| `TCGA-PAAD` | `KRAS_step` | `CD8A` | non | 178 | `-0.193` | `level_shift` | `-1.25` | `0.2399` | `ar1` (`0.040`) | **D** | `REJETE_NUL` |
| `GSE71729` | `KRAS_step` | `CD8A` | non | 145 | `-0.154` | `level_shift` | `-0.82` | `1.0000` | `ar1` (`0.776`) | **D** | `REJETE_NUL` |
| `GSE62452` | `KRAS_step` | `CD8A` | non | 69 | `-0.348` | `level_shift` | `-1.40` | `0.6269` | `ar1` (`0.393`) | **D** | `REJETE_NUL` |
| `ICGC-AU` | `KRAS_step` | `CD8A` | non | 70 | `-0.146` | `level_shift` | `+1.41` | `0.8856` | `ar1` (`0.677`) | **D** | `REJETE_NUL` |
