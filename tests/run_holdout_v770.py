# -*- coding: utf-8 -*-
"""7th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v7.7.0).

Tests BOTH single-threshold Voie 3 grading (Grade A-D) AND calibrated falsified
multi-regime detection (`detect_multi_regime`) on 6 brand-new unseen series
(4 strict negative controls + 2 multi-regime positive controls) locked by SHA-256
manifest BEFORE single-look evaluation.

Usage:
    python tests/run_holdout_v770.py --prepare
    python tests/run_holdout_v770.py --evaluate
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "datasets_holdout_v770"
MANIFEST_PATH = DATA_DIR / "HOLDOUT_MANIFEST_v770.sha256"
META_PATH = DATA_DIR / "holdout_v770_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v770"

CORE_FILES = [
    "universal_log/config.py",
    "universal_log/data.py",
    "universal_log/stats.py",
    "universal_log/detection.py",
    "universal_log/falsification.py",
    "universal_log/pipeline.py",
    "universal_log/estimators.py",
]


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _ar1(n: int, phi: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = np.empty(n, dtype=float)
    x[0] = rng.normal(0.0, 1.0 / math.sqrt(max(1.0 - phi * phi, 0.05)))
    eps = rng.normal(0.0, 1.0, size=n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + eps[i]
    return x


def _arima110(n: int, phi_dy: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    burn = 50
    dy = np.zeros(n + burn, dtype=float)
    eps = rng.normal(0.0, 1.0, size=n + burn)
    for i in range(1, n + burn):
        dy[i] = phi_dy * dy[i - 1] + eps[i]
    return np.cumsum(dy[burn:])


def prepare_holdout() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        {
            "id": "holdout_v770_neg_ar1_090_n240",
            "role": "NEG-CTRL",
            "expected_single": "D",
            "expected_multi_breaks": 0,
            "description": "Unseen stationary AR(1) phi=0.90 (n=240, seed=7701)",
            "y": _ar1(240, 0.90, 7701),
        },
        {
            "id": "holdout_v770_neg_rw_n240",
            "role": "NEG-CTRL",
            "expected_single": "D",
            "expected_multi_breaks": 0,
            "description": "Unseen pure random walk ARIMA(0,1,0) (n=240, seed=7702)",
            "y": np.cumsum(np.random.default_rng(7702).normal(0.0, 1.0, 240)),
        },
        {
            "id": "holdout_v770_neg_arima110_n240",
            "role": "NEG-CTRL",
            "expected_single": "D",
            "expected_multi_breaks": 0,
            "description": "Unseen integrated ARIMA(1,1,0) phi_dy=0.70 (n=240, seed=7703)",
            "y": _arima110(240, 0.70, 7703),
        },
        {
            "id": "holdout_v770_neg_ramp_n240",
            "role": "NEG-CTRL",
            "expected_single": "C_or_D",
            "expected_multi_breaks": 0,
            "description": "Unseen smooth monotone linear trend + noise (n=240, seed=7704)",
            "y": 0.06 * np.arange(240, dtype=float) + np.random.default_rng(7704).normal(0.0, 0.5, 240),
        },
        {
            "id": "holdout_v770_pos_boxcar_2break",
            "role": "POS-MULTI",
            "expected_single": "any",
            "expected_multi_breaks": 2,
            "description": "Unseen 2-break reversible boxcar (0 -> +3.2 -> 0 at 90, 190; n=280, seed=7705)",
            "y": np.random.default_rng(7705).normal(0.0, 1.0, 280)
            + np.where((np.arange(280) >= 90) & (np.arange(280) < 190), 3.2, 0.0),
        },
        {
            "id": "holdout_v770_pos_alt_3break",
            "role": "POS-MULTI",
            "expected_single": "any",
            "expected_multi_breaks": 3,
            "description": "Unseen 3-break alternating regimes (0 -> +3.2 -> -0.5 -> +3.0 at 70, 140, 210; n=280, seed=7706)",
            "y": np.random.default_rng(7706).normal(0.0, 1.0, 280)
            + np.where((np.arange(280) >= 70) & (np.arange(280) < 140), 3.2, 0.0)
            + np.where((np.arange(280) >= 140) & (np.arange(280) < 210), -0.5, 0.0)
            + np.where(np.arange(280) >= 210, 3.0, 0.0),
        },
    ]

    meta_list: List[Dict[str, Any]] = []
    manifest_lines: List[str] = [
        f"# UNIVERSAL_LOG v7.7.0 7th Pre-Committed Blind Holdout Manifest (UTC {datetime.now(timezone.utc).isoformat()})",
        "# Core code files hashed BEFORE single-look evaluation:",
    ]
    for rel in CORE_FILES:
        p = ROOT / rel
        manifest_lines.append(f"{_sha256(p)}  {rel}")

    manifest_lines.append("# Unseen holdout CSV files hashed BEFORE single-look evaluation:")
    for sp in specs:
        y = sp["y"]
        csv_p = DATA_DIR / f"{sp['id']}.csv"
        pd.DataFrame({"t": np.arange(len(y), dtype=float), "y": np.round(y, 6)}).to_csv(
            csv_p, index=False, lineterminator="\n"
        )
        rel_csv = f"datasets_holdout_v770/{csv_p.name}"
        h = _sha256(csv_p)
        manifest_lines.append(f"{h}  {rel_csv}")
        meta_list.append(
            {
                "id": sp["id"],
                "role": sp["role"],
                "expected_single": sp["expected_single"],
                "expected_multi_breaks": sp["expected_multi_breaks"],
                "description": sp["description"],
                "csv": rel_csv,
                "sha256": h,
                "n": len(y),
            }
        )

    MANIFEST_PATH.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    META_PATH.write_text(json.dumps({"version": "v7.7.0", "datasets": meta_list}, indent=2), encoding="utf-8")
    print(f"[PREPARE] Locked {len(CORE_FILES)} core files + {len(meta_list)} holdout CSVs in {MANIFEST_PATH}")


def verify_manifest() -> int:
    if not MANIFEST_PATH.exists():
        raise SystemExit(f"Missing manifest: {MANIFEST_PATH}. Run --prepare first.")
    checked = 0
    for line in MANIFEST_PATH.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        expected_hash, rel = s.split(None, 1)
        p = ROOT / rel.strip()
        if not p.exists():
            raise SystemExit(f"HASH MISMATCH: missing file {rel}")
        actual = _sha256(p)
        if actual != expected_hash:
            raise SystemExit(f"HASH MISMATCH on {rel}: expected {expected_hash}, got {actual}")
        checked += 1
    print(f"[VERIFY] {checked}/{checked} SHA-256 hashes verified intact BEFORE evaluation.")
    return checked


def evaluate_holdout() -> None:
    n_verified = verify_manifest()
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    for ds in meta["datasets"]:
        csv_p = ROOT / ds["csv"]
        run_out = OUT_DIR / ds["id"]
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(run_out), verbose=False)
        res = analyze(csv_p, control="t", target="y", config=cfg)
        sc = res["scan"]
        gr = res["grade"]
        ar = res["falsification"].get("ar1_surrogate_null", {})
        mr = res["multi_regime"]
        rec = {
            "id": ds["id"],
            "role": ds["role"],
            "n": ds["n"],
            "description": ds["description"],
            "expected_single": ds["expected_single"],
            "expected_multi_breaks": ds["expected_multi_breaks"],
            "single_detector": sc.get("detector"),
            "single_t0": sc.get("control_value"),
            "single_d": round(float(sc.get("cohen_d", float("nan"))), 3),
            "single_surrogate": ar.get("surrogate_model"),
            "single_p_surr": round(float(ar.get("p_ar1_scan_corrected", float("nan"))), 4),
            "single_grade": gr.get("grade"),
            "multi_verdict": mr.get("verdict"),
            "multi_n_breaks": int(mr.get("n_breaks", 0)),
            "multi_breaks": [round(bp["control_value"], 1) for bp in mr.get("breakpoints", [])],
        }
        rows.append(rec)
        print(
            f"  [{rec['role']:9s}] {rec['id']:32s} | Single={rec['single_grade']} ({rec['single_detector']}, {rec['single_surrogate']}={rec['single_p_surr']}) | "
            f"Multi={rec['multi_verdict']} (k={rec['multi_n_breaks']} @ {rec['multi_breaks']})"
        )

    neg_rows = [r for r in rows if r["role"] == "NEG-CTRL"]
    pos_rows = [r for r in rows if r["role"] == "POS-MULTI"]
    neg_single_ab = sum(1 for r in neg_rows if r["single_grade"] in ("A", "B"))
    neg_multi_fp = sum(1 for r in neg_rows if r["multi_n_breaks"] >= 1)
    pos_multi_exact = sum(1 for r in pos_rows if r["multi_n_breaks"] == r["expected_multi_breaks"])

    summary = {
        "version": "v7.7.0",
        "manifest_verified_files": n_verified,
        "neg_controls_total": len(neg_rows),
        "neg_single_false_AB": neg_single_ab,
        "neg_multi_false_breaks": neg_multi_fp,
        "pos_multi_total": len(pos_rows),
        "pos_multi_exact_k": pos_multi_exact,
        "results": rows,
    }
    (OUT_DIR / "holdout_v770_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md = [
        "# 7th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.7.0`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact",
        f"- **Negative Controls (`n = {len(neg_rows)}`):** Single-threshold false Grade A/B = **`{neg_single_ab}/{len(neg_rows)}`** · Multi-regime false breaks = **`{neg_multi_fp}/{len(neg_rows)}`**",
        f"- **Multi-Regime Positive Controls (`n = {len(pos_rows)}`):** Exact-`k` recovery = **`{pos_multi_exact}/{len(pos_rows)}`**",
        "",
        "| Holdout Series | Role | Single-Threshold Grade (Surrogate) | Multi-Regime Verdict (`k` @ Breaks) |",
        "|---|---|---|---|",
    ]
    for r in rows:
        md.append(
            f"| `{r['id']}` | `{r['role']}` | **Grade {r['single_grade']}** (`{r['single_detector']}`, `{r['single_surrogate']}` `p={r['single_p_surr']}`) | "
            f"`{r['multi_verdict']}` (`k={r['multi_n_breaks']}` @ `{r['multi_breaks']}`) |"
        )
    (OUT_DIR / "holdout_v770_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(
        f"[EVALUATE] NEG single false A/B={neg_single_ab}/{len(neg_rows)} | "
        f"NEG multi false breaks={neg_multi_fp}/{len(neg_rows)} | "
        f"POS multi exact_k={pos_multi_exact}/{len(pos_rows)}"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    args = ap.parse_args()
    if args.prepare:
        prepare_holdout()
    if args.evaluate:
        evaluate_holdout()
    if not args.prepare and not args.evaluate:
        ap.error("Specify --prepare or --evaluate")


if __name__ == "__main__":
    main()
