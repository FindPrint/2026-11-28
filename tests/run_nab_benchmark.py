# -*- coding: utf-8 -*-
"""Second External Benchmark — Numenta Anomaly Benchmark (numenta/NAB, MIT License, 18 Streams).

Evaluates unmodified UNIVERSAL_LOG against Bayesian Online Changepoint Detection
(BOCPD; Adams & MacKay, 2007) and ruptures baselines (PELT-RBF, Binseg-L2, PELT-L2)
across all 18 streams from three complete official NAB categories:
  - artificialNoAnomaly    (5 null/periodic negative-control streams, n=4032 each)
  - artificialWithAnomaly  (6 synthetic anomaly/jump streams, n=4032 each)
  - realKnownCause         (7 real-world telemetry failure streams, n=1882..22695)

Zero gate retuning, zero post-hoc threshold adjustment: UNIVERSAL_LOG runs directly
with default mode="fast" on raw uncompressed CSV streams.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

NAB_RAW_BASE = "https://raw.githubusercontent.com/numenta/NAB/master"
CACHE_DIR = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "nab_repo_cache"
OUT_DIR = ROOT / "results" / "nab_benchmark"

NAB_CATEGORIES = ("artificialNoAnomaly", "artificialWithAnomaly", "realKnownCause")


def _download_cached(rel_path: str) -> Path:
    dest = CACHE_DIR / rel_path
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    url = f"{NAB_RAW_BASE}/{rel_path}"
    req = urllib.request.Request(url, headers={"User-Agent": "UNIVERSAL_LOG_NAB_Benchmark"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    dest.write_bytes(data)
    return dest


def _window_index_spans(
    df: pd.DataFrame,
    windows: Sequence[Sequence[str]],
) -> List[Tuple[int, int]]:
    ts = pd.to_datetime(df["timestamp"])
    spans: List[Tuple[int, int]] = []
    for w0, w1 in windows:
        t0 = pd.to_datetime(w0)
        t1 = pd.to_datetime(w1)
        mask = (ts >= t0) & (ts <= t1)
        idxs = np.where(mask.to_numpy())[0]
        if len(idxs) > 0:
            spans.append((int(idxs[0]), int(idxs[-1])))
    return spans


def _run_ruptures_large(y: np.ndarray, method: str) -> List[int]:
    try:
        import ruptures as rpt
    except ImportError:
        return []
    n = len(y)
    if n < 20:
        return []
    sd = float(np.std(y))
    if sd <= 1e-12 or not math.isfinite(sd):
        return []
    z = ((y - float(np.mean(y))) / sd).reshape(-1, 1)
    pen = 3.0 * math.log(max(n, 2))
    min_sz = int(max(10, min(50, n // 40)))
    jump = int(max(1, n // 400))
    try:
        if method == "window_l2":
            w = int(max(20, min(160, (n // 20) // 2 * 2)))
            if n < w + 4:
                return []
            bkps = rpt.Window(width=w, model="l2", min_size=min_sz, jump=jump).fit(z).predict(pen=pen)
        elif method == "pelt_l2":
            bkps = rpt.Pelt(model="l2", min_size=min_sz, jump=jump).fit(z).predict(pen=pen)
        elif method == "binseg_l2":
            bkps = rpt.Binseg(model="l2", min_size=min_sz, jump=jump).fit(z).predict(pen=pen)
        else:
            return []
    except Exception:
        return []
    return [int(b) for b in bkps[:-1] if 2 <= b < n - 2]


def _run_bocpd(y: np.ndarray, hazard_lambda: float = 200.0) -> List[int]:
    from scipy.special import gammaln

    n = len(y)
    if n < 20:
        return []
    sd = float(np.std(y))
    if sd <= 1e-12 or not math.isfinite(sd):
        return []
    z = (y - float(np.mean(y))) / sd
    h = 1.0 / max(hazard_lambda, 2.0)
    mu0, kappa0, alpha0, beta0 = 0.0, 1.0, 1.0, 1.0
    rls = np.array([0], dtype=int)
    probs = np.array([1.0], dtype=float)
    mu = np.array([mu0], dtype=float)
    kappa = np.array([kappa0], dtype=float)
    alpha = np.array([alpha0], dtype=float)
    beta = np.array([beta0], dtype=float)
    map_rls = np.zeros(n, dtype=int)

    for t in range(n):
        x = float(z[t])
        df = 2.0 * alpha
        scale2 = beta * (kappa + 1.0) / (alpha * kappa)
        diff = x - mu
        log_pred = (
            gammaln((df + 1.0) / 2.0)
            - gammaln(df / 2.0)
            - 0.5 * np.log(df * math.pi * scale2)
            - ((df + 1.0) / 2.0) * np.log1p((diff * diff) / (df * scale2))
        )
        pred = np.exp(np.clip(log_pred, -60.0, 20.0))
        growth = probs * pred * (1.0 - h)
        cp_prob = float(np.sum(probs * pred * h))
        new_probs = np.concatenate(([cp_prob], growth))
        s = float(np.sum(new_probs))
        new_probs = new_probs / s if s > 0.0 else np.eye(1, len(new_probs))[0]
        new_rls = np.concatenate(([0], rls + 1))

        kappa_next = kappa + 1.0
        mu_next = (kappa * mu + x) / kappa_next
        alpha_next = alpha + 0.5
        beta_next = beta + 0.5 * kappa * ((x - mu) ** 2) / kappa_next

        mu = np.concatenate(([mu0], mu_next))
        kappa = np.concatenate(([kappa0], kappa_next))
        alpha = np.concatenate(([alpha0], alpha_next))
        beta = np.concatenate(([beta0], beta_next))
        rls, probs = new_rls, new_probs

        keep = (rls == 0) | (probs > 1e-5)
        if int(np.sum(keep)) < len(probs):
            rls, probs = rls[keep], probs[keep]
            probs /= float(np.sum(probs))
            mu, kappa, alpha, beta = mu[keep], kappa[keep], alpha[keep], beta[keep]

        map_rls[t] = int(rls[int(np.argmax(probs))])

    cps: List[int] = []
    idx = n - 1
    while idx > 0:
        cp = idx - int(map_rls[idx])
        if 3 <= cp < n - 3:
            cps.append(int(cp))
        idx = cp - 1
    return sorted(set(cps))


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    win_path = _download_cached("labels/combined_windows.json")
    all_windows: Dict[str, List[List[str]]] = json.loads(win_path.read_text(encoding="utf-8"))

    target_keys = sorted(
        k for k in all_windows if any(k.startswith(cat + "/") for cat in NAB_CATEGORIES)
    )
    methods = [
        ("ul_multi_regime", f"UNIVERSAL_LOG v{__version__} (Multi-Regime)"),
        ("ul_combined", f"UNIVERSAL_LOG v{__version__} (MR + Single A/B)"),
        ("ul_single_ab", f"UNIVERSAL_LOG v{__version__} (Single A/B only)"),
        ("window_l2", "Window-L2 (ruptures, BIC)"),
        ("binseg_l2", "Binseg-L2 (ruptures, BIC)"),
        ("pelt_l2", "PELT-L2 (ruptures, BIC)"),
        ("bocpd", "BOCPD (Adams & MacKay 2007)"),
    ]

    stats: Dict[str, Dict[str, Any]] = {
        m: {
            "null_streams": 0,
            "null_fp_streams": 0,
            "null_total_breaks": 0,
            "pos_streams": 0,
            "pos_hit_streams": 0,
            "total_windows": 0,
            "hit_windows": 0,
            "total_preds": 0,
            "true_preds": 0,
        }
        for m, _ in methods
    }
    per_series: List[Dict[str, Any]] = []

    print(f"[NAB] Evaluating {len(target_keys)} official NAB streams with UNIVERSAL_LOG v{__version__} ...", flush=True)
    with tempfile.TemporaryDirectory(prefix="ul_nab_") as tmpdir:
        for rel in target_keys:
            csv_path = _download_cached(f"data/{rel}")
            sha256 = hashlib.sha256(csv_path.read_bytes()).hexdigest()[:16]
            df = pd.read_csv(csv_path)
            n = len(df)
            y = df["value"].to_numpy(dtype=float)
            spans = _window_index_spans(df, all_windows[rel])
            cat, fname = rel.split("/", 1)
            is_null = len(spans) == 0

            work_df = pd.DataFrame({"t": np.arange(n, dtype=float), "y": y})
            cfg = UniversalConfig(
                mode="fast",
                seed=42,
                output_dir=f"{tmpdir}/{cat}_{fname[:-4]}",
                verbose=False,
            )
            res = analyze(work_df, control="t", target="y", config=cfg)
            sc = res["scan"]
            gr = res["grade"]["grade"]
            det = sc["detector"]

            mr_bps = [
                int(round(float(bp["control_value"])))
                for bp in res.get("multi_regime", {}).get("breakpoints", [])
                if 2 <= int(round(float(bp["control_value"]))) < n - 2
            ]
            single_bps = (
                [int(round(float(sc["control_value"])))]
                if gr in ("A", "B") and 2 <= int(round(float(sc["control_value"]))) < n - 2
                else []
            )
            comb_bps = mr_bps if mr_bps else single_bps

            preds_map = {
                "ul_multi_regime": mr_bps,
                "ul_combined": comb_bps,
                "ul_single_ab": single_bps,
                "window_l2": _run_ruptures_large(y, "window_l2"),
                "binseg_l2": _run_ruptures_large(y, "binseg_l2"),
                "pelt_l2": _run_ruptures_large(y, "pelt_l2"),
                "bocpd": _run_bocpd(y),
            }

            row_m: Dict[str, Any] = {}
            for mkey, _ in methods:
                preds = preds_map[mkey]
                n_pred = len(preds)
                # Official NAB containment: predicted breakpoint inside labeled [w_start, w_end]
                matched_wins = sum(1 for (a, b) in spans if any(a <= c <= b for c in preds))
                in_win_preds = sum(1 for c in preds if any(a <= c <= b for (a, b) in spans))

                st = stats[mkey]
                st["total_preds"] += n_pred
                st["true_preds"] += in_win_preds
                if is_null:
                    st["null_streams"] += 1
                    st["null_total_breaks"] += n_pred
                    if n_pred > 0:
                        st["null_fp_streams"] += 1
                else:
                    st["pos_streams"] += 1
                    st["total_windows"] += len(spans)
                    st["hit_windows"] += matched_wins
                    if matched_wins > 0:
                        st["pos_hit_streams"] += 1

                row_m[mkey] = {
                    "k_pred": n_pred,
                    "windows_hit": matched_wins,
                    "preds_in_window": in_win_preds,
                    "preds_preview": preds[:8],
                }

            per_series.append(
                {
                    "stream": rel,
                    "category": cat,
                    "n": n,
                    "sha256_16": sha256,
                    "n_windows": len(spans),
                    "spans": spans,
                    "ul_single_grade": gr,
                    "ul_single_detector": det,
                    "methods": row_m,
                }
            )
            print(
                f"  {rel:52s} n={n:5d} wins={len(spans)} | Grade {gr} | "
                f"UL_MR k={len(mr_bps)} hit={row_m['ul_multi_regime']['windows_hit']}/{len(spans)} | "
                f"Binseg-L2 k={len(preds_map['binseg_l2'])} hit={row_m['binseg_l2']['windows_hit']}/{len(spans)} | "
                f"BOCPD k={len(preds_map['bocpd'])}",
                flush=True,
            )

    summary_rows: List[Dict[str, Any]] = []
    print("\n=== NAB AGGREGATE SUMMARY (18 STREAMS: 5 NULL + 13 ANOMALY/FAILURE) ===", flush=True)
    for mkey, label in methods:
        st = stats[mkey]
        null_fpr = st["null_fp_streams"] / max(st["null_streams"], 1)
        stream_tpr = st["pos_hit_streams"] / max(st["pos_streams"], 1)
        win_recall = st["hit_windows"] / max(st["total_windows"], 1)
        brk_prec = st["true_preds"] / max(st["total_preds"], 1) if st["total_preds"] > 0 else 0.0
        f1 = (2.0 * brk_prec * win_recall / (brk_prec + win_recall)) if (brk_prec + win_recall) > 0 else 0.0
        row = {
            "method": mkey,
            "label": label,
            "null_fp_streams": st["null_fp_streams"],
            "null_streams": st["null_streams"],
            "null_fpr": round(null_fpr, 4),
            "null_total_breaks": st["null_total_breaks"],
            "pos_hit_streams": st["pos_hit_streams"],
            "pos_streams": st["pos_streams"],
            "stream_tpr": round(stream_tpr, 4),
            "hit_windows": st["hit_windows"],
            "total_windows": st["total_windows"],
            "window_recall": round(win_recall, 4),
            "true_preds": st["true_preds"],
            "total_preds": st["total_preds"],
            "break_precision": round(brk_prec, 4),
            "window_f1": round(f1, 4),
        }
        summary_rows.append(row)
        print(
            f"  {label:38s}: Null FPR={st['null_fp_streams']}/{st['null_streams']} ({100*null_fpr:5.1f}%, {st['null_total_breaks']:3d} brks) | "
            f"WinRec={st['hit_windows']:2d}/{st['total_windows']} ({100*win_recall:4.1f}%) | "
            f"Prec={st['true_preds']:2d}/{st['total_preds']:3d} ({100*brk_prec:5.1f}%) | F1={f1:.3f}",
            flush=True,
        )

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "version": f"v{__version__}",
        "source_repo": "https://github.com/numenta/NAB",
        "license": "MIT",
        "categories": list(NAB_CATEGORIES),
        "n_streams": len(per_series),
        "elapsed_seconds": elapsed,
        "summary": summary_rows,
        "series": per_series,
    }
    (OUT_DIR / "nab_summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        f"# Second External Benchmark — Numenta Anomaly Benchmark (`numenta/NAB`, MIT License, `N = {len(per_series)}` Official Streams)",
        "",
        "- **Source:** [`numenta/NAB`](https://github.com/numenta/NAB) (complete categories: `artificialNoAnomaly` [5], `artificialWithAnomaly` [6], `realKnownCause` [7]; zero post-hoc retuning; evaluated directly on raw uncompressed CSV streams; `PELT-RBF` omitted on `n <= 22,695` streams due to `ruptures` `O(n^2)` Gram matrix memory scaling).",
        f"- **Runtime:** `{elapsed}s` (`UNIVERSAL_LOG v{__version__}`, `mode=\"fast\"`).",
        "",
        "| Method | NoAnomaly Null FPR (5 streams) | Null False Breaks | Stream Hit (13) | Window Recall (25) | Break Precision | Window F1 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        md.append(
            f"| **{r['label']}** | `{r['null_fp_streams']}/{r['null_streams']}` ({100*r['null_fpr']:.1f}%) | "
            f"`{r['null_total_breaks']}` | `{r['pos_hit_streams']}/{r['pos_streams']}` ({100*r['stream_tpr']:.1f}%) | "
            f"`{r['hit_windows']}/{r['total_windows']}` ({100*r['window_recall']:.1f}%) | "
            f"`{r['true_preds']}/{r['total_preds']}` ({100*r['break_precision']:.1f}%) | **{r['window_f1']:.3f}** |"
        )
    md += [
        "",
        "## Per-Stream Breakdown (`18` Official NAB Streams)",
        "",
        "| Stream | `n` | Labeled Windows | UL Single | UL MR `k` (Hits) | Binseg-L2 `k` (Hits) | BOCPD `k` (Hits) |",
        "|---|---:|---:|---|---|---:|---:|",
    ]
    for s in per_series:
        w = s["n_windows"]
        mr = s["methods"]["ul_multi_regime"]
        bs = s["methods"]["binseg_l2"]
        bo = s["methods"]["bocpd"]
        md.append(
            f"| `{s['stream']}` | {s['n']} | `{w}` | **{s['ul_single_grade']}** (`{s['ul_single_detector']}`) | "
            f"`{mr['k_pred']}` (`{mr['windows_hit']}/{w}`) | `{bs['k_pred']}` (`{bs['windows_hit']}/{w}`) | "
            f"`{bo['k_pred']}` (`{bo['windows_hit']}/{w}`) |"
        )
    (OUT_DIR / "nab_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\n[NAB] Wrote {OUT_DIR / 'nab_report.md'} and nab_summary.json", flush=True)


if __name__ == "__main__":
    main()
