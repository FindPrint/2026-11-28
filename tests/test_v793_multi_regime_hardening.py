# -*- coding: utf-8 -*-
"""TDD tests for v7.9.3 detect_multi_regime() hardening against smooth curves, irregular grids, and volatility nulls."""

from __future__ import annotations

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze
from universal_log.falsification import detect_multi_regime


def _irreg_jump_grid(n: int, jump_idx: int, ratio: float) -> np.ndarray:
    dx = np.ones(n - 1, dtype=float)
    dx[jump_idx:] = ratio
    return np.concatenate([[0.0], np.cumsum(dx)])


def _irreg_exp_grid(n: int, rng: np.random.Generator) -> np.ndarray:
    dx = rng.exponential(scale=1.0, size=n - 1) + 0.05
    return np.concatenate([[0.0], np.cumsum(dx)])


def test_detect_multi_regime_rejects_irregular_cadence_and_smooth_curves():
    rng = np.random.default_rng(79301)

    # 1. Constant physical slope across 5x cadence jump (used to trip index-space detrended_jump)
    x_cad = _irreg_jump_grid(220, 95, 5.0)
    y_cad = 0.08 * x_cad + rng.normal(0.0, 0.25, 220)
    mr_cad = detect_multi_regime(x_cad, y_cad, seed=42)
    assert mr_cad["n_breaks"] == 0, f"Cadence-jump line tripped multi_regime: {mr_cad}"

    # 2. Exponential-grid low-noise convex curve u^1.5 (must lose to H0_quad)
    x_pow = _irreg_exp_grid(220, rng)
    u_pow = x_pow / x_pow[-1] * 10.0
    y_pow = u_pow ** 1.5 + rng.normal(0.0, 0.05, 220)
    mr_pow = detect_multi_regime(x_pow, y_pow, seed=42)
    assert mr_pow["n_breaks"] == 0, f"Low-noise u^1.5 curve tripped multi_regime: {mr_pow}"

    # 3. Smooth irregular log curve and smooth cubic curve (must be rejected)
    x_log = _irreg_jump_grid(220, 95, 4.0) + 1.0
    y_log = 8.0 * np.log(x_log) + rng.normal(0.0, 0.05, 220)
    mr_log = detect_multi_regime(x_log, y_log, seed=42)
    assert mr_log["n_breaks"] == 0, f"Smooth irregular log curve tripped multi_regime: {mr_log}"

    x_cub = _irreg_exp_grid(220, rng)
    u_cub = x_cub / x_cub[-1] * 4.0
    y_cub = 0.5 * u_cub + 0.25 * (u_cub ** 3) + rng.normal(0.0, 0.25, 220)
    mr_cub = detect_multi_regime(x_cub, y_cub, seed=42)
    assert mr_cub["n_breaks"] == 0, f"Smooth irregular cubic curve tripped multi_regime: {mr_cub}"


def test_analyze_rejects_integrated_and_ar1_drift_volatility_mr_nulls(tmp_path):
    def _cfg(sub: str) -> UniversalConfig:
        return UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / sub), verbose=False)

    # 1. Irregular random walk (seed chosen cleanly outside holdout ranges)
    rng_rw = np.random.default_rng(79311)
    x_rw = _irreg_exp_grid(240, rng_rw)
    y_rw = np.cumsum(rng_rw.normal(0.0, 0.8, 240))
    res_rw = analyze(pd.DataFrame({"t": x_rw, "y": y_rw}), control="t", target="y", config=_cfg("rw"))
    assert res_rw["grade"]["grade"] in ("C", "D")
    assert res_rw["multi_regime"]["n_breaks"] == 0, (
        f"RW null produced spurious multi_regime break: {res_rw['multi_regime']}"
    )

    # 2. Irregular AR(1) phi=0.85 + linear drift
    rng_ar = np.random.default_rng(79312)
    x_ar = _irreg_jump_grid(240, 100, 3.0)
    eps_ar = rng_ar.normal(0.0, 1.0, 240)
    ar = np.zeros(240, dtype=float)
    for i in range(1, 240):
        ar[i] = 0.85 * ar[i - 1] + eps_ar[i]
    y_ar = 0.04 * x_ar + ar
    res_ar = analyze(pd.DataFrame({"t": x_ar, "y": y_ar}), control="t", target="y", config=_cfg("ar1_drift"))
    assert res_ar["grade"]["grade"] in ("C", "D")
    assert res_ar["multi_regime"]["n_breaks"] == 0, (
        f"AR(1)+drift null produced spurious multi_regime break: {res_ar['multi_regime']}"
    )

    # 3. Irregular ARIMA(1,1,0)
    rng_ari = np.random.default_rng(79313)
    x_ari = _irreg_exp_grid(240, rng_ari)
    w = np.zeros(240, dtype=float)
    e = rng_ari.normal(0.0, 1.0, 240)
    for i in range(1, 240):
        w[i] = 0.55 * w[i - 1] + e[i]
    y_ari = np.cumsum(w)
    res_ari = analyze(pd.DataFrame({"t": x_ari, "y": y_ari}), control="t", target="y", config=_cfg("arima"))
    assert res_ari["grade"]["grade"] in ("C", "D")
    assert res_ari["multi_regime"]["n_breaks"] == 0, (
        f"ARIMA(1,1,0) null produced spurious multi_regime break: {res_ari['multi_regime']}"
    )


