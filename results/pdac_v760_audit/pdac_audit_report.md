# Proposition 1 — Audit croisé en lecture seule des données PDAC & HP35 (`UNIVERSAL_LOG v7.6.0` + `Voie 1.1 v6.6.0`)

> **Audit méthodologique non clinique en lecture seule :** aucun fichier des dépôts `tlogNext-pdac-phase2` ou `tlogNext-cancer-pdac` n'a été modifié. Aucun diagnostic ni recommandation thérapeutique.

| Série / Contrôle | Type | n | Détecteur & $T_0$ | $d$ | $p_{\text{adj}}$ | Substitut ($p$) | **Grade Voie 3** | $T_{\log}$ ($z$) | Voie 1.1 `L7b` |
|---|---|---:|---|---:|---:|---|---:|---:|---|
| `tcga_paad_kras_cea_resid_class` | SIGNAL_CANDIDATE | 179 | `level_shift` (`137.0`) | `0.803` | `1.0` | `ar1` (`0.8308`) | **D** | `0.128` (`0.38`) | `REJETE_NUL` |
| `tcga_paad_kras_ceacam5_raw` | SIGNAL_CANDIDATE | 179 | `level_shift` (`145.0`) | `0.79` | `0.6915` | `ar1` (`0.7562`) | **D** | `-0.113` (`-0.45`) | `REJETE_NUL` |
| `tcga_paad_kras_muc16` | SIGNAL_CANDIDATE | 179 | `level_shift` (`151.0`) | `-0.951` | `1.0` | `ar1` (`0.7164`) | **D** | `0.053` (`0.22`) | `REJETE_NUL` |
| `tcga_paad_mtap_prmt5` | SIGNAL_CANDIDATE | 179 | `level_shift` (`9.742`) | `0.797` | `1.0` | `ar1` (`0.7065`) | **D** | `-0.026` (`-0.09`) | `REJETE_NUL` |
| `geo71729_g1_kras_tff1` | SIGNAL_CANDIDATE | 145 | `level_shift` (`14.0`) | `1.059` | `1.0` | `ar1` (`0.9055`) | **D** | `0.002` (`0.01`) | `REJETE_NUL` |
| `geo71729_g1_kras_tff1_NUL` | PAIRED_NULL_CTRL | 145 | `level_shift` (`44.0`) | `1.147` | `0.8557` | `ar1` (`0.2687`) | **D** | `-0.082` (`-0.3`) | `REJETE_NUL` |
| `tcga_estimate_immunescore_cd8a` | SIGNAL_CANDIDATE | 178 | `level_shift` (`1137.49`) | `1.391` | `0.1019` | `ar1` (`0.0249`) | **D** | `-1.337` (`-4.75`) | `ROBUSTE` |
| `tcga_estimate_immunescore_cd8a_NUL` | PAIRED_NULL_CTRL | 178 | `level_shift` (`788.61`) | `-0.877` | `1.0` | `ar1` (`0.5174`) | **D** | `0.095` (`0.37`) | `REJETE_NUL` |
| `hp35_biophysics_rmsd` | BIOPHYSICS_CTRL | 1000 | `level_shift` (`100.0`) | `2.481` | `0.002` | `ar1` (`0.005`) | **D** | `-2.217` (`-11.8`) | `FRAGILE` |
| `hp35_biophysics_native_q` | BIOPHYSICS_CTRL | 1000 | `level_shift` (`106.0`) | `-1.021` | `0.002` | `ar1` (`0.005`) | **C** | `-0.253` (`-2.98`) | `FRAGILE` |
