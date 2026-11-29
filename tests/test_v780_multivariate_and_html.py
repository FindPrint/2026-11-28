# -*- coding: utf-8 -*-
"""Unit tests for UNIVERSAL_LOG v7.8.0 multivariate Cholesky surrogate and HTML/TXT rendering."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze, scan_multivariate_channels


def _corr_innov(k: int, n: int, r: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    mat = np.full((k, k), r, dtype=float)
    np.fill_diagonal(mat, 1.0)
    chol = np.linalg.cholesky(mat)
    return chol @ rng.normal(0.0, 1.0, size=(k, n))


def test_v780_multivariate_surrogate_rejects_correlated_ar1_and_rw() -> None:
    """Cholesky-coupled multivariate surrogate rejects correlated AR(1) and RW nulls."""
    n = 240
    x = np.arange(n, dtype=float)

    # Correlated AR(1) phi=0.90, r=0.70
    e_ar = _corr_innov(3, n, 0.70, seed=78101)
    ar = np.zeros((3, n), dtype=float)
    ar[:, 0] = e_ar[:, 0] / math.sqrt(1.0 - 0.90 ** 2)
    for t in range(1, n):
        ar[:, t] = 0.90 * ar[:, t - 1] + e_ar[:, t]
    res_ar = scan_multivariate_channels(
        x,
        {"c0": ar[0], "c1": ar[1], "c2": ar[2]},
        window=40,
        n_perm=80,
        n_surrogates=150,
        seed=42,
    )
    assert res_ar["status"] == "ok"
    assert res_ar["p_permutation_scan_corrected"] <= 0.05
    assert res_ar["p_multivariate_surrogate"] > 0.05
    assert res_ar["verdict"] == "rejected_autocorrelated_null"
    assert res_ar["multivariate_surrogate_null"]["mean_abs_cross_corr"] > 0.50

    # Correlated unit-root random walk r=0.70
    e_rw = _corr_innov(3, n, 0.70, seed=78102)
    rw = np.cumsum(e_rw, axis=1)
    res_rw = scan_multivariate_channels(
        x,
        {"c0": rw[0], "c1": rw[1], "c2": rw[2]},
        window=40,
        n_perm=80,
        n_surrogates=150,
        seed=42,
    )
    assert res_rw["status"] == "ok"
    assert res_rw["p_multivariate_surrogate"] > 0.05
    assert res_rw["verdict"] == "rejected_autocorrelated_null"
    assert "arima_0_1_0" in res_rw["multivariate_surrogate_null"]["per_channel_models"].values()


def test_v780_multivariate_surrogate_rejects_smooth_monotone_ramp() -> None:
    """Smooth correlated monotone ramps are flagged as rejected_monotone_trend."""
    n = 240
    x = np.arange(n, dtype=float)
    e = _corr_innov(3, n, 0.70, seed=78103) * 0.4
    ramp = 0.05 * x[None, :] + e
    res = scan_multivariate_channels(
        x,
        {"c0": ramp[0], "c1": ramp[1], "c2": ramp[2]},
        window=40,
        n_perm=80,
        n_surrogates=120,
        seed=42,
    )
    assert res["status"] == "ok"
    assert res["verdict"] == "rejected_monotone_trend"


def test_v780_multivariate_surrogate_confirms_synchronized_step() -> None:
    """True synchronized multi-channel step passes Cholesky multivariate surrogate."""
    n = 240
    x = np.arange(n, dtype=float)
    e = _corr_innov(3, n, 0.65, seed=78104)
    step = np.where(x >= 120.0, 3.0, 0.0)
    res = scan_multivariate_channels(
        x,
        {"c0": e[0] + step, "c1": e[1] + step, "c2": e[2] + step},
        window=40,
        n_perm=100,
        n_surrogates=150,
        seed=42,
    )
    assert res["status"] == "ok"
    assert res["verdict"] == "multivariate_break_confirmed"
    assert res["p_multivariate_surrogate"] <= 0.05
    assert abs(int(res["idx"]) - 120) <= 5


def test_v780_html_and_txt_reports_render_multi_regime_and_multivariate(tmp_path: Path) -> None:
    """HTML5/SVG and plain-text reports surface multi-regime and v7.8.0 multivariate results."""
    n = 260
    t = np.arange(n, dtype=float)
    rng = np.random.default_rng(78105)
    box = np.where((t >= 85) & (t < 175), 3.2, 0.0)
    df = pd.DataFrame(
        {
            "t": t,
            "y": rng.normal(0.0, 1.0, n) + box,
            "f2": rng.normal(0.0, 1.0, n) + 0.9 * box,
            "f3": rng.normal(0.0, 1.0, n) + 0.7 * box,
        }
    )
    out_dir = tmp_path / "v780_report"
    cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(out_dir), verbose=False)
    res = analyze(df, control="t", target="y", config=cfg)

    assert res["multi_regime"]["verdict"] == "multi_regime_confirmed"
    assert res["multi_regime"]["n_breaks"] == 2
    assert res["multivariate_scan"]["verdict"] == "multivariate_break_confirmed"

    html_path = out_dir / "report.html"
    txt_path = out_dir / "report.txt"
    assert html_path.exists()
    assert txt_path.exists()

    html = html_path.read_text(encoding="utf-8")
    txt = txt_path.read_text(encoding="utf-8")

    assert "Calibrated Falsified Multi-Regime Segmentation" in html
    assert "Multivariate scan (v7.8.0):" in html
    assert "multivariate_break_confirmed" in html
    assert "multi_regime_confirmed" in html
    assert "svg_multi_regime" in html

    assert "Multi-regime (v7.7.0+):" in txt
    assert "Multivariate composite:" in txt
    assert "p_surr=" in txt
