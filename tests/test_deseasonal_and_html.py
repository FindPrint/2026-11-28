# -*- coding: utf-8 -*-
"""Unit and integration tests for FFT deseasonalization and self-contained HTML reports."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze, render_html_report
from universal_log.detection import _deseasonalize_fft_dominant


def test_deseasonalize_fft_dominant_extracts_cycle_and_skips_white_noise() -> None:
    rng = np.random.default_rng(42)
    n = 360
    t = np.arange(n, dtype=float)
    y_seasonal_shift = (
        6.0 * np.sin(2.0 * np.pi * 12.0 * t / n)
        + np.where(t >= 180.0, -2.5, 0.0)
        + 0.2 * rng.normal(size=n)
    )
    out = _deseasonalize_fft_dominant(y_seasonal_shift)
    assert out is not None
    y_des, dom_frac, k_dom, removed_bins = out
    assert len(y_des) == n
    assert dom_frac >= 0.70
    assert k_dom in removed_bins
    # Seasonal amplitude suppressed: std within first 120 samples drops strongly
    assert float(np.std(y_des[:120])) < 0.35 * float(np.std(y_seasonal_shift[:120]))

    y_noise = rng.normal(size=n)
    assert _deseasonalize_fft_dominant(y_noise) is None


def test_analyze_detects_seasonal_shift_and_rejects_pure_sine(tmp_path: Path) -> None:
    rng = np.random.default_rng(7)
    n = 360
    t = np.arange(n, dtype=float)
    cfg = UniversalConfig(mode="fast", seed=42, verbose=False, output_dir=str(tmp_path / "shift"))

    y_shift = (
        6.0 * np.sin(2.0 * np.pi * 12.0 * t / n)
        + np.where(t >= 180.0, -2.5, 0.0)
        + 0.25 * rng.normal(size=n)
    )
    res_shift = analyze(pd.DataFrame({"t": t, "val": y_shift}), control="t", target="val", config=cfg)
    assert res_shift["scan"]["status"] == "ok"
    assert res_shift["scan"]["detector"] == "deseasonalized_shift"
    assert abs(res_shift["scan"]["control_value"] - 180.0) <= 15.0
    assert res_shift["scan"]["null_model"] == "target_permutation_scan"
    assert res_shift["scan"]["n_channels_family"] == 5
    assert res_shift["scan"]["p_screen"] <= 0.10
    assert res_shift["scan"]["p_refined"] is not None
    assert res_shift["scan"]["n_scan_perm_used"] == 2000
    assert res_shift["scan"]["p_channel_adjusted"] <= 0.05
    # Refined floor is finer than Stage-1 floor (0.005 * 5 = 0.0249)
    assert res_shift["scan"]["p_channel_adjusted"] < 0.01
    assert res_shift["grade"]["grade"] in ("A", "B")

    # Pure periodic wave without break must NOT refine past Stage 1 and yields Grade D
    y_pure = 6.0 * np.sin(2.0 * np.pi * 12.0 * t / n) + 0.25 * rng.normal(size=n)
    cfg_pure = UniversalConfig(mode="fast", seed=42, verbose=False, output_dir=str(tmp_path / "pure"))
    res_pure = analyze(pd.DataFrame({"t": t, "val": y_pure}), control="t", target="val", config=cfg_pure)
    assert res_pure["grade"]["grade"] == "D"
    assert res_pure["scan"]["p_screen"] > 0.10
    assert res_pure["scan"]["p_refined"] is None


def test_grade_caps_stability_walkforward_and_monotone_ar1(tmp_path: Path) -> None:
    from universal_log import grade_evidence

    cfg = UniversalConfig(mode="fast", seed=42, verbose=False)
    base_scan = {
        "status": "ok",
        "detector": "level_shift",
        "cohen_d": 3.0,
        "p_channel_adjusted": 0.0025,
        "p_scan_null": 0.0025,
        "null_model": "target_permutation_scan",
        "n_channels_family": 4,
    }
    good_wf = {"mean_f1": 0.85, "n_splits_used": 3, "n_abstentions": 0}
    good_f = {
        "multi_window": {"stability": 0.90},
        "white_noise_null": {"cohen_d": 0.2},
        "permuted_control_same_cut": {"d_permuted_median": 0.1},
        "shuffled_target_null": {"cohen_d": 0.2},
        "trend_spearman": {"rho_control_target": 0.4},
        "ar1_surrogate_null": {"phi_simulated": 0.2, "p_ar1_scan_corrected": 0.01},
        "split_half": {"opposite_significant_halves": False},
    }
    assert grade_evidence(base_scan, good_f, good_wf, cfg)["grade"] == "A"

    # Instability (< 0.60) MUST cap at C even if 4/5 other checks pass
    unstable_f = dict(good_f, multi_window={"stability": 0.20})
    assert grade_evidence(base_scan, unstable_f, good_wf, cfg)["grade"] == "C"

    # Weak walk-forward (< 0.50 or < 2 votes) MUST cap at C
    weak_wf = {"mean_f1": 0.0, "n_splits_used": 1, "n_abstentions": 3}
    assert grade_evidence(base_scan, good_f, weak_wf, cfg)["grade"] == "C"

    # Monotonic trend (|rho| >= 0.85) on level_shift -> cap at C even without AR(1) failure
    mono_f = dict(good_f, trend_spearman={"rho_control_target": 0.95})
    assert grade_evidence(base_scan, mono_f, good_wf, cfg)["grade"] == "C"

    # Monotonic trend on level_shift with AR(1) failure also C
    mono_ar1_f = dict(
        good_f,
        trend_spearman={"rho_control_target": 0.98},
        ar1_surrogate_null={"phi_simulated": 0.96, "p_ar1_scan_corrected": 0.40},
    )
    assert grade_evidence(base_scan, mono_ar1_f, good_wf, cfg)["grade"] == "C"

    # Monotonic trend on slope_break caps at B (not C) — shape detectors get more credit
    sb_scan = dict(base_scan, detector="slope_break")
    mono_sb_f = dict(good_f, trend_spearman={"rho_control_target": 0.95})
    assert grade_evidence(sb_scan, mono_sb_f, good_wf, cfg)["grade"] == "B"

    # Compound falsification failures (v7.4.0) MUST demote to Grade D
    ar1_unstable_f = dict(
        good_f,
        multi_window={"stability": 0.20},
        ar1_surrogate_null={"phi_within": 0.85, "phi_simulated": 0.85, "surrogate_model": "ar1", "p_ar1_scan_corrected": 0.40},
    )
    assert grade_evidence(base_scan, ar1_unstable_f, good_wf, cfg)["grade"] == "D"

    arima_wf_f = dict(
        good_f,
        ar1_surrogate_null={"phi_within": 0.90, "phi_diff1": 0.55, "phi_simulated": 0.55, "surrogate_model": "arima_1_1_0", "p_ar1_scan_corrected": 0.25},
    )
    assert grade_evidence(base_scan, arima_wf_f, weak_wf, cfg)["grade"] == "D"

    unstable_split_f = dict(
        good_f,
        multi_window={"stability": 0.30},
        split_half={"opposite_significant_halves": True},
    )
    assert grade_evidence(base_scan, unstable_split_f, good_wf, cfg)["grade"] == "D"


def test_arima110_surrogate_rejects_smooth_momentum_drift(tmp_path: Path) -> None:
    rng = np.random.default_rng(123)
    n = 336
    dy = np.zeros(n + 50, dtype=float)
    eps = rng.normal(0.0, 1.0, size=n + 50)
    for i in range(1, n + 50):
        dy[i] = 0.65 * dy[i - 1] + eps[i]
    y = np.cumsum(dy[50:])
    cfg = UniversalConfig(mode="fast", seed=42, verbose=False, output_dir=str(tmp_path / "arima"))
    res = analyze(pd.DataFrame({"hour": np.arange(n, dtype=float), "pressure": y}), config=cfg)
    ar_info = res["falsification"]["ar1_surrogate_null"]
    assert ar_info["surrogate_model"] == "arima_1_1_0"
    assert res["grade"]["grade"] == "D"


def test_statistical_contract_slope_break_and_default_exploratory_gate(tmp_path: Path) -> None:
    rng = np.random.default_rng(12)
    x = np.arange(250, dtype=float)
    y = np.concatenate([0.01 * x[:150] + rng.normal(0, 0.1, 150), 1.5 + 0.03 * np.arange(100) + rng.normal(0, 0.1, 100)])
    cfg = UniversalConfig(mode="fast", seed=42, verbose=False, output_dir=str(tmp_path / "sb"))
    res = analyze(pd.DataFrame({"time": x, "value": y}), config=cfg)

    sc = res["scan"]
    assert sc["detector"] == "slope_break"
    assert sc["stat_kind"] == "slope_per_control_unit"
    assert sc["null_model"].startswith("residual_block_permutation_scan")
    assert sc["p_permutation_scan_corrected"] is None
    assert 0.0 < sc["p_residual_block_perm_scan"] <= 0.05
    assert sc["p_channel_adjusted"] <= 0.05
    assert abs(sc["post_stat"]) > abs(sc["pre_stat"])
    assert res["levels"]["L5_complexity"]["status"] == "ok"
    assert res["levels"]["L5_complexity"]["mode"] == "single_pass_contrast"
    assert res["levels"]["L5_complexity"]["exploratory"] is False
    assert "contrast" in res["levels"]["L5_complexity"]
    assert res["levels"]["L5_complexity"]["n_estimators_evaluated"] == 13
    assert res["falsification"]["white_noise_null"]["detector_matched"] == "slope_break"
    assert res["falsification"]["shuffled_target_null"]["detector_matched"] == "slope_break"
    assert res["invariance_rename_test"]["passed"] is True
    assert res["levels"]["L7_interactions"]["status"] == "disabled_by_default"
    assert "Slope (per_unit_time)" in (tmp_path / "sb" / "report.html").read_text(encoding="utf-8")
    assert "slope (per_unit_time)" in (tmp_path / "sb" / "report.txt").read_text(encoding="utf-8")
    # L5 roughness contrast appears in report.txt
    report_txt = (tmp_path / "sb" / "report.txt").read_text(encoding="utf-8")
    assert "L5 roughness contrast" in report_txt

    # Explicit opt-in runs exploratory L5/L7 diagnostics
    cfg_on = UniversalConfig(mode="fast", seed=42, verbose=False, run_complexity_diagnostics=True, output_dir=str(tmp_path / "sb_on"))
    res_on = analyze(pd.DataFrame({"time": x, "value": y}), config=cfg_on)
    assert res_on["levels"]["L5_complexity"]["status"] == "ok"
    assert res_on["levels"]["L7_interactions"]["status"] == "ok"
    assert "contrast" in res_on["levels"]["L5_complexity"]
    assert res_on["levels"]["L5_complexity"].get("n_dimension_estimators_finite", 0) > 0
    report_on_txt = (tmp_path / "sb_on" / "report.txt").read_text(encoding="utf-8")
    assert "L5 roughness contrast" in report_on_txt
    assert "L7 interactions (exploratory)" in report_on_txt


def test_report_html_generated_self_contained_and_escaped(tmp_path: Path) -> None:
    rng = np.random.default_rng(9)
    n = 360
    t = np.arange(n, dtype=float)
    y = (
        5.5 * np.sin(2.0 * np.pi * 10.0 * t / n)
        + np.where(t >= 180.0, 2.5, 0.0)
        + 0.2 * rng.normal(size=n)
    )
    # Also test HTML escaping on potentially adversarial column names
    df = pd.DataFrame({"time_<x>": t, "<script>alert(1)</script>": y})
    out_dir = tmp_path / "html_out"
    cfg = UniversalConfig(mode="fast", seed=42, verbose=False, output_dir=str(out_dir))
    res = analyze(df, config=cfg)

    html_file = out_dir / "report.html"
    assert html_file.exists()
    content = html_file.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in content
    assert 'id="raw_chart"' in content
    assert 'id="active_chart"' in content
    assert "deseasonalized_shift" in content
    assert f"Evidence Grade {res['grade']['grade']}" in content
    # Adversarial script tag in column name must be escaped
    assert "<script>alert(1)</script>" not in content
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in content
    # Rendered offline without CDN scripts
    assert "cdn." not in content.lower()
    # Direct helper call returns matching standalone string
    direct_html = render_html_report(res, t, y, active_target=y)
    assert "UNIVERSAL_LOG" in direct_html
