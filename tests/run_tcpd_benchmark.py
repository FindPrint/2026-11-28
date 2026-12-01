# -*- coding: utf-8 -*-
"""External Human-Annotated Benchmark — Turing Change Point Dataset (TCPD, 32 Series).

Evaluates unmodified UNIVERSAL_LOG against Bayesian Online Changepoint Detection
(BOCPD; Adams & MacKay, 2007) and ruptures baselines (PELT-RBF, Window-L2, Binseg-L2,
PELT-L2) across the 32 official JSON datasets bundled in alan-turing-institute/TCPD
(van den Burg & Williams, 2020, arXiv:2003.06222), using the exact official F1-measure
(margin=5) and Covering metrics from TCPDBench.

Zero gate retuning, zero post-hoc adjustments: UNIVERSAL_LOG runs with default
mode="fast" directly on each raw series.
"""

from __future__ import annotations

import json
import math
import os
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

TCPD_ZIP_URL = "https://github.com/alan-turing-institute/TCPD/archive/refs/heads/master.zip"
CACHE_DIR = Path(os.environ.get("TEMP", tempfile.gettempdir())) / "tcpd_repo"
OUT_DIR = ROOT / "results" / "tcpd_benchmark"


# ---------------------------------------------------------------------------
# Exact official metrics from alan-turing-institute/TCPDBench metrics.py
# ---------------------------------------------------------------------------

def _true_positives(T: Iterable[int], X: Iterable[int], margin: int = 5) -> set[int]:
    X_set = set(X)
    TP: set[int] = set()
    for tau in T:
        close = [(abs(tau - x), x) for x in X_set if abs(tau - x) <= margin]
        close.sort()
        if not close:
            continue
        _, xstar = close[0]
        TP.add(tau)
        X_set.remove(xstar)
    return TP


def tcpd_f_measure(
    annotations: Dict[str, Sequence[int]],
    predictions: Iterable[int],
    margin: int = 5,
    alpha: float = 0.5,
) -> Tuple[float, float, float]:
    Tks = {k + 1: set(int(v) for v in annotations[uid]) for k, uid in enumerate(annotations)}
    for Tk in Tks.values():
        Tk.add(0)
    X = set(int(p) for p in predictions)
    X.add(0)
    Tstar: set[int] = set()
    for Tk in Tks.values():
        Tstar.update(Tk)
    K = len(Tks)
    P = len(_true_positives(Tstar, X, margin=margin)) / len(X)
    TPk = {k: _true_positives(Tks[k], X, margin=margin) for k in Tks}
    R = (1.0 / K) * sum(len(TPk[k]) / len(Tks[k]) for k in Tks)
    F = P * R / (alpha * R + (1.0 - alpha) * P) if (P > 0 or R > 0) else 0.0
    return float(F), float(P), float(R)


def _overlap(A: set[int], B: set[int]) -> float:
    return len(A.intersection(B)) / len(A.union(B))


def _partition_from_cps(locations: Iterable[int], n_obs: int) -> List[set[int]]:
    partition: List[set[int]] = []
    current: set[int] = set()
    all_cps = iter(sorted(set(int(x) for x in locations)))
    cp = next(all_cps, None)
    for i in range(n_obs):
        if i == cp:
            if current:
                partition.append(current)
            current = set()
            cp = next(all_cps, None)
        current.add(i)
    partition.append(current)
    return partition


def _cover_single(S: List[set[int]], Sprime: List[set[int]]) -> float:
    T = sum(len(x) for x in Sprime)
    C = 0.0
    for R in S:
        C += len(R) * max(_overlap(R, Rprime) for Rprime in Sprime)
    return C / T


def tcpd_covering(annotations: Dict[str, Sequence[int]], predictions: Iterable[int], n_obs: int) -> float:
    Ak = {k + 1: _partition_from_cps(annotations[uid], n_obs) for k, uid in enumerate(annotations)}
    pX = _partition_from_cps(predictions, n_obs)
    Cs = [_cover_single(Ak[k], pX) for k in Ak]
    return float(sum(Cs) / len(Cs))


# ---------------------------------------------------------------------------
# Dataset loading & baseline runners
# ---------------------------------------------------------------------------