def test_multi_regime_preserves_true_discrete_and_volatility_breaks(tmp_path):
    def _cfg(sub: str) -> UniversalConfig:
        return UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / sub), verbose=False)

    rng = np.random.default_rng(79321)

    # 1. Irregular staircase (2 upward shifts at 100 & 200 across 4x cadence jump at 120)
    x_st = _irreg_jump_grid(300, 120, 4.0)
    idx = np.arange(300)
    y_st = rng.normal(0.0, 1.0, 300) + np.where(idx >= 100, 3.0, 0.0) + np.where(idx >= 200, 3.0, 0.0)
    mr_st = detect_multi_regime(x_st, y_st, seed=42)
    b_st = [b["idx"] for b in mr_st["breakpoints"]]
    assert mr_st["n_breaks"] == 2
    assert any(abs(b - 100) <= 8 for b in b_st)
    assert any(abs(b - 200) <= 8 for b in b_st)

    # 2. Irregular boxcar (up at 100, down at 200)
    y_box = rng.normal(0.0, 1.0, 300) + np.where((idx >= 100) & (idx < 200), 3.0, 0.0)
    mr_box = detect_multi_regime(x_st, y_box, seed=42)
    b_box = [b["idx"] for b in mr_box["breakpoints"]]
    assert mr_box["n_breaks"] == 2
    assert any(abs(b - 100) <= 8 for b in b_box)
    assert any(abs(b - 200) <= 8 for b in b_box)

    # 3. True steep sigmoid transition must remain detected (k = 1)
    x_sig = np.linspace(-6.0, 6.0, 220)
    y_sig = 6.0 / (1.0 + np.exp(-2.5 * x_sig)) + rng.normal(0.0, 0.3, 220)
    mr_sig = detect_multi_regime(x_sig, y_sig, seed=42)
    assert mr_sig["n_breaks"] == 1
    assert abs(mr_sig["breakpoints"][0]["idx"] - 110) <= 10

    # 4. True 2-break volatility boxcar on a random walk through analyze()
    sig_rw = np.where((idx >= 100) & (idx < 200), 2.8, 0.4)
    y_v2 = np.cumsum(rng.normal(0.0, sig_rw, 300))
    res_v2 = analyze(pd.DataFrame({"t": x_st, "y": y_v2}), control="t", target="y", config=_cfg("vol_box2"))
    assert res_v2["scan"]["detector"] == "volatility_shift"
    assert res_v2["multi_regime"]["n_breaks"] == 2, f"Expected 2 volatility breaks, got {res_v2['multi_regime']}"
    b_v2 = [b["idx"] for b in res_v2["multi_regime"]["breakpoints"]]
    assert any(abs(b - 100) <= 12 for b in b_v2)
    assert any(abs(b - 200) <= 12 for b in b_v2)

    # 5. True 1-break volatility jump on a random walk through analyze()
    x_v1 = np.arange(260, dtype=float)
    eps_v1 = np.random.default_rng(79322).normal(0.0, np.where(x_v1 >= 140, 2.8, 0.35), 260)
    y_v1 = np.cumsum(eps_v1)
    res_v1 = analyze(pd.DataFrame({"t": x_v1, "y": y_v1}), control="t", target="y", config=_cfg("vol_1brk"))
    assert res_v1["scan"]["detector"] == "volatility_shift"
    assert res_v1["multi_regime"]["n_breaks"] == 1, f"Expected 1 volatility break, got {res_v1['multi_regime']}"
    assert abs(res_v1["multi_regime"]["breakpoints"][0]["idx"] - 140) <= 12
