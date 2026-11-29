# -*- coding: utf-8 -*-
"""Regression tests for UNIVERSAL_LOG v7.8.1 software & hygiene fixes."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from universal_log.cli import cli_entry
from universal_log.data import load_universal_dataset

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_cli_entry_returns_zero_exit_code_and_writes_outputs(tmp_path: Path) -> None:
    """Console entry point returns integer 0 on valid CSV and writes all 4 outputs."""
    rng = np.random.default_rng(781)
    n = 120
    csv_path = tmp_path / "sample.csv"
    out_dir = tmp_path / "out_cli"
    pd.DataFrame(
        {
            "t": np.arange(n, dtype=float),
            "y": rng.normal(0.0, 1.0, n) + np.where(np.arange(n) >= 60, 3.0, 0.0),
        }
    ).to_csv(csv_path, index=False)

    code = cli_entry(
        [
            "--input",
            str(csv_path),
            "--control",
            "t",
            "--target",
            "y",
            "--mode",
            "fast",
            "--output",
            str(out_dir),
            "--quiet",
        ]
    )
    assert code == 0
    for name in ("results.json", "report.txt", "report.html", "thresholds.csv"):
        assert (out_dir / name).exists()


def test_module_cli_from_outside_repo_returns_zero(tmp_path: Path) -> None:
    """Running `python -m universal_log` from an external working dir exits with 0."""
    csv_path = tmp_path / "ext.csv"
    out_dir = tmp_path / "ext_out"
    rng = np.random.default_rng(782)
    pd.DataFrame({"x": np.arange(100, dtype=float), "y": rng.normal(size=100)}).to_csv(csv_path, index=False)

    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "universal_log",
            "--input",
            str(csv_path),
            "--mode",
            "fast",
            "--output",
            str(out_dir),
            "--quiet",
        ],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc.returncode == 0, f"Expected exit 0, got {proc.returncode}; stderr={proc.stderr}"
    assert (out_dir / "results.json").exists()


def test_monotone_single_column_target_is_not_inferred_as_control() -> None:
    """Explicit target on a 1-column monotone DataFrame must use synthetic __index__."""
    df = pd.DataFrame({"y": np.linspace(1.0, 20.0, 80)})
    ds = load_universal_dataset(df, target="y")
    assert ds.target_name == "y"
    assert ds.control_name == "__index__"
    assert ds.metadata["control_inferred"] is True
    assert ds.metadata["control_source"] == "synthetic_index"
    assert np.allclose(ds.control, np.arange(80, dtype=float))


def test_integration_runner_returns_nonzero_on_empty_or_invalid_corpus(tmp_path: Path) -> None:
    """tests/run_tests.py must exit non-zero when corpus is empty or any CSV fails."""
    from tests.run_tests import main as run_integration_main

    # 1. Empty datasets directory -> exit code 1
    empty_root = tmp_path / "empty_proj"
    (empty_root / "datasets").mkdir(parents=True)
    assert run_integration_main(empty_root) == 1

    # 2. Invalid CSV (non-numeric single column) -> execution failure -> exit code 1
    bad_root = tmp_path / "bad_proj"
    (bad_root / "datasets").mkdir(parents=True)
    (bad_root / "datasets" / "broken.csv").write_text("col_a\nnot_a_number\nstill_bad\n", encoding="utf-8")
    assert run_integration_main(bad_root) == 1


def test_missing_ruptures_marked_unavailable_not_false(monkeypatch) -> None:
    """Optional ruptures comparators report None when missing, never silent False."""
    import tests.run_sota_benchmark as sota_mod
    import tests.run_mc_calibration as mc_mod

    monkeypatch.setattr(sota_mod, "rpt", None)
    x = np.arange(60, dtype=float)
    y = np.random.default_rng(783).normal(size=60)
    res_pelt = sota_mod.run_pelt(x, y, model="l2")
    assert res_pelt["detected"] is None

    row = mc_mod._eval_one_task(
        (
            {"name": "null_white", "group": "NULL", "kind": "null_white", "n": 80, "param": "iid", "base_seed": 1000, "reps": 1, "sota": True},
            0,
            True,
        )
    )
    assert row["pelt_l2"] is None
    assert row["pelt_rbf"] is None
