#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Additional tests for CLI, diagnostics, multi-threshold, multivariate, prediction, and edge cases."""

from __future__ import annotations

import math
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

import universal_log
from universal_log import (
    UniversalConfig,
    analyze,
    demo_dataset,
    load_universal_dataset,
    predict_universal,
    run_regression_tests,
)
from universal_log.cli import main as cli_main
from universal_log.detection import (
    _f1_f2,
    cascade_5_thresholds,
    detect_multiple_thresholds,
    scan_multivariate_channels,
    scan_threshold,
)
from universal_log.diagnostics import estimator_validation_suite, monte_carlo_estimators
from universal_log.estimators import (
    compute_tlog,
    est_autocorr1,
    est_corr_dim_d2,
    est_danco,
    est_grassberger_procaccia,
    est_katz,
    est_kurtosis,
    est_levina_bickel,
    est_local_pca,
    est_lyapunov_rosenstein,
    est_mfa,
    est_mfdfa_spectrum,
    est_persistent_homology,
    est_petrosian,
    est_sevcik,
    est_skew,
    est_two_nn,
)
from universal_log.stats import stability_weight


class TestDataAndStatsEdgeCases:
    def test_load_errors_and_explicit_fluxes(self):
        with pytest.raises(ValueError):
            load_universal_dataset(pd.DataFrame())
        with pytest.raises(ValueError):
            load_universal_dataset(pd.DataFrame({"a": [1, 2, 3]}))
        df = pd.DataFrame({"x": [3.0, 1.0, 2.0], "y": [10.0, 20.0, 30.0], "z": [1.0, 2.0, 3.0]})
        with pytest.raises(ValueError):
            load_universal_dataset(df, control="missing")
        with pytest.raises(ValueError):
            load_universal_dataset(df, control="x", target="missing")
        ds = load_universal_dataset(df, control="x", target="y", fluxes=["z"])
        assert ds.control.tolist() == [1.0, 2.0, 3.0]
        assert "y" in ds.fluxes and "z" in ds.fluxes

    def test_json_input_and_stability_edge_cases(self, tmp_path):
        df = demo_dataset("step", n=120, seed=42)
        json_path = tmp_path / "step.json"
        df.to_json(json_path)
        cfg = UniversalConfig(mode="fast", verbose=False)
        res = analyze(json_path, config=cfg, output_dir=tmp_path / "out")
        assert res["scan"]["status"] == "ok"
        assert stability_weight([]) == 0.0
        assert stability_weight([5.0]) == 1.0
        assert stability_weight([0.0, 0.0, 0.0]) == 0.5


class TestEstimatorsEdgeCases:
    def test_constant_and_short_arrays_return_nan(self):
        short = np.array([1.0, 2.0, 3.0])
        const = np.ones(100)
        for fn in (
            est_katz,
            est_petrosian,
            est_sevcik,
            est_corr_dim_d2,
            est_levina_bickel,
            est_two_nn,
            est_local_pca,
            est_lyapunov_rosenstein,
            est_grassberger_procaccia,
            est_mfa,
            est_mfdfa_spectrum,
            est_danco,
            est_autocorr1,
            est_skew,
            est_kurtosis,
        ):
            assert math.isnan(fn(short))
            assert math.isnan(fn(const))
        # PersistentHomology uses ripser if installed else autonomous H0_UnionFind; short/const -> NaN
        assert math.isnan(est_persistent_homology(short))
        assert math.isnan(est_persistent_homology(const))
        rng = np.random.default_rng(7)
        assert math.isfinite(est_persistent_homology(rng.normal(0.0, 1.0, 120)))

    def test_volatility_shift_random_walk_surrogate_rejects_pure_rw(self, tmp_path):
        """v7.5.0/v7.6.0: pure Gaussian random walks (incl. finite-sample n=200) must not achieve Grade A/B."""
        for seed, n_pts in ((42, 300), (50485, 200)):
            rng = np.random.default_rng(seed)
            df = pd.DataFrame({"t": np.arange(n_pts, dtype=float), "y": np.cumsum(rng.normal(0.0, 1.0, n_pts))})
            cfg = UniversalConfig(mode="fast", seed=42, verbose=False)
            res = analyze(df, control="t", target="y", config=cfg, output_dir=tmp_path / f"rw_{seed}")
            assert res["grade"]["grade"] in ("C", "D")
            if res["scan"].get("detector") == "volatility_shift":
                assert res["falsification"]["ar1_surrogate_null"]["surrogate_model"] == "vol_arima_0_1_0"

    def test_uncalibrated_and_empty_tlog(self):
        t_empty = compute_tlog({}, 100)
        assert t_empty["calibrated"] is False and math.isnan(t_empty["t_log"])
        t_uncal = compute_tlog({"Higuchi": 1.5, "DFA": 0.7}, 100)
        assert t_uncal["calibrated"] is False and math.isfinite(t_uncal["d_median"])