def ensure_tcpd_repo() -> Path:
    if CACHE_DIR.exists():
        matches = list(CACHE_DIR.glob("TCPD-*"))
        if matches and (matches[0] / "annotations.json").exists():
            return matches[0]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = CACHE_DIR / "tcpd.zip"
    if not zip_path.exists():
        print(f"[TCPD] Downloading {TCPD_ZIP_URL} ...", flush=True)
        urllib.request.urlretrieve(TCPD_ZIP_URL, zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(CACHE_DIR)
    matches = sorted(CACHE_DIR.glob("TCPD-*"))
    if not matches:
        raise RuntimeError(f"TCPD extraction failed in {CACHE_DIR}")
    return matches[0]


def _run_ruptures(mat: np.ndarray, kept_idx: np.ndarray, method: str) -> List[int]:
    try:
        import ruptures as rpt
    except ImportError:
        return []
    n_clean, d = mat.shape
    if n_clean < 12:
        return []
    z = np.empty_like(mat, dtype=float)
    for col in range(d):
        v = mat[:, col]
        sd = float(np.std(v))
        z[:, col] = (v - float(np.mean(v))) / sd if sd > 1e-12 else 0.0
    pen = 3.0 * d * math.log(max(n_clean, 2))
    min_sz = int(max(3, min(15, n_clean // 8)))
    try:
        if method == "pelt_rbf":
            bkps = rpt.Pelt(model="rbf", min_size=min_sz).fit(z).predict(pen=pen)
        elif method == "pelt_l2":
            bkps = rpt.Pelt(model="l2", min_size=min_sz).fit(z).predict(pen=pen)
        elif method == "binseg_l2":
            bkps = rpt.Binseg(model="l2", min_size=min_sz).fit(z).predict(pen=pen)
        elif method == "window_l2":
            w = int(max(6, min(40, max(6, (n_clean // 4) // 2 * 2))))
            if n_clean < w + 2:
                return []
            bkps = rpt.Window(width=w, model="l2", min_size=min_sz).fit(z).predict(pen=pen)
        else:
            return []
    except Exception:
        return []
    return [int(kept_idx[b]) for b in bkps[:-1] if 1 <= b < n_clean]


def run_bocpd_adams_mackay(
    mat: np.ndarray,
    kept_idx: np.ndarray,
    hazard_lambda: float = 100.0,
    kappa0: float = 1.0,
    alpha0: float = 1.0,
    beta0: float = 1.0,
    prune_eps: float = 1e-6,
) -> List[int]:
    """Adams & MacKay (2007) exact conjugate Normal-Inverse-Gamma BOCPD with MAP backtracking."""
    from scipy.special import gammaln

    n_clean, d = mat.shape
    if n_clean < 12:
        return []
    z = np.empty_like(mat, dtype=float)
    for col in range(d):
        v = mat[:, col]
        sd = float(np.std(v))
        z[:, col] = (v - float(np.mean(v))) / sd if sd > 1e-12 else 0.0

    h = 1.0 / max(hazard_lambda, 2.0)
    mu0 = 0.0
    rls = np.array([0], dtype=int)
    probs = np.array([1.0], dtype=float)
    mu = np.full((1, d), mu0, dtype=float)
    kappa = np.full((1, d), kappa0, dtype=float)
    alpha = np.full((1, d), alpha0, dtype=float)
    beta = np.full((1, d), beta0, dtype=float)
    map_rls = np.zeros(n_clean, dtype=int)

    for t in range(n_clean):
        x = z[t]
        df = 2.0 * alpha
        scale2 = beta * (kappa + 1.0) / (alpha * kappa)
        diff = x[None, :] - mu
        log_pred = (
            gammaln((df + 1.0) / 2.0)
            - gammaln(df / 2.0)
            - 0.5 * np.log(df * math.pi * scale2)
            - ((df + 1.0) / 2.0) * np.log1p((diff * diff) / (df * scale2))
        )
        pred = np.exp(np.clip(np.sum(log_pred, axis=1), -60.0, 20.0))
        growth = probs * pred * (1.0 - h)
        cp_prob = float(np.sum(probs * pred * h))
        new_probs = np.concatenate(([cp_prob], growth))
        s = float(np.sum(new_probs))
        new_probs = new_probs / s if s > 0.0 else np.eye(1, len(new_probs))[0]
        new_rls = np.concatenate(([0], rls + 1))

        kappa_next = kappa + 1.0
        mu_next = (kappa * mu + x[None, :]) / kappa_next
        alpha_next = alpha + 0.5
        beta_next = beta + 0.5 * kappa * ((x[None, :] - mu) ** 2) / kappa_next

        mu = np.vstack((np.full((1, d), mu0), mu_next))
        kappa = np.vstack((np.full((1, d), kappa0), kappa_next))
        alpha = np.vstack((np.full((1, d), alpha0), alpha_next))
        beta = np.vstack((np.full((1, d), beta0), beta_next))
        rls, probs = new_rls, new_probs

        keep = (rls == 0) | (probs > prune_eps)
        if int(np.sum(keep)) < len(probs):
            rls, probs = rls[keep], probs[keep]
            probs /= float(np.sum(probs))
            mu, kappa, alpha, beta = mu[keep], kappa[keep], alpha[keep], beta[keep]

        map_rls[t] = int(rls[int(np.argmax(probs))])

    cps: List[int] = []
    idx = n_clean - 1
    while idx > 0:
        cp = idx - int(map_rls[idx])
        if 3 <= cp < n_clean - 3:
            cps.append(int(kept_idx[cp]))
        idx = cp - 1
    return sorted(set(cps))


def _clean_series_df(d: Dict[str, Any]) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    n_obs = int(d["n_obs"])
    t_arr = np.arange(n_obs, dtype=float)
    cols: Dict[str, Any] = {"t": t_arr}
    mat_list: List[np.ndarray] = []
    target_names: List[str] = []
    for k, s in enumerate(d["series"]):
        arr = np.array([float(v) if v is not None else float("nan") for v in s["raw"]], dtype=float)
        cname = "y" if len(d["series"]) == 1 else f"c{k + 1}"
        cols[cname] = arr
        mat_list.append(arr)
        target_names.append(cname)
    df = pd.DataFrame(cols)
    mat_raw = np.column_stack(mat_list)
    good = np.all(np.isfinite(mat_raw), axis=1)
    kept_idx = np.where(good)[0]
    mat_clean = mat_raw[good]
    return df, kept_idx, mat_clean


def main() -> None:
    t0 = time.perf_counter()
    tcpd_root = ensure_tcpd_repo()
    ann_all = json.loads((tcpd_root / "annotations.json").read_text(encoding="utf-8"))
    json_paths = sorted((tcpd_root / "datasets").rglob("*.json"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    methods = [
        ("ul_multi_regime", f"UNIVERSAL_LOG v{__version__} (Multi-Regime)"),
        ("ul_combined", f"UNIVERSAL_LOG v{__version__} (MR + Single A/B)"),
        ("ul_single_ab", f"UNIVERSAL_LOG v{__version__} (Single A/B only)"),
        ("pelt_rbf", "PELT-RBF (ruptures, BIC)"),
        ("window_l2", "Window-L2 (ruptures, BIC)"),
        ("binseg_l2", "Binseg-L2 (ruptures, BIC)"),
        ("pelt_l2", "PELT-L2 (ruptures, BIC)"),
        ("bocpd", "BOCPD (Adams & MacKay 2007)"),
    ]

    per_series: List[Dict[str, Any]] = []
    agg: Dict[str, Dict[str, List[float]]] = {
        m: {"f1_all": [], "cov_all": [], "p_all": [], "r_all": [], "f1_ge30": [], "cov_ge30": [], "n_pred": []}
        for m, _ in methods
    }
    unanimous_zero_fps: Dict[str, int] = {m: 0 for m, _ in methods}

    print(f"[TCPD] Evaluating {len(json_paths)} bundled series with UNIVERSAL_LOG v{__version__} ...", flush=True)
    with tempfile.TemporaryDirectory(prefix="ul_tcpd_") as tmpdir:
        for jp in json_paths:
            d = json.loads(jp.read_text(encoding="utf-8"))
            name = str(d["name"])
            n_obs = int(d["n_obs"])
            n_dim = int(d["n_dim"])
            ann = ann_all[name]
            df, kept_idx, mat_clean = _clean_series_df(d)
            target_col = "y" if n_dim == 1 else "c1"

            cfg = UniversalConfig(mode="fast", seed=42, output_dir=f"{tmpdir}/{name}", verbose=False)
            res = analyze(df, control="t", target=target_col, config=cfg)
            sc = res["scan"]
            gr = res["grade"]["grade"]
            det = sc["detector"]

            mr_bps = [
                int(round(float(bp["control_value"])))
                for bp in res.get("multi_regime", {}).get("breakpoints", [])
                if 1 <= int(round(float(bp["control_value"]))) < n_obs
            ]
            single_bps = (
                [int(round(float(sc["control_value"])))]
                if gr in ("A", "B") and 1 <= int(round(float(sc["control_value"]))) < n_obs
                else []
            )
            comb_bps = mr_bps if mr_bps else single_bps

            preds_map = {
                "ul_multi_regime": mr_bps,
                "ul_combined": comb_bps,
                "ul_single_ab": single_bps,
                "pelt_rbf": _run_ruptures(mat_clean, kept_idx, "pelt_rbf"),
                "window_l2": _run_ruptures(mat_clean, kept_idx, "window_l2"),
                "binseg_l2": _run_ruptures(mat_clean, kept_idx, "binseg_l2"),
                "pelt_l2": _run_ruptures(mat_clean, kept_idx, "pelt_l2"),
                "bocpd": run_bocpd_adams_mackay(mat_clean, kept_idx),
            }

            is_unanimous_zero = all(len(v) == 0 for v in ann.values())
            human_mean_k = sum(len(v) for v in ann.values()) / max(len(ann), 1)
            row_scores: Dict[str, Any] = {}
            for mkey, _ in methods:
                pr = sorted(set(x for x in preds_map[mkey] if 1 <= x < n_obs))
                f1, prec, rec = tcpd_f_measure(ann, pr, margin=5)
                cov = tcpd_covering(ann, pr, n_obs)
                agg[mkey]["f1_all"].append(f1)
                agg[mkey]["p_all"].append(prec)
                agg[mkey]["r_all"].append(rec)
                agg[mkey]["cov_all"].append(cov)
                agg[mkey]["n_pred"].append(len(pr))
                if n_obs >= 30:
                    agg[mkey]["f1_ge30"].append(f1)
                    agg[mkey]["cov_ge30"].append(cov)
                if is_unanimous_zero and len(pr) > 0:
                    unanimous_zero_fps[mkey] += 1
                row_scores[mkey] = {
                    "preds": pr,
                    "f1": round(f1, 4),
                    "precision": round(prec, 4),
                    "recall": round(rec, 4),
                    "covering": round(cov, 4),
                }

            per_series.append({
                "name": name,
                "n_obs": n_obs,
                "n_dim": n_dim,
                "unanimous_zero": is_unanimous_zero,
                "human_mean_breaks": round(human_mean_k, 2),
                "ul_single_grade": gr,
                "ul_single_detector": det,
                "scores": row_scores,
            })
            print(
                f"  {name:20s} (n={n_obs:3d}, dim={n_dim}) | Grade {gr} ({det:16s}) | "
                f"UL_MR F1={row_scores['ul_multi_regime']['f1']:.3f} Cov={row_scores['ul_multi_regime']['covering']:.3f} k={len(mr_bps)} | "
                f"PELT-RBF F1={row_scores['pelt_rbf']['f1']:.3f} Cov={row_scores['pelt_rbf']['covering']:.3f} k={len(preds_map['pelt_rbf'])}",
                flush=True,
            )

    summary_rows: List[Dict[str, Any]] = []
    print("\n=== TCPD AGGREGATE SUMMARY (32 SERIES) ===", flush=True)
    for mkey, label in methods:
        a = agg[mkey]
        row = {
            "method": mkey,
            "label": label,
            "mean_f1_all32": round(float(np.mean(a["f1_all"])), 4),
            "mean_precision_all32": round(float(np.mean(a["p_all"])), 4),
            "mean_recall_all32": round(float(np.mean(a["r_all"])), 4),
            "mean_covering_all32": round(float(np.mean(a["cov_all"])), 4),
            "mean_f1_n_ge30_29": round(float(np.mean(a["f1_ge30"])), 4),
            "mean_covering_n_ge30_29": round(float(np.mean(a["cov_ge30"])), 4),
            "mean_k_predicted": round(float(np.mean(a["n_pred"])), 2),
            "zero_change_fp_of_2": unanimous_zero_fps[mkey],
        }
        summary_rows.append(row)
        print(
            f"  {label:38s}: F1={row['mean_f1_all32']:.3f} (P={row['mean_precision_all32']:.3f}, R={row['mean_recall_all32']:.3f}) | "
            f"Cov={row['mean_covering_all32']:.3f} | zero-FP={row['zero_change_fp_of_2']}/2 | mean_k={row['mean_k_predicted']:.2f}",
            flush=True,
        )

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "version": f"v{__version__}",
        "source_repo": "https://github.com/alan-turing-institute/TCPD",
        "metrics_reference": "van den Burg & Williams (2020), arXiv:2003.06222 (TCPDBench metrics.py, margin=5)",
        "n_series": len(per_series),
        "elapsed_seconds": elapsed,
        "summary": summary_rows,
        "series": per_series,
    }
    (OUT_DIR / "tcpd_summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        f"# External Benchmark — Alan Turing Institute TCPD (`UNIVERSAL_LOG v{__version__}` vs `ruptures`, `N = {len(per_series)}` Human-Annotated Real Series)",
        "",
        "- **Source:** [`alan-turing-institute/TCPD`](https://github.com/alan-turing-institute/TCPD) (`32` in-repo JSON datasets: `31` univariate + `run_log` multivariate, `5` human annotators per series; metrics per `van den Burg & Williams 2020`, `margin = 5`, zero post-hoc tuning).",
        f"- **Runtime:** `{elapsed}s` (`UNIVERSAL_LOG` run with default `mode=\"fast\"`).",
        "",
        "| Method | Mean F1 (all 32) | Mean Precision | Mean Recall | Mean Covering (all 32) | Mean F1 (`n >= 30`, 29) | Mean Covering (`n >= 30`, 29) | Zero-Change FP (`bank`, `qc5`) | Mean `k` pred |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in summary_rows:
        md.append(
            f"| **{r['label']}** | **{r['mean_f1_all32']:.3f}** | `{r['mean_precision_all32']:.3f}` | `{r['mean_recall_all32']:.3f}` | "
            f"**{r['mean_covering_all32']:.3f}** | `{r['mean_f1_n_ge30_29']:.3f}` | `{r['mean_covering_n_ge30_29']:.3f}` | "
            f"`{r['zero_change_fp_of_2']}/2` | `{r['mean_k_predicted']:.2f}` |"
        )
    md += [
        "",
        "## Per-Series Breakdown (`32` Bundled TCPD Series)",
        "",
        "| Series | `n` | Dim | Human Mean `k` | UL Single | UL MR `k` | UL MR F1 | UL MR Cov | PELT-RBF `k` | PELT-RBF F1 | PELT-RBF Cov |",
        "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for s in per_series:
        sc_mr = s["scores"]["ul_multi_regime"]
        sc_pr = s["scores"]["pelt_rbf"]
        md.append(
            f"| `{s['name']}` | {s['n_obs']} | {s['n_dim']} | `{s['human_mean_breaks']:.1f}` | "
            f"**{s['ul_single_grade']}** (`{s['ul_single_detector']}`) | `{len(sc_mr['preds'])}` | `{sc_mr['f1']:.3f}` | `{sc_mr['covering']:.3f}` | "
            f"`{len(sc_pr['preds'])}` | `{sc_pr['f1']:.3f}` | `{sc_pr['covering']:.3f}` |"
        )
    (OUT_DIR / "tcpd_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\n[TCPD] Wrote {OUT_DIR / 'tcpd_report.md'} and tcpd_summary.json", flush=True)


if __name__ == "__main__":
    main()
