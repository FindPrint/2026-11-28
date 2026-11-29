# -*- coding: utf-8 -*-
"""TDD tests for v7.9.2 physical-axis within_regime_ar1() (two_lines_x)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze
from universal_log.detection import within_regime_ar1


def _irreg_jump_grid(n: int, jump_idx: int, ratio: float) -> np.ndarray:
    dx = np.ones(n - 1, dtype=float)
    dx[jump_idx:] = ratio
    return np.concatenate([[0.0], np.cumsum(dx)])


def test_within_regime_ar1_physical_axis_invariance_and_models():
    rng = np.random.default_rng(79201)
    n = 220

    # 1. On any regular grid, two_lines_x matches row_index identically (up to float precision)
    x_reg = 10.0 + 2.5 * np.arange(n, dtype=float)
    y_reg = 0.05 * x_reg + 0.08 * np.maximum(x_reg - x_reg[110], 0.0) + rng.normal(0.0, 0.3, n)
    phi_idx = within_regime_ar1(y_reg, 110, control=x_reg, residual_model="row_index")
    phi_two = within_regime_ar1(y_reg, 110, control=x_reg, residual_model="two_lines_x")
    assert abs(phi_two - phi_idx) < 1e-12

    # 2. On an irregular-cadence true slope break (cadence jump inside left regime),
    #    row_index inflates phi_within > 0.45 while two_lines_x recovers ~0 white-noise residuals
    x_irreg = _irreg_jump_grid(n, 85, 4.0)
    y_irreg = 0.14 * x_irreg - 0.10 * np.maximum(x_irreg - x_irreg[115], 0.0) + rng.normal(0.0, 0.25, n)
    phi_row_ir = within_regime_ar1(y_irreg, 115, control=x_irreg, residual_model="row_index")
    phi_two_ir = within_regime_ar1(y_irreg, 115, control=x_irreg)  # default two_lines_x
    phi_hinge_ir = within_regime_ar1(y_irreg, 115, control=x_irreg, residual_model="continuous_hinge_x")
    assert phi_row_ir > 0.45, f"Expected row_index inflation > 0.45, got {phi_row_ir}"
    assert phi_two_ir < 0.20, f"Expected physical two_lines_x < 0.20, got {phi_two_ir}"
    assert phi_hinge_ir < 0.35, f"Expected physical continuous_hinge_x < 0.35, got {phi_hinge_ir}"

    # 3. On a smooth irregular parabola, physical-axis residuals remain strongly autocorrelated (> 0.50)
    u = x_irreg / x_irreg[-1] * 10.0
    y_parab = 0.5 * u + 0.25 * (u ** 2) + rng.normal(0.0, 0.25, n)
    phi_parab = within_regime_ar1(y_parab, 110, control=x_irreg)
    assert phi_parab > 0.50, f"Expected smooth irregular parabola phi_within > 0.50, got {phi_parab}"


def test_v792_recovers_irregular_cadence_slope_break_end_to_end(tmp_path):
    rng = np.random.default_rng(79202)
    n = 220
    x = _irreg_jump_grid(n, 85, 4.0)
    x0 = float(x[115])
    y = 0.14 * x - 0.10 * np.maximum(x - x0, 0.0) + rng.normal(0.0, 0.25, n)
    cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / "irreg_slope"), verbose=False)
    res = analyze(pd.DataFrame({"t": x, "y": y}), control="t", target="y", config=cfg)

    assert res["scan"]["detector"] == "slope_break"
    assert res["grade"]["grade"] in ("A", "B")
    assert abs(float(res["scan"]["control_value"]) - x0) <= 20.0
    sb = res["structural_scans"]["slope_break"]
    assert sb["phi_within_model"] == "two_lines_x"
    assert float(sb["phi_within"]) < 0.25
    assert res["falsification"]["ar1_surrogate_null"]["phi_within_model"] == "two_lines_x"


def test_v792_rejects_irregular_smooth_curves_and_cadence_lines(tmp_path):
    rng = np.random.default_rng(79203)
    n = 220
    x = _irreg_jump_grid(n, 95, 4.0)
    u = x / x[-1] * 10.0

    cases = [
        ("parabola", x, 0.5 * u + 0.25 * (u ** 2) + rng.normal(0.0, 0.25, n)),
        ("log_curve", x + 1.0, 6.0 * np.log(x + 1.0) + rng.normal(0.0, 0.25, n)),
        ("cadence_line", _irreg_jump_grid(n, 100, 6.0), 0.08 * _irreg_jump_grid(n, 100, 6.0) + rng.normal(0.0, 0.25, n)),
    ]
    for name, xc, yc in cases:
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(tmp_path / name), verbose=False)
        res = analyze(pd.DataFrame({"t": xc, "y": yc}), control="t", target="y", config=cfg)
        assert res["grade"]["grade"] not in ("A", "B"), f"False A/B on {name}: {res['grade']}"
