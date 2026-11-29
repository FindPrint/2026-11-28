# -*- coding: utf-8 -*-
"""Monte Carlo FPR & Power Calibration Study for UNIVERSAL_LOG v7.5.0 (Option A).

Evaluates the frozen v7.5.0 core (ZERO changes to universal_log/ or DEFAULT_ROUTING_GATES)
across independent stochastic realizations to measure exact operating characteristics:

Part 1 — Null FPR Calibration (7 null regimes x N_null_rep replicates, n=200):
  1. White noise N(0, 1)
  2. Stationary AR(1), phi = 0.50
  3. Stationary AR(1), phi = 0.85
  4. Near-unit-root AR(1), phi = 0.95
  5. Pure random walk ARIMA(0, 1, 0), phi = 1.00
  6. Integrated momentum diffusion ARIMA(1, 1, 0), phi_dy = 0.65
  7. Pure periodic sine wave + small noise (sigma = 0.05)
  Also runs PELT-L2, PELT-RBF, Pettitt, CUSUM, and Andrews Sup-F on the exact same
  realizations for direct side-by-side Monte Carlo FPR comparison.

Part 2 — Power (TPR) & Localization Curves (N_sig_rep replicates per point):
  - Step-shift SNR curve (n=200, delta/sigma in {0.5, 1.0, 1.5, 2.0, 3.0})
  - Step-shift sample-size curve (delta/sigma=2.0, n in {80, 120, 200, 400})
  - Structural channels (n=240):
      * seasonal_step (sine + 2.0*sigma step -> deseasonalized_shift)
      * volatility_jump (AR(1) phi=0.80, 3x innovation SD jump -> volatility_shift)
      * slope_break (piecewise linear slope 0.01 -> 0.05, sigma=0.3 -> slope_break)

Usage:
    python tests/run_mc_calibration.py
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
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402
from tests.run_sota_benchmark import (  # noqa: E402
    run_andrews_supf,
    run_cusum,
    run_pelt,
    run_pettitt,
)


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> Tuple[float, float]:
    """95% Wilson score confidence interval for binomial proportion k/n."""
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def simulate_series(spec: Dict[str, Any], seed: int) -> Tuple[np.ndarray, np.ndarray]:
    """Deterministic generator for null and signal Monte Carlo scenarios."""
    rng = np.random.default_rng(seed)
    kind = spec["kind"]
    n = int(spec["n"])
    x = np.arange(n, dtype=float)

    if kind == "null_white":
        y = rng.normal(0.0, 1.0, size=n)
    elif kind == "null_ar1":
        phi = float(spec["phi"])
        y = np.zeros(n, dtype=float)
        sd_innov = math.sqrt(max(1e-6, 1.0 - phi * phi))
        y[0] = rng.normal(0.0, 1.0)
        for i in range(1, n):
            y[i] = phi * y[i - 1] + rng.normal(0.0, sd_innov)
    elif kind == "null_rw":
        y = np.cumsum(rng.normal(0.0, 1.0, size=n))
    elif kind == "null_arima110":
        phi_dy = float(spec.get("phi_dy", 0.65))
        dy = np.zeros(n, dtype=float)
        for i in range(1, n):
            dy[i] = phi_dy * dy[i - 1] + rng.normal(0.0, 1.0)
        y = np.cumsum(dy)
    elif kind == "null_sine":
        period = float(spec.get("period", 24.0))
        y = np.sin(2.0 * np.pi * x / period) + rng.normal(0.0, 0.05, size=n)
    elif kind == "sig_step":
        snr = float(spec["snr"])
        t0 = n // 2
        y = rng.normal(0.0, 1.0, size=n)
        y[t0:] += snr
    elif kind == "sig_seasonal_step":
        snr = float(spec["snr"])
        t0 = n // 2
        y = 3.0 * np.sin(2.0 * np.pi * x / 12.0) + rng.normal(0.0, 1.0, size=n)
        y[t0:] += snr
    elif kind == "sig_vol_jump":
        phi = 0.80
        t0 = n // 2
        y = np.zeros(n, dtype=float)
        for i in range(1, n):
            sd = 1.0 if i < t0 else float(spec.get("vol_mult", 3.5))
            y[i] = phi * y[i - 1] + rng.normal(0.0, sd)
    elif kind == "sig_slope_break":
        t0 = n // 2
        y = np.where(x < t0, 0.01 * x, 0.01 * t0 + 0.06 * (x - t0)) + rng.normal(
            0.0, 0.25, size=n
        )
    else:
        raise ValueError(f"Unknown scenario kind: {kind}")
    return x, y


def _eval_one_task(task: Tuple[Dict[str, Any], int, bool]) -> Dict[str, Any]:
    """Worker function evaluating one Monte Carlo realization in an isolated temp dir."""
    spec, rep_idx, run_sota_baselines = task
    seed = int(spec["base_seed"]) + rep_idx * 97
    x, y = simulate_series(spec, seed)
    df = pd.DataFrame({"x": x, "y": y})

    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)
    with tempfile.TemporaryDirectory(prefix="ul_mc_") as tmpdir:
        res = analyze(df, control="x", target="y", config=cfg, output_dir=tmpdir)

    grade = res.get("grade", {}).get("grade", "D")
    scan = res.get("scan", {})
    det = scan.get("detector", "none")
    t0_est = scan.get("control_value", float("nan"))
    n = int(spec["n"])
    true_t0 = spec.get("true_t0")
    rel_err = (
        abs(float(t0_est) - float(true_t0)) / max(float(n), 1.0)
        if (true_t0 is not None and isinstance(t0_est, (int, float)) and math.isfinite(t0_est))
        else None
    )

    row: Dict[str, Any] = {
        "scenario": spec["name"],
        "group": spec["group"],
        "kind": spec["kind"],
        "n": n,
        "param": spec.get("param", ""),
        "rep": rep_idx,
        "seed": seed,
        "grade": grade,
        "call_AB": grade in ("A", "B"),
        "call_ABC": grade in ("A", "B", "C"),
        "detector": det,
        "t0_est": float(t0_est) if isinstance(t0_est, (int, float)) else None,
        "rel_err": round(rel_err, 5) if rel_err is not None else None,
    }

    if run_sota_baselines:
        def _opt_bool(val: Any) -> Optional[bool]:
            return None if val is None else bool(val)

        row["pelt_l2"] = _opt_bool(run_pelt(x, y, "l2").get("detected"))
        row["pelt_rbf"] = _opt_bool(run_pelt(x, y, "rbf").get("detected"))
        row["pettitt"] = _opt_bool(run_pettitt(x, y).get("detected"))
        row["cusum"] = _opt_bool(run_cusum(x, y).get("detected"))
        row["supf"] = _opt_bool(run_andrews_supf(x, y).get("detected"))

    return row


def build_scenarios(n_null_rep: int, n_sig_rep: int) -> List[Tuple[Dict[str, Any], int, bool]]:
    scenarios: List[Dict[str, Any]] = [
        # Part 1: 7 null regimes (n=200)
        {"name": "null_white", "group": "NULL", "kind": "null_white", "n": 200, "param": "iid N(0,1)", "base_seed": 10000, "reps": n_null_rep, "sota": True},
        {"name": "null_ar1_050", "group": "NULL", "kind": "null_ar1", "phi": 0.50, "n": 200, "param": "phi=0.50", "base_seed": 20000, "reps": n_null_rep, "sota": True},
        {"name": "null_ar1_085", "group": "NULL", "kind": "null_ar1", "phi": 0.85, "n": 200, "param": "phi=0.85", "base_seed": 30000, "reps": n_null_rep, "sota": True},
        {"name": "null_ar1_095", "group": "NULL", "kind": "null_ar1", "phi": 0.95, "n": 200, "param": "phi=0.95", "base_seed": 40000, "reps": n_null_rep, "sota": True},
        {"name": "null_rw_arima010", "group": "NULL", "kind": "null_rw", "n": 200, "param": "phi=1.00", "base_seed": 50000, "reps": n_null_rep, "sota": True},
        {"name": "null_arima110", "group": "NULL", "kind": "null_arima110", "phi_dy": 0.65, "n": 200, "param": "phi_dy=0.65", "base_seed": 60000, "reps": n_null_rep, "sota": True},
        {"name": "null_pure_sine", "group": "NULL", "kind": "null_sine", "period": 24.0, "n": 200, "param": "T=24", "base_seed": 70000, "reps": n_null_rep, "sota": True},
        # Part 2A: Step-shift SNR curve (n=200)
        {"name": "power_step_snr05", "group": "POWER_SNR", "kind": "sig_step", "snr": 0.5, "n": 200, "true_t0": 100.0, "param": "SNR=0.5", "base_seed": 110000, "reps": n_sig_rep, "sota": False},
        {"name": "power_step_snr10", "group": "POWER_SNR", "kind": "sig_step", "snr": 1.0, "n": 200, "true_t0": 100.0, "param": "SNR=1.0", "base_seed": 120000, "reps": n_sig_rep, "sota": False},
        {"name": "power_step_snr15", "group": "POWER_SNR", "kind": "sig_step", "snr": 1.5, "n": 200, "true_t0": 100.0, "param": "SNR=1.5", "base_seed": 130000, "reps": n_sig_rep, "sota": False},
        {"name": "power_step_snr20", "group": "POWER_SNR", "kind": "sig_step", "snr": 2.0, "n": 200, "true_t0": 100.0, "param": "SNR=2.0", "base_seed": 140000, "reps": n_sig_rep, "sota": False},
        {"name": "power_step_snr30", "group": "POWER_SNR", "kind": "sig_step", "snr": 3.0, "n": 200, "true_t0": 100.0, "param": "SNR=3.0", "base_seed": 150000, "reps": n_sig_rep, "sota": False},
        # Part 2B: Sample-size curve (SNR=2.0)
        {"name": "power_step_n080", "group": "POWER_N", "kind": "sig_step", "snr": 2.0, "n": 80, "true_t0": 40.0, "param": "n=80", "base_seed": 210000, "reps": n_sig_rep, "sota": False},
        {"name": "power_step_n120", "group": "POWER_N", "kind": "sig_step", "snr": 2.0, "n": 120, "true_t0": 60.0, "param": "n=120", "base_seed": 220000, "reps": n_sig_rep, "sota": False},
        {"name": "power_step_n400", "group": "POWER_N", "kind": "sig_step", "snr": 2.0, "n": 400, "true_t0": 200.0, "param": "n=400", "base_seed": 240000, "reps": n_sig_rep, "sota": False},
        # Part 2C: Structural channels (n=240)
        {"name": "power_seasonal_step", "group": "POWER_CHAN", "kind": "sig_seasonal_step", "snr": 2.5, "n": 240, "true_t0": 120.0, "param": "deseas SNR=2.5", "base_seed": 310000, "reps": n_sig_rep, "sota": False},
        {"name": "power_vol_jump", "group": "POWER_CHAN", "kind": "sig_vol_jump", "vol_mult": 3.5, "n": 240, "true_t0": 120.0, "param": "vol 3.5x", "base_seed": 320000, "reps": n_sig_rep, "sota": False},
        {"name": "power_slope_break", "group": "POWER_CHAN", "kind": "sig_slope_break", "n": 240, "true_t0": 120.0, "param": "slope 0.01->0.06", "base_seed": 330000, "reps": n_sig_rep, "sota": False},
    ]
    tasks: List[Tuple[Dict[str, Any], int, bool]] = []
    for sp in scenarios:
        for r in range(int(sp["reps"])):
            tasks.append((sp, r, bool(sp["sota"])))
    return tasks


def main() -> None:
    ap = argparse.ArgumentParser(description="Monte Carlo FPR & Power Calibration Study (v7.5.0)")
    ap.add_argument("--null-reps", type=int, default=30, help="Replicates per null regime (default: 30)")
    ap.add_argument("--sig-reps", type=int, default=20, help="Replicates per signal regime (default: 20)")
    ap.add_argument("--workers", type=int, default=max(1, min((os.cpu_count() or 4) - 2, 6)))
    args = ap.parse_args()

    out_dir = ROOT / "results" / "mc_calibration"
    out_dir.mkdir(parents=True, exist_ok=True)

    tasks = build_scenarios(args.null_reps, args.sig_reps)
    print(
        f"[MC Calibration v{__version__}] Total tasks={len(tasks)} "
        f"(null_reps={args.null_reps}, sig_reps={args.sig_reps}, workers={args.workers})",
        flush=True,
    )
    t0 = time.perf_counter()
    rows: List[Dict[str, Any]] = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(_eval_one_task, task) for task in tasks]
        done = 0
        for fut in concurrent.futures.as_completed(futs):
            rows.append(fut.result())
            done += 1
            if done % 50 == 0 or done == len(tasks):
                print(f"  progress: {done}/{len(tasks)} ({time.perf_counter() - t0:.1f}s)", flush=True)

    elapsed = round(time.perf_counter() - t0, 2)
    df = pd.DataFrame(rows).sort_values(["group", "scenario", "rep"]).reset_index(drop=True)
    df.to_csv(out_dir / "mc_raw_runs.csv", index=False, lineterminator="\n")

    # Aggregate summary per scenario
    summary_rows: List[Dict[str, Any]] = []
    scenario_order = [
        "null_white", "null_ar1_050", "null_ar1_085", "null_ar1_095",
        "null_rw_arima010", "null_arima110", "null_pure_sine",
        "power_step_snr05", "power_step_snr10", "power_step_snr15",
        "power_step_snr20", "power_step_snr30",
        "power_step_n080", "power_step_n120", "power_step_n400",
        "power_seasonal_step", "power_vol_jump", "power_slope_break",
    ]
    for name in scenario_order:
        sub = df[df["scenario"] == name]
        if sub.empty:
            continue
        m = len(sub)
        n_a = int((sub["grade"] == "A").sum())
        n_b = int((sub["grade"] == "B").sum())
        n_c = int((sub["grade"] == "C").sum())
        n_d = int((sub["grade"] == "D").sum())
        n_ab = n_a + n_b
        lo, hi = wilson_ci(n_ab, m)
        errs = sub["rel_err"].dropna()
        med_err = round(float(errs.median()), 4) if len(errs) else None
        top_det = str(sub["detector"].value_counts().index[0])

        rec: Dict[str, Any] = {
            "scenario": name,
            "group": str(sub["group"].iloc[0]),
            "n_len": int(sub["n"].iloc[0]),
            "param": str(sub["param"].iloc[0]),
            "reps": m,
            "grade_A": n_a,
            "grade_B": n_b,
            "grade_C": n_c,
            "grade_D": n_d,
            "rate_AB": round(n_ab / m, 4),
            "ci95_lo": round(lo, 4),
            "ci95_hi": round(hi, 4),
            "rate_ABC": round((n_ab + n_c) / m, 4),
            "median_rel_err": med_err,
            "dominant_detector": top_det,
        }
        if str(sub["group"].iloc[0]) == "NULL":
            for col in ("pelt_l2", "pelt_rbf", "pettitt", "cusum", "supf"):
                valid = sub[col].dropna()
                rec[f"fpr_{col}"] = round(float(valid.astype(bool).mean()), 4) if len(valid) else None
        summary_rows.append(rec)

    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(out_dir / "mc_summary.csv", index=False, lineterminator="\n")

    null_df = df[df["group"] == "NULL"]
    n_null_tot = len(null_df)
    k_null_ab = int(null_df["call_AB"].sum())
    lo_all, hi_all = wilson_ci(k_null_ab, n_null_tot)
    aggregate_null = {
        "total_null_runs": n_null_tot,
        "ul_v750_fp_AB": k_null_ab,
        "ul_v750_fpr_AB": round(k_null_ab / n_null_tot, 4),
        "ul_v750_fpr_ci95": [round(lo_all, 4), round(hi_all, 4)],
        "ul_v750_grade_counts": {g: int((null_df["grade"] == g).sum()) for g in ("A", "B", "C", "D")},
        "sota_null_fpr": {
            col: (
                round(float(null_df[col].dropna().astype(bool).mean()), 4)
                if len(null_df[col].dropna())
                else None
            )
            for col in ("pelt_l2", "pelt_rbf", "pettitt", "cusum", "supf")
        },
    }

    payload = {
        "version": __version__,
        "elapsed_s": elapsed,
        "total_runs": len(df),
        "null_reps": args.null_reps,
        "sig_reps": args.sig_reps,
        "aggregate_null": aggregate_null,
        "scenarios": summary_rows,
    }
    (out_dir / "mc_summary.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8", newline="\n"
    )

    # Markdown report
    md: List[str] = [
        f"# Monte Carlo FPR & Power Calibration Study — UNIVERSAL_LOG v{__version__}",
        "",
        f"- **Total evaluations:** `{len(df)}` independent trajectories (`{elapsed}s`, frozen `v{__version__}` core, zero gate edits).",
        f"- **Aggregate Null FPR (Grade A/B across 7 null regimes, `N = {n_null_tot}`):** "
        f"**`{k_null_ab}/{n_null_tot}` (`{100 * k_null_ab / n_null_tot:.1f}%`, Wilson 95% CI `[{100*lo_all:.1f}%, {100*hi_all:.1f}%]`)** "
        f"vs `PELT-RBF {100*aggregate_null['sota_null_fpr']['pelt_rbf']:.1f}%`, "
        f"`Pettitt {100*aggregate_null['sota_null_fpr']['pettitt']:.1f}%`, "
        f"`CUSUM {100*aggregate_null['sota_null_fpr']['cusum']:.1f}%`, "
        f"`Sup-F {100*aggregate_null['sota_null_fpr']['supf']:.1f}%`, "
        f"`PELT-L2 {100*aggregate_null['sota_null_fpr']['pelt_l2']:.1f}%`.",
        "",
        "## Part 1 — Null False Positive Rate Calibration (7 Null Regimes)",
        "",
        "| Null Regime | Param | Reps | A | B | C | D | **UL FPR (A/B)** | 95% CI | PELT-L2 | PELT-RBF | Pettitt | CUSUM | Sup-F |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        if r["group"] != "NULL":
            continue
        md.append(
            f"| `{r['scenario']}` | {r['param']} | {r['reps']} | {r['grade_A']} | {r['grade_B']} | "
            f"{r['grade_C']} | {r['grade_D']} | **{100*r['rate_AB']:.1f}%** | "
            f"[{100*r['ci95_lo']:.1f}%, {100*r['ci95_hi']:.1f}%] | "
            f"{100*r['fpr_pelt_l2']:.0f}% | {100*r['fpr_pelt_rbf']:.0f}% | "
            f"{100*r['fpr_pettitt']:.0f}% | {100*r['fpr_cusum']:.0f}% | {100*r['fpr_supf']:.0f}% |"
        )

    md += [
        "",
        "## Part 2 — Power (TPR) & Localization Curves",
        "",
        "| Scenario | Group | n | Param | Reps | A | B | C | D | **TPR (A/B)** | TPR (A/B/C) | Median |ΔT0|/n | Dominant Detector |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in summary_rows:
        if r["group"] == "NULL":
            continue
        err_s = f"{r['median_rel_err']:.4f}" if r["median_rel_err"] is not None else "—"
        md.append(
            f"| `{r['scenario']}` | {r['group']} | {r['n_len']} | {r['param']} | {r['reps']} | "
            f"{r['grade_A']} | {r['grade_B']} | {r['grade_C']} | {r['grade_D']} | "
            f"**{100*r['rate_AB']:.1f}%** | {100*r['rate_ABC']:.1f}% | {err_s} | `{r['dominant_detector']}` |"
        )

    (out_dir / "mc_calibration_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
