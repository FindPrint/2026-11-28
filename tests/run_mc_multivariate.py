# -*- coding: utf-8 -*-
"""Monte Carlo calibration of UNIVERSAL_LOG v7.8.0 multivariate Cholesky surrogate null.

Compares naive joint-time i.i.d. permutation (`p_perm <= 0.05`) vs v7.8.0 falsified
Cholesky-coupled Marriott-Pope AR(1)/ARIMA(1,1,0) surrogate (`verdict == 'multivariate_break_confirmed'`)
across:
- 6 correlated multivariate null regimes (N=30 each = 180 null runs, n=240, K=3..4, r=0.70):
  white_noise_corr, ar1_0.50_corr, ar1_0.85_corr, ar1_0.95_corr, random_walk_corr, smooth_ramp_corr
- 3 multivariate true break signals (N=20 each = 60 signal runs, n=240):
  sync_3ch_step, partial_2of4_step, ar1_0.50_sync_step

Usage:
    python tests/run_mc_multivariate.py
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

import numpy as np

from universal_log import scan_multivariate_channels

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "results" / "mc_multivariate"


def wilson_ci95(k: int, n: int) -> Tuple[float, float]:
    if n <= 0:
        return 0.0, 0.0
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, center - half), min(1.0, center + half)


def _corr_innov(k: int, n: int, r: float, rng: np.random.Generator) -> np.ndarray:
    mat = np.full((k, k), r, dtype=float)
    np.fill_diagonal(mat, 1.0)
    chol = np.linalg.cholesky(mat)
    return chol @ rng.normal(0.0, 1.0, size=(k, n))


def _corr_ar1(k: int, n: int, phi: float, r: float, rng: np.random.Generator) -> Dict[str, np.ndarray]:
    e = _corr_innov(k, n, r, rng)
    out = np.zeros((k, n), dtype=float)
    out[:, 0] = e[:, 0] / math.sqrt(max(1.0 - phi * phi, 0.05))
    for t in range(1, n):
        out[:, t] = phi * out[:, t - 1] + e[:, t]
    return {f"ch{i}": out[i] for i in range(k)}


def _corr_rw(k: int, n: int, r: float, rng: np.random.Generator) -> Dict[str, np.ndarray]:
    e = _corr_innov(k, n, r, rng)
    out = np.cumsum(e, axis=1)
    return {f"ch{i}": out[i] for i in range(k)}


def _corr_ramp(k: int, n: int, r: float, rng: np.random.Generator) -> Dict[str, np.ndarray]:
    e = _corr_innov(k, n, r, rng) * 0.5
    t = np.arange(n, dtype=float)
    return {f"ch{i}": 0.05 * (1.0 + 0.2 * i) * t + e[i] for i in range(k)}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    n = 240
    x = np.arange(n, dtype=float)

    null_specs: List[Tuple[str, Callable[[np.random.Generator], Dict[str, np.ndarray]]]] = [
        ("white_corr_K3_r0.7", lambda r: _corr_ar1(3, n, 0.0, 0.70, r)),
        ("ar1_0.50_corr_K3", lambda r: _corr_ar1(3, n, 0.50, 0.70, r)),
        ("ar1_0.85_corr_K3", lambda r: _corr_ar1(3, n, 0.85, 0.70, r)),
        ("ar1_0.95_corr_K3", lambda r: _corr_ar1(3, n, 0.95, 0.70, r)),
        ("random_walk_corr_K3", lambda r: _corr_rw(3, n, 0.70, r)),
        ("smooth_ramp_corr_K3", lambda r: _corr_ramp(3, n, 0.70, r)),
    ]

    def _sync_step(rng: np.random.Generator) -> Dict[str, np.ndarray]:
        e = _corr_innov(3, n, 0.50, rng)
        step = np.where(x >= 120, 2.5, 0.0)
        return {f"ch{i}": e[i] + step for i in range(3)}

    def _partial_step(rng: np.random.Generator) -> Dict[str, np.ndarray]:
        e = _corr_innov(4, n, 0.40, rng)
        step = np.where(x >= 120, 3.0, 0.0)
        return {f"ch{i}": e[i] + (step if i < 2 else 0.0) for i in range(4)}

    def _ar1_step(rng: np.random.Generator) -> Dict[str, np.ndarray]:
        d = _corr_ar1(3, n, 0.50, 0.50, rng)
        step = np.where(x >= 120, 3.5, 0.0)
        return {k: v + step for k, v in d.items()}

    sig_specs: List[Tuple[str, Callable[[np.random.Generator], Dict[str, np.ndarray]]]] = [
        ("sync_3ch_step_2.5s", _sync_step),
        ("partial_2of4_step_3.0s", _partial_step),
        ("ar1_0.50_sync_step_3.5s", _ar1_step),
    ]

    n_null = 30
    n_sig = 20
    null_rows: List[Dict[str, Any]] = []
    tot_iid_fp, tot_v780_fp, tot_n = 0, 0, 0

    print("=== MULTIVARIATE NULL CALIBRATION (6 regimes x 30 = 180 runs) ===", flush=True)
    for si, (name, fn) in enumerate(null_specs):
        fp_iid, fp_v780 = 0, 0
        for rep in range(n_null):
            rng = np.random.default_rng(30000 + si * 100 + rep)
            fluxes = fn(rng)
            mv = scan_multivariate_channels(x, fluxes, window=40, n_perm=150, n_surrogates=200, seed=42 + rep)
            if mv.get("p_permutation_scan_corrected", 1.0) <= 0.05:
                fp_iid += 1
            if mv.get("verdict") == "multivariate_break_confirmed":
                fp_v780 += 1
        lo, hi = wilson_ci95(fp_v780, n_null)
        null_rows.append(
            {
                "regime": name,
                "n_runs": n_null,
                "iid_perm_fp": fp_iid,
                "iid_perm_fpr": fp_iid / n_null,
                "v780_fp": fp_v780,
                "v780_fpr": fp_v780 / n_null,
                "v780_ci95": [round(lo, 4), round(hi, 4)],
            }
        )
        tot_iid_fp += fp_iid
        tot_v780_fp += fp_v780
        tot_n += n_null
        print(
            f"  {name:24s}: i.i.d. perm FPR={fp_iid:2d}/{n_null} ({100*fp_iid/n_null:5.1f}%) -> "
            f"v7.8.0 Cholesky surr FPR={fp_v780:2d}/{n_null} ({100*fp_v780/n_null:4.1f}%)",
            flush=True,
        )

    agg_ci = wilson_ci95(tot_v780_fp, tot_n)
    print(
        f"  AGGREGATE ({tot_n} null runs): i.i.d. perm={tot_iid_fp}/{tot_n} ({100*tot_iid_fp/tot_n:.1f}%) -> "
        f"v7.8.0={tot_v780_fp}/{tot_n} ({100*tot_v780_fp/tot_n:.1f}%, CI [{100*agg_ci[0]:.1f}%, {100*agg_ci[1]:.1f}%])",
        flush=True,
    )

    print("\n=== MULTIVARIATE SIGNAL POWER (3 regimes x 20 = 60 runs) ===", flush=True)
    sig_rows: List[Dict[str, Any]] = []
    for si, (name, fn) in enumerate(sig_specs):
        tp = 0
        errs: List[float] = []
        for rep in range(n_sig):
            rng = np.random.default_rng(40000 + si * 100 + rep)
            fluxes = fn(rng)
            mv = scan_multivariate_channels(x, fluxes, window=40, n_perm=150, n_surrogates=200, seed=42 + rep)
            if mv.get("verdict") == "multivariate_break_confirmed":
                tp += 1
                errs.append(abs(float(mv["idx"]) - 120.0) / n)
        sig_rows.append(
            {
                "regime": name,
                "n_runs": n_sig,
                "tp": tp,
                "tpr": tp / n_sig,
                "median_loc_error": round(float(np.median(errs)), 4) if errs else None,
            }
        )
        print(f"  {name:24s}: TPR={tp:2d}/{n_sig} ({100*tp/n_sig:5.1f}%) | med_err={sig_rows[-1]['median_loc_error']}", flush=True)

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "version": "v7.8.0",
        "elapsed_seconds": elapsed,
        "total_runs": tot_n + len(sig_specs) * n_sig,
        "aggregate_null": {
            "total_null_runs": tot_n,
            "iid_perm_fp": tot_iid_fp,
            "iid_perm_fpr": tot_iid_fp / tot_n,
            "v780_fp": tot_v780_fp,
            "v780_fpr": tot_v780_fp / tot_n,
            "v780_ci95": [round(agg_ci[0], 4), round(agg_ci[1], 4)],
        },
        "null_regimes": null_rows,
        "signal_regimes": sig_rows,
    }
    (OUT_DIR / "mc_multivariate_summary.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md = [
        "# Multivariate Monte Carlo Calibration — `UNIVERSAL_LOG v7.8.0` Cholesky-Coupled Surrogate",
        "",
        f"- **Total trajectories:** `{payload['total_runs']}` (`180` correlated nulls + `60` multivariate break signals) in `{elapsed}s`",
        f"- **Aggregate Null FPR:** Legacy i.i.d. permutation = **`{tot_iid_fp}/{tot_n}` (`{100*tot_iid_fp/tot_n:.1f}%`)** → `v7.8.0` Cholesky-coupled surrogate = **`{tot_v780_fp}/{tot_n}` (`{100*tot_v780_fp/tot_n:.1f}%`, 95% CI `[{100*agg_ci[0]:.1f}%, {100*agg_ci[1]:.1f}%]`)**",
        "",
        "| Correlated Null Regime (`K=3, r=0.70`) | Legacy i.i.d. Perm FPR | `v7.8.0` Cholesky Surrogate FPR | Wilson 95% CI |",
        "|---|---:|---:|---|",
    ]
    for r in null_rows:
        md.append(
            f"| `{r['regime']}` | `{r['iid_perm_fp']}/{r['n_runs']}` ({100*r['iid_perm_fpr']:.1f}%) | "
            f"`{r['v780_fp']}/{r['n_runs']}` (**{100*r['v780_fpr']:.1f}%**) | [{100*r['v780_ci95'][0]:.1f}%, {100*r['v780_ci95'][1]:.1f}%] |"
        )
    md.extend(["", "## Multivariate Signal Power (`N = 20` each)", "", "| Signal Regime | `v7.8.0` TPR | Median Loc. Error |", "|---|---:|---:|"])
    for r in sig_rows:
        md.append(f"| `{r['regime']}` | `{r['tp']}/{r['n_runs']}` (**{100*r['tpr']:.1f}%**) | `{r['median_loc_error']}` |")
    (OUT_DIR / "mc_multivariate_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nWrote {OUT_DIR / 'mc_multivariate_report.md'} in {elapsed}s", flush=True)


if __name__ == "__main__":
    main()
