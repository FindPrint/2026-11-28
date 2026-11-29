# -*- coding: utf-8 -*-
"""Monte Carlo calibration of UNIVERSAL_LOG v7.7.0 falsified multi-regime detector.

Evaluates `detect_multi_regime()` across:
- 7 stochastic null regimes (N=30 each = 210 null trajectories, n=240)
- 1 smooth monotone ramp null (N=30, n=240)
- 4 structured multi-regime / single-regime signals (N=20 each = 80 trajectories, n=300):
  1) 2-break reversible boxcar (0 -> +3.0 -> 0)
  2) 2-break ascending staircase (0 -> +3.0 -> +6.0)
  3) 3-break alternating regimes (0 -> +3.0 -> 0 -> +3.0)
  4) 1-break single step (0 -> +3.0, verifying no over-segmentation!)

Usage:
    python tests/run_mc_multi_regime.py
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

import numpy as np

from universal_log import detect_multi_regime

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results" / "mc_multi_regime"


def wilson_ci95(k: int, n: int) -> Tuple[float, float]:
    if n <= 0:
        return 0.0, 0.0
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, center - half), min(1.0, center + half)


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


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t_start = time.perf_counter()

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

    signal_specs: List[Tuple[str, int, List[int], Callable[[np.random.Generator], np.ndarray]]] = [
        (
            "boxcar_2break_3sigma",
            2,
            [100, 200],
            lambda r: r.normal(0.0, 1.0, 300) + np.where((np.arange(300) >= 100) & (np.arange(300) < 200), 3.0, 0.0),
        ),
        (
            "staircase_2break_3sigma",
            2,
            [100, 200],
            lambda r: r.normal(0.0, 1.0, 300) + np.where(np.arange(300) >= 100, 3.0, 0.0) + np.where(np.arange(300) >= 200, 3.0, 0.0),
        ),
        (
            "alternating_3break_3sigma",
            3,
            [75, 150, 225],
            lambda r: r.normal(0.0, 1.0, 300) + np.where(((np.arange(300) >= 75) & (np.arange(300) < 150)) | (np.arange(300) >= 225), 3.0, 0.0),
        ),
        (
            "single_step_1break_3sigma",
            1,
            [150],
            lambda r: r.normal(0.0, 1.0, 300) + np.where(np.arange(300) >= 150, 3.0, 0.0),
        ),
    ]

    n_null_rep = 30
    n_sig_rep = 20
    null_summary: List[Dict[str, Any]] = []
    tot_null_fp_any = 0
    tot_null_fp_multi = 0
    tot_null_n = 0

    print("=== NULL CALIBRATION (8 null regimes x 30 = 240 trajectories) ===", flush=True)
    for s_idx, (name, gen_fn) in enumerate(null_specs):
        fp_any = 0
        fp_multi = 0
        x = np.arange(240, dtype=float)
        for rep in range(n_null_rep):
            rng = np.random.default_rng(10000 + s_idx * 100 + rep)
            y = gen_fn(rng)
            mr = detect_multi_regime(x, y, seed=42 + rep)
            nb = int(mr["n_breaks"])
            if nb >= 1:
                fp_any += 1
            if nb >= 2:
                fp_multi += 1
        lo_a, hi_a = wilson_ci95(fp_any, n_null_rep)
        lo_m, hi_m = wilson_ci95(fp_multi, n_null_rep)
        row = {
            "regime": name,
            "n_runs": n_null_rep,
            "fp_any_break": fp_any,
            "fpr_any_break": fp_any / n_null_rep,
            "ci95_any": [round(lo_a, 4), round(hi_a, 4)],
            "fp_multi_break": fp_multi,
            "fpr_multi_break": fp_multi / n_null_rep,
            "ci95_multi": [round(lo_m, 4), round(hi_m, 4)],
        }
        null_summary.append(row)
        tot_null_fp_any += fp_any
        tot_null_fp_multi += fp_multi
        tot_null_n += n_null_rep
        print(
            f"  {name:22s}: FPR(>=1 break)={fp_any:2d}/{n_null_rep} ({100*fp_any/n_null_rep:4.1f}%) | "
            f"FPR(>=2 breaks)={fp_multi:2d}/{n_null_rep} ({100*fp_multi/n_null_rep:4.1f}%)",
            flush=True,
        )

    agg_any_ci = wilson_ci95(tot_null_fp_any, tot_null_n)
    agg_multi_ci = wilson_ci95(tot_null_fp_multi, tot_null_n)
    print(
        f"  AGGREGATE ({tot_null_n} null runs): FPR(>=1)={tot_null_fp_any}/{tot_null_n} ({100*tot_null_fp_any/tot_null_n:.1f}%, CI [{100*agg_any_ci[0]:.1f}%, {100*agg_any_ci[1]:.1f}%]) | "
        f"FPR(>=2)={tot_null_fp_multi}/{tot_null_n} ({100*tot_null_fp_multi/tot_null_n:.1f}%)",
        flush=True,
    )

    print("\n=== SIGNAL POWER CALIBRATION (4 regimes x 20 = 80 trajectories) ===", flush=True)
    sig_summary: List[Dict[str, Any]] = []
    for s_idx, (name, true_k, true_pos, gen_fn) in enumerate(signal_specs):
        exact_k = 0
        at_least_2 = 0
        loc_errs: List[float] = []
        x = np.arange(300, dtype=float)
        for rep in range(n_sig_rep):
            rng = np.random.default_rng(20000 + s_idx * 100 + rep)
            y = gen_fn(rng)
            mr = detect_multi_regime(x, y, seed=42 + rep)
            nb = int(mr["n_breaks"])
            if nb == true_k:
                exact_k += 1
            if nb >= 2:
                at_least_2 += 1
            if nb > 0:
                det_pos = [bp["idx"] for bp in mr["breakpoints"]]
                # Mean nearest-neighbor normalized error for each true break
                err = float(np.mean([min(abs(tp - dp) for dp in det_pos) / 300.0 for tp in true_pos]))
                loc_errs.append(err)
        row = {
            "regime": name,
            "true_breaks": true_k,
            "n_runs": n_sig_rep,
            "exact_k_hits": exact_k,
            "exact_k_rate": exact_k / n_sig_rep,
            "multi_confirmed_hits": at_least_2,
            "multi_confirmed_rate": at_least_2 / n_sig_rep,
            "median_loc_error": round(float(np.median(loc_errs)), 4) if loc_errs else None,
        }
        sig_summary.append(row)
        print(
            f"  {name:26s} (true k={true_k}): exact_k={exact_k:2d}/{n_sig_rep} ({100*exact_k/n_sig_rep:5.1f}%) | "
            f"multi(>=2)={at_least_2:2d}/{n_sig_rep} ({100*at_least_2/n_sig_rep:5.1f}%) | med_err={row['median_loc_error']}",
            flush=True,
        )

    elapsed = round(time.perf_counter() - t_start, 2)
    payload = {
        "version": "v7.7.0",
        "elapsed_seconds": elapsed,
        "total_runs": tot_null_n + len(signal_specs) * n_sig_rep,
        "aggregate_null": {
            "total_null_runs": tot_null_n,
            "fp_any_break": tot_null_fp_any,
            "fpr_any_break": tot_null_fp_any / tot_null_n,
            "ci95_any": [round(agg_any_ci[0], 4), round(agg_any_ci[1], 4)],
            "fp_multi_break": tot_null_fp_multi,
            "fpr_multi_break": tot_null_fp_multi / tot_null_n,
            "ci95_multi": [round(agg_multi_ci[0], 4), round(agg_multi_ci[1], 4)],
        },
        "null_regimes": null_summary,
        "signal_regimes": sig_summary,
    }
    (OUT_DIR / "mc_multi_regime_summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md = [
        "# Monte Carlo Calibration — `UNIVERSAL_LOG v7.7.0` Falsified Multi-Regime Detector",
        "",
        f"- **Total trajectories:** `{payload['total_runs']}` (`240` null + `80` signal) in `{elapsed}s`",
        f"- **Aggregate Null FPR (`>= 1` break):** **`{tot_null_fp_any}/{tot_null_n}` (`{100*tot_null_fp_any/tot_null_n:.1f}%`, 95% CI `[{100*agg_any_ci[0]:.1f}%, {100*agg_any_ci[1]:.1f}%]`)**",
        f"- **Aggregate Null FPR (`>= 2` breaks / `multi_regime_confirmed`):** **`{tot_null_fp_multi}/{tot_null_n}` (`{100*tot_null_fp_multi/tot_null_n:.1f}%`, 95% CI `[{100*agg_multi_ci[0]:.1f}%, {100*agg_multi_ci[1]:.1f}%]`)**",
        "",
        "## Null Regimes (`N = 30` each, `n = 240`)",
        "",
        "| Null Regime | FPR (`>= 1` break) | Wilson 95% CI | FPR (`>= 2` breaks) |",
        "|---|---:|---|---:|",
    ]
    for r in null_summary:
        md.append(
            f"| `{r['regime']}` | `{r['fp_any_break']}/{r['n_runs']}` (**{100*r['fpr_any_break']:.1f}%**) | "
            f"[{100*r['ci95_any'][0]:.1f}%, {100*r['ci95_any'][1]:.1f}%] | "
            f"`{r['fp_multi_break']}/{r['n_runs']}` (**{100*r['fpr_multi_break']:.1f}%**) |"
        )
    md.extend(
        [
            "",
            "## Multi-Regime & Single-Step Signal Power (`N = 20` each, `n = 300`)",
            "",
            "| Signal Regime | True $k$ | Exact $k$ Hit Rate | Multi-Regime (`>= 2`) Rate | Median Loc. Error |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for r in sig_summary:
        md.append(
            f"| `{r['regime']}` | `{r['true_breaks']}` | `{r['exact_k_hits']}/{r['n_runs']}` (**{100*r['exact_k_rate']:.1f}%**) | "
            f"`{r['multi_confirmed_hits']}/{r['n_runs']}` ({100*r['multi_confirmed_rate']:.1f}%) | `{r['median_loc_error']}` |"
        )
    (OUT_DIR / "mc_multi_regime_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT_DIR / 'mc_multi_regime_report.md'} in {elapsed}s", flush=True)


if __name__ == "__main__":
    main()
