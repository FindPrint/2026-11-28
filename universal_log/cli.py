# -*- coding: utf-8 -*-
"""Command-line interface for UNIVERSAL_LOG."""

from __future__ import annotations

import argparse
from typing import Any, List, Optional

from .config import VERSION, UniversalConfig
from .data import generate_example_csv
from .estimators import ESTIMATORS
from .pipeline import DEFAULT_ROUTING_GATES, analyze
from .regression import run_regression_tests


def describe_limits() -> str:
    """Return a human-readable summary of frozen gates, stubs, and non-claims."""
    lines = [
        f"UNIVERSAL_LOG {VERSION} — frozen limits and non-claims",
        "",
        "Routing gates (DEFAULT_ROUTING_GATES):",
    ]
    for k, v in DEFAULT_ROUTING_GATES.items():
        lines.append(f"  {k} = {v}")
    n_stubs = 1  # Danco
    lines += [
        "",
        f"Estimators registered: {len(ESTIMATORS)} total "
        f"(13 unique dimension estimators evaluated in default L5 contrast; "
        f"Danco is a permanent NaN stub; PersistentHomology uses ripser if installed else autonomous H0_UnionFind; "
        f"{n_stubs} stub total).",
        "Surrogate null: Kendall/Marriott-Pope bias-corrected AR(1), integrated ARIMA(1,1,0) when phi_within >= 0.75 and phi_diff1 >= 0.25, "
        "and pipeline-matched raw-to-volatility surrogates (vol_arima_0_1_0 / vol_arima_1_1_0 / vol_ar1) on volatility_shift.",
        "Grading: compound falsification failure (AR/ARIMA + unstable/WF/white-noise/split-half, or unstable + opposite split-half) drops to Grade D.",
        "Multi-regime (v7.7.0): two-pass binary segmentation + isolated adjacent-regime Marriott-Pope AR(1)/ARIMA(1,1,0) surrogate pruning with Holm-Bonferroni correction and physical-axis smooth-trend/quadratic-curvature (H0_quad) continuity guard (separate from single-threshold A-D grade).",
        "Multivariate surrogate (v7.8.0): Cholesky-coupled Marriott-Pope AR(1)/ARIMA(1,1,0) surrogate null preserving both per-channel temporal autocorrelation and K x K instantaneous cross-channel innovation covariance.",
        "Reliability & invariance (v7.9.0-v8.0.0): P3 canonical numeric values_hash (column-rename & input-format invariant grades across pandas 2.x/3.x), B=100 vectorized white-noise/shuffled nulls, physical-axis OLS slope_break with H0_quad and physical two_lines_x within-regime AR(1) detrending, strictly causal walk-forward, deduplicated L6/L7 prediction gating, v7.9.3 hardened multi-regime pruning (physical-axis local continuity + span H0_quad guard + pipeline-matched raw-to-volatility surrogates), and v8.0.0 within-regime residual block-bootstrap T0 95% localization CI + spectral dom_frac >= 0.50 periodic-harmonic immunity in detect_multi_regime() + joint_evidence staircase reporting.",
        "T_log: permutation-calibrated diagnostic, n_perm=25 -> p-value floor 1/26 ~= 0.0385 "
        "(resolution limit, not proof).",
        "T_log never changes the A/B/C/D grade.",
        "",
        "Non-claims: detection + falsification only. NOT causal proof, NOT medical diagnosis, "
        "NOT financial advice.",
        "Any threshold (even Grade A) requires independent replication before action.",
    ]
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> Any:
    """Parse CLI arguments and dispatch analysis, demo, or regression self-test."""
    ap = argparse.ArgumentParser(
        description=f"UNIVERSAL_LOG ({VERSION}) — Domain-agnostic threshold detection & falsification."
    )
    ap.add_argument("--input", type=str, default=None, help="Input CSV, Parquet, or JSON file.")
    ap.add_argument(
        "--describe-limits",
        action="store_true",
        help="Print frozen gates, placeholders, and non-claims, then exit.",
    )
    ap.add_argument(
        "--control",
        type=str,
        default=None,
        help="Ordered control column name (auto-inferred if omitted).",
    )
    ap.add_argument(
        "--target",
        type=str,
        default=None,
        help="Target variable column name (auto-inferred if omitted).",
    )
    ap.add_argument(
        "--mode",
        type=str,
        default="fast",
        choices=["fast", "robust", "full"],
        help="Sampling intensity preset.",
    )
    ap.add_argument(
        "--detection-mode",
        type=str,
        default="auto",
        choices=["auto", "mean"],
        help="'auto' evaluates structural channels (jump/slope/vol) alongside level shifts; 'mean' restricts primary scan to level shift.",
    )
    ap.add_argument(
        "--output",
        type=str,
        default="./results_v7",
        help="Output directory for results.json, thresholds.csv, report.txt, and report.html.",
    )
    ap.add_argument(
        "--demo",
        type=str,
        default=None,
        choices=["step", "logistic", "null"],
        help="Generate and analyze a synthetic domain-free demo dataset.",
    )
    ap.add_argument(
        "--harmonic-ablation",
        action="store_true",
        help="Run comparative harmonic-jitter ablation test (P4).",
    )
    ap.add_argument(
        "--complexity-diagnostics",
        action="store_true",
        help="Enable exploratory 29-estimator complexity (L5 T_log) and L7 sliding interactions.",
    )
    ap.add_argument(
        "--full-validation",
        action="store_true",
        help="Run the heavy 3-cohort segmented MC + trajectory validation suite.",
    )
    ap.add_argument(
        "--self-test",
        action="store_true",
        help="Run the built-in non-regression test suite.",
    )
    ap.add_argument(
        "--no-multi-regime",
        action="store_true",
        help="Disable calibrated falsified multi-regime segmentation (enabled by default in v7.7.0).",
    )
    ap.add_argument(
        "--max-breaks",
        type=int,
        default=4,
        help="Maximum candidate breakpoints for calibrated multi-regime detection (default: 4).",
    )
    ap.add_argument("--seed", type=int, default=42, help="Random seed (default: 42).")
    ap.add_argument("--quiet", action="store_true", help="Suppress verbose console output.")

    args = ap.parse_args(argv)
    cfg = UniversalConfig(
        mode=args.mode,
        seed=args.seed,
        output_dir=args.output,
        harmonic_ablation=args.harmonic_ablation,
        run_complexity_diagnostics=args.complexity_diagnostics,
        run_estimator_validation=args.full_validation,
        run_multi_regime=not args.no_multi_regime,
        multi_regime_max_breaks=int(args.max_breaks),
        detection_mode=args.detection_mode,
        verbose=not args.quiet,
    )

    if args.describe_limits:
        print(describe_limits())
        return None

    if args.self_test:
        res = run_regression_tests()
        if not res.get("all_passed"):
            raise SystemExit(1)
        return res

    if args.demo:
        path = generate_example_csv(args.demo, f"./demo_{args.demo}.csv", seed=args.seed)
        if cfg.verbose:
            print(f"[DEMO {args.demo}] generated: {path}", flush=True)
        return analyze(path, config=cfg, output_dir=args.output)

    if not args.input:
        ap.error("--input is required (or specify --demo step|logistic|null or --self-test)")

    return analyze(
        args.input,
        control=args.control,
        target=args.target,
        config=cfg,
        output_dir=args.output,
    )


def cli_entry(argv: Optional[List[str]] = None) -> int:
    """Console-script entry point returning an integer exit code (0 on success).

    Preserves ``main()`` returning the Python result dictionary for API callers while
    ensuring ``universal-log`` installed via ``pyproject.toml`` exits with status 0.
    """
    main(argv)
    return 0