class TestDetectionMultiAndCascade:
    def test_multi_threshold_recovers_two_steps(self):
        rng = np.random.default_rng(123)
        x = np.arange(300, dtype=float)
        y = np.concatenate(
            [
                rng.normal(0.0, 0.1, 100),
                rng.normal(3.0, 0.1, 100),
                rng.normal(-1.0, 0.1, 100),
            ]
        )
        mt = detect_multiple_thresholds(x, y, min_seg_len=40, n_perm=100, seed=42)
        assert mt["status"] == "ok"
        assert mt["n_thresholds"] >= 2
        vals = [t["control_value"] for t in mt["thresholds"]]
        assert any(abs(v - 100.0) <= 5.0 for v in vals)
        assert any(abs(v - 200.0) <= 5.0 for v in vals)

    def test_multivariate_scan_and_insufficient_cases(self):
        rng = np.random.default_rng(42)
        x = np.arange(200, dtype=float)
        f1 = np.concatenate([rng.normal(0.0, 0.5, 100), rng.normal(1.5, 0.5, 100)])
        f2 = np.concatenate([rng.normal(2.0, 0.5, 100), rng.normal(0.5, 0.5, 100)])
        mv = scan_multivariate_channels(x, {"s1": f1, "s2": f2}, window=20, n_perm=100, seed=42)
        assert mv["status"] == "ok"
        assert abs(mv["control_value"] - 100.0) <= 3.0
        assert mv["p_permutation_scan_corrected"] <= 0.05

        mv_uni = scan_multivariate_channels(x, {"s1": f1})
        assert mv_uni["status"] == "univariate_only"

        assert scan_threshold(x[:6], f1[:6])["status"] == "insufficient_data"
        assert cascade_5_thresholds(x[:10], f1[:10], 5)["status"] == "insufficient_data"
        f_nan = _f1_f2(np.array([1.0, np.nan, 2.0, 3.0, 4.0]), np.arange(5, dtype=float))
        assert "f1" in f_nan


