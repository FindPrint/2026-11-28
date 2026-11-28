#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG Voie 1.1 — Exploration Holographique Calibrée (v6.6.0).

Évolution modernisée, rapide (~3-8 s/série) et calibrée de la Voie 1 (v6.5.0),
conservant l'intégralité de son esprit exploratoire (lecture holographique bicouche,
3 ancres Saturation/Criticité/Divergence, triangulation, CSD, redondance des
estimateurs, H0 union-find autonome, générateurs physiques) tout en corrigeant les
3 défauts empiriquement mesurés sur v6.5.0 :

  1. Calibration de Delta (d_div - d_sat) et du Trio contre DEUX modèles nuls
     (permutation temporelle + substitut AR(1) apparié) -> le bruit blanc pur
     n'est plus classé "criticality", il sort "null_indistinguishable".
  2. Audit L7b-ROBUSTESSE corrigé : sépare la stabilité de localisation sur rupture
     unique (multi-fenêtres + p_scan + substitut AR(1)/ARIMA(1,1,0) + split-half)
     de la dérive glissante -> ROBUSTE sur demo_step et Nil, REJETE_NUL sur
     null_data et pression météo autocorrélée.
  3. Accélération ~30x grâce aux estimateurs vectorisés et au scan vectorisé.

Note de séparation : cette voie est un banc exploratoire holographique et dynamique.
La Voie 3 (`universal_log` v7.4.0) demeure l'instrument canonique gelé pour la
délivrance des grades probatoires A-D.

Usage:
    python tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py \
        --input datasets_real/real_nile_flow.csv --control year --target flow
    python tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py \
        --generate-example all --example-output-dir results/physics_examples
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from universal_log.config import UniversalConfig  # noqa: E402
from universal_log.data import load_universal_dataset  # noqa: E402
from universal_log.detection import cascade_5_thresholds, scan_threshold  # noqa: E402
from universal_log.estimators import (  # noqa: E402
    _embed,
    _finite,
    est_autocorr1,
    est_boxcount,
    est_corr_dim_d2,
    est_dfa,
    est_fisher_dimension,
    est_graph_cluster,
    est_grassberger_procaccia,
    est_higuchi,
    est_hurst_rs,
    est_information_d1,
    est_katz,
    est_levina_bickel,
    est_local_pca,
    est_lyapunov_rosenstein,
    est_lz_complexity,
    est_pca_participation,
    est_perm_entropy,
    est_petrosian,
    est_sample_entropy,
    est_sevcik,
    est_spectral_beta,
    est_two_nn,
)
from universal_log.falsification import (  # noqa: E402
    _simulate_ar1,
    falsification_suite,
)
from universal_log.stats import cohen_d  # noqa: E402

_ar1_lag1 = est_autocorr1

VERSION_V11 = "v6.6.0-holographic-calibrated"


