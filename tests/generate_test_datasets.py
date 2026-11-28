#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Synthetic benchmark dataset generator for UNIVERSAL_LOG."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd


def generate_step_function(
    rng: np.random.Generator, n: int = 200, step_pos: int = 100, noise_level: float = 0.1
) -> pd.DataFrame:
    """Abrupt step function with Gaussian noise."""
    x = np.arange(n)
    y = np.concatenate(
        [
            rng.normal(0.0, noise_level, step_pos),
            rng.normal(2.0, noise_level, n - step_pos),
        ]
    )
    return pd.DataFrame({"time": x, "value": y})


def generate_logistic_transition(
    rng: np.random.Generator,
    n: int = 200,
    center: int = 100,
    steepness: float = 0.1,
    noise_level: float = 0.1,
) -> pd.DataFrame:
    """Smooth logistic S-curve transition."""
    x = np.arange(n)
    y = 4.0 / (1.0 + np.exp(-steepness * (x - center))) + rng.normal(0.0, noise_level, n)
    return pd.DataFrame({"time": x, "value": y})


def generate_stock_price(
    rng: np.random.Generator,
    n: int = 300,
    drift: float = 0.0002,
    volatility: float = 0.02,
    regime_change: int = 150,
) -> pd.DataFrame:
    """Simulated asset price random walk with volatility/drift regime shift."""
    x = np.arange(n)
    returns = rng.normal(drift, volatility, n)
    returns[regime_change:] = rng.normal(drift * 3.0, volatility * 2.0, n - regime_change)
    price = 100.0 * np.cumprod(1.0 + returns)
    return pd.DataFrame({"day": x, "close": price})


def generate_medical_measurements(
    rng: np.random.Generator, n: int = 250, intervention: int = 120, effect_size: float = 1.5
) -> pd.DataFrame:
    """Clinical biomarker measurements before and after intervention."""
    x = np.arange(n)
    pre = rng.normal(5.0, 0.3, intervention)
    post = rng.normal(5.0 + effect_size, 0.3, n - intervention)
    return pd.DataFrame({"visit": x, "biomarker": np.concatenate([pre, post])})


def generate_temperature_sensor(
    rng: np.random.Generator,
    n: int = 365,
    anomaly_day: int = 200,
    anomaly_magnitude: float = 5.0,
) -> pd.DataFrame:
    """Seasonal temperature sensor series with step offset anomaly."""
    x = np.arange(n)
    seasonal = 20.0 + 10.0 * np.sin(2.0 * np.pi * x / 365.0)
    noise = rng.normal(0.0, 1.5, n)
    y = seasonal + noise
    y[anomaly_day:] += anomaly_magnitude
    return pd.DataFrame({"day": x, "temperature": y})


def generate_web_traffic(
    rng: np.random.Generator, n: int = 180, campaign_day: int = 90, boost_factor: float = 2.5
) -> pd.DataFrame:
    """Weekly cyclic web traffic with marketing campaign step boost."""
    x = np.arange(n)
    base_traffic = 1000.0 + 200.0 * np.sin(2.0 * np.pi * x / 7.0)
    y = base_traffic + rng.normal(0.0, 100.0, n)
    y[campaign_day:] *= boost_factor
    return pd.DataFrame({"date": x, "visitors": y})


def generate_null_data(
    rng: np.random.Generator, n: int = 200, noise_level: float = 0.1
) -> pd.DataFrame:
    """Pure i.i.d. Gaussian white noise with no regime change (falsification test)."""
    x = np.arange(n)
    y = rng.normal(0.0, noise_level, n)
    return pd.DataFrame({"time": x, "value": y})


def generate_trend_with_break(
    rng: np.random.Generator, n: int = 250, break_point: int = 150
) -> pd.DataFrame:
    """Piecewise linear trend with continuous slope break (0.01 -> 0.03)."""
    x = np.arange(n)
    pre = 0.01 * x[:break_point] + rng.normal(0.0, 0.1, break_point)
    post = 0.01 * break_point + 0.03 * np.arange(n - break_point) + rng.normal(
        0.0, 0.1, n - break_point
    )
    return pd.DataFrame({"time": x, "value": np.concatenate([pre, post])})


def generate_multivariate_system(
    rng: np.random.Generator, n: int = 300, break_point: int = 150
) -> pd.DataFrame:
    """Multivariate coupled system with mean and variance breaks at break_point."""
    x = np.arange(n)
    y1 = np.concatenate([rng.normal(0.0, 1.0, break_point), rng.normal(2.0, 1.0, n - break_point)])
    y2 = np.concatenate([rng.normal(0.0, 1.0, break_point), rng.normal(1.5, 1.0, n - break_point)])
    y3 = np.concatenate([rng.normal(5.0, 0.5, break_point), rng.normal(5.0, 0.8, n - break_point)])
    return pd.DataFrame({"time": x, "signal_1": y1, "signal_2": y2, "signal_3": y3})


def get_description(name: str) -> str:
    descriptions: Dict[str, str] = {
        "demo_step.csv": "Abrupt step function at x=100 (demonstration)",
        "demo_logistic.csv": "Smooth logistic transition centered at x=100 (demonstration)",
        "finance_stock.csv": "Simulated price walk with volatility/drift regime shift at day=150",
        "medical_biomarker.csv": "Clinical biomarker series with intervention step at visit=120",
        "sensor_temperature.csv": "Seasonal temperature sensor with +5.0 offset anomaly at day=200",
        "web_traffic.csv": "Weekly periodic web traffic with 2.5x campaign boost at date=90",
        "null_data.csv": "Pure white noise with no change point (falsification negative control)",
        "trend_break.csv": "Continuous linear trend with slope break (0.01 -> 0.03) at time=150",
        "multivariate_system.csv": "Multivariate 3-signal system with structural break at time=150",
    }
    return descriptions.get(name, "Benchmark dataset")


def main(seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    output_dir = Path(__file__).parent.parent / "datasets"
    output_dir.mkdir(exist_ok=True)

    datasets = {
        "demo_step.csv": generate_step_function(rng),
        "demo_logistic.csv": generate_logistic_transition(rng),
        "finance_stock.csv": generate_stock_price(rng),
        "medical_biomarker.csv": generate_medical_measurements(rng),
        "sensor_temperature.csv": generate_temperature_sensor(rng),
        "web_traffic.csv": generate_web_traffic(rng),
        "null_data.csv": generate_null_data(rng),
        "trend_break.csv": generate_trend_with_break(rng),
        "multivariate_system.csv": generate_multivariate_system(rng),
    }

    metadata = {}
    for name, df in datasets.items():
        path = output_dir / name
        df.to_csv(path, index=False)
        metadata[name] = {
            "rows": len(df),
            "columns": list(df.columns),
            "description": get_description(name),
        }

    metadata_path = output_dir / "datasets_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"Generated {len(datasets)} datasets in {output_dir}")
    print(f"Metadata saved to {metadata_path}")


if __name__ == "__main__":
    main()
