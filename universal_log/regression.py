# -*- coding: utf-8 -*-
"""Fast built-in regression test suite (--self-test)."""

from __future__ import annotations

import contextlib
import io
import math
import tempfile
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from .config import UniversalConfig
from .data import demo_dataset
from .detection import scan_multivariate_channels
from .diagnostics import estimator_validation_suite
from .estimators import ESTIMATORS, UNIQUE_ESTIMATORS, est_boxcount, est_lz_complexity
from .falsification import detect_multi_regime
from .pipeline import analyze
from .prediction import predict_universal


def run_regression_tests() -> Dict[str, Any]:
    """Run comprehensive non-regression checks across core pipeline invariants."""
    with tempfile.TemporaryDirectory() as tmpdir:
        checks: List[Dict[str, Any]] = []

        def _check(name: str, ok: bool, detail: str = "") -> None:
            checks.append({"name": name, "passed": bool(ok), "detail": str(detail)[:200]})

        cfg = UniversalConfig(mode="fast", verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            res = analyze(demo_dataset("step", n=200), config=cfg, output_dir=f"{tmpdir}/step")

        _check("step finds threshold", res.get("scan", {}).get("status") == "ok")
        _check(
            "adjusted scan null p present",
            math.isfinite(res.get("scan", {}).get("p_channel_adjusted", float("nan"))),
        )
        _check(
            "L6 disabled in core",
            res.get("levels", {}).get("L6_prediction", {}).get("status") == "disabled_in_core",
        )
        _check(
            "L5 single-pass contrast on default path",
            res.get("levels", {}).get("L5_complexity", {}).get("status") == "ok"
            and res.get("levels", {}).get("L5_complexity", {}).get("mode") == "single_pass_contrast"
            and res.get("levels", {}).get("L7_interactions", {}).get("status") == "disabled_by_default",
        )
        _check(
            "L4 signal present",
            res.get("levels", {}).get("L4_signal", {}).get("status") == "ok",
        )
        _check(
            "relative windows applied",
            res.get("config", {}).get("window_sizes")
            == sorted({max(8, 200 // 10), max(8, 200 // 5), max(8, 200 // 3)}),
        )

        # Explicit opt-in enables exploratory T_log and L7 interactions
        cfg_exp = UniversalConfig(mode="fast", verbose=False, run_complexity_diagnostics=True)
        with contextlib.redirect_stdout(io.StringIO()):
            res_exp = analyze(demo_dataset("step", n=200), config=cfg_exp, output_dir=f"{tmpdir}/step_exp")
        _check(
            "T_log calibrated on step (exploratory opt-in)",
            bool(res_exp.get("t_log_target", {}).get("calibrated")),
        )
        _check(
            "L7 interactions ok (exploratory opt-in)",
            res_exp.get("levels", {}).get("L7_interactions", {}).get("status") == "ok",
        )

        # Null series MUST produce Grade D
        cfg2 = UniversalConfig(mode="fast", verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            res_null = analyze(
                demo_dataset("null", n=200), config=cfg2, output_dir=f"{tmpdir}/null"
            )
        _check(
            "null yields grade D",
            res_null.get("grade", {}).get("grade") == "D",
            f"grade={res_null.get('grade', {}).get('grade')}",
        )

        # Predict refused by default
        _check("predict refused on empty", predict_universal([], "").get("status") == "refused")
        _check(
            "predict refused on mixed/weak",
            predict_universal([res, res_null], "test question").get("status") == "refused",
        )

        # Permuted control collapses
        pc = res.get("falsification", {}).get("permuted_control_same_cut", {})
        _check(
            "permuted control collapses",
            math.isfinite(pc.get("d_permuted_median", float("nan")))
            and abs(pc.get("d_permuted_median", 999)) < 0.5 * abs(pc.get("d_observed", 0)),
        )

        # Walk-forward tracks abstentions & conservative F1
        wf = res.get("walk_forward", {})
        _check(
            "walk-forward tracks abstentions",
            "n_abstentions" in wf and "mean_f1_conservative" in wf,
        )

        # Candidates respect [w, n-w) for n > 400
        cfg_big = UniversalConfig(mode="fast", verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            res_big = analyze(
                demo_dataset("step", n=1000, seed=42),
                config=cfg_big,
                output_dir=f"{tmpdir}/big",
            )
        w_big = res_big.get("config", {}).get("window_sizes", [80])[0]
        idx_big = res_big.get("scan", {}).get("idx")
        _check(
            "candidate index inside [w, n-w)",
            idx_big is not None and w_big <= idx_big < 1000 - w_big,
            f"idx={idx_big} w={w_big}",
        )

        # 29 estimators registered and LZ / BoxCount distinguish noise from line
        _check("29 estimators registered", len(ESTIMATORS) == 29, f"unique={len(UNIQUE_ESTIMATORS)}")
        rng = np.random.default_rng(42)
        white = rng.normal(0.0, 1.0, 200)
        line = np.linspace(0.0, 10.0, 200)
        _check(
            "LZ distinguishes noise vs line",
            est_lz_complexity(white) > 3.0 * est_lz_complexity(line),
            f"white={est_lz_complexity(white):.3f} line={est_lz_complexity(line):.3f}",
        )
        _check(
            "BoxCount distinguishes noise vs line",
            est_boxcount(white) > est_boxcount(line) + 0.2,
            f"white={est_boxcount(white):.3f} line={est_boxcount(line):.3f}",
        )

        # Config immutability across consecutive analyze() calls
        cfg_mut = UniversalConfig(mode="fast", verbose=False)
        ws_before = list(cfg_mut.window_sizes)
        with contextlib.redirect_stdout(io.StringIO()):
            analyze(demo_dataset("step", n=120), config=cfg_mut, output_dir=f"{tmpdir}/mut1")
            analyze(demo_dataset("step", n=300), config=cfg_mut, output_dir=f"{tmpdir}/mut2")
        _check("config not mutated by analyze()", list(cfg_mut.window_sizes) == ws_before)

        # Single window stability == 0
        cfg_1w = UniversalConfig(
            mode="fast", verbose=False, use_relative_windows=False, window_sizes=[50]
        )
        with contextlib.redirect_stdout(io.StringIO()):
            res_1w = analyze(
                demo_dataset("step", n=200), config=cfg_1w, output_dir=f"{tmpdir}/1w"
            )
        _check(
            "single window stability is 0.0",
            res_1w.get("falsification", {}).get("multi_window", {}).get("stability") == 0.0,
        )

        # Optional segmented validation smoke check
        suite = estimator_validation_suite(
            np.sin(np.linspace(0, 20, 100)) + np.random.default_rng(7).normal(0, 0.1, 100),
            seed=123,
            n_mc_paths=50,
            threshold_idx=50,
        )
        _check(
            "29 estimators across 3 segmented cohorts",
            all(
                len(suite.get("stages", {}).get(st, {}).get("per_estimator", {})) == 29
                for st in ("initial", "pre_threshold", "post_threshold")
            ),
        )

        # v7.7.0 multi-regime falsification checks: 2-break boxcar confirmed, pure RW rejected
        rng_mr = np.random.default_rng(77)
        t_mr = np.arange(300, dtype=float)
        y_box = rng_mr.normal(0.0, 1.0, 300)
        y_box[100:200] += 3.5
        mr_box = detect_multi_regime(t_mr, y_box, seed=42)
        _check(
            "multi_regime confirms 2-break boxcar",
            mr_box.get("verdict") == "multi_regime_confirmed" and mr_box.get("n_breaks") == 2,
            f"verdict={mr_box.get('verdict')} n_breaks={mr_box.get('n_breaks')}",
        )
        y_rw = np.cumsum(rng_mr.normal(0.0, 1.0, 300))
        mr_rw = detect_multi_regime(t_mr, y_rw, seed=42)
        _check(
            "multi_regime rejects pure random walk",
            mr_rw.get("verdict") == "no_multi_regime_evidence" and mr_rw.get("n_breaks") == 0,
            f"verdict={mr_rw.get('verdict')} n_breaks={mr_rw.get('n_breaks')}",
        )

        # v7.8.0 multivariate Cholesky-coupled surrogate checks
        rng_mv = np.random.default_rng(78)
        t_mv = np.arange(240, dtype=float)
        # Correlated 3-channel AR(1) phi=0.90 null (should be rejected by multivariate surrogate!)
        z_mv = rng_mv.normal(0.0, 1.0, size=(3, 240))
        common = rng_mv.normal(0.0, 1.0, size=240)
        ar_mv = np.zeros((3, 240), dtype=float)
        for k_i in range(3):
            eps_k = 0.7 * common + 0.714 * z_mv[k_i]
            for ti in range(1, 240):
                ar_mv[k_i, ti] = 0.90 * ar_mv[k_i, ti - 1] + eps_k[ti]
        mv_null = scan_multivariate_channels(t_mv, {f"f{k}": ar_mv[k] for k in range(3)}, window=40, seed=42)
        _check(
            "multivariate surrogate rejects correlated AR(1) null",
            mv_null.get("verdict") != "multivariate_break_confirmed",
            f"verdict={mv_null.get('verdict')} p_surr={mv_null.get('p_multivariate_surrogate')}",
        )
        # Synchronized 3-channel step break (should be confirmed!)
        step_mv = {f"f{k}": rng_mv.normal(0.0, 1.0, 240) + np.where(t_mv >= 120, 2.8, 0.0) for k in range(3)}
        mv_pos = scan_multivariate_channels(t_mv, step_mv, window=40, seed=42)
        _check(
            "multivariate confirms synchronized step",
            mv_pos.get("verdict") == "multivariate_break_confirmed",
            f"verdict={mv_pos.get('verdict')} p_surr={mv_pos.get('p_multivariate_surrogate')}",
        )

        # v7.9.0 reliability checks: P3 canonical values_hash, irregular-cadence line guard, L6 dedup
        df_p3_a = demo_dataset("step", n=160, seed=79)
        df_p3_b = df_p3_a.rename(columns={df_p3_a.columns[0]: "x_alt", df_p3_a.columns[1]: "y_alt"})
        with contextlib.redirect_stdout(io.StringIO()):
            r_p3_a = analyze(df_p3_a, config=cfg, output_dir=f"{tmpdir}/p3_a")
            r_p3_b = analyze(df_p3_b, config=cfg, output_dir=f"{tmpdir}/p3_b")
        _check(
            "v7.9.0 P3 canonical rename invariance",
            r_p3_a["manifest"]["values_hash_sha256"] == r_p3_b["manifest"]["values_hash_sha256"]
            and r_p3_a["grade"]["grade"] == r_p3_b["grade"]["grade"]
            and r_p3_a["scan"]["cohen_d"] == r_p3_b["scan"]["cohen_d"],
            f"grades={r_p3_a['grade']['grade']}/{r_p3_b['grade']['grade']}",
        )
        rng_cad = np.random.default_rng(9000)
        x_cad = np.concatenate([np.arange(100, dtype=float) * 0.5, 50.0 + np.arange(100, dtype=float) * 2.0])
        y_cad = 0.05 * x_cad + rng_cad.normal(0.0, 0.05, len(x_cad))
        import pandas as pd  # local import

        with contextlib.redirect_stdout(io.StringIO()):
            r_cad = analyze(pd.DataFrame({"t": x_cad, "y": y_cad}), config=cfg, output_dir=f"{tmpdir}/cad")
        _check(
            "v7.9.0 physical-axis rejects cadence-jump constant line",
            r_cad["grade"]["grade"] not in ("A", "B")
            and r_cad["universal_contract"]["axis_regularity"] == "irregular",
            f"grade={r_cad['grade']['grade']} axis={r_cad['universal_contract']['axis_regularity']}",
        )
        _check(
            "v7.9.1 strictly causal walk-forward (past-only detector & window)",
            wf.get("strictly_causal") is True
            and wf.get("detector_selection_scope") == "past_prefix_only"
            and wf.get("window_selection_scope") == "past_prefix_only"
            and "persistence_rate" in wf,
        )
        _check(
            "v7.9.1 pre-holdout L7 segment boundaries & candidate motif scope",
            res_exp.get("levels", {}).get("L7_interactions", {}).get("segment_boundary_scope") == "pre_holdout_prefix_only"
            and res_exp.get("levels", {}).get("L7_interactions", {}).get("motif_selection_scope") == "pre_holdout_segments_only",
        )
        _check(
            "v7.9.0 predict_universal refuses 5 identical copies",
            predict_universal([res_exp] * 5, "duplicate check").get("status") == "refused",
        )
        rng_ir_sb = np.random.default_rng(79299)
        dx_ir = np.ones(219, dtype=float)
        dx_ir[85:] = 4.0
        x_ir_sb = np.concatenate([[0.0], np.cumsum(dx_ir)])
        y_ir_sb = 0.14 * x_ir_sb - 0.10 * np.maximum(x_ir_sb - x_ir_sb[115], 0.0) + rng_ir_sb.normal(0.0, 0.25, 220)
        with contextlib.redirect_stdout(io.StringIO()):
            r_ir_sb = analyze(pd.DataFrame({"t": x_ir_sb, "y": y_ir_sb}), config=cfg, output_dir=f"{tmpdir}/ir_sb")
        _check(
            "v7.9.2 physical-axis within_regime_ar1 recovers irregular slope break",
            r_ir_sb["scan"]["detector"] == "slope_break"
            and r_ir_sb["grade"]["grade"] in ("A", "B")
            and r_ir_sb["structural_scans"]["slope_break"].get("phi_within_model") == "two_lines_x",
            f"det={r_ir_sb['scan']['detector']} grade={r_ir_sb['grade']['grade']} phi={r_ir_sb['structural_scans']['slope_break'].get('phi_within'):.3f}",
        )
        x_nl = 10.0 + 2.5 * np.arange(240, dtype=float)
        y_nl = x_nl + np.maximum(0.0, x_nl - 310.0) + 1e6
        with contextlib.redirect_stdout(io.StringIO()):
            r_nl = analyze(pd.DataFrame({"t": x_nl, "y": y_nl}), config=cfg, output_dir=f"{tmpdir}/nl_sb")
        _check(
            "v7.9.2 noiseless hinge + constant offset preserves exact T0=310",
            r_nl["scan"]["detector"] == "slope_break"
            and float(r_nl["scan"]["control_value"]) == 310.0
            and r_nl["grade"]["grade"] == "B"
            and float(r_nl["structural_scans"]["slope_break"].get("phi_within", 1.0)) == 0.0,
            f"det={r_nl['scan']['detector']} T0={r_nl['scan']['control_value']} grade={r_nl['grade']['grade']} phi={r_nl['structural_scans']['slope_break'].get('phi_within')}",
        )
        rng_mr = np.random.default_rng(79399)
        dx_mr = rng_mr.exponential(scale=1.0, size=219) + 0.05
        x_mr_pow = np.concatenate([[0.0], np.cumsum(dx_mr)])
        y_mr_pow = (x_mr_pow / x_mr_pow[-1] * 10.0) ** 1.5 + rng_mr.normal(0.0, 0.05, 220)
        mr_pow_chk = detect_multi_regime(x_mr_pow, y_mr_pow, seed=42)
        dx_vb = np.ones(299, dtype=float)
        dx_vb[120:] = 4.0
        x_vb = np.concatenate([[0.0], np.cumsum(dx_vb)])
        idx_vb = np.arange(300)
        y_vb = np.cumsum(rng_mr.normal(0.0, np.where((idx_vb >= 100) & (idx_vb < 200), 2.8, 0.4), 300))
        y_rw_null = np.cumsum(np.random.default_rng(79402).normal(0.0, 0.8, 240))
        with contextlib.redirect_stdout(io.StringIO()):
            r_vb = analyze(pd.DataFrame({"t": x_vb, "y": y_vb}), config=cfg, output_dir=f"{tmpdir}/mr_vb")
            r_rw_n = analyze(pd.DataFrame({"t": np.arange(240, dtype=float), "y": y_rw_null}), config=cfg, output_dir=f"{tmpdir}/mr_rw_n")
        _check(
            "v7.9.3 hardened multi_regime rejects smooth curve & RW volatility while keeping 2-break vol boxcar",
            mr_pow_chk.get("n_breaks") == 0
            and r_rw_n.get("multi_regime", {}).get("n_breaks") == 0
            and r_vb["scan"]["detector"] == "volatility_shift"
            and r_vb.get("multi_regime", {}).get("n_breaks") == 2
            and all(str(b.get("surrogate_model", "")).startswith("vol_") for b in r_vb.get("multi_regime", {}).get("breakpoints", [])),
            f"pow={mr_pow_chk.get('n_breaks')} rw_mr={r_rw_n.get('multi_regime', {}).get('n_breaks')} vb_mr={r_vb.get('multi_regime', {}).get('n_breaks')}",
        )
        _check(
            "v8.0.0 bootstrap T0 localization CI present and P3 rename-invariant",
            r_p3_a["scan"].get("t0_ci_low") is not None
            and r_p3_a["scan"].get("t0_ci_high") is not None
            and r_p3_a["scan"]["t0_ci_low"] == r_p3_b["scan"]["t0_ci_low"]
            and r_p3_a["scan"]["t0_ci_high"] == r_p3_b["scan"]["t0_ci_high"]
            and r_p3_a["scan"]["t0_ci_low"] <= r_p3_a["scan"]["control_value"] <= r_p3_a["scan"]["t0_ci_high"],
            f"t0_ci=[{r_p3_a['scan'].get('t0_ci_low')}, {r_p3_a['scan'].get('t0_ci_high')}]",
        )
        t_per = np.arange(360, dtype=float)
        y_per = 10.0 * np.sin(2.0 * np.pi * t_per / 24.0) + 2.0 * np.cos(4.0 * np.pi * t_per / 24.0)
        mr_per = detect_multi_regime(t_per, y_per, seed=42)
        _check(
            "v8.0.0 multi_regime rejects pure multi-cycle periodic wave via FFT deseasonalization",
            mr_per.get("periodic_deseasonalized") is True and mr_per.get("n_breaks") == 0,
            f"des={mr_per.get('periodic_deseasonalized')} n_breaks={mr_per.get('n_breaks')}",
        )
        rng_sc = np.random.default_rng(8001)
        idx_sc = np.arange(300, dtype=float)
        y_sc = rng_sc.normal(0.0, 0.8, 300) + np.where(idx_sc >= 100, 3.0, 0.0) + np.where(idx_sc >= 200, 3.0, 0.0)
        with contextlib.redirect_stdout(io.StringIO()):
            r_sc = analyze(pd.DataFrame({"t": idx_sc, "y": y_sc}), config=cfg, output_dir=f"{tmpdir}/sc_v8")
        _check(
            "v8.0.0 joint_evidence surfaces multi-regime staircase confirmation",
            r_sc.get("multi_regime", {}).get("n_breaks") == 2
            and r_sc.get("joint_evidence", {}).get("staircase_multi_regime") is True
            and r_sc.get("joint_evidence", {}).get("overall_status") == "staircase_multi_regime_confirmed",
            f"joint={r_sc.get('joint_evidence', {}).get('overall_status')}",
        )
        _check(
            "v8.0.0 noiseless hinge T0 CI collapses to zero width",
            float(r_nl["scan"].get("t0_ci_width", 1.0)) == 0.0,
            f"width={r_nl['scan'].get('t0_ci_width')}",
        )

        ok_all = all(c["passed"] for c in checks)
        print(
            f"[REGRESSION] {'ALL PASSED' if ok_all else 'FAILED'}: "
            f"{sum(c['passed'] for c in checks)}/{len(checks)}"
        )
        for c in checks:
            print(f"  {'PASS' if c['passed'] else 'FAIL'} {c['name']} {c['detail']}")
        return {"all_passed": ok_all, "checks": checks}
