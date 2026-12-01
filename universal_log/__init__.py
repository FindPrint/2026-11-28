# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG — Domain-agnostic threshold detection and falsification instrument."""

from __future__ import annotations

from .config import MODE_PRESETS, VERSION, VERSION_MASTER, UniversalConfig
from .data import UniversalDataset, demo_dataset, generate_example_csv, load_universal_dataset
from .detection import bootstrap_ci_t0, scan_multivariate_channels
from .falsification import detect_multi_regime, grade_evidence
from .pipeline import analyze
from .prediction import predict_universal
from .regression import run_regression_tests
from .report_html import render_html_report

__version__ = "8.0.0"

__all__ = [
    "VERSION",
    "VERSION_MASTER",
    "MODE_PRESETS",
    "UniversalConfig",
    "UniversalDataset",
    "load_universal_dataset",
    "demo_dataset",
    "generate_example_csv",
    "analyze",
    "bootstrap_ci_t0",
    "detect_multi_regime",
    "scan_multivariate_channels",
    "predict_universal",
    "grade_evidence",
    "render_html_report",
    "run_regression_tests",
]
