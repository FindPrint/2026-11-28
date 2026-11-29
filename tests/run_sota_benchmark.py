# -*- coding: utf-8 -*-
"""External State-of-the-Art Change-Point Benchmark vs UNIVERSAL_LOG v7.5.0.

Evaluates the frozen v7.4.0 core (ZERO modifications to routing gates or thresholds)
side-by-side against standard textbook change-point detectors:
  1. UNIVERSAL_LOG v7.5.0 (Grade A/B positive call; full A/B/C/D reported)
  2. ruptures PELT (L2, BIC penalty 2*Var(y)*log(n))
  3. ruptures PELT (RBF kernel, penalty 3*log(n))
  4. Pettitt non-parametric rank test (p <= 0.05)
  5. CUSUM Brownian-bridge test (|S| > 1.358, alpha = 0.05)
  6. Andrews Sup-F / Bai-Perron single mean-break test (Sup-F > 8.85, 15% trim, alpha = 0.05)

Corpus: 10 negative controls (i.i.d. noise, AR(1), random walk, yeast, cortical BOLD,
hourly/daily atmospheric pressure & temperature) + 10 known transitions (synthetic steps,
slope break, Nile, GPU SGEMM, Arctic sea ice, high-res 2D Ising L=24, Kuramoto, Logistic).

Usage:
    python tests/run_sota_benchmark.py
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

try:
    import ruptures as rpt
except ImportError:
    rpt = None


# ---------------------------------------------------------------------------
# High-resolution deterministic physical transition generators
# ---------------------------------------------------------------------------
def generate_ising_2d_highres(
    L: int = 24,
    n_temps: int = 100,
    n_equil: int = 300,
    n_measure: int = 300,
    seed: int = 42,
) -> pd.DataFrame:
    """Vectorized checkerboard Metropolis 2D Ising model across Tc ~= 2.2692."""
    rng = np.random.default_rng(seed)
    temps = np.linspace(1.50, 3.00, n_temps)
    spins = np.ones((L, L), dtype=np.int8)
    ii, jj = np.indices((L, L))
    mask_even = (ii + jj) % 2 == 0
    mask_odd = ~mask_even

    rows = []
    for step, T in enumerate(temps):
        beta = 1.0 / float(T)
        # Precompute Boltzmann table for dE in {-8, -4, 0, 4, 8}
        exp_m4 = math.exp(-4.0 * beta)
        exp_m8 = math.exp(-8.0 * beta)

        def _sweep() -> None:
            for mask in (mask_even, mask_odd):
                nb = (
                    np.roll(spins, 1, axis=0)
                    + np.roll(spins, -1, axis=0)
                    + np.roll(spins, 1, axis=1)
                    + np.roll(spins, -1, axis=1)
                )
                dE = 2 * spins * nb
                u = rng.random((L, L))
                acc = (dE <= 0) | ((dE == 4) & (u < exp_m4)) | ((dE == 8) & (u < exp_m8))
                spins[mask & acc] *= -1

        for _ in range(n_equil):
            _sweep()
        mags = np.empty(n_measure, dtype=float)
        enes = np.empty(n_measure, dtype=float)
        for k in range(n_measure):
            _sweep()
            mags[k] = abs(float(spins.sum())) / (L * L)
            nb_e = np.roll(spins, -1, axis=0) + np.roll(spins, -1, axis=1)
            enes[k] = -float(np.sum(spins * nb_e)) / (L * L)
        rows.append(
            {
                "Step": step,
                "Temperature": round(float(T), 5),
                "Magnetization": float(np.mean(mags)),
                "Energy": float(np.mean(enes)),
                "Susceptibility": float(L * L * np.var(mags) * beta),
            }
        )
    return pd.DataFrame(rows)


def generate_kuramoto_highres(n_couplings: int = 80, N: int = 120, seed: int = 42) -> pd.DataFrame:
    """Kuramoto synchronization transition (theoretical Kc = sqrt(8/pi) ~= 1.5958)."""
    rng = np.random.default_rng(seed)
    omega = rng.normal(0.0, 1.0, size=N)
    couplings = np.linspace(0.0, 3.5, n_couplings)
    dt = 0.05
    rows = []
    for step, K in enumerate(couplings):
        theta = rng.uniform(0.0, 2.0 * np.pi, size=N)
        r_vals = []
        for it in range(260):
            z = np.mean(np.exp(1j * theta))
            r_cur = float(np.abs(z))
            psi = float(np.angle(z))
            theta = theta + dt * (omega + K * r_cur * np.sin(psi - theta))
            if it >= 160:
                r_vals.append(r_cur)
        rows.append(
            {
                "Step": step,
                "Coupling": round(float(K), 5),
                "OrderParameter": float(np.mean(r_vals)),
                "OrderStd": float(np.std(r_vals)),
            }
        )
    return pd.DataFrame(rows)


def generate_logistic_highres(n_r: int = 120, seed: int = 42) -> pd.DataFrame:
    """Stochastic logistic map period-doubling cascade (r1 = 3.00, r_chaos ~= 3.57)."""
    rng = np.random.default_rng(seed)
    rs = np.linspace(2.60, 3.90, n_r)
    rows = []
    for step, r in enumerate(rs):
        x = 0.37
        xs = []
        for it in range(260):
            x = float(np.clip(r * x * (1.0 - x) + rng.normal(0.0, 0.002), 1e-6, 1.0 - 1e-6))
            if it >= 160:
                xs.append(x)
        arr = np.asarray(xs, dtype=float)
        rows.append(
            {
                "Step": step,
                "R": round(float(r), 5),
                "WindowMean": float(np.mean(arr)),
                "WindowVar": float(np.var(arr)),
            }
        )
    return pd.DataFrame(rows)


def generate_synthetic_negatives(seed: int = 42) -> Dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    n = 300
    t = np.arange(n, dtype=float)
    # Stationary AR(1) phi=0.85
    ar1 = np.zeros(n)
    for i in range(1, n):
        ar1[i] = 0.85 * ar1[i - 1] + rng.normal(0.0, 1.0)
    # Pure random walk
    rw = np.cumsum(rng.normal(0.0, 1.0, size=n))
    return {
        "syn_ar1_phi085": pd.DataFrame({"t": t, "y": ar1}),
        "syn_random_walk": pd.DataFrame({"t": t, "y": rw}),
    }


# ---------------------------------------------------------------------------
# Standard textbook SOTA change-point detectors
# ---------------------------------------------------------------------------
def run_pettitt(x: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
    """Pettitt (1979) non-parametric single change-point rank test."""
    n = len(y)
    # Vectorized U_t = 2 * sum_{i<=t} rank(y_i) - t*(n+1)
    from scipy.stats import rankdata

    ranks = rankdata(y)
    t_idx = np.arange(1, n, dtype=float)
    u = 2.0 * np.cumsum(ranks[:-1]) - t_idx * (n + 1.0)
    k_idx = int(np.argmax(np.abs(u)))
    K = float(np.abs(u[k_idx]))
    p_val = float(min(1.0, 2.0 * math.exp((-6.0 * K * K) / (n**3 + n**2))))
    return {"detected": p_val <= 0.05, "t0": float(x[k_idx + 1]), "stat": K, "p": p_val}


def run_cusum(x: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
    """Mean-shift CUSUM Brownian bridge test (alpha=0.05 critical value = 1.358)."""
    n = len(y)
    sd = float(np.std(y, ddof=1))
    if sd <= 1e-12:
        return {"detected": False, "t0": float("nan"), "stat": 0.0}
    cs = np.cumsum(y - np.mean(y)) / (sd * math.sqrt(n))
    idx = int(np.argmax(np.abs(cs[:-1])))
    stat = float(np.abs(cs[idx]))
    return {"detected": stat > 1.358, "t0": float(x[idx + 1]), "stat": stat}


def run_andrews_supf(x: np.ndarray, y: np.ndarray, trim: float = 0.15) -> Dict[str, Any]:
    """Andrews (1993) / Bai-Perron single mean-break Sup-F test (15% trim, cv_5% = 8.85)."""
    n = len(y)
    lo = max(3, int(math.floor(trim * n)))
    hi = min(n - 3, int(math.ceil((1.0 - trim) * n)))
    if hi <= lo:
        return {"detected": False, "t0": float("nan"), "stat": 0.0}
    rss0 = float(np.sum((y - np.mean(y)) ** 2))
    if rss0 <= 1e-12:
        return {"detected": False, "t0": float("nan"), "stat": 0.0}
    best_f = -1.0
    best_k = lo
    for k in range(lo, hi):
        rss1 = float(np.sum((y[:k] - np.mean(y[:k])) ** 2) + np.sum((y[k:] - np.mean(y[k:])) ** 2))
        denom = max(rss1 / max(n - 2, 1), 1e-12)
        f_stat = (rss0 - rss1) / denom
        if f_stat > best_f:
            best_f = f_stat
            best_k = k
    return {"detected": best_f > 8.85, "t0": float(x[best_k]), "stat": best_f}


def run_pelt(x: np.ndarray, y: np.ndarray, model: str = "l2") -> Dict[str, Any]:
    """ruptures PELT with standard BIC (L2) or 3*log(n) (RBF) penalty."""
    if rpt is None:
        return {"detected": None, "t0": float("nan"), "n_bkps": 0}
    n = len(y)
    sig = y.reshape(-1, 1)
    if model == "l2":
        pen = float(2.0 * max(float(np.var(y)), 1e-12) * math.log(max(n, 2)))
    else:
        pen = float(3.0 * math.log(max(n, 2)))
    min_sz = max(4, min(10, n // 10))
    algo = rpt.Pelt(model=model, min_size=min_sz, jump=1).fit(sig)
    bkps = [b for b in algo.predict(pen=pen) if b < n]
    if not bkps:
        return {"detected": False, "t0": float("nan"), "n_bkps": 0}
    # Pick change point with largest local mean shift for localization comparison
    best_b = bkps[0]
    if len(bkps) > 1:
        best_score = -1.0
        for b in bkps:
            w = max(4, min(min_sz * 2, b, n - b))
            sc = abs(float(np.mean(y[b : b + w]) - np.mean(y[b - w : b])))
            if sc > best_score:
                best_score = sc
                best_b = b
    return {"detected": True, "t0": float(x[best_b]), "n_bkps": len(bkps)}


def main() -> None:
    out_dir = ROOT / "results" / "sota_benchmark"
    phys_dir = out_dir / "physics_series"
    phys_dir.mkdir(parents=True, exist_ok=True)

    # Generate high-res physical series and synthetic negatives
    ising_df = generate_ising_2d_highres(L=24, n_temps=100, n_equil=300, n_measure=300, seed=42)
    kuramoto_df = generate_kuramoto_highres(n_couplings=80, N=120, seed=42)
    logistic_df = generate_logistic_highres(n_r=120, seed=42)
    syn_negs = generate_synthetic_negatives(seed=42)

    ising_path = phys_dir / "ising_2d_L24_n100.csv"
    kura_path = phys_dir / "kuramoto_n80.csv"
    logi_path = phys_dir / "logistic_n120.csv"
    ar1_path = phys_dir / "syn_ar1_phi085.csv"
    rw_path = phys_dir / "syn_random_walk.csv"

    ising_df.to_csv(ising_path, index=False)
    kuramoto_df.to_csv(kura_path, index=False)
    logistic_df.to_csv(logi_path, index=False)
    syn_negs["syn_ar1_phi085"].to_csv(ar1_path, index=False)
    syn_negs["syn_random_walk"].to_csv(rw_path, index=False)

    # 10 negative controls + 10 known transitions
    corpus: List[Tuple[str, str, Path, str, str, Optional[float]]] = [
        # Negative controls (true_t0 = None)
        ("null_data", "NEG-CTRL", ROOT / "datasets/null_data.csv", "time", "value", None),
        ("syn_ar1_phi085", "NEG-CTRL", ar1_path, "t", "y", None),
        ("syn_random_walk", "NEG-CTRL", rw_path, "t", "y", None),
        ("real_fungi_yeast", "NEG-CTRL", ROOT / "datasets_real/real_fungi_yeast.csv", "seq_rank", "mit", None),
        ("holdout_brain_bold_lh", "NEG-CTRL", ROOT / "datasets_holdout_v731/holdout_brain_bold_1_1_lh.csv", "tr_index", "bold_net1_node1_lh", None),
        ("holdout_v740_brain_rh", "NEG-CTRL", ROOT / "datasets_holdout_v740/holdout_v740_brain_net2_rh.csv", "tr_index", "bold_net2_node1_rh", None),
        ("holdout_pacific_pressure", "NEG-CTRL", ROOT / "datasets_holdout_v731/holdout_pacific_pressure.csv", "day_index", "pressure_msl_mean", None),
        ("holdout_midatlantic_press", "NEG-CTRL", ROOT / "datasets_holdout_v732/holdout_hourly_pressure_midatlantic.csv", "hour_index", "pressure_msl", None),
        ("holdout_v740_satl_press", "NEG-CTRL", ROOT / "datasets_holdout_v740/holdout_v740_south_atlantic_pressure.csv", "hour_index", "pressure_msl", None),
        ("holdout_v740_indian_temp", "NEG-CTRL", ROOT / "datasets_holdout_v740/holdout_v740_indian_ocean_temp.csv", "hour_index", "temperature_2m", None),
        # Known positive transitions
        ("demo_step", "POSITIVE", ROOT / "datasets/demo_step.csv", "time", "value", 100.0),
        ("medical_biomarker", "POSITIVE", ROOT / "datasets/medical_biomarker.csv", "visit", "biomarker", 120.0),
        ("web_traffic", "POSITIVE", ROOT / "datasets/web_traffic.csv", "date", "visitors", 90.0),
        ("trend_break", "POSITIVE", ROOT / "datasets/trend_break.csv", "time", "value", 150.0),
        ("real_nile_flow", "POSITIVE", ROOT / "datasets_real/real_nile_flow.csv", "year", "flow", 1898.5),
        ("real_gpu_sgemm_kernel", "POSITIVE", ROOT / "datasets_real/real_gpu_sgemm_kernel.csv", "cfg_idx", "mean_ms", 212.0),
        ("real_arctic_seaice", "POSITIVE", ROOT / "datasets_real/real_arctic_seaice.csv", "year_frac", "extent_m_km2", 2005.0),
        ("ising_2d_L24_n100", "POSITIVE", ising_path, "Temperature", "Magnetization", 2.2692),
        ("kuramoto_n80", "POSITIVE", kura_path, "Coupling", "OrderParameter", 1.5958),
        ("logistic_n120", "POSITIVE", logi_path, "R", "WindowVar", 3.00),
    ]

    rows: List[Dict[str, Any]] = []
    for name, kind, path, ctrl, tgt, true_t0 in corpus:
        df = pd.read_csv(path).dropna(subset=[ctrl, tgt])
        df = df.sort_values(ctrl, kind="mergesort")
        x = df[ctrl].to_numpy(dtype=float)
        y = df[tgt].to_numpy(dtype=float)
        span = float(x[-1] - x[0]) if len(x) > 1 else 1.0

        t0 = time.time()
        cfg = UniversalConfig(mode="fast", seed=42, verbose=False)
        res = analyze(str(path), control=ctrl, target=tgt, config=cfg, output_dir=str(out_dir / "ul_runs" / name))
        ul_time = round(time.time() - t0, 2)
        ul_grade = res.get("grade", {}).get("grade", "D")
        ul_det = res.get("scan", {}).get("detector", "")
        ul_t0 = res.get("scan", {}).get("control_value", float("nan"))
        ul_call_ab = ul_grade in ("A", "B")

        pelt_l2 = run_pelt(x, y, model="l2")
        pelt_rbf = run_pelt(x, y, model="rbf")
        pettitt = run_pettitt(x, y)
        cusum = run_cusum(x, y)
        supf = run_andrews_supf(x, y)

        def _rel_err(val: float) -> Optional[float]:
            if true_t0 is None or val is None or not math.isfinite(val):
                return None
            return round(abs(val - true_t0) / max(span, 1e-12), 4)

        row = {
            "dataset": name,
            "kind": kind,
            "n": len(y),
            "true_t0": true_t0,
            "ul_grade": ul_grade,
            "ul_call_AB": ul_call_ab,
            "ul_detector": ul_det,
            "ul_t0": round(float(ul_t0), 4) if math.isfinite(float(ul_t0)) else None,
            "ul_rel_err": _rel_err(float(ul_t0)) if math.isfinite(float(ul_t0)) else None,
            "ul_time_s": ul_time,
            "pelt_l2_call": pelt_l2["detected"],
            "pelt_l2_nbkps": pelt_l2["n_bkps"],
            "pelt_l2_t0": round(pelt_l2["t0"], 4) if math.isfinite(pelt_l2["t0"]) else None,
            "pelt_rbf_call": pelt_rbf["detected"],
            "pelt_rbf_nbkps": pelt_rbf["n_bkps"],
            "pettitt_call": pettitt["detected"],
            "pettitt_t0": round(pettitt["t0"], 4) if math.isfinite(pettitt["t0"]) else None,
            "cusum_call": cusum["detected"],
            "cusum_t0": round(cusum["t0"], 4) if math.isfinite(cusum["t0"]) else None,
            "supf_call": supf["detected"],
            "supf_t0": round(supf["t0"], 4) if math.isfinite(supf["t0"]) else None,
        }
        rows.append(row)
        print(
            f"{kind:8s} | {name:26s} | UL={ul_grade}({ul_det:14s}, T0={row['ul_t0']}) | "
            f"PELT_L2={pelt_l2['detected']}({pelt_l2['n_bkps']}) | PELT_RBF={pelt_rbf['detected']}({pelt_rbf['n_bkps']}) | "
            f"Pettitt={pettitt['detected']} | CUSUM={cusum['detected']} | SupF={supf['detected']}",
            flush=True,
        )

    res_df = pd.DataFrame(rows)
    res_df.to_csv(out_dir / "sota_comparison.csv", index=False)

    # Aggregate FPR / TPR summary
    neg = res_df[res_df["kind"] == "NEG-CTRL"]
    pos = res_df[res_df["kind"] == "POSITIVE"]
    methods = [
        (f"UNIVERSAL_LOG v{__version__} (Grade A/B)", "ul_call_AB"),
        ("ruptures PELT-L2 (BIC)", "pelt_l2_call"),
        ("ruptures PELT-RBF (3 log n)", "pelt_rbf_call"),
        ("Pettitt rank test (alpha=0.05)", "pettitt_call"),
        ("CUSUM Brownian bridge (alpha=0.05)", "cusum_call"),
        ("Andrews Sup-F / Bai-Perron (alpha=0.05)", "supf_call"),
    ]
    summary = []
    print("\n=== AGGREGATE SOTA COMPARISON (10 NEG-CTRL, 10 POSITIVE) ===")
    for label, col in methods:
        neg_valid = neg[col].dropna()
        pos_valid = pos[col].dropna()
        if len(neg_valid) == 0 or len(pos_valid) == 0:
            summary.append(
                {
                    "method": label,
                    "status": "unavailable",
                    "FP": None,
                    "N_neg": 0,
                    "FPR": None,
                    "TP": None,
                    "N_pos": 0,
                    "TPR": None,
                }
            )
            print(f"  {label:40s} | UNAVAILABLE (optional dependency missing)")
            continue
        fp = int(neg_valid.astype(bool).sum())
        tp = int(pos_valid.astype(bool).sum())
        fpr = fp / len(neg_valid)
        tpr = tp / len(pos_valid)
        summary.append(
            {
                "method": label,
                "status": "ok",
                "FP": fp,
                "N_neg": len(neg_valid),
                "FPR": round(fpr, 3),
                "TP": tp,
                "N_pos": len(pos_valid),
                "TPR": round(tpr, 3),
            }
        )
        print(f"  {label:40s} | FPR = {fp:2d}/{len(neg_valid)} ({fpr:5.1%}) | TPR = {tp:2d}/{len(pos_valid)} ({tpr:5.1%})")

    (out_dir / "sota_summary.json").write_text(
        json.dumps({"summary": summary, "rows": rows}, indent=2, default=str),
        encoding="utf-8",
        newline="\n",
    )

    # Write concise Markdown report
    md_lines = [
        "# Benchmark Externe vs État de l'Art — UNIVERSAL_LOG v7.5.0",
        "",
        "Comparaison en boîte noire (cœur `v7.4.0` gelé, zéro retouche) sur **10 contrôles négatifs** (bruit blanc, AR(1), marche aléatoire, levure, BOLD cortical, météo horaire/journalière) et **10 transitions connues** (synthétiques, réelles et physiques haute résolution : Ising 2D `L=24`, Kuramoto `N=120`, logistique).",
        "",
        "## Synthèse globale (FPR vs TPR)",
        "",
        "| Méthode | Faux positifs (10 NEG-CTRL) | FPR | Détections (10 POSITIVE) | TPR |",
        "|---|---|---|---|---|",
    ]
    for s in summary:
        md_lines.append(f"| {s['method']} | {s['FP']}/{s['N_neg']} | **{s['FPR']*100:.0f} %** | {s['TP']}/{s['N_pos']} | **{s['TPR']*100:.0f} %** |")
    md_lines += [
        "",
        "## Détail par série",
        "",
        "| Série | Type | n | Vrai T0 | UL v7.4.0 (Grade / T0) | PELT-L2 | PELT-RBF | Pettitt | CUSUM | Sup-F |",
        "|---|---|---|---:|---|---|---|---|---|---|",
    ]
    for r in rows:
        md_lines.append(
            f"| `{r['dataset']}` | {r['kind']} | {r['n']} | {r['true_t0'] if r['true_t0'] is not None else '—'} | "
            f"**{r['ul_grade']}** (`{r['ul_detector']}`, `{r['ul_t0']}`) | "
            f"{'OUI (' + str(r['pelt_l2_nbkps']) + ')' if r['pelt_l2_call'] else 'non'} | "
            f"{'OUI (' + str(r['pelt_rbf_nbkps']) + ')' if r['pelt_rbf_call'] else 'non'} | "
            f"{'OUI' if r['pettitt_call'] else 'non'} | "
            f"{'OUI' if r['cusum_call'] else 'non'} | "
            f"{'OUI' if r['supf_call'] else 'non'} |"
        )
    (out_dir / "sota_comparison_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8", newline="\n")
    print(f"\nSaved SOTA benchmark reports to {out_dir}")


if __name__ == "__main__":
    main()