class TestDiagnosticsRegressionAndPrediction:
    def test_diagnostics_and_full_validation_pipeline(self, tmp_path):
        rng = np.random.default_rng(11)
        s = np.sin(np.linspace(0, 12, 120)) + rng.normal(0, 0.1, 120)
        mc = monte_carlo_estimators(s, n_paths=50, seed=42, window=30)
        assert mc["status"] == "ok" and mc["n_paths"] == 50

        suite = estimator_validation_suite(s, seed=42, n_mc_paths=50, threshold_idx=60)
        assert suite["predictive_mc_check"]["status"] == "ok"

        cfg = UniversalConfig(mode="fast", n_mc_paths=50, run_estimator_validation=True, verbose=False)
        res = analyze(demo_dataset("step", n=150, seed=42), config=cfg, output_dir=tmp_path / "fullval")
        assert res["estimator_validation_by_flux"]["observable"]["status"] == "segmented_validation_protocol"
        assert res["config"]["n_mc_paths"] == 50
        cfg_custom = UniversalConfig.from_mode("robust", n_bootstrap=77)
        assert cfg_custom.mode == "robust" and cfg_custom.n_bootstrap == 77 and cfg_custom.n_scan_permutations == 500

    def test_regression_runner(self):
        out = run_regression_tests()
        assert out["all_passed"] is True

    def test_predict_universal_allowed_and_refusal_paths(self, tmp_path):
        # Test public API surface stays clean (no _-prefixed helpers in __all__)
        assert not any(name.startswith("_") for name in universal_log.__all__)

        # Default path computes L5 single-pass contrast and leaves L7 disabled_by_default -> predict_universal must refuse
        cfg_default = UniversalConfig(mode="fast", verbose=False)
        r_base = analyze(demo_dataset("step", n=250, seed=42), config=cfg_default, output_dir=tmp_path / "base")
        assert r_base["levels"]["L5_complexity"]["status"] == "ok"
        assert r_base["levels"]["L5_complexity"]["mode"] == "single_pass_contrast"
        assert r_base["levels"]["L5_complexity"]["exploratory"] is False
        assert r_base["levels"]["L7_interactions"]["status"] == "disabled_by_default"
        r_base["prediction_metadata"] = {"question_id": "q0", "protocol_id": "p0"}
        ref_no_l7 = predict_universal([r_base] * 5, "Does pattern hold?")
        assert ref_no_l7["status"] == "refused"
        assert any("run_complexity_diagnostics" in r for r in ref_no_l7["reasons"])

        assert predict_universal([], "")["status"] == "refused"

        # Enable exploratory complexity diagnostics explicitly when using L7 motif prediction
        cfg = UniversalConfig(mode="fast", verbose=False, run_complexity_diagnostics=True)
        analyses = []
        for i in range(5):
            r = analyze(
                demo_dataset("step", n=250, seed=42 + i),
                config=cfg,
                output_dir=tmp_path / f"rep_{i}",
            )
            r["prediction_metadata"] = {"question_id": "q1", "protocol_id": "p1"}
            # Ensure shared complementary motif + held-out overlap if natural data varies slightly
            tgt = r["universal_contract"]["target"]
            pf = r["levels"]["L7_interactions"]["per_flux"][tgt]
            pf["complementary_pairs"] = [
                {"estimator_a": "Higuchi", "estimator_b": "Skewness"}
            ]
            last_seg = f"segment_{len(r['levels']['L7_interactions']['segments']) - 1}"
            pf["per_segment_top"][last_seg] = [{"estimator": "Skewness", "informativeness": 2.0}]
            for est_name, prof in pf["profiles"].items():
                if est_name == "Skewness":
                    n_segs = len(r["levels"]["L7_interactions"]["segments"])
                    prof["informativeness_per_segment"] = [0.2] * max(1, n_segs - 2) + [25.0, 2.0]
                    prof["train_only_informativeness"] = [0.2] * max(1, n_segs - 2) + [25.0]
                    prof["heldout_segment_informativeness"] = 2.0
                elif est_name == "Higuchi":
                    prof["heldout_segment_informativeness"] = 0.1
            analyses.append(r)

        # Duplicate copies of the same analysis must be refused (v7.9.0 deduplication guard)
        ref_dup = predict_universal([analyses[0]] * 5, "Does Skewness peak late after T0?")
        assert ref_dup["status"] == "refused"
        assert any("duplicate" in x for x in ref_dup["reasons"])

        allowed = predict_universal(analyses, "Does Skewness peak late after T0?")
        assert allowed["status"] == "allowed"
        assert allowed["motif"][0]["estimator_b"] == "Skewness"

        # Mismatched protocol refuses
        analyses[0]["prediction_metadata"]["protocol_id"] = "p2"
        refused = predict_universal(analyses, "Does Skewness peak late after T0?")
        assert refused["status"] == "refused"
        assert any("mismatch" in x for x in refused["reasons"])
        assert r_base["grade"]["grade"] == "A"


class TestCLI:
    def test_cli_entry_points(self, tmp_path):
        # Test direct cli_main calls
        res_st = cli_main(["--self-test"])
        assert res_st["all_passed"] is True

        csv_in = tmp_path / "cli_step.csv"
        demo_dataset("step", n=150, seed=42).to_csv(csv_in, index=False)
        out_dir = tmp_path / "cli_out"
        res = cli_main(["--input", str(csv_in), "--output", str(out_dir), "--quiet"])
        assert res["grade"]["grade"] == "A"
        assert (out_dir / "results.json").exists()

        # Test missing --input triggers SystemExit
        with pytest.raises(SystemExit):
            cli_main([])

        # Test python -m universal_log --help subprocess
        proc = subprocess.run(
            [sys.executable, "-m", "universal_log", "--help"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert proc.returncode == 0
        assert "UNIVERSAL_LOG" in proc.stdout

    def test_describe_limits(self, capsys):
        # --describe-limits must print frozen gates and non-claims, not raise NameError
        out = cli_main(["--describe-limits"])
        captured = capsys.readouterr().out
        assert out is None
        assert "DEFAULT_ROUTING_GATES" in captured or "Routing gates" in captured
        assert "T_log" in captured
        assert "Non-claims" in captured
