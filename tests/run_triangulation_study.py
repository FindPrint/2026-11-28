# -*- coding: utf-8 -*-
"""Falsifiable Study of "Triangulation sans perte" (d_intrinsic - d_fractal) & H0 Union-Find.

Tests the core conceptual hypothesis from theory/original/TLog_original.txt:
  Does the spread between phase-space intrinsic dimensions (d_intrinsic) and
  1D bounded fractal dimensions (d_fractal) carry a real nonlinear complexity
  signal that survives BOTH:
    1. Temporal Permutation Null (destroys all temporal order), AND
    2. Matched AR(1) Surrogate Null (preserves linear lag-1 autocorrelation)?

Also evaluates the autonomous H0 union-find scaling dimension (extracted from Voie 1,
requiring zero external ripser dependency) against both nulls.

Strictly exploratory diagnostic study — NEVER modifies UNIVERSAL_LOG v7.4.0 grades.

Usage:
    python tests/run_triangulation_study.py
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log.estimators import (  # noqa: E402
    _embed,
    _finite,
    apply_dimension_estimators,
    est_autocorr1,
)
from universal_log.falsification import _simulate_ar1  # noqa: E402

_ar1_lag1 = est_autocorr1

FRACTAL_ANCHORS = ("Higuchi", "Katz", "Petrosian", "Sevcik", "BoxCounting", "DFA")
INTRINSIC_ANCHORS = (
    "CorrelationD2",
    "GrassbergerProcaccia",
    "InformationD1",
    "LevinaBickel",
    "TwoNN",
    "PCA_Participation",
    "LocalPCA",
)


def est_h0_union_find(series: Any) -> float:
    """Autonomous H0 persistent-homology scaling dimension via union-find (from Voie 1).

    Estimates d in N(eps) ~ eps^{-d} from connected-component death scales of a
    3D Takens delay embedding without external ripser/gudhi dependencies.
    """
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
    edges_i = iu[0][order]
    edges_j = iu[1][order]
    edges_d = dvec[order]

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
    n_edges = len(edges_d)
    xs: List[float] = []
    ys: List[float] = []
    for r in radii:
        while ei < n_edges and edges_d[ei] <= r:
            if union(int(edges_i[ei]), int(edges_j[ei])):
                comp -= 1
            ei += 1
        if r > 1e-12 and comp >= 2:
            xs.append(math.log(1.0 / float(r)))
            ys.append(math.log(float(comp)))
    if len(xs) < 3:
        return float("nan")
    xa = np.asarray(xs, dtype=float)
    ya = np.asarray(ys, dtype=float)
    if float(np.std(xa)) <= 1e-12:
        return float("nan")
    slope, intercept = np.polyfit(xa, ya, 1)
    pred = slope * xa + intercept
    ss_res = float(np.sum((ya - pred) ** 2))
    ss_tot = float(np.sum((ya - np.mean(ya)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0
    if not math.isfinite(slope) or r2 < 0.2:
        return float("nan")
    return float(np.clip(slope, 0.0, 12.0))


def compute_triangulation_metrics(series: np.ndarray) -> Dict[str, float]:
    dims = apply_dimension_estimators(series)
    f_vals = [dims[k] for k in FRACTAL_ANCHORS if k in dims and math.isfinite(dims[k])]
    i_vals = [dims[k] for k in INTRINSIC_ANCHORS if k in dims and math.isfinite(dims[k])]
    d_frac = float(np.median(f_vals)) if f_vals else float("nan")
    d_intr = float(np.median(i_vals)) if i_vals else float("nan")
    spread = float(d_intr - d_frac) if (math.isfinite(d_frac) and math.isfinite(d_intr)) else float("nan")
    h0 = est_h0_union_find(series)
    return {"d_fractal": d_frac, "d_intrinsic": d_intr, "spread": spread, "h0_uf": h0}


def evaluate_against_nulls(
    series: np.ndarray,
    n_null: int = 39,
    seed: int = 42,
) -> Dict[str, Any]:
    xf = _finite(series)
    obs = compute_triangulation_metrics(xf)
    phi = float(_ar1_lag1(xf))
    phi_sim = float(np.clip(phi, -0.98, 0.98)) if math.isfinite(phi) else 0.0
    mean_y = float(np.mean(xf))
    std_y = float(np.std(xf, ddof=1)) if len(xf) > 1 else 1.0

    rng_perm = np.random.default_rng(np.random.SeedSequence([seed, 101]))
    rng_ar1 = np.random.default_rng(np.random.SeedSequence([seed, 202]))

    perm_spreads: List[float] = []
    ar1_spreads: List[float] = []
    perm_h0: List[float] = []
    ar1_h0: List[float] = []

    for _ in range(n_null):
        yp = rng_perm.permutation(xf)
        mp = compute_triangulation_metrics(yp)
        if math.isfinite(mp["spread"]):
            perm_spreads.append(mp["spread"])
        if math.isfinite(mp["h0_uf"]):
            perm_h0.append(mp["h0_uf"])

        ya = mean_y + _simulate_ar1(len(xf), phi_sim, max(std_y, 1e-6), rng_ar1)
        ma = compute_triangulation_metrics(ya)
        if math.isfinite(ma["spread"]):
            ar1_spreads.append(ma["spread"])
        if math.isfinite(ma["h0_uf"]):
            ar1_h0.append(ma["h0_uf"])

    def _null_stats(obs_val: float, null_vals: List[float]) -> Dict[str, Any]:
        if not math.isfinite(obs_val) or len(null_vals) < 5:
            return {"null_med": None, "delta": None, "z": None, "p": None}
        arr = np.asarray(null_vals, dtype=float)
        med = float(np.median(arr))
        sd = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
        delta = float(obs_val - med)
        z = float(delta / max(sd, 1e-6))
        p = float((1 + int(np.sum(np.abs(arr - med) >= abs(delta)))) / (len(arr) + 1))
        return {
            "null_med": round(med, 3),
            "delta": round(delta, 3),
            "z": round(z, 2),
            "p": round(p, 4),
        }

    return {
        "n": len(xf),
        "phi1": round(phi, 3) if math.isfinite(phi) else None,
        "d_fractal": round(obs["d_fractal"], 3) if math.isfinite(obs["d_fractal"]) else None,
        "d_intrinsic": round(obs["d_intrinsic"], 3) if math.isfinite(obs["d_intrinsic"]) else None,
        "spread_obs": round(obs["spread"], 3) if math.isfinite(obs["spread"]) else None,
        "h0_uf_obs": round(obs["h0_uf"], 3) if math.isfinite(obs["h0_uf"]) else None,
        "spread_perm": _null_stats(obs["spread"], perm_spreads),
        "spread_ar1": _null_stats(obs["spread"], ar1_spreads),
        "h0_perm": _null_stats(obs["h0_uf"], perm_h0),
        "h0_ar1": _null_stats(obs["h0_uf"], ar1_h0),
    }


def generate_lorenz_x(n: int = 400, seed: int = 42) -> np.ndarray:
    """Lorenz-63 chaotic attractor X coordinate (RK4, dt=0.02, after burn-in)."""
    sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0
    dt = 0.02
    state = np.array([1.0, 1.0, 1.0], dtype=float)

    def f(s: np.ndarray) -> np.ndarray:
        return np.array([sigma * (s[1] - s[0]), s[0] * (rho - s[2]) - s[1], s[0] * s[1] - beta * s[2]])

    out = []
    for i in range(n + 500):
        k1 = f(state)
        k2 = f(state + 0.5 * dt * k1)
        k3 = f(state + 0.5 * dt * k2)
        k4 = f(state + dt * k3)
        state = state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        if i >= 500:
            out.append(state[0])
    return np.asarray(out, dtype=float)


def generate_logistic_chaos(n: int = 300, r: float = 3.92) -> np.ndarray:
    x = 0.37
    out = []
    for i in range(n + 200):
        x = r * x * (1.0 - x)
        if i >= 200:
            out.append(x)
    return np.asarray(out, dtype=float)


def main() -> None:
    out_dir = ROOT / "results" / "triangulation_study"
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    # Synthetic linear & null controls
    ar1_05 = np.zeros(300)
    ar1_09 = np.zeros(300)
    for i in range(1, 300):
        ar1_05[i] = 0.5 * ar1_05[i - 1] + rng.normal(0.0, 1.0)
        ar1_09[i] = 0.9 * ar1_09[i - 1] + rng.normal(0.0, 1.0)
    t300 = np.linspace(0.0, 10.0 * np.pi, 300)

    series_list: List[Tuple[str, str, np.ndarray]] = [
        # Linear / Null controls
        ("white_noise_n300", "LINEAR_NULL", rng.normal(0.0, 1.0, size=300)),
        ("ar1_phi05_n300", "LINEAR_NULL", ar1_05),
        ("ar1_phi09_n300", "LINEAR_NULL", ar1_09),
        ("random_walk_n300", "LINEAR_NULL", np.cumsum(rng.normal(0.0, 1.0, size=300))),
        ("pure_sine_n300", "LINEAR_NULL", np.sin(t300) + rng.normal(0.0, 0.05, size=300)),
        ("linear_trend_n300", "LINEAR_NULL", np.linspace(0.0, 10.0, 300) + rng.normal(0.0, 0.2, size=300)),
        # Physical nonlinear / chaotic systems
        ("lorenz_63_chaos", "PHYSICS_NL", generate_lorenz_x(400)),
        ("logistic_r392_chaos", "PHYSICS_NL", generate_logistic_chaos(300, r=3.92)),
    ]

    # Reuse high-res physical series if generated by run_sota_benchmark, else generate quickly
    phys_dir = ROOT / "results" / "sota_benchmark" / "physics_series"
    for fn, col, label in [
        ("ising_2d_L24_n100.csv", "Magnetization", "ising_2d_L24"),
        ("kuramoto_n80.csv", "OrderParameter", "kuramoto_n80"),
        ("logistic_n120.csv", "WindowVar", "logistic_bifurc"),
    ]:
        p = phys_dir / fn
        if p.exists():
            series_list.append((label, "PHYSICS_NL", pd.read_csv(p)[col].to_numpy(dtype=float)))

    # Real empirical series
    real_specs = [
        ("real_nile_flow", "REAL", ROOT / "datasets_real/real_nile_flow.csv", "flow"),
        ("real_gpu_sgemm", "REAL", ROOT / "datasets_real/real_gpu_sgemm_kernel.csv", "mean_ms"),
        ("real_arctic_seaice", "REAL", ROOT / "datasets_real/real_arctic_seaice.csv", "extent_m_km2"),
        ("real_dowjones", "REAL", ROOT / "datasets_real/real_dowjones.csv", "index_price"),
        ("real_fungi_yeast", "REAL", ROOT / "datasets_real/real_fungi_yeast.csv", "mit"),
        ("holdout_brain_rh", "REAL_NEG", ROOT / "datasets_holdout_v740/holdout_v740_brain_net2_rh.csv", "bold_net2_node1_rh"),
        ("holdout_satl_press", "REAL_NEG", ROOT / "datasets_holdout_v740/holdout_v740_south_atlantic_pressure.csv", "pressure_msl"),
    ]
    for name, grp, path, col in real_specs:
        series_list.append((name, grp, pd.read_csv(path)[col].to_numpy(dtype=float)))

    t_start = time.time()
    rows: List[Dict[str, Any]] = []
    for name, group, arr in series_list:
        ev = evaluate_against_nulls(arr, n_null=39, seed=42)
        sp_p = ev["spread_perm"]
        sp_a = ev["spread_ar1"]
        h0_p = ev["h0_perm"]
        h0_a = ev["h0_ar1"]
        row = {
            "series": name,
            "group": group,
            "n": ev["n"],
            "phi1": ev["phi1"],
            "d_fractal": ev["d_fractal"],
            "d_intrinsic": ev["d_intrinsic"],
            "spread_obs": ev["spread_obs"],
            "delta_perm": sp_p["delta"],
            "z_perm": sp_p["z"],
            "p_perm": sp_p["p"],
            "delta_ar1": sp_a["delta"],
            "z_ar1": sp_a["z"],
            "p_ar1": sp_a["p"],
            "h0_uf_obs": ev["h0_uf_obs"],
            "h0_p_perm": h0_p["p"],
            "h0_p_ar1": h0_a["p"],
        }
        rows.append(row)
        print(
            f"{group:11s} | {name:20s} | phi={ev['phi1']} | d_f={ev['d_fractal']} d_i={ev['d_intrinsic']} spread={ev['spread_obs']} | "
            f"perm: d={sp_p['delta']} p={sp_p['p']} | AR1: d={sp_a['delta']} p={sp_a['p']} | "
            f"H0={ev['h0_uf_obs']} (p_perm={h0_p['p']}, p_ar1={h0_a['p']})",
            flush=True,
        )

    df_out = pd.DataFrame(rows)
    df_out.to_csv(out_dir / "triangulation_falsification.csv", index=False)

    # Group-level summary
    summary = {}
    for grp, sub in df_out.groupby("group"):
        summary[grp] = {
            "n_series": int(len(sub)),
            "spread_sig_perm_005": int((sub["p_perm"].fillna(1.0) <= 0.05).sum()),
            "spread_sig_ar1_005": int((sub["p_ar1"].fillna(1.0) <= 0.05).sum()),
            "h0_sig_perm_005": int((sub["h0_p_perm"].fillna(1.0) <= 0.05).sum()),
            "h0_sig_ar1_005": int((sub["h0_p_ar1"].fillna(1.0) <= 0.05).sum()),
        }
    elapsed = round(time.time() - t_start, 2)
    (out_dir / "triangulation_summary.json").write_text(
        json.dumps({"elapsed_s": elapsed, "n_null": 39, "summary_by_group": summary, "rows": rows}, indent=2),
        encoding="utf-8",
        newline="\n",
    )

    md = [
        "# Étude de Falsification — Triangulation 3 Ancres (`d_intrinsic − d_fractal`) & `H0_UnionFind`",
        "",
        f"Évaluation sur **{len(rows)} séries** (`n_null = 39` permutations + `n_null = 39` substituts AR(1) appariés, plancher `p = 1/40 = 0.025`, durée `{elapsed} s`).",
        "",
        "## Synthèse par famille (taux de significativité à `p <= 0.05`)",
        "",
        "| Famille | Nb séries | `spread` vs Permutation | `spread` vs AR(1) | `H0_UnionFind` vs Permutation | `H0_UnionFind` vs AR(1) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for grp, st in summary.items():
        md.append(
            f"| `{grp}` | {st['n_series']} | {st['spread_sig_perm_005']}/{st['n_series']} | "
            f"{st['spread_sig_ar1_005']}/{st['n_series']} | {st['h0_sig_perm_005']}/{st['n_series']} | "
            f"{st['h0_sig_ar1_005']}/{st['n_series']} |"
        )
    md += [
        "",
        "## Résultats détaillés",
        "",
        "| Série | Famille | $\\phi_1$ | `d_frac` | `d_intr` | `spread` | $\\Delta_{\\text{perm}}$ (`p`) | $\\Delta_{\\text{AR1}}$ (`p`) | `H0_UF` (`p_perm` / `p_ar1`) |",
        "|---|---|---:|---:|---:|---:|---|---|---|",
    ]
    for r in rows:
        md.append(
            f"| `{r['series']}` | {r['group']} | {r['phi1']} | {r['d_fractal']} | {r['d_intrinsic']} | {r['spread_obs']} | "
            f"`{r['delta_perm']}` (`{r['p_perm']}`) | `{r['delta_ar1']}` (`{r['p_ar1']}`) | "
            f"`{r['h0_uf_obs']}` (`{r['h0_p_perm']}` / `{r['h0_p_ar1']}`) |"
        )
    (out_dir / "triangulation_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\nTriangulation study complete in {elapsed}s. Summary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
