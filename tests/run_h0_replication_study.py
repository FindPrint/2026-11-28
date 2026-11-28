# -*- coding: utf-8 -*-
"""Pre-Registered Blind Replication Study of H0_UnionFind vs Permutation, AR(1), and IAAFT.

Tests whether the autonomous H0 union-find persistent-homology scaling dimension
(extracted from Voie 1, zero ripser dependency) detects genuine nonlinear dynamical
structure beyond BOTH lag-1 autocorrelation (AR(1)) AND full linear power spectrum
plus exact marginal distribution (IAAFT, Schreiber & Schmitz 1996).

Corpus: 26 unseen series (13 Linear/Stochastic Nulls vs 13 Known Nonlinear Dynamical Systems).
Strictly exploratory & honest: reports exact FPR and TPR against all three null models.

Usage:
    python tests/run_h0_replication_study.py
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

from tests.run_triangulation_study import est_h0_union_find  # noqa: E402
from universal_log.estimators import _finite, est_autocorr1  # noqa: E402
from universal_log.falsification import _simulate_ar1  # noqa: E402


# ---------------------------------------------------------------------------
# IAAFT surrogate generator (Schreiber & Schmitz 1996)
# Preserves BOTH exact marginal amplitude distribution AND linear power spectrum.
# ---------------------------------------------------------------------------
def simulate_iaaft(
    series: np.ndarray,
    rng: np.random.Generator,
    n_iter: int = 50,
    tol: float = 1e-6,
) -> np.ndarray:
    """Iterative Amplitude Adjusted Fourier Transform surrogate."""
    x = np.asarray(series, dtype=float)
    n = len(x)
    x_sorted = np.sort(x)
    target_amp = np.abs(np.fft.rfft(x))
    # Initialize with random shuffle preserving marginal distribution
    surr = rng.permutation(x)
    prev_ranks = np.argsort(np.argsort(surr))
    for _ in range(n_iter):
        # Step 1: match exact Fourier amplitudes while keeping surrogate phases
        ft = np.fft.rfft(surr)
        phases = np.angle(ft)
        matched = np.fft.irfft(target_amp * np.exp(1j * phases), n=n)
        # Step 2: rank-order remap to preserve exact marginal distribution
        ranks = np.argsort(np.argsort(matched))
        surr = x_sorted[ranks]
        if np.array_equal(ranks, prev_ranks):
            break
        if float(np.mean(np.abs(ranks - prev_ranks))) < tol * n:
            break
        prev_ranks = ranks
    return surr


def eval_h0_three_nulls(
    series: np.ndarray,
    n_null: int = 39,
    seed: int = 42,
) -> Dict[str, Any]:
    xf = _finite(series)
    n = len(xf)
    obs = est_h0_union_find(xf)
    phi = float(est_autocorr1(xf))
    phi_sim = float(np.clip(phi, -0.98, 0.98)) if math.isfinite(phi) else 0.0
    mu = float(np.mean(xf))
    sd = max(float(np.std(xf, ddof=1)) if n > 1 else 1.0, 1e-6)

    rng_p = np.random.default_rng(np.random.SeedSequence([seed, 1001]))
    rng_a = np.random.default_rng(np.random.SeedSequence([seed, 2002]))
    rng_i = np.random.default_rng(np.random.SeedSequence([seed, 3003]))

    null_p, null_a, null_i = [], [], []
    for _ in range(n_null):
        vp = est_h0_union_find(rng_p.permutation(xf))
        if math.isfinite(vp):
            null_p.append(vp)
        va = est_h0_union_find(mu + _simulate_ar1(n, phi_sim, sd, rng_a))
        if math.isfinite(va):
            null_a.append(va)
        vi = est_h0_union_find(simulate_iaaft(xf, rng_i, n_iter=50))
        if math.isfinite(vi):
            null_i.append(vi)

    def _stats(nulls: List[float]) -> Dict[str, Any]:
        if not math.isfinite(obs) or len(nulls) < 5:
            return {"null_med": None, "delta": None, "z": None, "p": None}
        arr = np.asarray(nulls, dtype=float)
        med = float(np.median(arr))
        s = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
        delta = float(obs - med)
        z = float(delta / max(s, 1e-6))
        p = float((1 + int(np.sum(np.abs(arr - med) >= abs(delta)))) / (len(arr) + 1))
        return {"null_med": round(med, 3), "delta": round(delta, 3), "z": round(z, 2), "p": round(p, 4)}

    return {
        "n": n,
        "phi1": round(phi, 3) if math.isfinite(phi) else None,
        "h0_obs": round(obs, 3) if math.isfinite(obs) else None,
        "perm": _stats(null_p),
        "ar1": _stats(null_a),
        "iaaft": _stats(null_i),
    }


# ---------------------------------------------------------------------------
# 26 Unseen Series Generators (13 Linear/Stochastic vs 13 Nonlinear Systems)
# ---------------------------------------------------------------------------
def _rk4(deriv, y0: np.ndarray, dt: float, n_steps: int, burn: int, sub: int = 1) -> np.ndarray:
    y = np.asarray(y0, dtype=float).copy()
    out = []
    total = burn + n_steps * sub
    for i in range(total):
        k1 = deriv(y, i * dt)
        k2 = deriv(y + 0.5 * dt * k1, (i + 0.5) * dt)
        k3 = deriv(y + 0.5 * dt * k2, (i + 0.5) * dt)
        k4 = deriv(y + dt * k3, (i + 1.0) * dt)
        y = y + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if i >= burn and (i - burn) % sub == 0:
            out.append(y[0])
    return np.asarray(out[:n_steps], dtype=float)


def build_replication_corpus(seed: int = 2026) -> List[Tuple[str, str, np.ndarray]]:
    rng = np.random.default_rng(seed)
    series: List[Tuple[str, str, np.ndarray]] = []

    # --- 13 LINEAR / STOCHASTIC CONTROLS ---
    series.append(("lin_white_gauss", "LINEAR_CTRL", rng.normal(0.0, 1.0, 300)))
    series.append(("lin_white_uniform", "LINEAR_CTRL", rng.uniform(-1.0, 1.0, 300)))
    series.append(("lin_white_lognormal", "LINEAR_CTRL", np.exp(rng.normal(0.0, 0.8, 300))))

    # AR(2) oscillatory linear process
    ar2 = np.zeros(350)
    for i in range(2, 350):
        ar2[i] = 1.2 * ar2[i - 1] - 0.6 * ar2[i - 2] + rng.normal(0.0, 1.0)
    series.append(("lin_ar2_osc", "LINEAR_CTRL", ar2[50:]))

    # ARMA(1,1)
    eps = rng.normal(0.0, 1.0, 350)
    arma = np.zeros(350)
    for i in range(1, 350):
        arma[i] = 0.7 * arma[i - 1] + eps[i] + 0.5 * eps[i - 1]
    series.append(("lin_arma11", "LINEAR_CTRL", arma[50:]))

    # 1/f pink noise (linear Gaussian phase-randomized)
    freqs = np.fft.rfftfreq(300)
    amp_pink = np.where(freqs > 0, 1.0 / np.sqrt(np.maximum(freqs, 1e-6)), 0.0)
    ph = rng.uniform(0.0, 2.0 * np.pi, len(freqs))
    pink = np.fft.irfft(amp_pink * np.exp(1j * ph), n=300)
    series.append(("lin_pink_1f", "LINEAR_CTRL", pink))

    # 1/f^2 Brownian random walk
    series.append(("lin_brown_rw", "LINEAR_CTRL", np.cumsum(rng.normal(0.0, 1.0, 300))))

    # GARCH(1,1) stochastic volatility
    g = np.zeros(350)
    h = np.ones(350)
    for i in range(1, 350):
        h[i] = 0.1 + 0.15 * g[i - 1] ** 2 + 0.80 * h[i - 1]
        g[i] = math.sqrt(h[i]) * rng.normal(0.0, 1.0)
    series.append(("lin_garch11", "LINEAR_CTRL", g[50:]))

    # Quasi-periodic sum of two linear sines
    t = np.linspace(0.0, 40.0, 300)
    series.append(("lin_multi_sine", "LINEAR_CTRL", np.sin(t) + 0.6 * np.sin(math.sqrt(2.0) * t) + rng.normal(0, 0.05, 300)))

    # 4 unseen real negative controls from repo
    series.append(("real_neg_brain_lh", "REAL_CTRL", pd.read_csv(ROOT / "datasets_holdout_v731/holdout_brain_bold_1_1_lh.csv")["bold_net1_node1_lh"].to_numpy(float)))
    series.append(("real_neg_pac_press", "REAL_CTRL", pd.read_csv(ROOT / "datasets_holdout_v731/holdout_pacific_pressure.csv")["pressure_msl_mean"].to_numpy(float)))
    series.append(("real_neg_midatl_p", "REAL_CTRL", pd.read_csv(ROOT / "datasets_holdout_v732/holdout_hourly_pressure_midatlantic.csv")["pressure_msl"].to_numpy(float)))
    series.append(("real_neg_indian_t", "REAL_CTRL", pd.read_csv(ROOT / "datasets_holdout_v740/holdout_v740_indian_ocean_temp.csv")["temperature_2m"].to_numpy(float)))

    # --- 13 NONLINEAR DYNAMICAL SYSTEMS ---
    # 1. Rössler chaos
    rossler = _rk4(
        lambda s, _: np.array([-s[1] - s[2], s[0] + 0.2 * s[1], 0.2 + s[2] * (s[0] - 5.7)]),
        np.array([1.0, 1.0, 1.0]), dt=0.05, n_steps=400, burn=600, sub=2,
    )
    series.append(("nl_rossler_x", "NONLINEAR", rossler))

    # 2. Hénon map
    hx, hy = 0.1, 0.1
    henon = []
    for i in range(500):
        hx, hy = 1.0 - 1.4 * hx * hx + hy, 0.3 * hx
        if i >= 200:
            henon.append(hx)
    series.append(("nl_henon_x", "NONLINEAR", np.asarray(henon)))

    # 3. Ikeda optical chaos map
    ix, iy = 0.1, 0.1
    ikeda = []
    for i in range(500):
        tn = 0.4 - 6.0 / (1.0 + ix * ix + iy * iy)
        ix, iy = 1.0 + 0.9 * (ix * math.cos(tn) - iy * math.sin(tn)), 0.9 * (ix * math.sin(tn) + iy * math.cos(tn))
        if i >= 200:
            ikeda.append(ix)
    series.append(("nl_ikeda_x", "NONLINEAR", np.asarray(ikeda)))

    # 4. Skewed tent map
    tx = 0.314159
    tent = []
    for i in range(500):
        tx = tx / 0.43 if tx < 0.43 else (1.0 - tx) / 0.57
        if i >= 200:
            tent.append(tx)
    series.append(("nl_tent_map", "NONLINEAR", np.asarray(tent)))

    # 5. Mackey-Glass delay differential chaos (tau=17)
    mg = np.full(1000, 1.2)
    tau_i = 17
    for i in range(tau_i, 999):
        mg[i + 1] = mg[i] + (0.2 * mg[i - tau_i] / (1.0 + mg[i - tau_i] ** 10) - 0.1 * mg[i])
    series.append(("nl_mackey_glass", "NONLINEAR", mg[600:1000]))

    # 6. Van der Pol nonlinear relaxation oscillator (mu=3.5)
    vdp = _rk4(
        lambda s, _: np.array([s[1], 3.5 * (1.0 - s[0] * s[0]) * s[1] - s[0]]),
        np.array([0.5, 0.0]), dt=0.05, n_steps=400, burn=400, sub=2,
    )
    series.append(("nl_van_der_pol", "NONLINEAR", vdp))

    # 7. Forced Duffing chaotic oscillator
    duff = _rk4(
        lambda s, tt: np.array([s[1], -0.25 * s[1] + s[0] - s[0] ** 3 + 0.3 * math.cos(1.2 * tt)]),
        np.array([0.2, 0.1]), dt=0.05, n_steps=400, burn=500, sub=2,
    )
    series.append(("nl_duffing_chaos", "NONLINEAR", duff))

    # 8. Stochastic double-well Kramers switching
    dw = np.zeros(800)
    dw[0] = -1.0
    dt_dw = 0.05
    for i in range(1, 800):
        dw[i] = dw[i - 1] + dt_dw * (dw[i - 1] - dw[i - 1] ** 3) + 0.35 * math.sqrt(dt_dw) * rng.normal()
    series.append(("nl_double_well", "NONLINEAR", dw[400:]))

    # 9. FitzHugh-Nagumo excitable neuron spiking
    fhn = _rk4(
        lambda s, _: np.array([s[0] - s[0] ** 3 / 3.0 - s[1] + 0.5, 0.08 * (s[0] + 0.7 - 0.8 * s[1])]),
        np.array([-1.0, -0.5]), dt=0.2, n_steps=400, burn=300, sub=1,
    )
    series.append(("nl_fitzhugh_nagumo", "NONLINEAR", fhn))

    # 10. Lotka-Volterra nonlinear predator-prey cycle
    lv = _rk4(
        lambda s, _: np.array([1.1 * s[0] - 0.4 * s[0] * s[1], 0.1 * s[0] * s[1] - 0.4 * s[1]]),
        np.array([5.0, 2.0]), dt=0.08, n_steps=400, burn=200, sub=1,
    )
    series.append(("nl_lotka_volterra", "NONLINEAR", lv))

    # 11. Chirikov standard map (K=2.2)
    cp, cth = 0.5, 0.5
    chir = []
    for i in range(500):
        cp = (cp + 2.2 * math.sin(cth)) % (2.0 * math.pi)
        cth = (cth + cp) % (2.0 * math.pi)
        if i >= 200:
            chir.append(math.sin(cth))
    series.append(("nl_chirikov_std", "NONLINEAR", np.asarray(chir)))

    # 12 & 13. Real nonlinear cycles (sunspots, lynx)
    series.append(("real_nl_sunspots", "REAL_NL", pd.read_csv(ROOT / "datasets_real/real_sunspots.csv")["sunspots"].to_numpy(float)))
    series.append(("real_nl_lynx", "REAL_NL", pd.read_csv(ROOT / "datasets_real/real_animal_lynx.csv")["lynx_trappings"].to_numpy(float)))

    return series


def main() -> None:
    out_dir = ROOT / "results" / "h0_replication"
    out_dir.mkdir(parents=True, exist_ok=True)
    corpus = build_replication_corpus(seed=2026)

    t0 = time.time()
    rows: List[Dict[str, Any]] = []
    for name, grp, arr in corpus:
        ev = eval_h0_three_nulls(arr, n_null=39, seed=42)
        row = {
            "series": name,
            "group": grp,
            "n": ev["n"],
            "phi1": ev["phi1"],
            "h0_obs": ev["h0_obs"],
            "perm_med": ev["perm"]["null_med"],
            "perm_p": ev["perm"]["p"],
            "ar1_med": ev["ar1"]["null_med"],
            "ar1_p": ev["ar1"]["p"],
            "iaaft_med": ev["iaaft"]["null_med"],
            "iaaft_delta": ev["iaaft"]["delta"],
            "iaaft_z": ev["iaaft"]["z"],
            "iaaft_p": ev["iaaft"]["p"],
        }
        rows.append(row)
        print(
            f"{grp:11s} | {name:20s} | H0={row['h0_obs']} | "
            f"perm p={row['perm_p']} | AR1 p={row['ar1_p']} | IAAFT med={row['iaaft_med']} d={row['iaaft_delta']} p={row['iaaft_p']}",
            flush=True,
        )

    elapsed = round(time.time() - t0, 2)
    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "h0_replication_results.csv", index=False)

    summary = {}
    for grp, sub in df.groupby("group"):
        summary[grp] = {
            "n_series": int(len(sub)),
            "sig_perm_005": int((sub["perm_p"].fillna(1.0) <= 0.05).sum()),
            "sig_ar1_005": int((sub["ar1_p"].fillna(1.0) <= 0.05).sum()),
            "sig_iaaft_005": int((sub["iaaft_p"].fillna(1.0) <= 0.05).sum()),
        }

    ctrl_df = df[df["group"].isin(["LINEAR_CTRL", "REAL_CTRL"])]
    nl_df = df[df["group"].isin(["NONLINEAR", "REAL_NL"])]
    agg = {
        "controls_n": int(len(ctrl_df)),
        "controls_fp_perm": int((ctrl_df["perm_p"].fillna(1.0) <= 0.05).sum()),
        "controls_fp_ar1": int((ctrl_df["ar1_p"].fillna(1.0) <= 0.05).sum()),
        "controls_fp_iaaft": int((ctrl_df["iaaft_p"].fillna(1.0) <= 0.05).sum()),
        "nonlinear_n": int(len(nl_df)),
        "nonlinear_tp_perm": int((nl_df["perm_p"].fillna(1.0) <= 0.05).sum()),
        "nonlinear_tp_ar1": int((nl_df["ar1_p"].fillna(1.0) <= 0.05).sum()),
        "nonlinear_tp_iaaft": int((nl_df["iaaft_p"].fillna(1.0) <= 0.05).sum()),
    }
    print(f"\nH0 Replication complete in {elapsed}s")
    print("AGGREGATE:", json.dumps(agg, indent=2))
    print("BY GROUP:", json.dumps(summary, indent=2))

    (out_dir / "h0_replication_summary.json").write_text(
        json.dumps({"elapsed_s": elapsed, "n_null": 39, "aggregate": agg, "by_group": summary, "rows": rows}, indent=2),
        encoding="utf-8",
        newline="\n",
    )

    md = [
        "# Réplication Aveugle de `H0_UnionFind` contre Permutation, AR(1) et IAAFT (26 séries inédites)",
        "",
        f"Protocole pré-enregistré sur **26 séries inédites** (13 contrôles linéaires/stochastiques + 13 systèmes dynamiques non-linéaires), `n_null = 39` tirages par modèle nul (plancher `p = 1/40 = 0.025`, durée `{elapsed} s`).",
        "",
        "## Synthèse globale (FPR sur 13 contrôles vs TPR sur 13 non-linéaires, `p <= 0.05`)",
        "",
        "| Modèle nul | Faux positifs (13 contrôles) | **FPR** | Détections (13 non-linéaires) | **TPR** |",
        "|---|---:|---:|---:|---:|",
        f"| Permutation temporelle | {agg['controls_fp_perm']}/{agg['controls_n']} | **{agg['controls_fp_perm']/agg['controls_n']*100:.1f} %** | {agg['nonlinear_tp_perm']}/{agg['nonlinear_n']} | **{agg['nonlinear_tp_perm']/agg['nonlinear_n']*100:.1f} %** |",
        f"| Substitut AR(1) apparié | {agg['controls_fp_ar1']}/{agg['controls_n']} | **{agg['controls_fp_ar1']/agg['controls_n']*100:.1f} %** | {agg['nonlinear_tp_ar1']}/{agg['nonlinear_n']} | **{agg['nonlinear_tp_ar1']/agg['nonlinear_n']*100:.1f} %** |",
        f"| **Substitut IAAFT (spectre complet + distribution)** | **{agg['controls_fp_iaaft']}/{agg['controls_n']}** | **{agg['controls_fp_iaaft']/agg['controls_n']*100:.1f} %** | **{agg['nonlinear_tp_iaaft']}/{agg['nonlinear_n']}** | **{agg['nonlinear_tp_iaaft']/agg['nonlinear_n']*100:.1f} %** |",
        "",
        "## Résultats détaillés",
        "",
        "| Série | Famille | $\\phi_1$ | `H0_obs` | `p_perm` | `p_AR1` | `IAAFT med` | $\\Delta_{\\text{IAAFT}}$ | `p_IAAFT` |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        md.append(
            f"| `{r['series']}` | {r['group']} | {r['phi1']} | {r['h0_obs']} | {r['perm_p']} | {r['ar1_p']} | "
            f"{r['iaaft_med']} | {r['iaaft_delta']} | **{r['iaaft_p']}** |"
        )
    (out_dir / "h0_replication_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
