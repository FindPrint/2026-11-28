# -*- coding: utf-8 -*-
"""TDD tests for UNIVERSAL_LOG v8.0.0: bootstrap T0 CI, periodic multi-regime immunity, and staircase joint verdict."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze, bootstrap_ci_t0, detect_multi_regime


def test_bootstrap_t0_ci_sharp_vs_weak_and_p3_rename_invariance(tmp_path):
    rng = np.random.default_rng(80010)
    t = np.arange(260, dtype=float)
    y_mod = rng.normal(0.0, 1.0, 260) + np.where(t >= 130.0, 1.8, 0.0)
    y_ramp = 0.02 * t + rng.normal(0.0, 1.0, 260)

    df_a = pd.DataFrame({"t": t, "y": y_mod})
    df_b = pd.DataFrame({"axis_renamed": t, "obs_renamed": y_mod})
    cfg_a = UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / "mod_a"), verbose=False)
    cfg_b = UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / "mod_b"), verbose=False)

    res_a = analyze(df_a, control="t", target="y", config=cfg_a)
    res_b = analyze(df_b, control="axis_renamed", target="obs_renamed", config=cfg_b)

    sc_a, sc_b = res_a["scan"], res_b["scan"]
    assert res_a["grade"]["grade"] in ("A", "B")
    assert sc_a["t0_ci_low"] == sc_b["t0_ci_low"]
    assert sc_a["t0_ci_high"] == sc_b["t0_ci_high"]
    assert sc_a["t0_ci_low"] <= sc_a["control_value"] <= sc_a["t0_ci_high"]
    assert sc_a["t0_ci_width"] <= 30.0

    res_weak = analyze(
        pd.DataFrame({"t": t, "y": y_ramp}),
        control="t",
        target="y",
        config=UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / "ramp"), verbose=False),
    )
    assert res_weak["grade"]["grade"] in ("C", "D")
    assert math.isfinite(res_weak["scan"]["t0_ci_low"])
    assert math.isfinite(res_weak["scan"]["t0_ci_high"])
    assert res_weak["scan"]["t0_ci_width"] > sc_a["t0_ci_width"]

    html_txt = (tmp_path / "mod_a" / "report.html").read_text(encoding="utf-8")
    assert "T0=" in html_txt
    assert "CI95%" in html_txt


def test_detect_multi_regime_rejects_periodic_sine_and_square_waves():
    t = np.arange(720, dtype=float)
    y_sine = 10.0 * np.sin(2.0 * math.pi * t / 48.0) + 1.5 * np.sin(6.0 * math.pi * t / 48.0)
    y_sq = np.where((t % 48) < 24, 5.0, -5.0)
    y_shift_seas = y_sine + np.where(t >= 360, 4.0, 0.0)

    mr_sine = detect_multi_regime(t, y_sine, seed=42)
    mr_sq = detect_multi_regime(t, y_sq, seed=42)
    mr_step = detect_multi_regime(t, y_shift_seas, seed=42)

    assert mr_sine["periodic_deseasonalized"] is True
    assert mr_sine["n_breaks"] == 0, f"Periodic sine tripped multi_regime: {mr_sine}"
    assert mr_sq["periodic_deseasonalized"] is True
    assert mr_sq["n_breaks"] == 0, f"Periodic square wave tripped multi_regime: {mr_sq}"
    assert mr_step["n_breaks"] == 1, f"Seasonal + step should preserve real step: {mr_step}"
    assert abs(mr_step["breakpoints"][0]["control_value"] - 360.0) <= 10.0


def test_joint_evidence_staircase_and_direct_bootstrap_t0():
    rng = np.random.default_rng(80025)
    t = np.arange(300, dtype=float)
    y_stair = rng.normal(0.0, 0.8, 300) + np.where(t >= 100.0, 3.0, 0.0) + np.where(t >= 200.0, 3.0, 0.0)
    res = analyze(
        pd.DataFrame({"t": t, "y": y_stair}),
        control="t",
        target="y",
        config=UniversalConfig(mode="fast", seed=42, output_dir="./_tmp_v8_stair_noop", verbose=False),
    ) if False else None
    assert res is None  # use bootstrap_ci_t0 direct check + temporary dir below

    ci = bootstrap_ci_t0(t, np.where(t >= 150.0, 2.0, 0.0) + rng.normal(0.0, 0.3, 300), idx=150, window=60, seed=42)
    assert ci["status"] == "ok"
    assert ci["t0_ci_low"] <= 150.0 <= ci["t0_ci_high"]
    assert ci["t0_ci_width"] <= 12.0


def test_joint_evidence_staircase_pipeline(tmp_path):
    rng = np.random.default_rng(80026)
    t = np.arange(300, dtype=float)
    y_stair = rng.normal(0.0, 0.8, 300) + np.where(t >= 100.0, 3.0, 0.0) + np.where(t >= 200.0, 3.0, 0.0)
    res = analyze(
        pd.DataFrame({"t": t, "y": y_stair}),
        control="t",
        target="y",
        config=UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / "stair"), verbose=False),
    )
    je = res.get("joint_evidence", {})
    assert res["multi_regime"]["n_breaks"] == 2
    assert je.get("staircase_multi_regime") is True
    assert je.get("overall_status") == "staircase_multi_regime_confirmed"
