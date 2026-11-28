# -*- coding: utf-8 -*-
"""Unit & empirical regression tests for Voie 1.1 (v6.6.0 holographic calibrated)."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V660_PATH = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"


def _load_v660():
    spec = importlib.util.spec_from_file_location("v660_cal", V660_PATH)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["v660_cal"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_v660_rejects_white_noise_null(tmp_path):
    """Fixes v6.5.0 defect: pure white noise must NOT be labeled 'criticality' or ROBUSTE."""
    mod = _load_v660()
    res = mod.analyze_voie1_calibrated(
        str(ROOT / "datasets/null_data.csv"),
        control="time",
        target="value",
        n_null=25,
        seed=42,
        output_dir=str(tmp_path / "null"),
    )
    assert res["status"] == "ok"
    assert res["L7b_robustesse"]["verdict"] == "REJETE_NUL"
    assert res["holographic_tension_calibrated"]["dominant_regime"] == "null_indistinguishable"
    assert res["elapsed_seconds"] < 20.0
    assert (tmp_path / "null" / "v660_results.json").exists()
    assert (tmp_path / "null" / "v660_report.txt").exists()


def test_v660_demo_step_is_robuste_and_fast(tmp_path):
    """Fixes v6.5.0 L7b defect: clean step must yield ROBUSTE and locate T0=100."""
    mod = _load_v660()
    res = mod.analyze_voie1_calibrated(
        str(ROOT / "datasets/demo_step.csv"),
        control="time",
        target="value",
        n_null=25,
        seed=42,
        output_dir=str(tmp_path / "step"),
    )
    assert res["L7b_robustesse"]["verdict"] == "ROBUSTE"
    assert abs(res["threshold"]["T0_raw"] - 100.0) <= 5.0
    assert math.isfinite(res["holographic_tension_calibrated"]["D_vector"]["H0_UnionFind"])
    assert res["elapsed_seconds"] < 20.0


def test_v660_nile_robuste_and_pressure_rejected(tmp_path):
    """Real Nile flow yields ROBUSTE near 1899; hourly ocean pressure negative control is rejected."""
    mod = _load_v660()
    nile = mod.analyze_voie1_calibrated(
        str(ROOT / "datasets_real/real_nile_flow.csv"),
        control="year",
        target="flow",
        n_null=25,
        seed=42,
        output_dir=str(tmp_path / "nile"),
    )
    assert nile["L7b_robustesse"]["verdict"] == "ROBUSTE"
    assert abs(nile["threshold"]["T0_raw"] - 1899.0) <= 3.0

    press = mod.analyze_voie1_calibrated(
        str(ROOT / "datasets_holdout_v740/holdout_v740_south_atlantic_pressure.csv"),
        control="hour_index",
        target="pressure_msl",
        n_null=25,
        seed=42,
        output_dir=str(tmp_path / "press"),
    )
    assert press["L7b_robustesse"]["verdict"] in ("REJETE_NUL", "FRAGILE")
    assert press["holographic_tension_calibrated"]["dominant_regime"] != "nonlinear_divergence"
