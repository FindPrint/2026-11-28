#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Core unit tests for UNIVERSAL_LOG utilities, statistics, and estimators."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from universal_log import UniversalConfig, load_universal_dataset
from universal_log.data import _finite, _safe_float
from universal_log.estimators import (
    ESTIMATORS,
    UNIQUE_ESTIMATORS,
    apply_estimators,
    compute_tlog,
    est_boxcount,
    est_dfa,
    est_higuchi,
    est_lz_complexity,
    est_sample_entropy,
)
from universal_log.stats import bootstrap_ci_cohen_d, cohen_d, permutation_p_value


def test_finite_filters_nan_and_inf():
    arr = np.array([1.0, 2.0, np.nan, 4.0, np.inf, -np.inf, 6.0])
    result = _finite(arr)
    assert np.array_equal(result, np.array([1.0, 2.0, 4.0, 6.0]))


def test_safe_float():
    assert _safe_float(3.14) == 3.14
    assert _safe_float("3.14") == 3.14
    assert math.isnan(_safe_float(np.nan))
    assert math.isnan(_safe_float("invalid"))
    assert _safe_float(np.inf, default=0.0) == 0.0


def test_cohen_d_direction_and_edge_cases():
    a = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    b = np.array([6.0, 7.0, 8.0, 9.0, 10.0])
    d = cohen_d(a, b)
    assert math.isfinite(d) and d > 0.0  # (mean(b) - mean(a)) / pooled > 0
    assert cohen_d(a, a) == 0.0
    assert math.isnan(cohen_d([1.0], [2.0]))
    assert math.isfinite(cohen_d([1.0, np.nan, 3.0, 4.0], [6.0, 7.0, 8.0]))


def test_bootstrap_ci_and_permutation_p():
    a = np.array([1.0, 2.0, 3.0, 4.0, 5.0] * 10)
    b = np.array([6.0, 7.0, 8.0, 9.0, 10.0] * 10)
    d, lo, hi = bootstrap_ci_cohen_d(a, b, n_boot=80, seed=42)
    assert math.isfinite(d) and lo <= d <= hi
    p_sig = permutation_p_value(a, b, n_perm=100, seed=42)
    p_null = permutation_p_value(a, a, n_perm=100, seed=42)
    assert 0.0 < p_sig < 0.05
    assert p_null > 0.5


def test_load_dataset_and_integer_columns():
    df = pd.DataFrame({0: np.arange(80), 1: np.random.default_rng(1).normal(0, 1, 80)})
    ds = load_universal_dataset(df, control=0, target=1)
    assert ds.n == 80
    assert ds.control_name == "0"
    assert ds.target_name == "1"


def test_config_defaults_and_presets():
    cfg = UniversalConfig()
    assert cfg.seed == 42
    assert cfg.mode == "fast"
    assert cfg.n_bootstrap == 200
    assert cfg.run_estimator_validation is False
    d = cfg.to_dict()
    assert d["seed"] == 42 and d["mode"] == "fast"


def test_estimators_and_fixed_lz_boxcount():
    rng = np.random.default_rng(42)
    white = rng.normal(0.0, 1.0, 200)
    line = np.linspace(0.0, 10.0, 200)
    assert est_lz_complexity(white) > 3.0 * est_lz_complexity(line)
    assert est_boxcount(white) > est_boxcount(line) + 0.2
    assert math.isfinite(est_higuchi(white))
    assert math.isfinite(est_dfa(white))
    assert math.isfinite(est_sample_entropy(white))
    res = apply_estimators(white)
    assert len(res) == 29
    assert len(ESTIMATORS) == 29
    assert len(UNIQUE_ESTIMATORS) == 29


def test_calibrated_tlog_distinguishes_noise_from_structure():
    rng = np.random.default_rng(42)
    white = rng.normal(0.0, 1.0, 200)
    sine = np.sin(np.linspace(0.0, 16.0 * np.pi, 200))
    tl_w = compute_tlog(apply_estimators(white), len(white), series=white, n_perm=20, seed=42)
    tl_s = compute_tlog(apply_estimators(sine), len(sine), series=sine, n_perm=20, seed=42)
    assert tl_w["calibrated"] is True
    assert tl_w["p_permutation"] > 0.10
    assert abs(tl_w["z_score"]) < 3.0
    assert tl_s["calibrated"] is True
    assert abs(tl_s["z_score"]) > 3.0
