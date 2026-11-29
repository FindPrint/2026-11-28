# -*- coding: utf-8 -*-
"""Unit tests for v7.7.0 batch vectorization parity and falsified multi-regime detection."""

from __future__ import annotations

import math
import tempfile

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze, detect_multi_regime
from universal_log.cli import describe_limits, main as cli_main
from universal_log.detection import (
    _local_linear_stats_batch,
    _local_linear_stats_vec,
    _sliding_cohen_d_batch,
    _sliding_cohen_d_vec,
)


def test_vectorized_batch_kernels_match_scalar_reference() -> None:
    rng = np.random.default_rng(2026)
    Y = rng.normal(1e5, 3.0, size=(6, 220))
    Y[:, 110:] += 9.0
    w = 30

    # Cohen's d batch vs scalar
    b_d = _sliding_cohen_d_batch(Y, w)
    s_d = np.array([float(np.nanmax(np.abs(_sliding_cohen_d_vec(row, w)[1]))) for row in Y])
    assert np.max(np.abs(b_d - s_d)) < 1e-10

    # Local linear jump & slope batch vs O(n) scalar vs explicit sliding_window_view OLS
    b_j = _local_linear_stats_batch(Y, w, stat="jump")
    b_s = _local_linear_stats_batch(Y, w, stat="slope")
    s_j = np.array([float(np.max(np.abs(_local_linear_stats_vec(row, w)[1]))) for row in Y])
    s_s = np.array([float(np.max(np.abs(_local_linear_stats_vec(row, w)[2]))) for row in Y])
    assert np.max(np.abs(b_j - s_j)) < 1e-9
    assert np.max(np.abs(b_s - s_s)) < 1e-9

    # Explicit sliding_window_view textbook reference on row 0
    win = np.lib.stride_tricks.sliding_window_view(Y[0], w)
    t = np.arange(w, dtype=float)
    tc = t - np.mean(t)
    denom = float(np.sum(tc * tc))
    ym = np.mean(win, axis=1)
    beta = np.sum((win - ym[:, None]) * tc[None, :], axis=1) / denom
    alpha = ym - beta * np.mean(t)
    sse = np.sum((win - (alpha[:, None] + beta[:, None] * t[None, :])) ** 2, axis=1)
    idx = np.arange(w, 220 - w)
    sd = np.sqrt(np.maximum((sse[idx - w] + sse[idx]) / (2 * w - 4), 1e-18))
    ref_j = float(np.max(np.abs((alpha[idx] - (alpha[idx - w] + beta[idx - w] * w)) / sd)))
    ref_s = float(np.max(np.abs((beta[idx] - beta[idx - w]) / np.maximum(sd * math.sqrt(2.0 / denom), 1e-18))))
    assert abs(s_j[0] - ref_j) < 1e-8
    assert abs(s_s[0] - ref_s) < 1e-8


def test_multi_regime_confirms_true_multi_breaks() -> None:
    t = np.arange(300, dtype=float)

    # 2-break reversible boxcar
    rng1 = np.random.default_rng(101)
    y_box = rng1.normal(0.0, 1.0, 300)
    y_box[100:200] += 3.2
    mr_box = detect_multi_regime(t, y_box, seed=42)
    assert mr_box["verdict"] == "multi_regime_confirmed"
    assert mr_box["n_breaks"] == 2
    assert mr_box["n_regimes"] == 3
    locs = [bp["idx"] for bp in mr_box["breakpoints"]]
    assert abs(locs[0] - 100) <= 5 and abs(locs[1] - 200) <= 5

    # 2-break ascending staircase (monotone overall, yet genuine local jumps!)
    rng2 = np.random.default_rng(102)
    y_stair = rng2.normal(0.0, 1.0, 300)
    y_stair[100:] += 3.2
    y_stair[200:] += 3.2
    mr_stair = detect_multi_regime(t, y_stair, seed=42)
    assert mr_stair["verdict"] == "multi_regime_confirmed"
    assert mr_stair["n_breaks"] == 2

    # 3-break alternating regimes
    rng3 = np.random.default_rng(103)
    y_alt = rng3.normal(0.0, 1.0, 300)
    y_alt[75:150] += 3.2
    y_alt[225:] += 3.2
    mr_alt = detect_multi_regime(t, y_alt, seed=42)
    assert mr_alt["verdict"] == "multi_regime_confirmed"
    assert mr_alt["n_breaks"] == 3


def test_multi_regime_rejects_nulls_and_smooth_trends() -> None:
    t = np.arange(240, dtype=float)

    # White noise
    y_wn = np.random.default_rng(201).normal(0.0, 1.0, 240)
    assert detect_multi_regime(t, y_wn, seed=42)["n_breaks"] == 0

    # Pure random walk
    y_rw = np.cumsum(np.random.default_rng(202).normal(0.0, 1.0, 240))
    assert detect_multi_regime(t, y_rw, seed=42)["n_breaks"] == 0

    # Pure sine wave
    y_sin = 3.0 * np.sin(2.0 * math.pi * t / 24.0) + np.random.default_rng(203).normal(0.0, 0.05, 240)
    assert detect_multi_regime(t, y_sin, seed=42)["n_breaks"] == 0

    # Smooth linear ramp
    y_ramp = 0.05 * t + np.random.default_rng(204).normal(0.0, 0.5, 240)
    assert detect_multi_regime(t, y_ramp, seed=42)["n_breaks"] == 0


def test_multi_regime_pipeline_integration_and_cli_flags() -> None:
    assert "Multi-regime (v7.7.0)" in describe_limits()
    with tempfile.TemporaryDirectory() as tmp:
        t = np.arange(240, dtype=float)
        y = np.random.default_rng(301).normal(0.0, 1.0, 240)
        y[80:160] += 3.5
        df = pd.DataFrame({"t": t, "y": y})
        res = analyze(df, control="t", target="y", config=UniversalConfig(mode="fast", seed=42, output_dir=tmp, verbose=False))
        assert "multi_regime" in res
        assert res["multi_regime"]["verdict"] == "multi_regime_confirmed"
        assert res["multi_regime"]["n_breaks"] == 2

        # Verify --no-multi-regime disables multi-regime segmentation cleanly
        csv_p = f"{tmp}/box.csv"
        df.to_csv(csv_p, index=False)
        res_off = cli_main(["--input", csv_p, "--control", "t", "--target", "y", "--mode", "fast", "--no-multi-regime", "--quiet", "--output", f"{tmp}/off"])
        assert res_off["multi_regime"]["status"] == "disabled"
