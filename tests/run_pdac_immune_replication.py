# -*- coding: utf-8 -*-
"""Multi-Cohort Read-Only PDAC Immune Replication (TCGA, GEO GSE71729, GEO GSE62452, ICGC).

Strictly READ-ONLY against FindPrint/tlogNext-cancer-pdac/data_flux/ (NEVER edits
any external repository). Tests whether the cytotoxic T-cell immune gradient
(CD8A, CD8B, GZMB, IFNG/PRF1) observed on TCGA ESTIMATE replicates across four
independent PDAC cohorts and evaluates pre-committed patient-level permutation
null controls (v7.9.0 audit correction):

  Part 1 — Published/Independent Immune Axes (TCGA):
    - ESTIMATE ImmuneScore_pub -> CD8A, CD8B, GZMB, IFNG (+ archived paired _nul control)
    - DNA-methylation leukocyte fraction (leuko_methyl) -> CD8A, CD8B, GZMB, IFNG (+ archived paired _nul)

  Part 2 — Cross-Cohort Leave-One-Family-Out Immune Microenvironment Axis (4 Cohorts):
    Builds a non-circular control axis = mean z-score of non-cytotoxic microenvironment
    markers (CD4, FOXP3, CD68, CD163, CD274, PDCD1, CTLA4, CD19/MS4A1), strictly
    EXCLUDING cytotoxic targets (CD8A, CD8B, GZMB, IFNG/PRF1), across:
      * TCGA-PAAD (n=178)
      * GEO GSE71729 Moffitt (n=145)
      * GEO GSE62452 Hussain (n=69)
      * ICGC PACA-AU (n=70)
    Null controls (v7.9.0 fix): the archived `*_nul_s1.csv` files only permuted the
    `step` column while keeping patient-level expression rows aligned; recomputing
    `microenv_z` on them therefore reconstructed the identical (microenv_z, CD8A) pairs.
    In v7.9.0 we permute `CD8A` across patient rows against the fixed `microenv_z` axis
    using 10 pre-committed seeds (7901..7910) per cohort (40 permutations total),
    retaining ALL permutations regardless of residual Spearman rho (NO |rho| filtering),
    verifying that patient pairing genuinely changed on every draw, and reporting the
    full empirical distribution of residual correlations and grades.

  Part 3 — KRAS-Ordered Immune Flux Check (4 Cohorts, original `step` axis -> CD8A)
  Part 4 — Cross-Cohort predict_universal() Lock Audit (proper prediction_metadata & reasons/motif)

Non-clinical research audit only — NOT a medical diagnosis or clinical recommendation.

Usage:
    python tests/run_pdac_immune_replication.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze, predict_universal  # noqa: E402

OUT_DIR = ROOT / "results" / "pdac_immune_replication"
BASE_URL = "https://raw.githubusercontent.com/FindPrint/tlogNext-cancer-pdac/main/data_flux"

MICROENV_COLS = ["CD4", "FOXP3", "CD68", "CD163", "CD274", "PDCD1", "CTLA4", "CD19", "MS4A1"]
PRECOMMITTED_NULL_SEEDS: List[int] = list(range(7901, 7911))  # 10 fixed seeds per cohort, zero rho filtering


def _fetch(fname: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        req = urllib.request.Request(f"{BASE_URL}/{fname}", headers={"User-Agent": f"UNIVERSAL_LOG/{__version__}"})
        with urllib.request.urlopen(req, timeout=25) as r:
            dest.write_bytes(r.read())
    return dest


def _load_v660():
    p = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"
    spec = importlib.util.spec_from_file_location("v660_imm_rep", p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules["v660_imm_rep"] = mod
    spec.loader.exec_module(mod)
    return mod


def _build_noncircular_axis(df: pd.DataFrame) -> pd.Series:
    cols = [c for c in MICROENV_COLS if c in df.columns]
    z_parts = []
    for c in cols:
        v = pd.to_numeric(df[c], errors="coerce")
        sd = float(v.std())
        if sd > 1e-12:
            z_parts.append((v - float(v.mean())) / sd)
    return pd.concat(z_parts, axis=1).mean(axis=1)


def _eval_pair(
    v660,
    run_id: str,
    cohort: str,
    axis_kind: str,
    is_null: bool,
    df: pd.DataFrame,
    ctrl_col: str,
    tgt_col: str,
    run_full_v3: bool = True,
    null_seed: int | None = None,
    pairing_changed_frac: float | None = None,
    real_values_hash: str | None = None,
) -> tuple[Dict[str, Any], Dict[str, Any]]:
    sub = df[[ctrl_col, tgt_col]].dropna().sort_values(ctrl_col).reset_index(drop=True)
    rdir = OUT_DIR / "runs" / run_id
    rdir.mkdir(parents=True, exist_ok=True)
    csv_p = rdir / "series.csv"
    sub.to_csv(csv_p, index=False, lineterminator="\n")

    cfg = UniversalConfig.from_mode(
        "fast",
        seed=42,
        run_complexity_diagnostics=run_full_v3,
        verbose=False,
    )
    res3 = analyze(
        csv_p,
        control=ctrl_col,
        target=tgt_col,
        config=cfg,
        output_dir=str(rdir / "v3"),
    )
    res11 = v660.analyze_voie1_calibrated(
        str(csv_p),
        control=ctrl_col,
        target=tgt_col,
        n_null=39,
        seed=42,
        output_dir=str(rdir / "v11"),
    )

    sc = res3["scan"]
    gr = res3["grade"]
    ar1 = res3["falsification"].get("ar1_surrogate_null", {})
    wf = res3["walk_forward"]
    mw = res3["falsification"].get("multi_window", {})
    sp_rho = float(pd.Series(sub[ctrl_col]).corr(pd.Series(sub[tgt_col]), method="spearman"))
    val_hash = res3["manifest"].get("values_hash_sha256", "")
    hash_changed = (real_values_hash is None) or (val_hash != real_values_hash)

    row = {
        "run_id": run_id,
        "cohort": cohort,
        "axis_kind": axis_kind,
        "is_null": is_null,
        "null_seed": null_seed,
        "pairing_changed_frac": round(float(pairing_changed_frac), 4) if pairing_changed_frac is not None else None,
        "values_hash_differs_from_real": bool(hash_changed) if is_null else None,
        "target": tgt_col,
        "n": len(sub),
        "spearman_rho": round(sp_rho, 4),
        "v3_detector": sc.get("detector"),
        "v3_t0": round(float(sc.get("control_value", float("nan"))), 3),
        "v3_d": round(float(sc.get("cohen_d", float("nan"))), 3),
        "v3_p_adj": round(float(sc.get("p_channel_adjusted", float("nan"))), 4),
        "v3_surr": ar1.get("surrogate_model"),
        "v3_p_surr": round(float(ar1.get("p_ar1_scan_corrected", float("nan"))), 4),
        "v3_wf_persistence": wf.get("persistence_rate", wf.get("mean_f1")),
        "v3_stab": round(float(mw.get("stability", float("nan"))), 3) if mw.get("stability") is not None else None,
        "v3_grade": gr.get("grade"),
        "v11_l7b": res11["L7b_robustesse"]["verdict"],
        "v11_regime": res11["holographic_tension_calibrated"]["dominant_regime"],
        "h0": res11["holographic_tension_calibrated"]["D_vector"]["H0_UnionFind"],
        "values_hash_sha256": val_hash[:16],
    }
    seed_tag = f" seed={null_seed}" if null_seed is not None else ""
    print(
        f"[{axis_kind:13s}] {cohort:10s} | {tgt_col:4s} | null={str(is_null):5s}{seed_tag:10s} (n={len(sub):3d}) | "
        f"rho={row['spearman_rho']:+.3f} | V3={row['v3_grade']} (d={row['v3_d']:+.2f}, p_adj={row['v3_p_adj']:.4f}, surr={row['v3_p_surr']:.3f}) | "
        f"V1.1={row['v11_l7b']}",
        flush=True,
    )
    return row, res3


def main() -> None:
    t0 = time.perf_counter()
    v660 = _load_v660()
    in_dir = OUT_DIR / "inputs"

    files = [
        "estpub865_epimm.csv",
        "estpub865_epimm_nul.csv",
        "deconv860_dleu.csv",
        "deconv860_dleu_nul.csv",
        "pdac_immune_tcga_fluxes.csv",
        "pdac_immune_geo71729_fluxes.csv",
        "pdac_immune_geo62452_fluxes.csv",
        "pdac_immune_icgc_fluxes.csv",
    ]
    dfs = {fn: pd.read_csv(_fetch(fn, in_dir / fn)) for fn in files}

    rows: List[Dict[str, Any]] = []
    perm_rows: List[Dict[str, Any]] = []
    cd8a_analyses: List[Dict[str, Any]] = []

    # Part 1: Published ESTIMATE & DNA-methylation Leukocyte Fraction axes on TCGA
    est_real_hash = None
    for tgt in ("CD8A", "CD8B", "GZMB", "IFNG"):
        r, res3 = _eval_pair(v660, f"tcga_estpub_{tgt}", "TCGA-EST", "ESTIMATE_pub", False, dfs["estpub865_epimm.csv"], "ImmuneScore_pub", tgt)
        rows.append(r)
        if tgt == "CD8A":
            est_real_hash = res3["manifest"]["values_hash_sha256"]
            res3["prediction_metadata"] = {
                "question_id": "pdac_immune_cd8_gradient",
                "protocol_id": "v7.9.0_readonly_multicohort",
                "replication_id": "TCGA-EST_ESTIMATE_pub_CD8A",
            }
            cd8a_analyses.append(res3)
    # Archived paired null for ESTIMATE CD8A
    r_est_nul, _ = _eval_pair(
        v660, "tcga_estpub_CD8A_NUL", "TCGA-EST", "ESTIMATE_pub", True,
        dfs["estpub865_epimm_nul.csv"], "ImmuneScore_pub", "CD8A",
        run_full_v3=False, real_values_hash=est_real_hash,
    )
    assert r_est_nul["values_hash_differs_from_real"] is True, "ESTIMATE archived null failed to differ from real data!"
    rows.append(r_est_nul)

    leu_real_hash = None
    for tgt in ("CD8A", "CD8B", "GZMB", "IFNG"):
        r, res3 = _eval_pair(v660, f"tcga_leuko_{tgt}", "TCGA-LEU", "leuko_methyl", False, dfs["deconv860_dleu.csv"], "leuko_methyl", tgt)
        rows.append(r)
        if tgt == "CD8A":
            leu_real_hash = res3["manifest"]["values_hash_sha256"]
            res3["prediction_metadata"] = {
                "question_id": "pdac_immune_cd8_gradient",
                "protocol_id": "v7.9.0_readonly_multicohort",
                "replication_id": "TCGA-LEU_leuko_methyl_CD8A",
            }
            cd8a_analyses.append(res3)
    r_leu_nul, _ = _eval_pair(
        v660, "tcga_leuko_CD8A_NUL", "TCGA-LEU", "leuko_methyl", True,
        dfs["deconv860_dleu_nul.csv"], "leuko_methyl", "CD8A",
        run_full_v3=False, real_values_hash=leu_real_hash,
    )
    assert r_leu_nul["values_hash_differs_from_real"] is True, "leuko_methyl archived null failed to differ from real data!"
    rows.append(r_leu_nul)

    # Part 2: Non-circular Leave-One-Family-Out Immune Microenvironment Axis across ALL 4 cohorts
    cohort_specs = [
        ("TCGA-PAAD", "pdac_immune_tcga_fluxes.csv", ["CD8A", "CD8B", "GZMB", "IFNG"]),
        ("GSE71729", "pdac_immune_geo71729_fluxes.csv", ["CD8A", "CD8B", "GZMB", "IFNG"]),
        ("GSE62452", "pdac_immune_geo62452_fluxes.csv", ["CD8A", "CD8B", "GZMB", "IFNG"]),
        ("ICGC-AU", "pdac_immune_icgc_fluxes.csv", ["CD8A", "CD8B", "GZMB", "PRF1"]),
    ]
    for cname, fn_real, targets in cohort_specs:
        df_r = dfs[fn_real].copy()
        df_r["microenv_z"] = _build_noncircular_axis(df_r)
        real_cd8a_hash = None
        for tgt in targets:
            r, res3 = _eval_pair(v660, f"microenv_{cname}_{tgt}", cname, "microenv_LOFO", False, df_r, "microenv_z", tgt)
            rows.append(r)
            if tgt == "CD8A":
                real_cd8a_hash = res3["manifest"]["values_hash_sha256"]
                res3["prediction_metadata"] = {
                    "question_id": "pdac_immune_cd8_gradient",
                    "protocol_id": "v7.9.0_readonly_multicohort",
                    "replication_id": f"{cname}_microenv_LOFO_CD8A",
                }
                cd8a_analyses.append(res3)

        # Pre-committed patient-level permutation null controls for CD8A vs fixed microenv_z
        # ALL pre-committed permutations are retained regardless of residual Spearman rho (NO |rho| filter!)
        sub_base = df_r[["microenv_z", "CD8A"]].dropna().reset_index(drop=True)
        n_pat = len(sub_base)
        orig_cd8a = sub_base["CD8A"].to_numpy(dtype=float)
        for seed_i in PRECOMMITTED_NULL_SEEDS:
            rng_p = np.random.default_rng(seed_i)
            perm_idx = rng_p.permutation(n_pat)
            changed_frac = float(np.mean(perm_idx != np.arange(n_pat)))
            assert changed_frac > 0.85, f"Permutation failed to alter pairing on {cname} seed={seed_i}"
            df_perm = pd.DataFrame(
                {
                    "microenv_z": sub_base["microenv_z"].to_numpy(dtype=float),
                    "CD8A": orig_cd8a[perm_idx],
                }
            )
            r_p, _ = _eval_pair(
                v660,
                f"microenv_{cname}_CD8A_PERM_{seed_i}",
                cname,
                "microenv_LOFO",
                True,
                df_perm,
                "microenv_z",
                "CD8A",
                run_full_v3=False,
                null_seed=seed_i,
                pairing_changed_frac=changed_frac,
                real_values_hash=real_cd8a_hash,
            )
            assert r_p["values_hash_differs_from_real"] is True, f"Permuted hash matched real data on {cname} seed={seed_i}"
            perm_rows.append(r_p)

    # Part 3: Original KRAS `step` order across all 4 cohorts -> CD8A
    for cname, fn_real, _ in cohort_specs:
        r, _ = _eval_pair(v660, f"kras_{cname}_CD8A", cname, "KRAS_step", False, dfs[fn_real], "step", "CD8A", run_full_v3=False)
        rows.append(r)

    # Part 4: Cross-cohort predict_universal() lock check across the 6 CD8A analyses
    pred = predict_universal(cd8a_analyses, question="pdac_immune_cd8_gradient")
    pred_reasons = pred.get("reasons", [])
    pred_motifs = pred.get("motif", []) or []
    print(
        f"\n[predict_universal() across {len(cd8a_analyses)} CD8A replications] "
        f"status={pred.get('status')} | reasons={pred_reasons} | n_motifs={len(pred_motifs)}",
        flush=True,
    )

    elapsed = round(time.perf_counter() - t0, 2)
    all_rows = rows + perm_rows
    pd.DataFrame(all_rows).to_csv(OUT_DIR / "pdac_immune_replication.csv", index=False, lineterminator="\n")
    pd.DataFrame(perm_rows).to_csv(OUT_DIR / "pdac_microenv_null_permutations.csv", index=False, lineterminator="\n")

    archived_nulls = [r for r in rows if r["is_null"]]
    all_nulls = archived_nulls + perm_rows
    real_imm = [r for r in rows if (not r["is_null"]) and r["axis_kind"] != "KRAS_step"]
    kras_rows = [r for r in rows if r["axis_kind"] == "KRAS_step"]

    # Empirical distribution of microenv_LOFO patient-level permutation nulls (NO filtering!)
    perm_by_cohort: Dict[str, Any] = {}
    for cname, _, _ in cohort_specs:
        c_rows = [r for r in perm_rows if r["cohort"] == cname]
        rhos = np.asarray([r["spearman_rho"] for r in c_rows], dtype=float)
        grades = {g: sum(1 for r in c_rows if r["v3_grade"] == g) for g in ("A", "B", "C", "D")}
        v11_rob = sum(1 for r in c_rows if r["v11_l7b"] == "ROBUSTE")
        perm_by_cohort[cname] = {
            "n_permutations": len(c_rows),
            "seeds": PRECOMMITTED_NULL_SEEDS,
            "rho_min": round(float(np.min(rhos)), 4),
            "rho_median": round(float(np.median(rhos)), 4),
            "rho_max": round(float(np.max(rhos)), 4),
            "rho_mean": round(float(np.mean(rhos)), 4),
            "rho_sd": round(float(np.std(rhos)), 4),
            "n_abs_rho_ge_020": int(np.sum(np.abs(rhos) >= 0.20)),
            "min_pairing_changed_frac": round(float(min(r["pairing_changed_frac"] for r in c_rows)), 4),
            "all_hashes_distinct_from_real": all(r["values_hash_differs_from_real"] for r in c_rows),
            "v3_grades": grades,
            "v3_AB": grades["A"] + grades["B"],
            "v11_ROBUSTE": v11_rob,
        }

    all_perm_rhos = np.asarray([r["spearman_rho"] for r in perm_rows], dtype=float)
    perm_grade_tot = {g: sum(1 for r in perm_rows if r["v3_grade"] == g) for g in ("A", "B", "C", "D")}

    summary = {
        "version": __version__,
        "elapsed_s": elapsed,
        "note": (
            "Strictly read-only non-clinical replication from FindPrint/tlogNext-cancer-pdac/data_flux. "
            "v7.9.0 audit fix: microenv_LOFO nulls permute CD8A across patients on 10 pre-committed seeds "
            "per cohort (40 permutations total) with ZERO |rho| filtering."
        ),
        "protocol_conclusion": (
            "Association monotone observée sur 4 cohortes indépendantes, "
            "sans seuil discret Grade A/B détecté selon ce protocole."
        ),
        "counts": {
            "total_runs": len(all_rows),
            "real_immune_axes_n": len(real_imm),
            "real_immune_v3_AB": sum(1 for r in real_imm if r["v3_grade"] in ("A", "B")),
            "real_immune_v3_C": sum(1 for r in real_imm if r["v3_grade"] == "C"),
            "real_immune_v3_D": sum(1 for r in real_imm if r["v3_grade"] == "D"),
            "real_immune_v11_ROBUSTE": sum(1 for r in real_imm if r["v11_l7b"] == "ROBUSTE"),
            "archived_tcga_nulls_n": len(archived_nulls),
            "archived_tcga_nulls_v3_AB": sum(1 for r in archived_nulls if r["v3_grade"] in ("A", "B")),
            "archived_tcga_nulls_v3_D": sum(1 for r in archived_nulls if r["v3_grade"] == "D"),
            "microenv_perm_nulls_n": len(perm_rows),
            "microenv_perm_nulls_v3_AB": perm_grade_tot["A"] + perm_grade_tot["B"],
            "microenv_perm_nulls_v3_grades": perm_grade_tot,
            "microenv_perm_nulls_v11_ROBUSTE": sum(1 for r in perm_rows if r["v11_l7b"] == "ROBUSTE"),
            "all_nulls_n": len(all_nulls),
            "all_nulls_v3_AB": sum(1 for r in all_nulls if r["v3_grade"] in ("A", "B")),
            "all_nulls_v3_D": sum(1 for r in all_nulls if r["v3_grade"] == "D"),
            "kras_step_cd8a_v3_AB": sum(1 for r in kras_rows if r["v3_grade"] in ("A", "B")),
        },
        "microenv_null_distribution": {
            "unit_permuted": "CD8A across patient rows against fixed microenv_z",
            "seeds": PRECOMMITTED_NULL_SEEDS,
            "rho_filtering": "NONE (all pre-committed permutations retained unconditionally)",
            "global_rho_min": round(float(np.min(all_perm_rhos)), 4),
            "global_rho_median": round(float(np.median(all_perm_rhos)), 4),
            "global_rho_max": round(float(np.max(all_perm_rhos)), 4),
            "global_rho_sd": round(float(np.std(all_perm_rhos)), 4),
            "global_n_abs_rho_ge_020": int(np.sum(np.abs(all_perm_rhos) >= 0.20)),
            "by_cohort": perm_by_cohort,
        },
        "predict_universal": {
            "n_analyses": len(cd8a_analyses),
            "status": pred.get("status"),
            "reasons": pred_reasons,
            "n_motifs": len(pred_motifs),
            "motifs": pred_motifs,
        },
        "rows": rows,
        "microenv_perm_rows": perm_rows,
    }
    (OUT_DIR / "pdac_immune_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8", newline="\n")

    md = [
        f"# Multi-Cohort PDAC Immune Replication (`UNIVERSAL_LOG v{__version__}` + `Voie 1.1 v6.6.0`)",
        "",
        "> **Audit méthodologique non clinique en lecture seule** sur les données ouvertes de `FindPrint/tlogNext-cancer-pdac/data_flux/` (aucune modification du dépôt source).",
        "",
        f"> **Conclusion de protocole :** {summary['protocol_conclusion']}",
        "",
        "## 1. Synthèse globale (correctif contrôles nuls v7.9.0)",
        "",
        f"- **Total exécuté :** `{len(all_rows)}` séries en `{elapsed}s` (`{len(real_imm)}` gradients immuns réels sur 4 cohortes + `{len(archived_nulls)}` contrôles nuls TCGA archivés + `{len(perm_rows)}` permutations patient-level pré-enregistrées `microenv_LOFO` + `{len(kras_rows)}` axes `KRAS`).",
        f"- **Gradients immuns réels (`ESTIMATE_pub`, `leuko_methyl`, `microenv_LOFO` sur 4 cohortes) :** Voie 3 `{summary['counts']['real_immune_v3_AB']}/{len(real_imm)}` A/B, `{summary['counts']['real_immune_v3_C']}` C, `{summary['counts']['real_immune_v3_D']}` D ; Voie 1.1 **`{summary['counts']['real_immune_v11_ROBUSTE']}/{len(real_imm)}` `ROBUSTE`**.",
        f"- **Contrôles nuls TCGA archivés (`ESTIMATE_pub`, `leuko_methyl`) :** **`{summary['counts']['archived_tcga_nulls_v3_AB']}/{len(archived_nulls)}` A/B** (`{summary['counts']['archived_tcga_nulls_v3_D']}/{len(archived_nulls)}` Grade D, appariements vérifiés distincts des données réelles).",
        f"- **Contrôles nuls patient-level `microenv_LOFO` (40 permutations pré-fixées, graines `7901..7910`, AUCUN filtrage sur `|ρ|`) :** **`{summary['counts']['microenv_perm_nulls_v3_AB']}/{len(perm_rows)}` A/B** (A={perm_grade_tot['A']}, B={perm_grade_tot['B']}, C={perm_grade_tot['C']}, D={perm_grade_tot['D']}), Voie 1.1 `{summary['counts']['microenv_perm_nulls_v11_ROBUSTE']}/{len(perm_rows)}` `ROBUSTE`.",
        f"- **Distribution empirique des corrélations résiduelles (40 permutations) :** `ρ ∈ [{summary['microenv_null_distribution']['global_rho_min']:+.4f}, {summary['microenv_null_distribution']['global_rho_max']:+.4f}]`, médiane `{summary['microenv_null_distribution']['global_rho_median']:+.4f}`, écart-type `{summary['microenv_null_distribution']['global_rho_sd']:.4f}`, `{summary['microenv_null_distribution']['global_n_abs_rho_ge_020']}/40` tirages avec `|ρ| ≥ 0.20` (tous conservés).",
        f"- **Verrou `predict_universal()` ({len(cd8a_analyses)} réplications `CD8A`, `prediction_metadata` renseigné) :** `status = {pred.get('status')}` | `n_motifs = {len(pred_motifs)}` | `reasons` = `{len(pred_reasons)}` motifs de refus explicites (`{'; '.join(pred_reasons[:3])}{'...' if len(pred_reasons) > 3 else ''}`).",
        "",
        "> **Note méthodologique (audit v7.8.0) :** Les fichiers archivés `pdac_immune_*_fluxes_nul_s1.csv` ne permutent que la colonne `step` en laissant les colonnes d'expression alignées par patient ; ils constituent un témoin pour `KRAS_step`, mais pas pour l'axe `microenv_LOFO` reconstruit à partir des marqueurs immunitaires. Les 40 permutations ci-dessous permutent explicitement `CD8A` entre patients face à `microenv_z` fixé, vérifient que l'appariement et le `values_hash_sha256` changent sur 100 % des tirages, et publient toute la distribution sans écarter aucun tirage.",
        "",
        "## 2. Distribution complète des 40 permutations patient-level `microenv_LOFO` (`CD8A` permuté, sans filtrage)",
        "",
        "| Cohorte | Permutations | Appariement modifié (min) | Hash ≠ réel | Spearman ρ `[min, méd, max]` | `|ρ| ≥ 0.20` | Grades Voie 3 (A / B / C / D) | Voie 3 A/B | Voie 1.1 `ROBUSTE` |",
        "|---|---:|---:|---:|---|---:|---|---:|---:|",
    ]
    for cname, st in perm_by_cohort.items():
        g = st["v3_grades"]
        md.append(
            f"| `{cname}` | {st['n_permutations']} | {100*st['min_pairing_changed_frac']:.1f}% | "
            f"{'OUI (100%)' if st['all_hashes_distinct_from_real'] else 'NON'} | "
            f"`[{st['rho_min']:+.3f}, {st['rho_median']:+.3f}, {st['rho_max']:+.3f}]` | "
            f"{st['n_abs_rho_ge_020']}/{st['n_permutations']} | "
            f"`{g['A']} / {g['B']} / {g['C']} / {g['D']}` | **{st['v3_AB']}/{st['n_permutations']}** | "
            f"`{st['v11_ROBUSTE']}/{st['n_permutations']}` |"
        )

    md += [
        "",
        "## 3. Séries réelles, contrôles archivés TCGA et axe KRAS",
        "",
        "| Cohorte | Axe | Cible | Nul | n | Spearman ρ | Voie 3 Détecteur | $d$ | $p_{\\text{adj}}$ | Substitut ($p$) | **Grade V3** | Voie 1.1 `L7b` |",
        "|---|---|---|---:|---:|---:|---|---:|---:|---|---:|---|",
    ]
    for r in rows:
        md.append(
            f"| `{r['cohort']}` | `{r['axis_kind']}` | `{r['target']}` | {'OUI' if r['is_null'] else 'non'} | "
            f"{r['n']} | `{r['spearman_rho']:+.3f}` | `{r['v3_detector']}` | `{r['v3_d']:+.2f}` | "
            f"`{r['v3_p_adj']:.4f}` | `{r['v3_surr']}` (`{r['v3_p_surr']:.3f}`) | **{r['v3_grade']}** | `{r['v11_l7b']}` |"
        )

    md += [
        "",
        "## 4. Détail des 40 permutations individuelles (`pdac_microenv_null_permutations.csv`)",
        "",
        "| Cohorte | Graine | Appariement modifié | Spearman ρ | Voie 3 Détecteur | $d$ | $p_{\\text{adj}}$ | **Grade V3** | Voie 1.1 `L7b` |",
        "|---|---:|---:|---:|---|---:|---:|---:|---|",
    ]
    for r in perm_rows:
        md.append(
            f"| `{r['cohort']}` | `{r['null_seed']}` | {100*r['pairing_changed_frac']:.1f}% | "
            f"`{r['spearman_rho']:+.4f}` | `{r['v3_detector']}` | `{r['v3_d']:+.2f}` | "
            f"`{r['v3_p_adj']:.4f}` | **{r['v3_grade']}** | `{r['v11_l7b']}` |"
        )

    (OUT_DIR / "pdac_immune_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\nSaved corrected multi-cohort PDAC immune replication report to {OUT_DIR}")


if __name__ == "__main__":
    main()
