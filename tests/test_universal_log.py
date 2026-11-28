#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Comprehensive integration, falsification, and reproducibility tests for UNIVERSAL_LOG."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from universal_log import (
    UniversalConfig,
    analyze,
    demo_dataset,
    load_universal_dataset,
    predict_universal,
)


class TestDatasetInference:
    """Verify automatic column inference, NaN handling, and flux exclusion."""

    def test_auto_infer_and_nan_drop(self):
        rng = np.random.default_rng(7)
        df = pd.DataFrame({"time": np.arange(100), "value": rng.normal(0, 1, 100)})
        df.loc[10:15, "value"] = np.nan
        ds = load_universal_dataset(df)
        assert ds.control_name == "time"
        assert ds.target_name == "value"
        assert ds.n == 94
        assert ds.dropped_rows == 6

    def test_multivariate_fluxes_exclude_control(self):
        rng = np.random.default_rng(8)
        df = pd.DataFrame(
            {
                "time": np.arange(100),
                "signal1": rng.normal(0, 1, 100),
                "signal2": rng.normal(0, 1, 100),
                "signal3": rng.normal(0, 1, 100),
            }
        )
        ds = load_universal_dataset(df, control="time", target="signal1")
        assert ds.flux_names == ["signal1", "signal2", "signal3"]


class TestEndToEndPipeline:
    """Verify detection accuracy, falsification rigor, and config immutability."""

    def test_step_detection_grade_a(self, tmp_path):
        cfg = UniversalConfig(mode="fast", verbose=False)
        res = analyze(demo_dataset("step", n=200, seed=42), config=cfg, output_dir=tmp_path)
        assert res["scan"]["status"] == "ok"
        assert abs(res["scan"]["control_value"] - 50.0) <= 2.0
        assert res["grade"]["grade"] == "A"
        assert res["invariance_rename_test"]["passed"] is True
        assert (tmp_path / "results.json").exists()
        assert (tmp_path / "thresholds.csv").exists()
        assert (tmp_path / "report.txt").exists()

    def test_null_data_yields_grade_d(self, tmp_path):
        cfg = UniversalConfig(mode="fast", verbose=False)
        res = analyze(demo_dataset("null", n=200, seed=42), config=cfg, output_dir=tmp_path)
        assert res["grade"]["grade"] == "D"

    def test_pure_sine_and_random_walk_never_grade_a(self, tmp_path):
        rng = np.random.default_rng(99)
        x365 = np.arange(365)
        df_sine = pd.DataFrame(
            {"day": x365, "val": 20.0 + 10.0 * np.sin(2.0 * np.pi * x365 / 365.0) + rng.normal(0, 1.5, 365)}
        )
        df_rw = pd.DataFrame(
            {"day": np.arange(300), "val": 100.0 * np.cumprod(1.0 + rng.normal(0.0002, 0.02, 300))}
        )
        cfg = UniversalConfig(mode="fast", verbose=False)
        res_sine = analyze(df_sine, config=cfg, output_dir=tmp_path / "sine")
        res_rw = analyze(df_rw, config=cfg, output_dir=tmp_path / "rw")
        assert res_sine["grade"]["grade"] in ("C", "D")
        assert res_rw["grade"]["grade"] in ("C", "D")

    def test_seasonal_step_anomaly_and_trend_slope_break(self, tmp_path):
        rng = np.random.default_rng(42)
        # Seasonal sine + step anomaly at day 200
        x365 = np.arange(365)
        y_temp = 20.0 + 10.0 * np.sin(2.0 * np.pi * x365 / 365.0) + rng.normal(0, 1.5, 365)
        y_temp[200:] += 5.0
        cfg = UniversalConfig(mode="fast", verbose=False)
        res_temp = analyze(
            pd.DataFrame({"day": x365, "temperature": y_temp}),
            config=cfg,
            output_dir=tmp_path / "temp",
        )
        assert res_temp["scan"]["detector"] == "detrended_jump"
        assert abs(res_temp["scan"]["control_value"] - 200.0) <= 5.0

        # Piecewise linear slope break at t=150
        x250 = np.arange(250)
        y_slope = np.concatenate(
            [
                0.01 * x250[:150] + rng.normal(0, 0.1, 150),
                0.01 * 150 + 0.03 * np.arange(100) + rng.normal(0, 0.1, 100),
            ]
        )
        res_slope = analyze(
            pd.DataFrame({"time": x250, "value": y_slope}),
            config=cfg,
            output_dir=tmp_path / "slope",
        )
        assert res_slope["scan"]["detector"] == "slope_break"
        assert abs(res_slope["scan"]["control_value"] - 150.0) <= 10.0

    def test_reproducibility_and_config_immutability(self, tmp_path):
        cfg = UniversalConfig(mode="fast", seed=42, verbose=False)
        ws_orig = list(cfg.window_sizes)
        df = demo_dataset("logistic", n=200, seed=42)
        r1 = analyze(df, config=cfg, output_dir=tmp_path / "r1")
        r2 = analyze(df, config=cfg, output_dir=tmp_path / "r2")
        assert list(cfg.window_sizes) == ws_orig
        assert r1["scan"]["control_value"] == r2["scan"]["control_value"]
        assert r1["scan"]["cohen_d"] == r2["scan"]["cohen_d"]
        assert r1["grade"]["grade"] == r2["grade"]["grade"]

    def test_predict_universal_refused_without_protocol_and_replications(self, tmp_path):
        cfg = UniversalConfig(mode="fast", verbose=False)
        r1 = analyze(demo_dataset("step", n=200), config=cfg, output_dir=tmp_path / "p1")
        out = predict_universal([r1] * 5, "Does pattern generalize?")
        assert out["status"] == "refused"
        assert any("question_id" in r for r in out["reasons"])
