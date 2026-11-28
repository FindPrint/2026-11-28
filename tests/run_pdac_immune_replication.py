# -*- coding: utf-8 -*-
"""Multi-Cohort Read-Only PDAC Immune Replication (TCGA, GEO GSE71729, GEO GSE62452, ICGC).

Strictly READ-ONLY against FindPrint/tlogNext-cancer-pdac/data_flux/ (NEVER edits
any external repository). Tests whether the cytotoxic T-cell immune gradient
(CD8A, CD8B, GZMB, IFNG/PRF1) observed on TCGA ESTIMATE replicates across four
independent PDAC cohorts and collapses on paired shuffled null controls:

  Part 1 — Published/Independent Immune Axes (TCGA):
    - ESTIMATE ImmuneScore_pub -> CD8A, CD8B, GZMB, IFNG (+ paired _nul control)
    - DNA-methylation leukocyte fraction (leuko_methyl) -> CD8A, CD8B, GZMB, IFNG (+ paired _nul)

  Part 2 — Cross-Cohort Leave-One-Family-Out Immune Microenvironment Axis (4 Cohorts):
    Builds a non-circular control axis = mean z-score of non-cytotoxic microenvironment
    markers (CD4, FOXP3, CD68, CD163, CD274, PDCD1, CTLA4, CD19/MS4A1), strictly
    EXCLUDING cytotoxic targets (CD8A, CD8B, GZMB, IFNG/PRF1), across:
      * TCGA-PAAD (n=178) + paired null
      * GEO GSE71729 Moffitt (n=145)
      * GEO GSE62452 Hussain (n=69) + paired null
      * ICGC PACA-AU (n=70) + paired null

  Part 3 — KRAS-Ordered Immune Flux Check (4 Cohorts, original `step` axis -> CD8A)
  Part 4 — Cross-Cohort predict_universal() Lock Audit (explicit question_id/protocol_id)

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

    row = {
        "run_id": run_id,
        "cohort": cohort,
        "axis_kind": axis_kind,
        "is_null": is_null,
        "target": tgt_col,
        "n": len(sub),
        "spearman_rho": round(sp_rho, 3),
        "v3_detector": sc.get("detector"),
        "v3_t0": round(float(sc.get("control_value", float("nan"))), 3),
        "v3_d": round(float(sc.get("cohen_d", float("nan"))), 3),
        "v3_p_adj": round(float(sc.get("p_channel_adjusted", float("nan"))), 4),
        "v3_surr": ar1.get("surrogate_model"),
        "v3_p_surr": round(float(ar1.get("p_ar1_scan_corrected", float("nan"))), 4),
        "v3_wf_f1": wf.get("mean_f1"),
        "v3_stab": round(float(mw.get("stability", float("nan"))), 3) if mw.get("stability") is not None else None,
        "v3_grade": gr.get("grade"),
        "v11_l7b": res11["L7b_robustesse"]["verdict"],
        "v11_regime": res11["holographic_tension_calibrated"]["dominant_regime"],
        "h0": res11["holographic_tension_calibrated"]["D_vector"]["H0_UnionFind"],
    }
    print(
        f"[{axis_kind:13s}] {cohort:10s} | {tgt_col:4s} | null={str(is_null):5s} (n={len(sub):3d}) | "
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
        "pdac_immune_tcga_fluxes_nul_s1.csv",
        "pdac_immune_geo71729_fluxes.csv",
        "pdac_immune_geo62452_fluxes.csv",
        "pdac_immune_geo62452_fluxes_nul_s1.csv",
        "pdac_immune_icgc_fluxes.csv",
        "pdac_immune_icgc_fluxes_nul_s1.csv",
    ]
    dfs = {fn: pd.read_csv(_fetch(fn, in_dir / fn)) for fn in files}

    rows: List[Dict[str, Any]] = []
    cd8a_analyses: List[Dict[str, Any]] = []

    # Part 1: Published ESTIMATE & DNA-methylation Leukocyte Fraction axes on TCGA
    for tgt in ("CD8A", "CD8B", "GZMB", "IFNG"):
        r, res3 = _eval_pair(v660, f"tcga_estpub_{tgt}", "TCGA-EST", "ESTIMATE_pub", False, dfs["estpub865_epimm.csv"], "ImmuneScore_pub", tgt)
        rows.append(r)
        if tgt == "CD8A":
            res3["question_id"] = "pdac_immune_cd8_gradient"
            res3["protocol_id"] = "v7.6.0_readonly_multicohort"
            cd8a_analyses.append(res3)
    # Paired null for ESTIMATE CD8A
    r, _ = _eval_pair(v660, "tcga_estpub_CD8A_NUL", "TCGA-EST", "ESTIMATE_pub", True, dfs["estpub865_epimm_nul.csv"], "ImmuneScore_pub", "CD8A", run_full_v3=False)
    rows.append(r)

    for tgt in ("CD8A", "CD8B", "GZMB", "IFNG"):
        r, res3 = _eval_pair(v660, f"tcga_leuko_{tgt}", "TCGA-LEU", "leuko_methyl", False, dfs["deconv860_dleu.csv"], "leuko_methyl", tgt)
        rows.append(r)
        if tgt == "CD8A":
            res3["question_id"] = "pdac_immune_cd8_gradient"
            res3["protocol_id"] = "v7.6.0_readonly_multicohort"
            cd8a_analyses.append(res3)
    r, _ = _eval_pair(v660, "tcga_leuko_CD8A_NUL", "TCGA-LEU", "leuko_methyl", True, dfs["deconv860_dleu_nul.csv"], "leuko_methyl", "CD8A", run_full_v3=False)
    rows.append(r)

    # Part 2: Non-circular Leave-One-Family-Out Immune Microenvironment Axis across ALL 4 cohorts
    cohort_specs = [
        ("TCGA-PAAD", "pdac_immune_tcga_fluxes.csv", "pdac_immune_tcga_fluxes_nul_s1.csv", ["CD8A", "CD8B", "GZMB", "IFNG"]),
        ("GSE71729", "pdac_immune_geo71729_fluxes.csv", None, ["CD8A", "CD8B", "GZMB", "IFNG"]),
        ("GSE62452", "pdac_immune_geo62452_fluxes.csv", "pdac_immune_geo62452_fluxes_nul_s1.csv", ["CD8A", "CD8B", "GZMB", "IFNG"]),
        ("ICGC-AU", "pdac_immune_icgc_fluxes.csv", "pdac_immune_icgc_fluxes_nul_s1.csv", ["CD8A", "CD8B", "GZMB", "PRF1"]),
    ]
    for cname, fn_real, fn_null, targets in cohort_specs:
        df_r = dfs[fn_real].copy()
        df_r["microenv_z"] = _build_noncircular_axis(df_r)
        for tgt in targets:
            r, res3 = _eval_pair(v660, f"microenv_{cname}_{tgt}", cname, "microenv_LOFO", False, df_r, "microenv_z", tgt)
            rows.append(r)
            if tgt == "CD8A":
                res3["question_id"] = "pdac_immune_cd8_gradient"
                res3["protocol_id"] = "v7.6.0_readonly_multicohort"
                cd8a_analyses.append(res3)
        # Paired null on CD8A (shuffle target against microenv_z, or use archived _nul file with microenv_z)
        if fn_null:
            df_n = dfs[fn_null].copy()
            df_n["microenv_z"] = _build_noncircular_axis(df_n)
            r, _ = _eval_pair(v660, f"microenv_{cname}_CD8A_NUL", cname, "microenv_LOFO", True, df_n, "microenv_z", "CD8A", run_full_v3=False)
            rows.append(r)

    # Part 3: Original KRAS `step` order across all 4 cohorts -> CD8A (testing whether KRAS axis drives CD8A)
    for cname, fn_real, _, _ in cohort_specs:
        r, _ = _eval_pair(v660, f"kras_{cname}_CD8A", cname, "KRAS_step", False, dfs[fn_real], "step", "CD8A", run_full_v3=False)
        rows.append(r)

    # Part 4: Cross-cohort predict_universal() lock check across the 6 CD8A analyses
    pred = predict_universal(cd8a_analyses, question="pdac_immune_cd8_gradient")
    print(f"\n[predict_universal() across {len(cd8a_analyses)} CD8A replications] status={pred.get('status')} | reason={pred.get('reason')}", flush=True)

    elapsed = round(time.perf_counter() - t0, 2)
    df_out = pd.DataFrame(rows)
    df_out.to_csv(OUT_DIR / "pdac_immune_replication.csv", index=False, lineterminator="\n")

    null_rows = [r for r in rows if r["is_null"]]
    real_imm = [r for r in rows if (not r["is_null"]) and r["axis_kind"] != "KRAS_step"]
    kras_rows = [r for r in rows if r["axis_kind"] == "KRAS_step"]
    summary = {
        "version": __version__,
        "elapsed_s": elapsed,
        "note": "Strictly read-only non-clinical replication from FindPrint/tlogNext-cancer-pdac/data_flux",
        "counts": {
            "total_runs": len(rows),
            "paired_nulls_n": len(null_rows),
            "paired_nulls_v3_AB": sum(1 for r in null_rows if r["v3_grade"] in ("A", "B")),
            "paired_nulls_v3_D": sum(1 for r in null_rows if r["v3_grade"] == "D"),
            "real_immune_axes_n": len(real_imm),
            "real_immune_v3_AB": sum(1 for r in real_imm if r["v3_grade"] in ("A", "B")),
            "real_immune_v3_C": sum(1 for r in real_imm if r["v3_grade"] == "C"),
            "real_immune_v3_D": sum(1 for r in real_imm if r["v3_grade"] == "D"),
            "real_immune_v11_ROBUSTE": sum(1 for r in real_imm if r["v11_l7b"] == "ROBUSTE"),
            "kras_step_cd8a_v3_AB": sum(1 for r in kras_rows if r["v3_grade"] in ("A", "B")),
        },
        "predict_universal": {
            "n_analyses": len(cd8a_analyses),
            "status": pred.get("status"),
            "reason": pred.get("reason"),
            "n_motifs": len(pred.get("motifs", [])),
        },
        "rows": rows,
    }
    (OUT_DIR / "pdac_immune_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8", newline="\n")

    md = [
        f"# Multi-Cohort PDAC Immune Replication (`UNIVERSAL_LOG v{__version__}` + `Voie 1.1 v6.6.0`)",
        "",
        "> **Audit méthodologique non clinique en lecture seule** sur les données ouvertes de `FindPrint/tlogNext-cancer-pdac/data_flux/` (aucune modification du dépôt source).",
        "",
        f"- **Total exécuté :** `{len(rows)}` séries en `{elapsed}s` (`{len(real_imm)}` gradients immuns réels sur 4 cohortes indépendantes + `{len(null_rows)}` contrôles nuls appariés + `{len(kras_rows)}` tests axe `KRAS`).",
        f"- **Contrôles nuls appariés :** **`{summary['counts']['paired_nulls_v3_AB']}/{len(null_rows)}` faux A/B** (`{summary['counts']['paired_nulls_v3_D']}/{len(null_rows)}` strictement **Grade D**).",
        f"- **Gradients immuns réels (`ESTIMATE_pub`, `leuko_methyl`, `microenv_LOFO` sur 4 cohortes) :** Voie 3 `{summary['counts']['real_immune_v3_AB']}` A/B, `{summary['counts']['real_immune_v3_C']}` C, `{summary['counts']['real_immune_v3_D']}` D ; Voie 1.1 **`{summary['counts']['real_immune_v11_ROBUSTE']}/{len(real_imm)}` `ROBUSTE`**.",
        f"- **Verrou `predict_universal()` sur les {len(cd8a_analyses)} réplications `CD8A` :** `status = {pred.get('status')}` (`motifs = {len(pred.get('motifs', []))}`).",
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
    (OUT_DIR / "pdac_immune_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\nSaved multi-cohort PDAC immune replication report to {OUT_DIR}")


if __name__ == "__main__":
    main()
