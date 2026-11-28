# -*- coding: utf-8 -*-
"""Run and compare the three analytical tracks (Voie 1, Voie 2, Voie 3) on one CSV.

Usage:
    # Fast Voie 3 check (default)
    python tools/compare_tracks.py --input datasets_real/real_nile_flow.csv --control year --target flow

    # Full 3-track comparison (Voie 1 ~2 min, Voie 2 ~1-2 min, Voie 3 ~3 s)
    python tools/compare_tracks.py --input datasets_real/real_nile_flow.csv --control year --target flow --tracks 1,2,3
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
V1_SCRIPT = ROOT / "tracks" / "voie_1_holographique_v6.5.0" / "universal_v6.5.0_cohen.py"
V1B_SCRIPT = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"
V2_SCRIPT = ROOT / "tracks" / "voie_2_socle_p1_p8_v7.1.5" / "UNIVERSAL_LOG_v7.1.5_universal.py"


def run_voie_1(csv_path: str, control: str, target: str, out_dir: Path, seed: int) -> Dict[str, Any]:
    od = out_dir / "voie_1_v6.5.0"
    od.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(V1_SCRIPT),
        "--input", csv_path,
        "--control", control,
        "--target", target,
        "--mode", "fast",
        "--seed", str(seed),
        "--no-dashboard",
        "--no-telemetry",
        "--output", str(od),
    ]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    dt = round(time.time() - t0, 2)
    mr_path = od / "master_results.json"
    if proc.returncode != 0 or not mr_path.exists():
        return {"track": "Voie 1 (v6.5.0)", "status": "error", "elapsed_s": dt, "stderr": proc.stderr[-400:]}
    mr = json.loads(mr_path.read_text(encoding="utf-8"))
    holo = mr.get("holographic_tension_state") or {}
    cas = mr.get("five_threshold_cascade") or {}
    t0_raw = (cas.get("thresholds_in_control_units") or {}).get("T_0_Monte_Carlo_Central", {}).get("control_value_raw")
    l7b = (mr.get("prediction_levels") or {}).get("L7b_robustesse") or {}
    gap = holo.get("tension_gap_diagnostics") or {}
    trio = gap.get("triangulation") or {}
    return {
        "track": "Voie 1 (v6.5.0 holographique)",
        "status": "ok",
        "elapsed_s": dt,
        "threshold_T0": t0_raw,
        "T0_pct": cas.get("T_0_Monte_Carlo_Central"),
        "regime": holo.get("dominant_regime"),
        "Delta_tension": holo.get("spectral_width_delta"),
        "trio_gap_E": trio.get("trio_gap_E"),
        "D_vector": holo.get("D_vector"),
        "T_log_class_median": (holo.get("geometric_layer") or {}).get("T_log_class_median"),
        "L7b_verdict": l7b.get("verdict"),
    }


def run_voie_1b(csv_path: str, control: str, target: str, out_dir: Path, seed: int) -> Dict[str, Any]:
    od = out_dir / "voie_1_1_v6.6.0"
    od.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(V1B_SCRIPT),
        "--input", csv_path,
        "--control", control,
        "--target", target,
        "--seed", str(seed),
        "--output", str(od),
    ]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    dt = round(time.time() - t0, 2)
    rp = od / "v660_results.json"
    if proc.returncode != 0 or not rp.exists():
        return {"track": "Voie 1.1 (v6.6.0)", "status": "error", "elapsed_s": dt, "stderr": proc.stderr[-400:]}
    res = json.loads(rp.read_text(encoding="utf-8"))
    holo = res.get("holographic_tension_calibrated") or {}
    th = res.get("threshold") or {}
    l7b = res.get("L7b_robustesse") or {}
    return {
        "track": "Voie 1.1 (v6.6.0 holographique calibrée)",
        "status": "ok",
        "elapsed_s": dt,
        "threshold_T0": th.get("T0_raw"),
        "cohen_d": th.get("cohen_d"),
        "p_scan": th.get("p_scan"),
        "regime": holo.get("dominant_regime"),
        "Delta_tension": holo.get("Delta_tension"),
        "Delta_p_perm": (holo.get("Delta_calibrated_perm") or {}).get("p"),
        "Delta_p_ar1": (holo.get("Delta_calibrated_ar1") or {}).get("p"),
        "H0_UnionFind": (holo.get("D_vector") or {}).get("H0_UnionFind"),
        "L7b_verdict": l7b.get("verdict"),
    }


def run_voie_2(csv_path: str, control: str, target: str, out_dir: Path, seed: int) -> Dict[str, Any]:
    od = out_dir / "voie_2_v7.1.5"
    od.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        str(V2_SCRIPT),
        "--input", csv_path,
        "--control", control,
        "--target", target,
        "--mode", "fast",
        "--seed", str(seed),
        "--output", str(od),
    ]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    dt = round(time.time() - t0, 2)
    rp = od / "results.json"
    if proc.returncode != 0 or not rp.exists():
        return {"track": "Voie 2 (v7.1.5)", "status": "error", "elapsed_s": dt, "stderr": proc.stderr[-400:]}
    res = json.loads(rp.read_text(encoding="utf-8"))
    sc = res.get("scan") or {}
    gr = res.get("grade") or {}
    tl = res.get("t_log_target") or {}
    wf = res.get("walk_forward") or {}
    mw = (res.get("falsification") or {}).get("multi_window") or {}
    return {
        "track": "Voie 2 (v7.1.5 socle P1-P8)",
        "status": "ok",
        "elapsed_s": dt,
        "detector": "level_shift",
        "threshold_T0": sc.get("control_value"),
        "cohen_d": sc.get("cohen_d"),
        "p_scan": sc.get("p_permutation_scan_corrected"),
        "wf_f1": wf.get("mean_f1"),
        "stability": mw.get("stability"),
        "grade": gr.get("grade"),
        "T_log": tl.get("t_log"),
        "d_median": tl.get("d_median"),
    }


def run_voie_3(
    csv_path: str,
    control: str,
    target: str,
    out_dir: Path,
    seed: int,
    complexity_diagnostics: bool = False,
) -> Dict[str, Any]:
    sys.path.insert(0, str(ROOT))
    from universal_log import UniversalConfig, analyze

    od = out_dir / "voie_3_v7.4.0"
    od.mkdir(parents=True, exist_ok=True)
    cfg = UniversalConfig(
        mode="fast",
        seed=seed,
        verbose=False,
        run_complexity_diagnostics=complexity_diagnostics,
    )
    t0 = time.time()
    res = analyze(csv_path, control=control, target=target, config=cfg, output_dir=str(od))
    dt = round(time.time() - t0, 2)
    sc = res.get("scan") or {}
    gr = res.get("grade") or {}
    tl = res.get("t_log_target") or {}
    wf = res.get("walk_forward") or {}
    mw = (res.get("falsification") or {}).get("multi_window") or {}
    return {
        "track": "Voie 3 (v7.4.0 instrument calibré)",
        "status": "ok",
        "elapsed_s": dt,
        "detector": sc.get("detector"),
        "threshold_T0": sc.get("control_value"),
        "cohen_d": sc.get("cohen_d"),
        "p_adjusted": sc.get("p_channel_adjusted"),
        "wf_f1": wf.get("mean_f1"),
        "stability": mw.get("stability"),
        "grade": gr.get("grade"),
        "T_log_calibrated": tl.get("t_log"),
        "z_tlog": tl.get("z_score"),
        "p_tlog": tl.get("p_permutation"),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Compare UNIVERSAL_LOG Voie 1, Voie 2, and Voie 3 on a CSV.")
    ap.add_argument("--input", required=True, help="Path to CSV file.")
    ap.add_argument("--control", required=True, help="Control column name.")
    ap.add_argument("--target", required=True, help="Target column name.")
    ap.add_argument("--tracks", default="3", help="Comma-separated tracks to run: e.g. '3', '1b,3', or '1,1b,2,3'.")
    ap.add_argument("--complexity-diagnostics", action="store_true", help="Enable calibrated T_log + L7 on Voie 3.")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--output", default="results/track_comparison")
    args = ap.parse_args()

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    selected = {t.strip() for t in args.tracks.split(",") if t.strip()}
    rows: List[Dict[str, Any]] = []

    if "1" in selected:
        rows.append(run_voie_1(args.input, args.control, args.target, out_dir, args.seed))
    if "1b" in selected:
        rows.append(run_voie_1b(args.input, args.control, args.target, out_dir, args.seed))
    if "2" in selected:
        rows.append(run_voie_2(args.input, args.control, args.target, out_dir, args.seed))
    if "3" in selected:
        rows.append(
            run_voie_3(
                args.input,
                args.control,
                args.target,
                out_dir,
                args.seed,
                complexity_diagnostics=args.complexity_diagnostics,
            )
        )

    out_json = out_dir / "comparison.json"
    out_json.write_text(json.dumps(rows, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(rows, indent=2, ensure_ascii=False, default=float))
    print(f"\nSaved comparison to {out_json}")


if __name__ == "__main__":
    main()
