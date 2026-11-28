#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Cross-domain real-world benchmark and empirical predict_universal() validation.

Fetches (and caches locally under ``datasets_real/``) authentic, non-synthetic
empirical datasets spanning climate/hydrology, public health, economics,
oncology, molecular physical chemistry, botany/dendrochronology, fungi/yeast,
zoology, ecology, CPU microarchitecture trends, GPU kernel benchmarks, and
multi-subject/multi-day replication cohorts for ``predict_universal()``.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from universal_log import UniversalConfig, analyze, predict_universal  # noqa: E402


def _fetch_bytes(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _load_or_prepare(
    cache_path: Path,
    builder: Any,
    control: str,
    target: str,
    domain: str,
    description: str,
    source: str,
) -> Optional[Dict[str, Any]]:
    if not cache_path.exists():
        try:
            df = builder()
            if df is None or len(df) < 20:
                return None
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(cache_path, index=False)
        except Exception as exc:
            print(f"[WARN] Could not prepare {cache_path.name}: {exc}")
            return None
    return {
        "path": cache_path,
        "control": control,
        "target": target,
        "domain": domain,
        "description": description,
        "source": source,
    }


def _build_breast_cancer() -> pd.DataFrame:
    from sklearn.datasets import load_breast_cancer

    bc = load_breast_cancer(as_frame=True).frame
    bc["malignant"] = 1.0 - bc["target"].astype(float)
    return (
        bc[["mean radius", "worst perimeter", "malignant"]]
        .rename(columns={"mean radius": "mean_radius", "worst perimeter": "worst_perimeter"})
        .sort_values("mean_radius")
        .reset_index(drop=True)
    )


def _build_melanoma() -> pd.DataFrame:
    df = pd.read_csv("https://vincentarelbundock.github.io/Rdatasets/csv/boot/melanoma.csv")
    return df[["time", "thickness", "age", "year", "ulcer"]].dropna().sort_values("time").reset_index(drop=True)


def _build_molecule_esol() -> pd.DataFrame:
    df = pd.read_csv("https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/delaney-processed.csv")
    df_s = (
        df[["Molecular Weight", "measured log solubility in mols per litre", "Polar Surface Area"]]
        .dropna()
        .sort_values("Molecular Weight")
        .reset_index(drop=True)
    )
    df_s.columns = ["mol_weight", "log_solubility", "polar_area"]
    return df_s.iloc[::2].reset_index(drop=True)


def _build_plant_treering() -> pd.DataFrame:
    df = pd.read_csv("https://vincentarelbundock.github.io/Rdatasets/csv/datasets/treering.csv")
    sub = df[["time", "value"]].dropna().tail(600).reset_index(drop=True)
    sub.columns = ["year", "ring_width_idx"]
    return sub


def _build_fungi_yeast() -> pd.DataFrame:
    raw = _fetch_bytes("https://archive.ics.uci.edu/ml/machine-learning-databases/yeast/yeast.data").decode("utf-8")
    rows = [ln.split() for ln in raw.strip().splitlines() if ln.strip()]
    df = pd.DataFrame(rows, columns=["seq", "mcg", "gvh", "alm", "mit", "erl", "pox", "vac", "nuc", "cls"])
    for col in ["mcg", "gvh", "mit"]:
        df[col] = df[col].astype(float)
    df = df.sort_values(["mcg", "gvh", "mit"]).reset_index(drop=True)
    df["seq_rank"] = np.arange(len(df), dtype=float)
    return df.iloc[::2][["seq_rank", "mit", "mcg", "gvh"]].reset_index(drop=True)


def _build_animal_lynx() -> pd.DataFrame:
    df = pd.read_csv("https://vincentarelbundock.github.io/Rdatasets/csv/datasets/lynx.csv")
    return df[["time", "value"]].rename(columns={"time": "year", "value": "lynx_trappings"}).dropna().reset_index(drop=True)


def _build_animal_beaver() -> pd.DataFrame:
    df = pd.read_csv("https://vincentarelbundock.github.io/Rdatasets/csv/datasets/beaver2.csv")
    df["sample_idx"] = np.arange(len(df), dtype=float)
    return df[["sample_idx", "temp", "activ"]].dropna().reset_index(drop=True)


def _build_ecology_lakehuron() -> pd.DataFrame:
    df = pd.read_csv("https://vincentarelbundock.github.io/Rdatasets/csv/datasets/LakeHuron.csv")
    return df[["time", "value"]].rename(columns={"time": "year", "value": "level_ft"}).dropna().reset_index(drop=True)


def _build_ecology_airquality() -> pd.DataFrame:
    df = pd.read_csv("https://vincentarelbundock.github.io/Rdatasets/csv/datasets/airquality.csv")
    df["day_idx"] = np.arange(len(df), dtype=float)
    return df[["day_idx", "Ozone", "Solar.R", "Wind", "Temp"]].dropna().reset_index(drop=True)


def _build_tools_cpu() -> pd.DataFrame:
    txt = _fetch_bytes(
        "https://raw.githubusercontent.com/karlrupp/microprocessor-trend-data/master/42yrs/transistors.dat"
    ).decode("utf-8")
    rows = [list(map(float, ln.split())) for ln in txt.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    df = pd.DataFrame(rows, columns=["year", "transistors_k"]).sort_values("year").reset_index(drop=True)
    df["log10_transistors"] = np.log10(np.maximum(df["transistors_k"], 1e-6))
    return df[["year", "log10_transistors", "transistors_k"]]


def _build_gpu_sgemm() -> pd.DataFrame:
    raw = _fetch_bytes("https://archive.ics.uci.edu/ml/machine-learning-databases/00440/sgemm_product_dataset.zip", timeout=30)
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        with zf.open("sgemm_product.csv") as f:
            df = pd.read_csv(f)
    df["mean_ms"] = df[["Run1 (ms)", "Run2 (ms)", "Run3 (ms)", "Run4 (ms)"]].mean(axis=1)
    df["tile_ops"] = df["MWG"] * df["NWG"] * df["KWG"]
    df["threads"] = df["MDIMC"] * df["NDIMC"]
    grp = df[(df["STRM"] == 1) & (df["STRN"] == 1) & (df["SA"] == 0) & (df["SB"] == 1)]
    sub = grp.sort_values(["tile_ops", "threads", "KWI", "VWM", "VWN", "MDIMA", "NDIMB"]).reset_index(drop=True)
    step = max(1, len(sub) // 500)
    sub = sub.iloc[::step].reset_index(drop=True)
    sub["cfg_idx"] = np.arange(len(sub), dtype=float)
    return sub[["cfg_idx", "mean_ms", "tile_ops", "threads"]]


def _build_occupancy_transitions(cache_dir: Path) -> Path:
    cache_file = cache_dir / "real_occupancy_transitions.csv"
    if cache_file.exists():
        return cache_file
    raw = _fetch_bytes("https://archive.ics.uci.edu/ml/machine-learning-databases/00357/occupancy_data.zip", timeout=20)
    dfs = []
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        for fn in ["datatraining.txt", "datatest.txt", "datatest2.txt"]:
            with zf.open(fn) as f:
                d = pd.read_csv(f)
                d["src"] = fn
                dfs.append(d)
    df_all = pd.concat(dfs, ignore_index=True)
    occ = df_all["Occupancy"].values
    edges = np.where(np.diff(occ) != 0)[0]
    windows: List[pd.DataFrame] = []
    last_c = -1000
    ev = 0
    for c in edges:
        if c - last_c >= 450 and c >= 220 and c + 220 < len(df_all):
            if df_all["src"].iloc[c - 220] == df_all["src"].iloc[c + 220]:
                sl = df_all.iloc[c - 220 : c + 220].copy().reset_index(drop=True)
                sl["event_id"] = ev
                sl["minute"] = np.arange(len(sl), dtype=float)
                windows.append(sl[["event_id", "minute", "Light", "Temperature", "CO2", "Humidity", "Occupancy", "date"]])
                last_c = int(c)
                ev += 1
                if ev >= 7:
                    break
    pd.concat(windows, ignore_index=True).to_csv(cache_file, index=False)
    return cache_file


def fetch_and_prepare_datasets(cache_dir: Path) -> List[Dict[str, Any]]:
    """Return specs for the curated 19 cross-domain non-synthetic datasets."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    specs: List[Dict[str, Any]] = []

    # 8 original curated real datasets (use cached CSVs already in datasets_real/)
    originals = [
        ("real_nile_flow.csv", "year", "flow", "Hydrology / Climate", "Nile river annual flow 1871-1970 (Aswan Dam shift ~1898)", "R datasets::Nile"),
        ("real_uk_driver_deaths.csv", "year_frac", "deaths", "Public Health / Policy", "UK monthly car driver casualties 1969-1984 (1983 seatbelt law)", "R datasets::UKDriverDeaths"),
        ("real_airline_flights.csv", "year_frac", "passengers", "Transport / Growth", "Monthly international airline passengers 1949-1960", "Box-Jenkins AirPassengers"),
        ("real_sunspots.csv", "year", "sunspots", "Solar Physics", "Yearly Wolf sunspot numbers 1700-1988 (Dalton Minimum)", "R datasets::sunspot.year"),
        ("real_dowjones.csv", "year_frac", "index_price", "Finance", "Dow Jones Industrial monthly closing index 1914-1968", "Rdatasets DowJones"),
        ("real_arctic_seaice.csv", "year_frac", "extent_m_km2", "Cryosphere / Climate", "Monthly NSIDC Northern Hemisphere sea-ice extent (seasonal + 2005 shift)", "NSIDC Sea Ice Index"),
        ("real_arctic_seaice_sep.csv", "year", "sep_extent_m_km2", "Cryosphere / Climate", "Annual September minimum Arctic sea-ice extent (2007 minima break)", "NSIDC Sea Ice Index (Sep)"),
        ("real_healthexp_us_jp.csv", "year", "usa_life_exp", "Health Economics", "Annual health spending & life expectancy US vs Japan", "seaborn::healthexp"),
    ]
    for fname, ctrl, tgt, dom, desc, src in originals:
        p = cache_dir / fname
        if p.exists():
            specs.append({"path": p, "control": ctrl, "target": tgt, "domain": dom, "description": desc, "source": src})

    # 11 cross-domain datasets requested by user
    new_builders: List[Tuple[str, Any, str, str, str, str, str]] = [
        ("real_cancer_breast.csv", _build_breast_cancer, "mean_radius", "worst_perimeter", "Oncology (Cancer)", "Wisconsin Breast Cancer diagnostic biopsy nuclei (n=569)", "scikit-learn load_breast_cancer"),
        ("real_cancer_melanoma.csv", _build_melanoma, "time", "thickness", "Oncology (Cancer)", "Danish malignant melanoma surgery cohort (n=205)", "Rdatasets boot::melanoma"),
        ("real_molecule_esol.csv", _build_molecule_esol, "mol_weight", "log_solubility", "Molecular Chemistry", "Delaney ESOL organic molecule aqueous solubility vs MW (n=564)", "DeepChem Delaney ESOL"),
        ("real_plant_treering.csv", _build_plant_treering, "year", "ring_width_idx", "Botany (Plants)", "Campito Mountain bristlecone pine ring widths 1380-1979 CE (n=600)", "Rdatasets datasets::treering"),
        ("real_fungi_yeast.csv", _build_fungi_yeast, "seq_rank", "mit", "Mycology / Fungi", "Saccharomyces cerevisiae fungal mitochondrial localization vs signal rank (n=742)", "UCI Yeast Dataset"),
        ("real_animal_lynx.csv", _build_animal_lynx, "year", "lynx_trappings", "Zoology (Animals)", "Canadian lynx annual fur trappings 1821-1934 (9.6-year cycle)", "Rdatasets datasets::lynx"),
        ("real_animal_beaver.csv", _build_animal_beaver, "sample_idx", "temp", "Zoology (Animals)", "Continuous 10-min body temperature telemetry of a beaver (n=100)", "Rdatasets datasets::beaver2"),
        ("real_ecology_lakehuron.csv", _build_ecology_lakehuron, "year", "level_ft", "Ecology", "Annual Lake Huron surface water elevation 1875-1972 (n=98)", "Rdatasets datasets::LakeHuron"),
        ("real_ecology_airquality.csv", _build_ecology_airquality, "day_idx", "Ozone", "Ecology", "NYC daily atmospheric ozone, solar radiation, wind, and temperature (n=111)", "Rdatasets datasets::airquality"),
        ("real_tools_cpu_transistors.csv", _build_tools_cpu, "year", "log10_transistors", "Computing Tools / CPU", "Microprocessor transistor count trajectory 1971-2021 (n=90)", "Karl Rupp microprocessor-trend-data"),
        ("real_gpu_sgemm_kernel.csv", _build_gpu_sgemm, "cfg_idx", "mean_ms", "GPUs (Graphics Processors)", "SGEMM GPU matrix-multiplication kernel runtime across tile/thread configs (n=504)", "UCI #00440 SGEMM GPU Kernel"),
    ]
    for fname, fn, ctrl, tgt, dom, desc, src in new_builders:
        spec = _load_or_prepare(cache_dir / fname, fn, ctrl, tgt, dom, desc, src)
        if spec is not None:
            specs.append(spec)

    # Update consolidated metadata catalog
    meta = {
        s["path"].name: {
            "domain": s["domain"],
            "control": s["control"],
            "target": s["target"],
            "description": s["description"],
            "source": s["source"],
        }
        for s in specs
    }
    (cache_dir / "real_datasets_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return specs


def validate_real_predict_universal(cache_dir: Path, out_root: Path, mode: str = "fast") -> Dict[str, Any]:
    """Empirical validation of predict_universal() on genuine multi-subject and multi-day cohorts."""
    import seaborn as sns

    cfg_default = UniversalConfig(mode=mode, seed=42, verbose=False, output_dir=str(out_root / "_predict_scratch"))
    cfg_expl = UniversalConfig(
        mode=mode,
        seed=42,
        verbose=False,
        run_complexity_diagnostics=True,
        output_dir=str(out_root / "_predict_scratch"),
    )
    summary: Dict[str, Any] = {}

    # 1. Human fMRI cohort (14 subjects, n=76 per stacked subject record -> expected conservative refusal)
    fmri = sns.load_dataset("fmri")
    fmri_analyses = []
    for subj in sorted(fmri["subject"].unique()):
        sub = fmri[fmri["subject"] == subj].sort_values(["region", "event", "timepoint"]).reset_index(drop=True)
        sub["step"] = np.arange(len(sub), dtype=float)
        r = analyze(sub[["step", "signal", "timepoint"]], control="step", target="signal", config=cfg_expl)
        r["prediction_metadata"] = {
            "question_id": "fmri_hrf_human_subjects",
            "protocol_id": f"v73_{mode}_fmri_14subj",
            "subject": subj,
        }
        fmri_analyses.append(r)
    pred_fmri = predict_universal(fmri_analyses, "Do 14 human fMRI subjects share a reproducible L7 motif?")
    summary["fmri_14_subjects"] = {
        "n_replications": len(fmri_analyses),
        "grades": [r["grade"]["grade"] for r in fmri_analyses],
        "status": pred_fmri["status"],
        "n_reasons": len(pred_fmri.get("reasons", [])),
        "first_reasons": pred_fmri.get("reasons", [])[:4],
    }

    # 2. Multi-day Office Telemetry (UCI Occupancy, 7 distinct day transitions, n=440 min each)
    occ_path = _build_occupancy_transitions(cache_dir)
    df_occ = pd.read_csv(occ_path)

    # Verify default analyze() (run_complexity_diagnostics=False) is refused cleanly for L7 prediction
    light_default = []
    for ev_id, grp in df_occ.groupby("event_id"):
        sub = grp[["minute", "Light", "CO2", "Humidity"]].reset_index(drop=True)
        r = analyze(sub, control="minute", target="Light", config=cfg_default)
        r["prediction_metadata"] = {
            "question_id": "occupancy_Light_440min",
            "protocol_id": f"v73_{mode}_occupancy_default",
            "event_id": int(ev_id),
        }
        light_default.append(r)
    pred_light_default = predict_universal(light_default, "Should refuse without run_complexity_diagnostics=True")
    summary["occupancy_light_without_exploratory_flag"] = {
        "n_replications": len(light_default),
        "grades": [r["grade"]["grade"] for r in light_default],
        "status": pred_light_default["status"],
        "reasons": pred_light_default.get("reasons", [])[:3],
    }

    for target_col in ("Temperature", "Light"):
        occ_analyses = []
        for ev_id, grp in df_occ.groupby("event_id"):
            sub = grp[["minute", target_col, "CO2", "Humidity"]].reset_index(drop=True)
            r = analyze(sub, control="minute", target=target_col, config=cfg_expl)
            r["prediction_metadata"] = {
                "question_id": f"occupancy_{target_col}_440min",
                "protocol_id": f"v73_{mode}_occupancy_days",
                "event_id": int(ev_id),
            }
            occ_analyses.append(r)
        pred_occ = predict_universal(occ_analyses, f"Do multi-day {target_col} transitions share a reproducible L7 motif?")
        summary[f"occupancy_{target_col.lower()}"] = {
            "n_replications": len(occ_analyses),
            "grades": [r["grade"]["grade"] for r in occ_analyses],
            "status": pred_occ["status"],
            "n_motifs": len(pred_occ.get("motif", [])) if pred_occ["status"] == "allowed" else 0,
            "motifs": pred_occ.get("motif", []),
            "holdout_details": pred_occ.get("holdout_details", []),
            "reasons": pred_occ.get("reasons", [])[:5],
        }

    scratch = out_root / "_predict_scratch"
    if scratch.exists():
        import shutil
        shutil.rmtree(scratch, ignore_errors=True)

    (out_root / "predict_universal_real_validation.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run cross-domain non-synthetic benchmark for UNIVERSAL_LOG")
    parser.add_argument("--mode", choices=["fast", "robust"], default="fast")
    args = parser.parse_args()

    cache_dir = PROJECT_ROOT / "datasets_real"
    out_root = PROJECT_ROOT / "results" / "real_datasets"
    out_root.mkdir(parents=True, exist_ok=True)

    specs = fetch_and_prepare_datasets(cache_dir)
    print(f"Prepared {len(specs)} real datasets in {cache_dir} (mode={args.mode}).\n")

    rows: List[Dict[str, Any]] = []
    for s in specs:
        stem = s["path"].stem
        out_dir = out_root / stem
        out_dir.mkdir(parents=True, exist_ok=True)
        cfg = UniversalConfig(mode=args.mode, seed=42, output_dir=str(out_dir), verbose=False)
        t0 = time.time()
        res = analyze(s["path"], control=s["control"], target=s["target"], config=cfg)
        elapsed = time.time() - t0
        sc = res["scan"]
        gr = res["grade"]
        wf = res["walk_forward"]
        mt = res.get("multi_thresholds", {})
        row = {
            "dataset": stem,
            "n": res["universal_contract"]["n"],
            "detector": sc.get("detector"),
            "stat_kind": sc.get("stat_kind"),
            "threshold": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "null_model": sc.get("null_model"),
            "n_channels_family": sc.get("n_channels_family"),
            "p_screen": sc.get("p_screen"),
            "p_refined": sc.get("p_refined"),
            "n_scan_perm_used": sc.get("n_scan_perm_used"),
            "p_channel_raw": sc.get("p_channel_raw"),
            "p_channel_adjusted": sc.get("p_channel_adjusted"),
            "wf_f1": wf.get("mean_f1"),
            "mw_stability": res["falsification"]["multi_window"]["stability"],
            "n_multi_thresholds": mt.get("n_thresholds", 0),
            "grade": gr["grade"],
            "elapsed_s": round(elapsed, 2),
        }
        rows.append(row)
        print(
            f"[{gr['grade']}] {stem:32s} | det={str(row['detector']):18s} | "
            f"thr={row['threshold']:.2f} | d={row['cohen_d']:.2f} | "
            f"p_scr={str(round(row['p_screen'], 4)) if row['p_screen'] is not None else 'N/A':6s} | "
            f"p_ref={str(round(row['p_refined'], 4)) if row['p_refined'] is not None else 'None':6s} | "
            f"p_adj={row['p_channel_adjusted']:.4f} (m={row['n_channels_family']}) | "
            f"mt={row['n_multi_thresholds']} | {elapsed:.2f}s"
        )

    df_sum = pd.DataFrame(rows)
    summary_csv = out_root / "real_benchmark_summary.csv"
    df_sum.to_csv(summary_csv, index=False)
    print(f"\nReal benchmark summary saved: {summary_csv}")

    print("\n--- Real Multi-Replication predict_universal() Validation ---")
    pred_summary = validate_real_predict_universal(cache_dir, out_root, mode=args.mode)
    for k, v in pred_summary.items():
        print(f"  {k}: n={v['n_replications']}, grades={v['grades']}, status={v['status']}, motifs={v.get('n_motifs', 0)}")


if __name__ == "__main__":
    main()