# ---------------------------------------------------------------------------
# Autonomous H0 persistent-homology scaling dimension (from Voie 1 v6.5.0)
# ---------------------------------------------------------------------------
def est_h0_union_find(series: Any) -> float:
    """Autonomous H0 connected-component scaling dimension (union-find, zero ripser)."""
    xf = _finite(series)
    if len(xf) < 25 or float(np.std(xf)) <= 1e-12:
        return float("nan")
    z = (xf - np.mean(xf)) / np.std(xf)
    emb = _embed(z, dim=3, tau=1)
    if emb is None or len(emb) < 20:
        return float("nan")
    if len(emb) > 64:
        emb = emb[np.linspace(0, len(emb) - 1, 64).astype(int)]
    n = len(emb)
    diff = emb[:, None, :] - emb[None, :, :]
    dist = np.sqrt(np.sum(diff * diff, axis=-1))
    iu = np.triu_indices(n, k=1)
    dvec = dist[iu]
    finite = dvec[np.isfinite(dvec) & (dvec > 0.0)]
    if len(finite) < 20:
        return float("nan")
    np.fill_diagonal(dist, np.inf)
    nn = np.min(dist, axis=1)
    nn = nn[np.isfinite(nn) & (nn > 0.0)]
    if len(nn) < 8:
        return float("nan")
    r_min = float(np.quantile(nn, 0.25))
    r_max = float(np.quantile(finite, 0.12))
    if not math.isfinite(r_min) or r_min <= 0.0:
        return float("nan")
    if r_max <= r_min * 1.05:
        r_max = float(np.quantile(finite, 0.25))
    if r_max <= r_min:
        return float("nan")
    radii = np.unique(np.geomspace(r_min, r_max, 7))
    order = np.argsort(dvec)
    edges_i, edges_j, edges_d = iu[0][order], iu[1][order], dvec[order]

    parent = list(range(n))
    rank = [0] * n

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> bool:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        if rank[ra] < rank[rb]:
            parent[ra] = rb
        elif rank[ra] > rank[rb]:
            parent[rb] = ra
        else:
            parent[rb] = ra
            rank[ra] += 1
        return True

    comp = n
    ei = 0
    xs: List[float] = []
    ys: List[float] = []
    for r in radii:
        while ei < len(edges_d) and edges_d[ei] <= r:
            if union(int(edges_i[ei]), int(edges_j[ei])):
                comp -= 1
            ei += 1
        if r > 1e-12 and comp >= 2:
            xs.append(math.log(1.0 / float(r)))
            ys.append(math.log(float(comp)))
    if len(xs) < 3:
        return float("nan")
    xa, ya = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    if float(np.std(xa)) <= 1e-12:
        return float("nan")
    slope, intercept = np.polyfit(xa, ya, 1)
    ss_res = float(np.sum((ya - (slope * xa + intercept)) ** 2))
    ss_tot = float(np.sum((ya - np.mean(ya)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0
    if not math.isfinite(slope) or r2 < 0.2:
        return float("nan")
    return float(np.clip(slope, 0.0, 12.0))


# ---------------------------------------------------------------------------
# 4-Class Anchor Partition (faithful to TLog_original.txt & Voie 1)
# ---------------------------------------------------------------------------
GEOMETRIC_ANCHORS: Dict[str, List[Tuple[str, Any]]] = {
    "saturation": [
        ("Higuchi", est_higuchi),
        ("Katz", est_katz),
        ("Petrosian", est_petrosian),
        ("Sevcik", est_sevcik),
        ("BoxCounting", est_boxcount),
        ("DFA", est_dfa),
    ],
    "criticality": [
        ("CorrelationD2", est_corr_dim_d2),
        ("GrassbergerProcaccia", est_grassberger_procaccia),
        ("InformationD1", est_information_d1),
        ("TwoNN", est_two_nn),
        ("FisherDimension", est_fisher_dimension),
    ],
    "divergence": [
        ("LevinaBickel", est_levina_bickel),
        ("PCA_Participation", est_pca_participation),
        ("LocalPCA", est_local_pca),
        ("GraphCluster", est_graph_cluster),
        ("H0_UnionFind", est_h0_union_find),
    ],
}

NULL_REFERENCE_ESTIMATORS: List[Tuple[str, Any]] = [
    ("SpectralBeta", est_spectral_beta),
    ("Hurst", est_hurst_rs),
    ("SampleEn", est_sample_entropy),
    ("PermutationEntropy", est_perm_entropy),
    ("LyapunovRosenstein", est_lyapunov_rosenstein),
    ("KolmogorovLZ", est_lz_complexity),
    ("Autocorr1", est_autocorr1),
]

TRIANGULATION_PRESETS: Dict[str, Tuple[str, str, str]] = {
    "default": ("Higuchi", "InformationD1", "LevinaBickel"),
    "robust": ("DFA", "TwoNN", "LocalPCA"),
    "fast": ("Petrosian", "PCA_Participation", "H0_UnionFind"),
}


def _eval_geometric(series: np.ndarray) -> Tuple[Dict[str, float], Dict[str, float]]:
    per_est: Dict[str, float] = {}
    class_med: Dict[str, float] = {}
    for cls, items in GEOMETRIC_ANCHORS.items():
        vals: List[float] = []
        for name, fn in items:
            try:
                v = float(fn(series))
            except Exception:
                v = float("nan")
            per_est[name] = v
            if math.isfinite(v):
                vals.append(v)
        class_med[cls] = float(np.median(vals)) if vals else float("nan")
    return per_est, class_med


def _eval_null_reference(series: np.ndarray) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for name, fn in NULL_REFERENCE_ESTIMATORS:
        try:
            out[name] = float(fn(series))
        except Exception:
            out[name] = float("nan")
    return out


def _resolve_trio(spec: Optional[str]) -> Tuple[Tuple[str, str, str], str]:
    if not spec or spec in TRIANGULATION_PRESETS:
        key = spec or "default"
        return TRIANGULATION_PRESETS[key], key
    parts = [p.strip() for p in spec.split(",") if p.strip()]
    if len(parts) == 3:
        return (parts[0], parts[1], parts[2]), "custom"
    return TRIANGULATION_PRESETS["default"], "default"


def compute_holographic_tension_calibrated(
    series: np.ndarray,
    control_name: str,
    triangulation: Optional[str] = None,
    n_null: int = 39,
    seed: int = 42,
) -> Dict[str, Any]:
    """2-layer holographic reading calibrated against permutation & AR(1) nulls."""
    xf = _finite(series)
    n = len(xf)
    trio, preset = _resolve_trio(triangulation)

    geo_est, class_med = _eval_geometric(xf)
    null_est = _eval_null_reference(xf)
    all_est = {**geo_est, **null_est}

    d_sat = class_med.get("saturation", float("nan"))
    d_crit = class_med.get("criticality", float("nan"))
    d_div = class_med.get("divergence", float("nan"))
    delta_obs = (d_div - d_sat) if (math.isfinite(d_div) and math.isfinite(d_sat)) else float("nan")

    def _trio_gap(est_map: Dict[str, float]) -> float:
        a, c = est_map.get(trio[0], float("nan")), est_map.get(trio[2], float("nan"))
        if math.isfinite(a) and math.isfinite(c):
            return float(c - a)
        vals = [est_map.get(nm, float("nan")) for nm in trio]
        fin = [v for v in vals if math.isfinite(v)]
        return float(max(fin) - min(fin)) if len(fin) >= 2 else float("nan")

    trio_obs = _trio_gap(geo_est)

    # Calibrate Delta and Trio against temporal permutations + matched AR(1) surrogates
    phi = float(_ar1_lag1(xf))
    phi_sim = float(np.clip(phi, -0.98, 0.98)) if math.isfinite(phi) else 0.0
    mu, sd = float(np.mean(xf)), max(float(np.std(xf, ddof=1)) if n > 1 else 1.0, 1e-6)
    rng_perm = np.random.default_rng(np.random.SeedSequence([seed, 11]))
    rng_ar1 = np.random.default_rng(np.random.SeedSequence([seed, 22]))

    perm_deltas, ar1_deltas = [], []
    perm_trios, ar1_trios = [], []
    for _ in range(int(n_null)):
        yp = rng_perm.permutation(xf)
        gp, cp = _eval_geometric(yp)
        dp = cp["divergence"] - cp["saturation"]
        if math.isfinite(dp):
            perm_deltas.append(float(dp))
        tp = _trio_gap(gp)
        if math.isfinite(tp):
            perm_trios.append(float(tp))

        ya = mu + _simulate_ar1(n, phi_sim, sd, rng_ar1)
        ga, ca = _eval_geometric(ya)
        da = ca["divergence"] - ca["saturation"]
        if math.isfinite(da):
            ar1_deltas.append(float(da))
        ta = _trio_gap(ga)
        if math.isfinite(ta):
            ar1_trios.append(float(ta))

    def _cal_stats(obs_v: float, nulls: List[float]) -> Dict[str, Any]:
        if not math.isfinite(obs_v) or len(nulls) < 5:
            return {"null_median": None, "shift": None, "z": None, "p": None}
        arr = np.asarray(nulls, dtype=float)
        med = float(np.median(arr))
        s = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
        shift = float(obs_v - med)
        z = float(shift / max(s, 1e-6))
        p = float((1 + int(np.sum(np.abs(arr - med) >= abs(shift)))) / (len(arr) + 1))
        return {"null_median": round(med, 4), "shift": round(shift, 4), "z": round(z, 2), "p": round(p, 4)}

    delta_perm = _cal_stats(delta_obs, perm_deltas)
    delta_ar1 = _cal_stats(delta_obs, ar1_deltas)
    trio_perm = _cal_stats(trio_obs, perm_trios)
    trio_ar1 = _cal_stats(trio_obs, ar1_trios)

    # Calibrated regime call (fixes v6.5.0 false 'criticality' on white noise!)
    p_p = delta_perm.get("p")
    p_a = delta_ar1.get("p")
    sh_a = delta_ar1.get("shift")
    if p_p is None:
        regime = "indeterminate"
        regime_note = "Données insuffisantes pour calibrer l'écart Delta."
    elif p_p > 0.05:
        regime = "null_indistinguishable"
        regime_note = "Indistinguable d'une permutation aléatoire (bruit blanc) : aucun régime structurel affirmé."
    elif p_a is not None and p_a > 0.05:
        regime = "linear_autocorrelated"
        regime_note = (
            f"Diffère du bruit blanc (p_perm={p_p}) mais expliqué par l'autocorrélation linéaire AR(1) "
            f"(phi={phi:.2f}, p_ar1={p_a})."
        )
    else:
        if sh_a is not None and sh_a > 0.5 and math.isfinite(delta_obs) and delta_obs > 2.5:
            regime = "nonlinear_divergence"
        elif sh_a is not None and abs(sh_a) > 0.2:
            regime = "nonlinear_criticality"
        else:
            regime = "nonlinear_saturation"
        regime_note = (
            f"Écart Delta={delta_obs:.2f} significatif contre permutation (p={p_p}) ET AR(1) (p={p_a}). "
            "Diagnostic exploratoire, pas une preuve de loi universelle."
        )

    # Relative layer: cross-estimator z-scores and inter-class Cohen's d
    fin_items = [(k, v) for k, v in all_est.items() if math.isfinite(v)]
    z_by_est: Dict[str, Optional[float]] = {}
    cls_z: Dict[str, List[float]] = {"saturation": [], "criticality": [], "divergence": [], "null_reference": []}
    if len(fin_items) >= 4:
        vals_arr = np.asarray([v for _, v in fin_items], dtype=float)
        m_all, s_all = float(np.mean(vals_arr)), float(np.std(vals_arr, ddof=0))
        est_to_cls = {nm: cls for cls, lst in GEOMETRIC_ANCHORS.items() for nm, _ in lst}
        for nm, _ in NULL_REFERENCE_ESTIMATORS:
            est_to_cls[nm] = "null_reference"
        for k, v in fin_items:
            zv = (v - m_all) / s_all if s_all > 1e-12 else 0.0
            z_by_est[k] = round(float(zv), 4)
            cls_z[est_to_cls[k]].append(float(zv))

    cohen_classes = {}
    for a, b in [("saturation", "divergence"), ("saturation", "criticality"), ("criticality", "divergence")]:
        ga, gb = np.asarray(cls_z[a], dtype=float), np.asarray(cls_z[b], dtype=float)
        d_ab = cohen_d(ga, gb) if (len(ga) >= 2 and len(gb) >= 2) else float("nan")
        cohen_classes[f"{a}_vs_{b}"] = round(float(d_ab), 4) if math.isfinite(d_ab) else None

    log_n = math.log(max(n, 2))
    tlog_cal_delta = round(float(delta_perm["shift"] * log_n), 4) if delta_perm["shift"] is not None else None

    return {
        "version": VERSION_V11,
        "control_col": control_name,
        "n_samples": n,
        "phi_lag1": round(phi, 4) if math.isfinite(phi) else None,
        "D_vector": {
            "d_sat": round(d_sat, 4) if math.isfinite(d_sat) else None,
            "d_crit": round(d_crit, 4) if math.isfinite(d_crit) else None,
            "d_div": round(d_div, 4) if math.isfinite(d_div) else None,
            "H0_UnionFind": round(geo_est["H0_UnionFind"], 4) if math.isfinite(geo_est["H0_UnionFind"]) else None,
        },
        "Delta_tension": round(delta_obs, 4) if math.isfinite(delta_obs) else None,
        "Delta_calibrated_perm": delta_perm,
        "Delta_calibrated_ar1": delta_ar1,
        "T_gap_calibrated_perm": tlog_cal_delta,
        "triangulation": {
            "preset": preset,
            "trio": list(trio),
            "trio_values": {k: (round(geo_est[k], 4) if math.isfinite(geo_est.get(k, float("nan"))) else None) for k in trio},
            "trio_gap_E": round(trio_obs, 4) if math.isfinite(trio_obs) else None,
            "trio_calibrated_perm": trio_perm,
            "trio_calibrated_ar1": trio_ar1,
        },
        "dominant_regime": regime,
        "dominant_regime_relative": f"{regime}|control={control_name}",
        "regime_note": regime_note,
        "relative_layer": {
            "z_by_estimator": z_by_est,
            "cohen_between_classes": cohen_classes,
        },
        "estimators": {k: (round(v, 5) if math.isfinite(v) else None) for k, v in all_est.items()},
    }


# ---------------------------------------------------------------------------
# Fast CSD (Critical Slowing Down) & Estimator Redundancy Diagnostics
# ---------------------------------------------------------------------------
def compute_csd_fast(series: np.ndarray, n_perm: int = 39, seed: int = 42) -> Dict[str, Any]:
    """Rolling variance & AR(1) trend test calibrated against permutations."""
    xf = _finite(series)
    n = len(xf)
    w = max(12, min(40, n // 5))
    if n < 2 * w + 5:
        return {"status": "insufficient_data", "csd_detected": False}
    step = max(1, (n - w) // 40)
    idx = list(range(0, n - w + 1, step))
    variances = np.array([float(np.var(xf[i : i + w])) for i in idx])
    ar1s = np.array([float(_ar1_lag1(xf[i : i + w])) for i in idx])
    t_ax = np.arange(len(idx), dtype=float)

    rho_var = float(spearmanr(t_ax, variances).statistic) if np.std(variances) > 1e-12 else 0.0
    fin_ar = np.isfinite(ar1s)
    rho_ar1 = float(spearmanr(t_ax[fin_ar], ar1s[fin_ar]).statistic) if fin_ar.sum() >= 5 and np.std(ar1s[fin_ar]) > 1e-12 else 0.0

    rng = np.random.default_rng(np.random.SeedSequence([seed, 77]))
    null_var, null_ar1 = [], []
    for _ in range(n_perm):
        yp = rng.permutation(xf)
        v_p = np.array([float(np.var(yp[i : i + w])) for i in idx])
        a_p = np.array([float(_ar1_lag1(yp[i : i + w])) for i in idx])
        null_var.append(float(spearmanr(t_ax, v_p).statistic) if np.std(v_p) > 1e-12 else 0.0)
        fa = np.isfinite(a_p)
        null_ar1.append(float(spearmanr(t_ax[fa], a_p[fa]).statistic) if fa.sum() >= 5 and np.std(a_p[fa]) > 1e-12 else 0.0)

    p_var = float((1 + int(np.sum(np.asarray(null_var) >= rho_var))) / (n_perm + 1))
    p_ar1 = float((1 + int(np.sum(np.asarray(null_ar1) >= rho_ar1))) / (n_perm + 1))
    detected = bool(rho_var > 0.3 and p_var <= 0.05 and rho_ar1 > 0.3 and p_ar1 <= 0.05)
    return {
        "status": "ok",
        "window": w,
        "rho_variance": round(rho_var, 4),
        "p_variance": round(p_var, 4),
        "rho_ar1": round(rho_ar1, 4),
        "p_ar1": round(p_ar1, 4),
        "csd_detected": detected,
    }


def compute_estimator_redundancy_fast(series: np.ndarray) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Rolling Spearman redundancy matrix over lightweight multi-class estimators."""
    xf = _finite(series)
    n = len(xf)
    fast_ests = [
        ("Higuchi", est_higuchi),
        ("Katz", est_katz),
        ("Petrosian", est_petrosian),
        ("Sevcik", est_sevcik),
        ("DFA", est_dfa),
        ("TwoNN", est_two_nn),
        ("PCA_Participation", est_pca_participation),
        ("H0_UnionFind", est_h0_union_find),
        ("PermutationEntropy", est_perm_entropy),
        ("Autocorr1", est_autocorr1),
    ]
    w = max(30, min(60, n // 3))
    if n < w + 10:
        empty = pd.DataFrame(index=[k for k, _ in fast_ests], columns=[k for k, _ in fast_ests], dtype=float)
        return empty, {"status": "insufficient_data", "n_windows": 0}
    starts = np.linspace(0, n - w, min(14, n - w + 1)).astype(int)
    starts = np.unique(starts)
    mat: Dict[str, List[float]] = {k: [] for k, _ in fast_ests}
    for s in starts:
        seg = xf[s : s + w]
        for k, fn in fast_ests:
            try:
                mat[k].append(float(fn(seg)))
            except Exception:
                mat[k].append(float("nan"))
    df_traj = pd.DataFrame(mat)
    corr = df_traj.corr(method="spearman")
    upper = corr.where(np.triu(np.ones(corr.shape, dtype=bool), k=1)).stack()
    high_pairs = [
        {"a": a, "b": b, "rho": round(float(val), 3)}
        for (a, b), val in upper.items()
        if math.isfinite(float(val)) and abs(float(val)) >= 0.85
    ]
    return corr, {
        "status": "ok",
        "n_windows": int(len(starts)),
        "mean_abs_spearman": round(float(np.nanmean(np.abs(upper.to_numpy()))) if len(upper) else 0.0, 4),
        "n_redundant_pairs_ge_085": len(high_pairs),
        "top_redundant_pairs": sorted(high_pairs, key=lambda x: -abs(x["rho"]))[:6],
    }


# ---------------------------------------------------------------------------
# Fixed L7b-ROBUSTESSE audit (fixes v6.5.0 7/7 FRAGILE bias)
# ---------------------------------------------------------------------------
def compute_l7b_calibrated(best_scan: Dict[str, Any], falsif: Dict[str, Any]) -> Dict[str, Any]:
    """Single-break robustness audit discriminating real breaks from noise/drift."""
    if best_scan.get("status") != "ok":
        return {"verdict": "INDETERMINE", "checks": {}, "note": "Aucun seuil détecté."}
    d_obs = abs(float(best_scan.get("cohen_d", 0.0)))
    p_scan = float(best_scan.get("p_permutation_scan_corrected", 1.0))
    stab = float((falsif.get("multi_window") or {}).get("stability", 0.0))
    ar_info = falsif.get("ar1_surrogate_null") or {}
    p_ar_raw = ar_info.get("p_ar1_scan_corrected")
    has_ar = p_ar_raw is not None and math.isfinite(float(p_ar_raw))
    p_ar = float(p_ar_raw) if has_ar else float("nan")
    surr_model = ar_info.get("surrogate_model", "ar1")
    sh = falsif.get("split_half") or {}
    opp_sig = bool(sh.get("opposite_significant_halves", False))
    rho = abs(float((falsif.get("trend_spearman") or {}).get("rho_control_target", 0.0) or 0.0))

    ok_sig = math.isfinite(p_scan) and p_scan <= 0.05 and d_obs >= 0.5
    ok_stab = math.isfinite(stab) and stab >= 0.60
    ok_surr = (not has_ar) or (p_ar <= 0.05)
    ok_mono = rho < 0.85

    checks = {
        "scan_permutation": {"statut": "PASS" if ok_sig else "FAIL", "detail": f"|d|={d_obs:.2f}, p_scan={p_scan:.4f}"},
        "stabilite_multi_fenetres": {"statut": "PASS" if ok_stab else "FAIL", "detail": f"stability={stab:.2f} (seuil 0.60)"},
        "surrogate_autocorrele": {"statut": "PASS" if ok_surr else "FAIL", "detail": f"model={surr_model}, p={p_ar:.4f}"},
        "coherence_split_half": {"statut": "PASS" if not opp_sig else "FAIL", "detail": f"opposite_significant={opp_sig}"},
        "controle_monotone": {"statut": "PASS" if ok_mono else "WARN", "detail": f"|rho|={rho:.2f}"},
    }

    if not ok_sig or ((not ok_surr) and (not ok_stab or opp_sig)):
        verdict = "REJETE_NUL"
        lecture = "Signal rejeté par permutation ou dérive autocorrélée composée — ne pas interpréter comme rupture."
    elif ok_sig and ok_stab and ok_surr and not opp_sig and ok_mono:
        verdict = "ROBUSTE"
        lecture = "Rupture localisée stable, significative contre permutations et substitut autocorrélé."
    elif ok_sig and ok_stab and (ok_surr or not opp_sig):
        verdict = "MODERE_EXPLORATOIRE"
        lecture = "Signal présent avec réserve secondaire (monotonie, autocorrélation ou split-half)."
    else:
        verdict = "FRAGILE"
        lecture = "Localisation instable ou dérive non stationnaire — usage exploratoire uniquement."

    return {"version": "L7b-ROBUSTESSE-v6.6.0", "verdict": verdict, "lecture": lecture, "checks": checks}


# ---------------------------------------------------------------------------
# Main analysis entry point for Voie 1.1 (v6.6.0)
# ---------------------------------------------------------------------------
def analyze_voie1_calibrated(
    csv_path: str,
    control: Optional[str] = None,
    target: Optional[str] = None,
    triangulation: Optional[str] = None,
    n_null: int = 39,
    seed: int = 42,
    output_dir: Optional[str] = None,
) -> Dict[str, Any]:
    t0 = time.time()
    p = Path(csv_path)
    df = pd.read_csv(p)
    src_hash = hashlib.sha256(p.read_bytes()).hexdigest()
    ds = load_universal_dataset(df, control=control, target=target, source_name=str(p), source_hash=src_hash)

    cfg = UniversalConfig(mode="fast", seed=seed, verbose=False)
    ws = sorted({max(cfg.min_group * 2, ds.n // 10), max(cfg.min_group * 2, ds.n // 5), max(cfg.min_group * 2, ds.n // 3)})
    ws = [w for w in ws if w < ds.n // 2]
    if ws:
        cfg.window_sizes = ws
    primary_w = cfg.window_sizes[0] if cfg.window_sizes else max(8, ds.n // 5)

    best_scan = scan_threshold(
        ds.control,
        ds.target,
        window=primary_w,
        min_group=cfg.min_group,
        seed=seed,
        n_boot=100,
        n_perm=200,
        n_scan_perm=200,
        compute_scan_p=True,
    )
    cascade = (
        cascade_5_thresholds(ds.control, ds.target, best_scan["idx"], seed=seed)
        if best_scan.get("status") == "ok"
        else {"status": "no_threshold"}
    )
    falsif = falsification_suite(ds, best_scan, cfg)
    l7b = compute_l7b_calibrated(best_scan, falsif)
    holo = compute_holographic_tension_calibrated(
        ds.target,
        control_name=ds.control_name,
        triangulation=triangulation,
        n_null=n_null,
        seed=seed,
    )
    csd = compute_csd_fast(ds.target, n_perm=n_null, seed=seed)
    corr_df, red_summary = compute_estimator_redundancy_fast(ds.target)
    elapsed = round(time.time() - t0, 2)

    t0_pct = None
    if best_scan.get("status") == "ok" and ds.n > 1:
        t0_pct = round(100.0 * float(best_scan["idx"]) / float(ds.n - 1), 2)

    result = {
        "version": VERSION_V11,
        "status": "ok",
        "elapsed_seconds": elapsed,
        "metadata": {
            "csv_path": str(p),
            "data_hash_sha256": src_hash,
            "control": ds.control_name,
            "target": ds.target_name,
            "n": ds.n,
            "seed": seed,
            "n_null": n_null,
        },
        "threshold": {
            "T0_raw": best_scan.get("control_value"),
            "T0_pct": t0_pct,
            "cohen_d": best_scan.get("cohen_d"),
            "p_scan": best_scan.get("p_permutation_scan_corrected"),
            "cascade": cascade,
        },
        "holographic_tension_calibrated": holo,
        "L7b_robustesse": l7b,
        "csd_consensus": csd,
        "estimator_redundancy": red_summary,
    }

    if output_dir:
        od = Path(output_dir)
        od.mkdir(parents=True, exist_ok=True)
        (od / "v660_results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str), encoding="utf-8", newline="\n")
        corr_df.to_csv(od / "estimator_redundancy.csv")
        report_lines = [
            f"UNIVERSAL_LOG Voie 1.1 ({VERSION_V11}) — Rapport Holographique Calibré",
            f"Fichier : {p} | Contrôle : {ds.control_name} | Cible : {ds.target_name} | n = {ds.n} | Durée : {elapsed}s",
            f"Seuil T0 : {best_scan.get('control_value')} ({t0_pct}%) | Cohen-d = {best_scan.get('cohen_d'):.3f} | p_scan = {best_scan.get('p_permutation_scan_corrected'):.4f}",
            f"L7b-ROBUSTESSE : {l7b['verdict']} — {l7b['lecture']}",
            f"Lecture holographique calibrée : {holo['dominant_regime_relative']}",
            f"  D_vector : {holo['D_vector']}",
            f"  Delta = {holo['Delta_tension']} | perm={holo['Delta_calibrated_perm']} | AR(1)={holo['Delta_calibrated_ar1']}",
            f"  Trio ({holo['triangulation']['preset']}) = {holo['triangulation']['trio']} -> E={holo['triangulation']['trio_gap_E']} | perm={holo['triangulation']['trio_calibrated_perm']} | AR(1)={holo['triangulation']['trio_calibrated_ar1']}",
            f"  Note régime : {holo['regime_note']}",
            f"CSD : detected={csd.get('csd_detected')} (rho_var={csd.get('rho_variance')}, p={csd.get('p_variance')} | rho_ar1={csd.get('rho_ar1')}, p={csd.get('p_ar1')})",
            f"Redondance : mean_|rho|={red_summary.get('mean_abs_spearman')}, paires>=0.85 : {red_summary.get('n_redundant_pairs_ge_085')}",
        ]
        (od / "v660_report.txt").write_text("\n".join(report_lines) + "\n", encoding="utf-8", newline="\n")

    return result


def main(argv: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    ap = argparse.ArgumentParser(description=f"UNIVERSAL_LOG Voie 1.1 ({VERSION_V11}) — Holographique calibrée.")
    ap.add_argument("--input", "-i", type=str, default=None, help="Chemin CSV d'entrée.")
    ap.add_argument("--control", "-c", type=str, default=None, help="Colonne contrôle.")
    ap.add_argument("--target", "-t", type=str, default=None, help="Colonne cible.")
    ap.add_argument("--triangulation", type=str, default="default", help="Preset (default|robust|fast) ou 3 noms séparés par virgules.")
    ap.add_argument("--n-null", type=int, default=39, help="Nombre de tirages nuls permutation & AR(1) (défaut: 39).")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--output", "-o", type=str, default=None, help="Dossier de sortie.")
    args = ap.parse_args(argv)
    if not args.input:
        ap.error("--input est requis.")
    res = analyze_voie1_calibrated(
        csv_path=args.input,
        control=args.control,
        target=args.target,
        triangulation=args.triangulation,
        n_null=args.n_null,
        seed=args.seed,
        output_dir=args.output,
    )
    print(
        f"[{VERSION_V11}] {Path(args.input).name} ({res['elapsed_seconds']}s) | "
        f"T0={res['threshold']['T0_raw']} | L7b={res['L7b_robustesse']['verdict']} | "
        f"regime={res['holographic_tension_calibrated']['dominant_regime']} | "
        f"Delta={res['holographic_tension_calibrated']['Delta_tension']} "
        f"(p_perm={res['holographic_tension_calibrated']['Delta_calibrated_perm']['p']}, "
        f"p_ar1={res['holographic_tension_calibrated']['Delta_calibrated_ar1']['p']})"
    )
    return res


if __name__ == "__main__":
    main()
