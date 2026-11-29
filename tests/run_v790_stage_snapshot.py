# -*- coding: utf-8 -*-
"""Stage-by-stage 910-trajectory + 90-audit-trial + rename-invariance benchmark harness for v7.9.0.

Captures exact per-trajectory outcomes (grades, detectors, breakpoints, verdicts) at each
isolated methodological stage so every single grade flip (A/B <-> C/D and exact letter changes)
between v7.8.1 and v7.9.0 can be traced to the exact change that caused it.

Usage:
    python tests/run_v790_stage_snapshot.py --stage stage0_v781
    python tests/run_v790_stage_snapshot.py --compare stage0_v781 stage1_p3 stage2_axis stage3_v790
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from universal_log import (  # noqa: E402
    UniversalConfig,
    __version__,
    analyze,
    detect_multi_regime,
    scan_multivariate_channels,
)
from tests.run_mc_calibration import build_scenarios as build_uni_scenarios  # noqa: E402
from tests.run_mc_calibration import simulate_series as sim_uni  # noqa: E402
from tests.run_mc_multivariate import _corr_ar1, _corr_innov, _corr_ramp, _corr_rw  # noqa: E402
from tests.run_sota_multi_regime import _ar1, _arima110, _bp_f1  # noqa: E402

OUT_DIR = ROOT / "results" / "v790_ablation"


def _eval_uni(args: Tuple[Dict[str, Any], int]) -> Dict[str, Any]:
    spec, rep_idx = args
    seed = int(spec["base_seed"]) + rep_idx * 97
    x, y = sim_uni(spec, seed)
    df = pd.DataFrame({"x": x, "y": y})
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)
    with tempfile.TemporaryDirectory(prefix="ul_s790_") as td:
        res = analyze(df, control="x", target="y", config=cfg, output_dir=td)
    sc = res.get("scan", {})
    gr = res.get("grade", {})
    t0 = sc.get("control_value", float("nan"))
    true_t0 = spec.get("true_t0")
    rel_err = (
        round(abs(float(t0) - float(true_t0)) / max(float(spec["n"]), 1.0), 5)
        if (true_t0 is not None and isinstance(t0, (int, float)) and math.isfinite(t0))
        else None
    )
    return {
        "id": f"uni::{spec['name']}::{rep_idx}",
        "scenario": spec["name"],
        "group": spec["group"],
        "rep": rep_idx,
        "grade": gr.get("grade", "D"),
        "call_AB": gr.get("grade", "D") in ("A", "B"),
        "detector": sc.get("detector", "none"),
        "t0": round(float(t0), 4) if isinstance(t0, (int, float)) and math.isfinite(t0) else None,
        "rel_err": rel_err,
    }


def _eval_mr(args: Tuple[str, str, int, int, List[int]]) -> Dict[str, Any]:
    group, name, idx, seed, true_bkps = args
    rng = np.random.default_rng(seed)
    n = 240 if group == "NULL" else 300
    t = np.arange(n, dtype=float)
    if name == "white_noise":
        y = rng.normal(0.0, 1.0, n)
    elif name == "ar1_0.50":
        y = _ar1(n, 0.50, rng)
    elif name == "ar1_0.85":
        y = _ar1(n, 0.85, rng)
    elif name == "ar1_0.95":
        y = _ar1(n, 0.95, rng)
    elif name == "random_walk":
        y = np.cumsum(rng.normal(0.0, 1.0, n))
    elif name == "arima_110_0.65":
        y = _arima110(n, 0.65, rng)
    elif name == "pure_sine_T24":
        y = 3.0 * np.sin(2.0 * math.pi * t / 24.0) + rng.normal(0.0, 0.05, n)
    elif name == "smooth_linear_ramp":
        y = 0.05 * t + rng.normal(0.0, 0.5, n)
    elif name == "boxcar_2break":
        y = rng.normal(0.0, 1.0, n) + np.where((t >= 100) & (t < 200), 3.0, 0.0)
    elif name == "staircase_2break":
        y = rng.normal(0.0, 1.0, n) + np.where(t >= 100, 3.0, 0.0) + np.where(t >= 200, 3.0, 0.0)
    elif name == "alternating_3break":
        y = rng.normal(0.0, 1.0, n) + np.where(((t >= 75) & (t < 150)) | (t >= 225), 3.0, 0.0)
    else:  # single_step_1break
        y = rng.normal(0.0, 1.0, n) + np.where(t >= 150, 3.0, 0.0)

    mr = detect_multi_regime(t, y, seed=42 + idx)
    est_bkps = [int(bp["idx"]) for bp in mr.get("breakpoints", [])]
    f1 = _bp_f1(true_bkps, est_bkps, tol=15) if group == "SIGNAL" else None
    return {
        "id": f"mr::{name}::{idx}",
        "regime": name,
        "group": group,
        "rep": idx,
        "n_breaks": int(mr.get("n_breaks", 0)),
        "exact_k": len(est_bkps) == len(true_bkps),
        "f1": round(f1, 4) if f1 is not None else None,
        "verdict": mr.get("verdict"),
    }


def _eval_mv(args: Tuple[str, str, int, int]) -> Dict[str, Any]:
    group, name, idx, seed = args
    rng = np.random.default_rng(seed)
    n = 240
    t = np.arange(n, dtype=float)
    if name == "white_corr_K3_r0.7":
        fluxes = _corr_ar1(3, n, 0.0, 0.70, rng)
    elif name == "ar1_0.50_corr_K3":
        fluxes = _corr_ar1(3, n, 0.50, 0.70, rng)
    elif name == "ar1_0.85_corr_K3":
        fluxes = _corr_ar1(3, n, 0.85, 0.70, rng)
    elif name == "ar1_0.95_corr_K3":
        fluxes = _corr_ar1(3, n, 0.95, 0.70, rng)
    elif name == "random_walk_corr_K3":
        fluxes = _corr_rw(3, n, 0.70, rng)
    elif name == "smooth_ramp_corr_K3":
        fluxes = _corr_ramp(3, n, 0.70, rng)
    elif name == "sync_3ch_step_2.5s":
        e = _corr_innov(3, n, 0.50, rng)
        step = np.where(t >= 120.0, 2.5, 0.0)
        fluxes = {f"ch{i}": e[i] + step for i in range(3)}
    elif name == "partial_2of4_step_3.0s":
        e = _corr_innov(4, n, 0.40, rng)
        step = np.where(t >= 120.0, 3.0, 0.0)
        fluxes = {f"ch{i}": e[i] + (step if i < 2 else 0.0) for i in range(4)}
    else:  # ar1_0.50_sync_step_3.5s
        fluxes = _corr_ar1(3, n, 0.50, 0.50, rng)
        step = np.where(t >= 120.0, 3.5, 0.0)
        fluxes = {k: v + step for k, v in fluxes.items()}

    res = scan_multivariate_channels(t, fluxes, window=40, n_perm=150, n_surrogates=200, seed=42 + idx)
    return {
        "id": f"mv::{name}::{idx}",
        "regime": name,
        "group": group,
        "rep": idx,
        "verdict": res.get("verdict"),
        "confirmed": res.get("verdict") == "multivariate_break_confirmed",
        "loc_err": abs(int(res.get("idx", 0)) - 120) if group == "SIGNAL" else None,
    }


def _eval_audit_trial(args: Tuple[str, int]) -> Dict[str, Any]:
    kind, seed = args
    i = np.arange(240, dtype=float)
    e = np.random.default_rng(seed).normal(0.0, 0.18, 240)
    if kind == "regular_line":
        x = i
        y = 0.03 * x + e
    elif kind == "cadence_jump_line":
        x = i + 3.0 * np.maximum(i - 120.0, 0.0)
        y = 0.03 * x + e
    elif kind == "smooth_parabola":
        x = i
        y = 8.0 * (x / 239.0) ** 2 + e
    else:  # true_slope_break_irregular
        x = i + 3.0 * np.maximum(i - 120.0, 0.0)
        # True physical slope change at x=120 (0.01 -> 0.05 per unit x)
        y = np.where(x < 120.0, 0.01 * x, 0.01 * 120.0 + 0.05 * (x - 120.0)) + e
    df = pd.DataFrame({"t": x, "y": y})
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)
    with tempfile.TemporaryDirectory(prefix="ul_aud_") as td:
        res = analyze(df, control="t", target="y", config=cfg, output_dir=td)
    sc = res.get("scan", {})
    gr = res.get("grade", {})
    return {
        "id": f"audit::{kind}::{seed}",
        "kind": kind,
        "seed": seed,
        "grade": gr.get("grade", "D"),
        "call_AB": gr.get("grade", "D") in ("A", "B"),
        "detector": sc.get("detector", "none"),
        "t0": round(float(sc.get("control_value", float("nan"))), 2)
        if isinstance(sc.get("control_value"), (int, float)) and math.isfinite(sc["control_value"])
        else None,
    }


def _eval_rename_probe() -> Dict[str, Any]:
    y = np.random.default_rng(130388).normal(0.0, 1.0, 200)
    y[100:] += 1.5
    x = np.arange(200, dtype=float)
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)
    out = {}
    with tempfile.TemporaryDirectory(prefix="ul_ren_") as td:
        td_p = Path(td)
        p1 = td_p / "a.csv"
        p2 = td_p / "b.csv"
        df1 = pd.DataFrame({"t": x, "y": y})
        df1.to_csv(p1, index=False, lineterminator="\n")
        p2.write_text(p1.read_text(encoding="utf-8").replace("t,y\n", "t1,y1\n", 1), encoding="utf-8")
        r_csv1 = analyze(p1, control="t", target="y", config=cfg, output_dir=td_p / "o1")
        r_csv2 = analyze(p2, control="t1", target="y1", config=cfg, output_dir=td_p / "o2")
        r_df = analyze(df1, control="t", target="y", config=cfg, output_dir=td_p / "o3")
        for tag, r in (("csv_t_y", r_csv1), ("csv_t1_y1", r_csv2), ("df_t_y", r_df)):
            out[tag] = {
                "grade": r["grade"]["grade"],
                "detector": r["scan"]["detector"],
                "idx": r["scan"]["idx"],
                "cohen_d": round(float(r["scan"]["cohen_d"]), 6),
                "p_adj": round(float(r["scan"].get("p_channel_adjusted", float("nan"))), 6),
            }
    out["all_identical"] = (out["csv_t_y"] == out["csv_t1_y1"] == out["df_t_y"])
    return out


def run_stage(stage_name: str, workers: int) -> Path:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. 430 univariate MC tasks
    uni_tasks = [(sp, rep) for sp, rep, _ in build_uni_scenarios(n_null_rep=30, n_sig_rep=20)]

    # 2. 240 multi-regime SOTA tasks (exact seeds from run_sota_multi_regime.py)
    mr_null_names = [
        "white_noise", "ar1_0.50", "ar1_0.85", "ar1_0.95",
        "random_walk", "arima_110_0.65", "pure_sine_T24", "smooth_linear_ramp",
    ]
    mr_sig_specs = [
        ("boxcar_2break", [100, 200]),
        ("staircase_2break", [100, 200]),
        ("alternating_3break", [75, 150, 225]),
        ("single_step_1break", [150]),
    ]
    mr_tasks: List[Tuple[str, str, int, int, List[int]]] = []
    for r_i, nm in enumerate(mr_null_names):
        for k in range(20):
            mr_tasks.append(("NULL", nm, k, 50000 + r_i * 100 + k, []))
    for r_i, (nm, bkps) in enumerate(mr_sig_specs):
        for k in range(20):
            mr_tasks.append(("SIGNAL", nm, k, 60000 + r_i * 100 + k, bkps))

    # 3. 240 multivariate MC tasks (exact seeds from run_mc_multivariate.py)
    mv_null_names = [
        "white_corr_K3_r0.7", "ar1_0.50_corr_K3", "ar1_0.85_corr_K3",
        "ar1_0.95_corr_K3", "random_walk_corr_K3", "smooth_ramp_corr_K3",
    ]
    mv_sig_names = ["sync_3ch_step_2.5s", "partial_2of4_step_3.0s", "ar1_0.50_sync_step_3.5s"]
    mv_tasks: List[Tuple[str, str, int, int]] = []
    for r_i, nm in enumerate(mv_null_names):
        for k in range(30):
            mv_tasks.append(("NULL", nm, k, 30000 + r_i * 100 + k))
    for r_i, nm in enumerate(mv_sig_names):
        for k in range(20):
            mv_tasks.append(("SIGNAL", nm, k, 40000 + r_i * 100 + k))

    # 4. 90 audit cadence/curvature trials + 30 irregular true slope break check
    audit_tasks: List[Tuple[str, int]] = []
    for kind in ("regular_line", "cadence_jump_line", "smooth_parabola"):
        for s in range(9000, 9030):
            audit_tasks.append((kind, s))

    print(f"[STAGE {stage_name}] Running 430 uni + 240 MR + 240 MV + 90 audit + rename probe (workers={workers})...", flush=True)
    if workers <= 1:
        uni_res = [_eval_uni(t) for t in uni_tasks]
        mr_res = [_eval_mr(t) for t in mr_tasks]
        mv_res = [_eval_mv(t) for t in mv_tasks]
        audit_res = [_eval_audit_trial(t) for t in audit_tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            uni_res = list(ex.map(_eval_uni, uni_tasks))
            mr_res = list(ex.map(_eval_mr, mr_tasks))
            mv_res = list(ex.map(_eval_mv, mv_tasks))
            audit_res = list(ex.map(_eval_audit_trial, audit_tasks))

    rename_res = _eval_rename_probe()
    elapsed = round(time.perf_counter() - t0, 2)

    uni_null_fp = sum(1 for r in uni_res if r["group"] == "NULL" and r["call_AB"])
    uni_sig_tp = sum(1 for r in uni_res if r["group"] != "NULL" and r["call_AB"])
    mr_null_any = sum(1 for r in mr_res if r["group"] == "NULL" and r["n_breaks"] >= 1)
    mr_null_multi = sum(1 for r in mr_res if r["group"] == "NULL" and r["n_breaks"] >= 2)
    mr_sig_ex = sum(1 for r in mr_res if r["group"] == "SIGNAL" and r["exact_k"])
    mv_null_fp = sum(1 for r in mv_res if r["group"] == "NULL" and r["confirmed"])
    mv_sig_tp = sum(1 for r in mv_res if r["group"] == "SIGNAL" and r["confirmed"])

    aud_sum = {}
    for kind in ("regular_line", "cadence_jump_line", "smooth_parabola"):
        sub = [r for r in audit_res if r["kind"] == kind]
        aud_sum[kind] = {
            "ab": sum(1 for r in sub if r["call_AB"]),
            "n": len(sub),
            "grades": {g: sum(1 for r in sub if r["grade"] == g) for g in ("A", "B", "C", "D")},
        }

    payload = {
        "stage": stage_name,
        "version": __version__,
        "elapsed_s": elapsed,
        "summary": {
            "uni_null_AB": f"{uni_null_fp}/210",
            "uni_sig_AB": f"{uni_sig_tp}/220",
            "mr_null_any": f"{mr_null_any}/160",
            "mr_null_multi": f"{mr_null_multi}/160",
            "mr_sig_exact_k": f"{mr_sig_ex}/80",
            "mv_null_fp": f"{mv_null_fp}/180",
            "mv_sig_tp": f"{mv_sig_tp}/60",
            "audit_90": aud_sum,
            "rename_probe": rename_res,
        },
        "uni": uni_res,
        "mr": mr_res,
        "mv": mv_res,
        "audit_90": audit_res,
    }
    out_p = OUT_DIR / f"{stage_name}.json"
    out_p.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"[STAGE {stage_name}] Done in {elapsed}s -> {out_p}", flush=True)
    print(json.dumps(payload["summary"], indent=2), flush=True)
    return out_p


def compare_stages(stage_names: List[str]) -> None:
    stages = [json.loads((OUT_DIR / f"{nm}.json").read_text(encoding="utf-8")) for nm in stage_names]
    base, final = stages[0], stages[-1]

    md: List[str] = [
        "# Tableau Avant / Après — Ablation Étape par Étape (`v7.8.1` → `v7.9.0`)",
        "",
        f"- **Stages comparés :** `{' -> '.join(stage_names)}`",
        "",
        "## 1. Synthèse globale par étape (910 trajectoires + 90 essais d'audit + invariance renommage)",
        "",
        "| Étape | Uni Nuls A/B (210) | Uni Signaux A/B (220) | MR Nuls ≥1 / ≥2 (160) | MR Exact-k (80) | MV Nuls (180) | MV Signaux (60) | Audit Cadence (30) | Audit Parabole (30) | Invariance CSV |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for st in stages:
        s = st["summary"]
        aud = s["audit_90"]
        ren = "PASS" if s["rename_probe"]["all_identical"] else f"FAIL ({s['rename_probe']['csv_t_y']['grade']} vs {s['rename_probe']['csv_t1_y1']['grade']})"
        md.append(
            f"| `{st['stage']}` | `{s['uni_null_AB']}` | `{s['uni_sig_AB']}` | `{s['mr_null_any']}` / `{s['mr_null_multi']}` | "
            f"`{s['mr_sig_exact_k']}` | `{s['mv_null_fp']}` | `{s['mv_sig_tp']}` | "
            f"`{aud['cadence_jump_line']['ab']}/30` | `{aud['smooth_parabola']['ab']}/30` | `{ren}` |"
        )

    # Per-family univariate gains & losses + exact A/B <-> C/D flips
    md += [
        "",
        "## 2. Gains, pertes et bascules A/B ↔ C/D par famille univariée (430 trajectoires)",
        "",
        "| Famille / Scénario | Groupe | N | `v7.8.1` A/B | `v7.9.0` A/B | Δ A/B | Bascules `A/B → C/D` | Bascules `C/D → A/B` | Lettres changées |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    b_map = {r["id"]: r for r in base["uni"]}
    f_map = {r["id"]: r for r in final["uni"]}
    scenarios_order = list(dict.fromkeys(r["scenario"] for r in base["uni"]))
    ab_to_cd_list = []
    cd_to_ab_list = []
    for sc in scenarios_order:
        b_rows = [r for r in base["uni"] if r["scenario"] == sc]
        grp = b_rows[0]["group"]
        n_sc = len(b_rows)
        b_ab = sum(1 for r in b_rows if r["call_AB"])
        f_ab = sum(1 for r in b_rows if f_map[r["id"]]["call_AB"])
        to_cd = [r["id"] for r in b_rows if r["call_AB"] and not f_map[r["id"]]["call_AB"]]
        to_ab = [r["id"] for r in b_rows if (not r["call_AB"]) and f_map[r["id"]]["call_AB"]]
        let_chg = sum(1 for r in b_rows if r["grade"] != f_map[r["id"]]["grade"])
        ab_to_cd_list.extend(to_cd)
        cd_to_ab_list.extend(to_ab)
        md.append(
            f"| `{sc}` | `{grp}` | {n_sc} | {b_ab} ({100*b_ab/n_sc:.1f}%) | {f_ab} ({100*f_ab/n_sc:.1f}%) | "
            f"{f_ab - b_ab:+d} | {len(to_cd)} | {len(to_ab)} | {let_chg} |"
        )

    # Attribution of every single A/B <-> C/D flip to exact intermediate stage
    md += [
        "",
        "## 3. Attribution exacte des bascules binaires `A/B ↔ C/D` par étape intermédiaire",
        "",
        f"- Total bascules `A/B → C/D` : **{len(ab_to_cd_list)}**",
        f"- Total bascules `C/D → A/B` : **{len(cd_to_ab_list)}**",
        "",
        "| Trajectoire | Groupe | Chaîne des grades par étape | Étape de bascule |",
        "|---|---|---|---|",
    ]
    stage_maps = [{r["id"]: r for r in st["uni"]} for st in stages]
    for tid in ab_to_cd_list + cd_to_ab_list:
        chain = [f"{m[tid]['grade']} ({m[tid]['detector']})" for m in stage_maps]
        flip_stage = "none"
        for i in range(1, len(stages)):
            if stage_maps[i - 1][tid]["call_AB"] != stage_maps[i][tid]["call_AB"]:
                flip_stage = f"{stage_names[i-1]} -> {stage_names[i]}"
        md.append(f"| `{tid}` | `{b_map[tid]['group']}` | `{' -> '.join(chain)}` | `{flip_stage}` |")

    # Section 3b: Intra-band letter changes (C <-> D or A <-> B)
    intra_ids = [
        r["id"] for r in base["uni"]
        if r["grade"] != f_map[r["id"]]["grade"]
        and r["id"] not in set(ab_to_cd_list)
        and r["id"] not in set(cd_to_ab_list)
    ]
    md += [
        "",
        "## 3b. Changements de lettre intra-bande (`C ↔ D` ou `A ↔ B`, sans bascule binaire)",
        "",
        f"- Total changements intra-bande : **{len(intra_ids)}**",
        "",
        "| Trajectoire | Groupe | Chaîne des grades par étape | Étape du changement |",
        "|---|---|---|---|",
    ]
    for tid in intra_ids:
        chain = [f"{m[tid]['grade']} ({m[tid]['detector']})" for m in stage_maps]
        chg_stages = [
            f"{stage_names[i-1]} -> {stage_names[i]}"
            for i in range(1, len(stages))
            if stage_maps[i - 1][tid]["grade"] != stage_maps[i][tid]["grade"]
        ]
        md.append(f"| `{tid}` | `{b_map[tid]['group']}` | `{' -> '.join(chain)}` | `{', '.join(chg_stages)}` |")

    # Section 4: Multi-Regime (240) and Multivariate (240) per-family check
    md += [
        "",
        "## 4. Familles Multi-Régimes (240 trajectoires) et Multivariées (240 trajectoires)",
        "",
        "| Volet | Famille / Scénario | Groupe | N | `v7.8.1` | `v7.9.0` | Δ |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    f_mr_map = {r["id"]: r for r in final["mr"]}
    for sc in list(dict.fromkeys(r["regime"] for r in base["mr"])):
        b_rows = [r for r in base["mr"] if r["regime"] == sc]
        grp = b_rows[0]["group"]
        if grp == "NULL":
            b_v = sum(1 for r in b_rows if r["n_breaks"] >= 1)
            f_v = sum(1 for r in b_rows if f_mr_map[r["id"]]["n_breaks"] >= 1)
            lbl = "MR (≥1 break FP)"
        else:
            b_v = sum(1 for r in b_rows if r["exact_k"])
            f_v = sum(1 for r in b_rows if f_mr_map[r["id"]]["exact_k"])
            lbl = "MR (exact k TP)"
        md.append(f"| {lbl} | `{sc}` | `{grp}` | {len(b_rows)} | {b_v} | {f_v} | {f_v - b_v:+d} |")

    f_mv_map = {r["id"]: r for r in final["mv"]}
    for sc in list(dict.fromkeys(r["regime"] for r in base["mv"])):
        b_rows = [r for r in base["mv"] if r["regime"] == sc]
        grp = b_rows[0]["group"]
        b_v = sum(1 for r in b_rows if r["confirmed"])
        f_v = sum(1 for r in b_rows if f_mv_map[r["id"]]["confirmed"])
        lbl = "MV (confirmed FP)" if grp == "NULL" else "MV (confirmed TP)"
        md.append(f"| {lbl} | `{sc}` | `{grp}` | {len(b_rows)} | {b_v} | {f_v} | {f_v - b_v:+d} |")

    # Section 5: 90 Audit Regression Trials
    md += [
        "",
        "## 5. Tests de régression sur les 90 essais d'audit (graines 9000–9029)",
        "",
        "| Famille (30 essais) | `stage0_v781` | `stage1_p3` | `stage2_axis` | `stage3_v790` |",
        "|---|---|---|---|---|",
    ]
    for kind in ("regular_line", "cadence_jump_line", "smooth_parabola"):
        cells = []
        for st in stages:
            a = st["summary"]["audit_90"][kind]
            g = a["grades"]
            cells.append(f"`{a['ab']}/30` (A={g['A']}, B={g['B']}, C={g['C']}, D={g['D']})")
        md.append(f"| `{kind}` | " + " | ".join(cells) + " |")

    out_md = OUT_DIR / "v790_before_after_report.md"
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {out_md}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", type=str, default=None)
    ap.add_argument("--workers", type=int, default=max(1, min(6, (os.cpu_count() or 2) - 1)))
    ap.add_argument("--compare", nargs="+", default=None)
    args = ap.parse_args()
    if args.stage:
        run_stage(args.stage, args.workers)
    if args.compare:
        compare_stages(args.compare)


if __name__ == "__main__":
    main()
