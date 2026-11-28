# -*- coding: utf-8 -*-
"""Proposition 1 — Read-Only Cross-Audit of Public PDAC & HP35 Datasets with UNIVERSAL_LOG v7.6.0 & Voie 1.1 v6.6.0.

Fetches public open-data CSVs READ-ONLY from FindPrint/tlogNext-pdac-phase2 and
FindPrint/tlogNext-cancer-pdac (NEVER modifies those repositories) and evaluates them
under the calibrated v7.6.0 statistical falsification engine vs historical v6.2 runs.

Non-clinical research audit only — NOT a medical diagnosis or treatment recommendation.

Usage:
    python tests/run_pdac_v760_audit.py
"""

from __future__ import annotations

import base64
import gzip
import hashlib
import importlib.util
import io
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

OUT_DIR = ROOT / "results" / "pdac_v760_audit"


def _fetch_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"UNIVERSAL_LOG/{__version__}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _load_v660():
    p = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"
    spec = importlib.util.spec_from_file_location("v660_pdac_audit", p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules["v660_pdac_audit"] = mod
    spec.loader.exec_module(mod)
    return mod


def reconstruct_tcga_enriched_p2() -> Path:
    """Reconstruct tcga_enriched_p2.csv read-only from b64_chunks and verify SHA-256."""
    parts = []
    for i in range(9):
        u = f"https://raw.githubusercontent.com/FindPrint/tlogNext-pdac-phase2/main/data/b64_chunks/chunk_{i:02d}.txt"
        parts.append(_fetch_bytes(u).decode("utf-8").strip())
    raw = gzip.decompress(base64.b64decode("".join(parts)))
    expected = "6a53c8c64a20f8da0464642308841a3afafeade41bf044e0de226116fa7bfcfd"
    actual = hashlib.sha256(raw).hexdigest()
    assert actual == expected, f"tcga_enriched_p2 SHA-256 mismatch: {actual}"
    out = OUT_DIR / "inputs" / "tcga_enriched_p2.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(raw)
    return out


def prepare_inputs() -> List[Dict[str, Any]]:
    in_dir = OUT_DIR / "inputs"
    in_dir.mkdir(parents=True, exist_ok=True)
    p_tcga = reconstruct_tcga_enriched_p2()
    df_tcga = pd.read_csv(p_tcga)
    print(f"[PDAC] Reconstructed tcga_enriched_p2.csv (n={len(df_tcga)}, cols={list(df_tcga.columns)[:12]})", flush=True)

    # Download read-only CSVs from tlogNext-pdac-phase2 & tlogNext-cancer-pdac/data_flux
    raw_files = {
        "joined_kras_allele_survival.csv": "https://raw.githubusercontent.com/FindPrint/tlogNext-pdac-phase2/main/data/joined_kras_allele_survival.csv",
        "pdac_858_geo71729_G1_kras.csv": "https://raw.githubusercontent.com/FindPrint/tlogNext-cancer-pdac/main/data_flux/pdac_858_geo71729_G1_kras.csv",
        "pdac_858_geo71729_G1_kras_nul.csv": "https://raw.githubusercontent.com/FindPrint/tlogNext-cancer-pdac/main/data_flux/pdac_858_geo71729_G1_kras_nul.csv",
        "estpub865_epimm.csv": "https://raw.githubusercontent.com/FindPrint/tlogNext-cancer-pdac/main/data_flux/estpub865_epimm.csv",
        "estpub865_epimm_nul.csv": "https://raw.githubusercontent.com/FindPrint/tlogNext-cancer-pdac/main/data_flux/estpub865_epimm_nul.csv",
        "pdac_862_hp35_n1000.csv": "https://raw.githubusercontent.com/FindPrint/tlogNext-cancer-pdac/main/data_flux/pdac_862_hp35_n1000.csv",
    }
    paths: Dict[str, Path] = {"tcga_enriched_p2.csv": p_tcga}
    for fname, url in raw_files.items():
        p = in_dir / fname
        p.write_bytes(_fetch_bytes(url))
        paths[fname] = p

    return [
        {
            "id": "tcga_paad_kras_cea_resid_class",
            "title": "TCGA-PAAD Phase 2 (kras_rank -> cea_resid_class)",
            "repo_source": "FindPrint/tlogNext-pdac-phase2 (joined_kras_allele_survival.csv)",
            "kind": "SIGNAL_CANDIDATE",
            "path": paths["joined_kras_allele_survival.csv"],
            "control": "kras_rank",
            "target": "cea_resid_class",
        },
        {
            "id": "tcga_paad_kras_ceacam5_raw",
            "title": "TCGA-PAAD Unadjusted (kras_rank -> CEACAM5_log2)",
            "repo_source": "FindPrint/tlogNext-pdac-phase2 (tcga_enriched_p2.csv)",
            "kind": "SIGNAL_CANDIDATE",
            "path": paths["tcga_enriched_p2.csv"],
            "control": "kras_rank",
            "target": "CEACAM5_log2",
        },
        {
            "id": "tcga_paad_kras_muc16",
            "title": "TCGA-PAAD CA125 (kras_rank -> MUC16_log2)",
            "repo_source": "FindPrint/tlogNext-pdac-phase2 (tcga_enriched_p2.csv)",
            "kind": "SIGNAL_CANDIDATE",
            "path": paths["tcga_enriched_p2.csv"],
            "control": "kras_rank",
            "target": "MUC16_log2",
        },
        {
            "id": "tcga_paad_mtap_prmt5",
            "title": "TCGA-PAAD Axis (MTAP_log2 -> PRMT5_log2)",
            "repo_source": "FindPrint/tlogNext-pdac-phase2 (tcga_enriched_p2.csv)",
            "kind": "SIGNAL_CANDIDATE",
            "path": paths["tcga_enriched_p2.csv"],
            "control": "MTAP_log2",
            "target": "PRMT5_log2",
        },
        {
            "id": "geo71729_g1_kras_tff1",
            "title": "GEO GSE71729 Moffitt KRAS-ordered G1 (step -> TFF1)",
            "repo_source": "FindPrint/tlogNext-cancer-pdac (pdac_858_geo71729_G1_kras.csv)",
            "kind": "SIGNAL_CANDIDATE",
            "path": paths["pdac_858_geo71729_G1_kras.csv"],
            "control": "step",
            "target": "TFF1",
        },
        {
            "id": "geo71729_g1_kras_tff1_NUL",
            "title": "GEO GSE71729 Paired Null Control (step -> TFF1)",
            "repo_source": "FindPrint/tlogNext-cancer-pdac (pdac_858_geo71729_G1_kras_nul.csv)",
            "kind": "PAIRED_NULL_CTRL",
            "path": paths["pdac_858_geo71729_G1_kras_nul.csv"],
            "control": "step",
            "target": "TFF1",
        },
        {
            "id": "tcga_estimate_immunescore_cd8a",
            "title": "TCGA-PAAD ESTIMATE ImmuneScore (ImmuneScore_pub -> CD8A)",
            "repo_source": "FindPrint/tlogNext-cancer-pdac (estpub865_epimm.csv)",
            "kind": "SIGNAL_CANDIDATE",
            "path": paths["estpub865_epimm.csv"],
            "control": "ImmuneScore_pub",
            "target": "CD8A",
        },
        {
            "id": "tcga_estimate_immunescore_cd8a_NUL",
            "title": "TCGA-PAAD ESTIMATE Paired Null Control (ImmuneScore_pub -> CD8A)",
            "repo_source": "FindPrint/tlogNext-cancer-pdac (estpub865_epimm_nul.csv)",
            "kind": "PAIRED_NULL_CTRL",
            "path": paths["estpub865_epimm_nul.csv"],
            "control": "ImmuneScore_pub",
            "target": "CD8A",
        },
        {
            "id": "hp35_biophysics_rmsd",
            "title": "HP35 Protein Folding Trajectory (step -> RMSD, n=1000)",
            "repo_source": "FindPrint/tlogNext-cancer-pdac (pdac_862_hp35_n1000.csv)",
            "kind": "BIOPHYSICS_CTRL",
            "path": paths["pdac_862_hp35_n1000.csv"],
            "control": "step",
            "target": "RMSD",
        },
        {
            "id": "hp35_biophysics_native_q",
            "title": "HP35 Protein Folding Trajectory (step -> Fraction_Native_Contacts_Q, n=1000)",
            "repo_source": "FindPrint/tlogNext-cancer-pdac (pdac_862_hp35_n1000.csv)",
            "kind": "BIOPHYSICS_CTRL",
            "path": paths["pdac_862_hp35_n1000.csv"],
            "control": "step",
            "target": "Fraction_Native_Contacts_Q",
        },
    ]


def main() -> None:
    v660 = _load_v660()
    specs = prepare_inputs()
    results: List[Dict[str, Any]] = []

    for sp in specs:
        sid = sp["id"]
        df = pd.read_csv(sp["path"])[[sp["control"], sp["target"]]].dropna().reset_index(drop=True)
        out_v3 = OUT_DIR / sid / f"voie_3_v{__version__}"
        out_v11 = OUT_DIR / sid / "voie_1_1_v6.6.0"
        out_v3.mkdir(parents=True, exist_ok=True)
        out_v11.mkdir(parents=True, exist_ok=True)

        # Save clean 2-col slice for v660
        slice_csv = OUT_DIR / sid / "series.csv"
        df.to_csv(slice_csv, index=False, lineterminator="\n")

        t0 = time.perf_counter()
        cfg = UniversalConfig.from_mode("fast", seed=42, run_complexity_diagnostics=True, verbose=False)
        res3 = analyze(slice_csv, control=sp["control"], target=sp["target"], config=cfg, output_dir=str(out_v3))
        t3 = round(time.perf_counter() - t0, 2)

        t1 = time.perf_counter()
        res11 = v660.analyze_voie1_calibrated(
            str(slice_csv), control=sp["control"], target=sp["target"], n_null=39, seed=42, output_dir=str(out_v11)
        )
        t11 = round(time.perf_counter() - t1, 2)

        sc = res3["scan"]
        gr = res3["grade"]
        ar1 = res3["falsification"].get("ar1_surrogate_null", {})
        wf = res3["walk_forward"]
        mw = res3["falsification"].get("multi_window", {})
        tl = res3["t_log_target"]
        h0 = res3["estimators_by_flux"][sp["target"]].get("PersistentHomology")
        holo = res11["holographic_tension_calibrated"]

        rec = {
            "id": sid,
            "title": sp["title"],
            "kind": sp["kind"],
            "repo_source": sp["repo_source"],
            "n": len(df),
            "voie_3": {
                "version": __version__,
                "elapsed_s": t3,
                "detector": sc.get("detector"),
                "threshold": round(float(sc.get("control_value", float("nan"))), 3),
                "cohen_d": round(float(sc.get("cohen_d", float("nan"))), 3),
                "p_adjusted": round(float(sc.get("p_channel_adjusted", float("nan"))), 4),
                "surrogate_model": ar1.get("surrogate_model"),
                "p_surrogate": round(float(ar1.get("p_ar1_scan_corrected", float("nan"))), 4),
                "wf_f1": wf.get("mean_f1"),
                "stability": round(float(mw.get("stability", float("nan"))), 3) if mw.get("stability") is not None else None,
                "grade": gr.get("grade"),
                "reasons": gr.get("reasons", []),
                "t_log": round(float(tl.get("t_log", float("nan"))), 3),
                "z_tlog": round(float(tl.get("z_score", float("nan"))), 2),
                "h0_union_find": round(float(h0), 4) if h0 is not None else None,
            },
            "voie_1_1": {
                "elapsed_s": t11,
                "T0_raw": res11["threshold"]["T0_raw"],
                "L7b_verdict": res11["L7b_robustesse"]["verdict"],
                "regime": holo["dominant_regime"],
                "H0_UnionFind": holo["D_vector"]["H0_UnionFind"],
                "csd_detected": res11["csd_consensus"]["csd_detected"],
            },
        }
        results.append(rec)
        v3 = rec["voie_3"]
        v11 = rec["voie_1_1"]
        print(
            f"[AUDIT {sp['kind']:16s}] {sid:36s} (n={len(df):4d}) | "
            f"V3={v3['grade']} ({v3['detector']}, T0={v3['threshold']}, d={v3['cohen_d']}, p_adj={v3['p_adjusted']}, surr={v3['surrogate_model']}:{v3['p_surrogate']}) | "
            f"V1.1={v11['L7b_verdict']} ({v11['regime']})",
            flush=True,
        )

    (OUT_DIR / "pdac_audit_summary.json").write_text(
        json.dumps({"version": __version__, "note": "Read-only non-clinical audit; source repos untouched", "results": results}, indent=2),
        encoding="utf-8",
        newline="\n",
    )

    md = [
        f"# Proposition 1 — Audit croisé en lecture seule des données PDAC & HP35 (`UNIVERSAL_LOG v{__version__}` + `Voie 1.1 v6.6.0`)",
        "",
        "> **Audit méthodologique non clinique en lecture seule :** aucun fichier des dépôts `tlogNext-pdac-phase2` ou `tlogNext-cancer-pdac` n'a été modifié. Aucun diagnostic ni recommandation thérapeutique.",
        "",
        "| Série / Contrôle | Type | n | Détecteur & $T_0$ | $d$ | $p_{\\text{adj}}$ | Substitut ($p$) | **Grade Voie 3** | $T_{\\log}$ ($z$) | Voie 1.1 `L7b` |",
        "|---|---|---:|---|---:|---:|---|---:|---:|---|",
    ]
    for r in results:
        v3 = r["voie_3"]
        v11 = r["voie_1_1"]
        md.append(
            f"| `{r['id']}` | {r['kind']} | {r['n']} | `{v3['detector']}` (`{v3['threshold']}`) | "
            f"`{v3['cohen_d']}` | `{v3['p_adjusted']}` | `{v3['surrogate_model']}` (`{v3['p_surrogate']}`) | "
            f"**{v3['grade']}** | `{v3['t_log']}` (`{v3['z_tlog']}`) | `{v11['L7b_verdict']}` |"
        )
    (OUT_DIR / "pdac_audit_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\nSaved PDAC v7.6.0 audit to", OUT_DIR)


if __name__ == "__main__":
    main()
