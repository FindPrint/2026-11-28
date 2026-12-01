# -*- coding: utf-8 -*-
"""Head-to-head Multi-Regime SOTA Benchmark: UNIVERSAL_LOG v7.8.0 vs ruptures (PELT / Binseg / Window).

Evaluates 5 multi-changepoint detectors on identical trajectories:
  1. UNIVERSAL_LOG v7.8.0 `detect_multi_regime()` (Marriott-Pope AR(1)/ARIMA surrogates + Holm)
  2. ruptures PELT-L2 (BIC penalty: 2 * var * log(n))
  3. ruptures PELT-RBF (calibrated penalty: 3 * log(n))
  4. ruptures Binseg-L2 (BIC penalty: 2 * var * log(n))
  5. ruptures Window-L2 (width=30, BIC penalty: 2 * var * log(n))

Across:
  - 8 null regimes (N=20 each = 160 null trajectories, n=240):
    white_noise, ar1_0.50, ar1_0.85, ar1_0.95, random_walk, arima_110_0.65, pure_sine_T24, smooth_linear_ramp
  - 4 signal regimes (N=20 each = 80 signal trajectories, n=300):
    boxcar_2break_3sigma, staircase_2break_3sigma, alternating_3break_3sigma, single_step_1break_3sigma

Metrics:
  - Null FPR (>=1 break) and Null Multi-Regime FPR (>=2 breaks)
  - Exact-k accuracy and Breakpoint F1 (tolerance = 5% of series length = 15 points)

Usage:
    python tests/run_sota_multi_regime.py
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

import numpy as np
import ruptures as rpt

from universal_log import __version__, detect_multi_regime

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results" / "sota_multi_regime"


def _ar1(n: int, phi: float, rng: np.random.Generator) -> np.ndarray:
    x = np.empty(n, dtype=float)
    x[0] = rng.normal(0.0, 1.0 / math.sqrt(max(1.0 - phi * phi, 0.05)))
    eps = rng.normal(0.0, 1.0, size=n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + eps[i]
    return x


def _arima110(n: int, phi_dy: float, rng: np.random.Generator) -> np.ndarray:
    burn = 50
    dy = np.zeros(n + burn, dtype=float)
    eps = rng.normal(0.0, 1.0, size=n + burn)
    for i in range(1, n + burn):
        dy[i] = phi_dy * dy[i - 1] + eps[i]
    return np.cumsum(dy[burn:])


def _bp_f1(true_bps: List[int], pred_bps: List[int], tol: int = 15) -> float:
    if not true_bps and not pred_bps:
        return 1.0
    if not true_bps or not pred_bps:
        return 0.0
    used = set()
    tp = 0
    for tb in true_bps:
        best_j, best_d = None, tol + 1
        for j, pb in enumerate(pred_bps):
            if j in used:
                continue
            d = abs(tb - pb)
            if d <= tol and d < best_d:
                best_d = d
                best_j = j
        if best_j is not None:
            used.add(best_j)
            tp += 1
    prec = tp / len(pred_bps)
    rec = tp / len(true_bps)
    return 2.0 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0


def _run_ruptures(y: np.ndarray, method: str) -> List[int]:
    n = len(y)
    # Standardize for scale-invariant BIC / RBF penalty
    sd = float(np.std(y))
    yn = (y - float(np.mean(y))) / (sd if sd > 0 else 1.0)
    # Robust innovation noise scale estimate (MAD of first differences / sqrt(2))
    dy = np.diff(yn)
    sigma_hat = float(np.median(np.abs(dy - np.median(dy))) / (0.6745 * math.sqrt(2.0)))
    var_hat = max(sigma_hat * sigma_hat, 1e-3)
    bic_pen = 2.0 * var_hat * math.log(n)
    if method == "pelt_l2":
        bkps = rpt.Pelt(model="l2", min_size=24).fit(yn).predict(pen=bic_pen)
    elif method == "pelt_rbf":
        bkps = rpt.Pelt(model="rbf", min_size=24).fit(yn).predict(pen=3.0 * math.log(n))
    elif method == "binseg_l2":
        bkps = rpt.Binseg(model="l2", min_size=24).fit(yn).predict(pen=bic_pen)
    elif method == "window_l2":
        bkps = rpt.Window(width=30, model="l2", min_size=24).fit(yn).predict(pen=bic_pen)
    else:
        raise ValueError(method)
    return [int(b) for b in bkps if 0 < int(b) < n]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    methods = [
        ("ul_multi_regime", f"UNIVERSAL_LOG v{__version__}"),
        ("pelt_rbf", "PELT-RBF (ruptures)"),
        ("window_l2", "Window-L2 (ruptures)"),
        ("binseg_l2", "Binseg-L2 (ruptures)"),
        ("pelt_l2", "PELT-L2 (ruptures)"),
    ]

    null_specs: List[Tuple[str, Callable[[np.random.Generator], np.ndarray]]] = [
        ("white_noise", lambda r: r.normal(0.0, 1.0, 240)),
        ("ar1_0.50", lambda r: _ar1(240, 0.50, r)),
        ("ar1_0.85", lambda r: _ar1(240, 0.85, r)),
        ("ar1_0.95", lambda r: _ar1(240, 0.95, r)),
        ("random_walk", lambda r: np.cumsum(r.normal(0.0, 1.0, 240))),
        ("arima_110_0.65", lambda r: _arima110(240, 0.65, r)),
        ("pure_sine_T24", lambda r: 3.0 * np.sin(2.0 * math.pi * np.arange(240) / 24.0) + r.normal(0.0, 0.05, 240)),
        ("smooth_linear_ramp", lambda r: 0.05 * np.arange(240, dtype=float) + r.normal(0.0, 0.5, 240)),
    ]

    signal_specs: List[Tuple[str, List[int], Callable[[np.random.Generator], np.ndarray]]] = [
        (
            "boxcar_2break",
            [100, 200],
            lambda r: r.normal(0.0, 1.0, 300) + np.where((np.arange(300) >= 100) & (np.arange(300) < 200), 3.0, 0.0),
        ),
        (
            "staircase_2break",
            [100, 200],
            lambda r: r.normal(0.0, 1.0, 300) + np.where(np.arange(300) >= 100, 3.0, 0.0) + np.where(np.arange(300) >= 200, 3.0, 0.0),
        ),
        (
            "alternating_3break",
            [75, 150, 225],
            lambda r: r.normal(0.0, 1.0, 300) + np.where(((np.arange(300) >= 75) & (np.arange(300) < 150)) | (np.arange(300) >= 225), 3.0, 0.0),
        ),
        (
            "single_step_1break",
            [150],
            lambda r: r.normal(0.0, 1.0, 300) + np.where(np.arange(300) >= 150, 3.0, 0.0),
        ),
    ]

    n_rep = 20
    null_per_regime: Dict[str, Dict[str, Any]] = {}
    null_agg: Dict[str, Dict[str, int]] = {m: {"fp_any": 0, "fp_multi": 0, "n": 0} for m, _ in methods}

    print("=== MULTI-REGIME SOTA NULL BENCHMARK (8 regimes x 20 = 160 runs) ===", flush=True)
    x240 = np.arange(240, dtype=float)
    for si, (rname, gen_fn) in enumerate(null_specs):
        reg_res = {m: {"fp_any": 0, "fp_multi": 0} for m, _ in methods}
        for rep in range(n_rep):
            rng = np.random.default_rng(50000 + si * 100 + rep)
            y = gen_fn(rng)
            for mkey, _ in methods:
                if mkey == "ul_multi_regime":
                    mr = detect_multi_regime(x240, y, seed=42 + rep)
                    bps = [bp["idx"] for bp in mr["breakpoints"]]
                else:
                    bps = _run_ruptures(y, mkey)
                if len(bps) >= 1:
                    reg_res[mkey]["fp_any"] += 1
                    null_agg[mkey]["fp_any"] += 1
                if len(bps) >= 2:
                    reg_res[mkey]["fp_multi"] += 1
                    null_agg[mkey]["fp_multi"] += 1
                null_agg[mkey]["n"] += 1
        null_per_regime[rname] = {
            m: {
                "fpr_any": reg_res[m]["fp_any"] / n_rep,
                "fpr_multi": reg_res[m]["fp_multi"] / n_rep,
            }
            for m, _ in methods
        }
        line = " | ".join(
            f"{m[:8]}:{100*reg_res[m]['fp_any']/n_rep:4.0f}%({100*reg_res[m]['fp_multi']/n_rep:3.0f}%)"
            for m, _ in methods
        )
        print(f"  {rname:20s} -> {line}", flush=True)

    print("\n=== MULTI-REGIME SOTA SIGNAL BENCHMARK (4 regimes x 20 = 80 runs) ===", flush=True)
    x300 = np.arange(300, dtype=float)
    sig_per_regime: Dict[str, Dict[str, Any]] = {}
    sig_agg: Dict[str, Dict[str, Any]] = {m: {"exact_k": 0, "f1_list": [], "n": 0} for m, _ in methods}

    for si, (rname, true_bps, gen_fn) in enumerate(signal_specs):
        reg_res = {m: {"exact_k": 0, "f1": []} for m, _ in methods}
        for rep in range(n_rep):
            rng = np.random.default_rng(60000 + si * 100 + rep)
            y = gen_fn(rng)
            for mkey, _ in methods:
                if mkey == "ul_multi_regime":
                    mr = detect_multi_regime(x300, y, seed=42 + rep)
                    bps = [bp["idx"] for bp in mr["breakpoints"]]
                else:
                    bps = _run_ruptures(y, mkey)
                f1 = _bp_f1(true_bps, bps, tol=15)
                reg_res[mkey]["f1"].append(f1)
                sig_agg[mkey]["f1_list"].append(f1)
                if len(bps) == len(true_bps):
                    reg_res[mkey]["exact_k"] += 1
                    sig_agg[mkey]["exact_k"] += 1
                sig_agg[mkey]["n"] += 1
        sig_per_regime[rname] = {
            m: {
                "exact_k_rate": reg_res[m]["exact_k"] / n_rep,
                "mean_f1": round(float(np.mean(reg_res[m]["f1"])), 4),
            }
            for m, _ in methods
        }
        line = " | ".join(
            f"{m[:8]}:exK={100*reg_res[m]['exact_k']/n_rep:4.0f}%,F1={np.mean(reg_res[m]['f1']):.2f}"
            for m, _ in methods
        )
        print(f"  {rname:20s} -> {line}", flush=True)

    summary_rows: List[Dict[str, Any]] = []
    print("\n=== AGGREGATE SUMMARY ===", flush=True)
    for mkey, mlabel in methods:
        na = null_agg[mkey]
        sa = sig_agg[mkey]
        row = {
            "method": mkey,
            "label": mlabel,
            "null_fpr_any": na["fp_any"] / na["n"],
            "null_fpr_multi": na["fp_multi"] / na["n"],
            "null_fp_any": na["fp_any"],
            "null_fp_multi": na["fp_multi"],
            "null_n": na["n"],
            "signal_exact_k_rate": sa["exact_k"] / sa["n"],
            "signal_mean_f1": round(float(np.mean(sa["f1_list"])), 4),
            "signal_n": sa["n"],
        }
        summary_rows.append(row)
        print(
            f"  {mlabel:24s}: Null FPR(>=1)={100*row['null_fpr_any']:5.1f}% | "
            f"Null FPR(>=2)={100*row['null_fpr_multi']:5.1f}% | "
            f"Signal exact_k={100*row['signal_exact_k_rate']:5.1f}% | Mean F1={row['signal_mean_f1']:.3f}",
            flush=True,
        )

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "version": f"v{__version__}",
        "elapsed_seconds": elapsed,
        "summary": summary_rows,
        "null_per_regime": null_per_regime,
        "signal_per_regime": sig_per_regime,
    }
    (OUT_DIR / "sota_multi_regime_summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md = [
        f"# Multi-Regime SOTA Benchmark — `UNIVERSAL_LOG v{__version__}` vs `ruptures` (`PELT` / `Binseg` / `Window`)",
        "",
        f"- **Evaluated:** `160` null trajectories (`8` processes × `20`) + `80` multi-/single-regime signal trajectories (`4` regimes × `20`) in `{elapsed}s`",
        "",
        "| Method | Null FPR (`>= 1` break) | Null FPR (`>= 2` breaks) | Signal Exact-`k` Rate | Signal Mean F1 |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        md.append(
            f"| **{r['label']}** | `{r['null_fp_any']}/{r['null_n']}` (**{100*r['null_fpr_any']:.1f}%**) | "
            f"`{r['null_fp_multi']}/{r['null_n']}` (**{100*r['null_fpr_multi']:.1f}%**) | "
            f"**{100*r['signal_exact_k_rate']:.1f}%** | **{r['signal_mean_f1']:.3f}** |"
        )
    (OUT_DIR / "sota_multi_regime_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT_DIR / 'sota_multi_regime_report.md'} in {elapsed}s", flush=True)


if __name__ == "__main__":
    main()
