# -*- coding: utf-8 -*-
"""8th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v7.8.0).

Tests ALL THREE layers simultaneously on 6 brand-new unseen multi-channel series
locked by SHA-256 manifest BEFORE single-look evaluation:
  1. Single-threshold Voie 3 grading (Grade A-D)
  2. Calibrated falsified multi-regime segmentation (`detect_multi_regime`)
  3. Cholesky-coupled multivariate surrogate falsification (`scan_multivariate_channels`)

Usage:
    python tests/run_holdout_v780.py --prepare
    python tests/run_holdout_v780.py --evaluate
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
DATA_DIR = ROOT / "datasets_holdout_v780"
MANIFEST_TXT = DATA_DIR / "HOLDOUT_MANIFEST_v780.sha256"
MANIFEST_JSON = DATA_DIR / "HOLDOUT_MANIFEST.sha256"
META_PATH = DATA_DIR / "holdout_v780_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v780"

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


def _sha256_lf(p: Path) -> str:
    norm = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def _corr_innov(k: int, n: int, r: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    mat = np.full((k, k), r, dtype=float)
    np.fill_diagonal(mat, 1.0)
    chol = np.linalg.cholesky(mat)
    return chol @ rng.normal(0.0, 1.0, size=(k, n))


def _corr_ar1(k: int, n: int, phi: float, r: float, seed: int) -> np.ndarray:
    e = _corr_innov(k, n, r, seed)
    out = np.zeros((k, n), dtype=float)
    out[:, 0] = e[:, 0] / math.sqrt(max(1.0 - phi * phi, 0.05))
    for t in range(1, n):
        out[:, t] = phi * out[:, t - 1] + e[:, t]
    return out


def _corr_rw(k: int, n: int, r: float, seed: int) -> np.ndarray:
    return np.cumsum(_corr_innov(k, n, r, seed), axis=1)


def _corr_arima110(k: int, n: int, phi_dy: float, r: float, seed: int) -> np.ndarray:
    burn = 50
    e = _corr_innov(k, n + burn, r, seed)
    dy = np.zeros((k, n + burn), dtype=float)
    for t in range(1, n + burn):
        dy[:, t] = phi_dy * dy[:, t - 1] + e[:, t]
    return np.cumsum(dy[:, burn:], axis=1)


def prepare_holdout() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    t240 = np.arange(240, dtype=float)
    t280 = np.arange(280, dtype=float)

    mv_ramp = 0.055 * t240[None, :] + 0.45 * _corr_innov(3, 240, 0.70, seed=8804)
    mv_step = _corr_innov(3, 240, 0.65, seed=8805) + np.where(t240 >= 120.0, 3.0, 0.0)[None, :]
    mv_box = _corr_innov(3, 280, 0.60, seed=8806) + np.where((t280 >= 90.0) & (t280 < 190.0), 3.2, 0.0)[None, :]

    specs = [
        {
            "id": "holdout_v780_neg_mv_ar1_090_3ch",
            "role": "NEG-MV",
            "expected_single": "D",
            "expected_multi_breaks": 0,
            "expected_mv": "rejected_autocorrelated_null",
            "description": "Unseen 3-ch correlated AR(1) phi=0.90, r=0.72 (n=240, seed=8801)",
            "mat": _corr_ar1(3, 240, 0.90, 0.72, seed=8801),
        },
        {
            "id": "holdout_v780_neg_mv_rw_3ch",
            "role": "NEG-MV",
            "expected_single": "D",
            "expected_multi_breaks": 0,
            "expected_mv": "rejected_autocorrelated_null",
            "description": "Unseen 3-ch correlated unit-root random walk r=0.72 (n=240, seed=8802)",
            "mat": _corr_rw(3, 240, 0.72, seed=8802),
        },
        {
            "id": "holdout_v780_neg_mv_arima110_3ch",
            "role": "NEG-MV",
            "expected_single": "D",
            "expected_multi_breaks": 0,
            "expected_mv": "rejected_autocorrelated_null",
            "description": "Unseen 3-ch correlated ARIMA(1,1,0) phi_dy=0.65, r=0.72 (n=240, seed=8803)",
            "mat": _corr_arima110(3, 240, 0.65, 0.72, seed=8803),
        },
        {
            "id": "holdout_v780_neg_mv_ramp_3ch",
            "role": "NEG-MV",
            "expected_single": "C_or_D",
            "expected_multi_breaks": 0,
            "expected_mv": "rejected_monotone_trend",
            "description": "Unseen 3-ch correlated smooth monotone trend r=0.70 (n=240, seed=8804)",
            "mat": mv_ramp,
        },
        {
            "id": "holdout_v780_pos_mv_sync_step_3ch",
            "role": "POS-MV",
            "expected_single": "A_or_B",
            "expected_multi_breaks": 1,
            "expected_mv": "multivariate_break_confirmed",
            "description": "Unseen 3-ch correlated synchronized step +3.0s at t=120 (n=240, seed=8805)",
            "mat": mv_step,
        },
        {
            "id": "holdout_v780_pos_mv_boxcar_2break",
            "role": "POS-MULTI-MV",
            "expected_single": "any",
            "expected_multi_breaks": 2,
            "expected_mv": "multivariate_break_confirmed",
            "description": "Unseen 3-ch correlated 2-break boxcar [90, 190) +3.2s (n=280, seed=8806)",
            "mat": mv_box,
        },
    ]

    meta_list: List[Dict[str, Any]] = []
    manifest_lines: List[str] = [
        f"# UNIVERSAL_LOG v7.8.0 8th Pre-Committed Blind Holdout Manifest (UTC {datetime.now(timezone.utc).isoformat()})",
        "# Core code files hashed BEFORE single-look evaluation:",
    ]
    frozen_code_json: Dict[str, str] = {}
    csv_hashes_json: Dict[str, str] = {}

    for rel in CORE_FILES:
        p = ROOT / rel
        h_raw = _sha256(p)
        manifest_lines.append(f"{h_raw}  {rel}")
        frozen_code_json[rel] = _sha256_lf(p)

    manifest_lines.append("# Unseen holdout CSV files hashed BEFORE single-look evaluation:")
    for sp in specs:
        mat = sp["mat"]
        n = mat.shape[1]
        csv_p = DATA_DIR / f"{sp['id']}.csv"
        df = pd.DataFrame(
            {
                "t": np.arange(n, dtype=float),
                "y": np.round(mat[0], 6),
                "ch1": np.round(mat[1], 6),
                "ch2": np.round(mat[2], 6),
            }
        )
        df.to_csv(csv_p, index=False, lineterminator="\n")
        rel_csv = f"datasets_holdout_v780/{csv_p.name}"
        h = _sha256(csv_p)
        manifest_lines.append(f"{h}  {rel_csv}")
        csv_hashes_json[rel_csv] = _sha256_lf(csv_p)
        meta_list.append(
            {
                "id": sp["id"],
                "role": sp["role"],
                "expected_single": sp["expected_single"],
                "expected_multi_breaks": sp["expected_multi_breaks"],
                "expected_mv": sp["expected_mv"],
                "description": sp["description"],
                "csv": rel_csv,
                "sha256": h,
                "n": n,
                "k_channels": int(mat.shape[0]),
            }
        )

    MANIFEST_TXT.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8", newline="\n")
    MANIFEST_JSON.write_text(
        json.dumps(
            {
                "version": "v7.8.0",
                "frozen_code_sha256": frozen_code_json,
                "holdout_csv_sha256": csv_hashes_json,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    META_PATH.write_text(
        json.dumps({"version": "v7.8.0", "datasets": meta_list}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"[PREPARE] Locked {len(CORE_FILES)} core files + {len(meta_list)} holdout CSVs in {MANIFEST_TXT}")


def verify_manifest() -> int:
    if not MANIFEST_TXT.exists():
        raise SystemExit(f"Missing manifest: {MANIFEST_TXT}. Run --prepare first.")
    checked = 0
    for line in MANIFEST_TXT.read_text(encoding="utf-8").splitlines():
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
        mv = res["multivariate_scan"]
        rec = {
            "id": ds["id"],
            "role": ds["role"],
            "n": ds["n"],
            "description": ds["description"],
            "expected_single": ds["expected_single"],
            "expected_multi_breaks": ds["expected_multi_breaks"],
            "expected_mv": ds["expected_mv"],
            "single_detector": sc.get("detector"),
            "single_t0": sc.get("control_value"),
            "single_d": round(float(sc.get("cohen_d", float("nan"))), 3),
            "single_surrogate": ar.get("surrogate_model"),
            "single_p_surr": round(float(ar.get("p_ar1_scan_corrected", float("nan"))), 4),
            "single_grade": gr.get("grade"),
            "multi_verdict": mr.get("verdict"),
            "multi_n_breaks": int(mr.get("n_breaks", 0)),
            "multi_breaks": [round(bp["control_value"], 1) for bp in mr.get("breakpoints", [])],
            "mv_verdict": mv.get("verdict"),
            "mv_t0": mv.get("control_value"),
            "mv_comp": round(float(mv.get("composite_effect", float("nan"))), 3),
            "mv_p_perm": round(float(mv.get("p_permutation_scan_corrected", float("nan"))), 4),
            "mv_p_surr": round(float(mv.get("p_multivariate_surrogate", float("nan"))), 4),
        }
        rows.append(rec)
        print(
            f"  [{rec['role']:12s}] {rec['id']:34s} | Single={rec['single_grade']} | "
            f"Multi=k={rec['multi_n_breaks']}@{rec['multi_breaks']} | "
            f"MV={rec['mv_verdict']} (p_perm={rec['mv_p_perm']}, p_surr={rec['mv_p_surr']})"
        )

    neg_rows = [r for r in rows if r["role"] == "NEG-MV"]
    pos_rows = [r for r in rows if r["role"] != "NEG-MV"]
    neg_single_ab = sum(1 for r in neg_rows if r["single_grade"] in ("A", "B"))
    neg_multi_fp = sum(1 for r in neg_rows if r["multi_n_breaks"] >= 1)
    neg_mv_fp = sum(1 for r in neg_rows if r["mv_verdict"] == "multivariate_break_confirmed")
    pos_mv_tp = sum(1 for r in pos_rows if r["mv_verdict"] == "multivariate_break_confirmed")
    pos_multi_exact = sum(1 for r in pos_rows if r["multi_n_breaks"] == r["expected_multi_breaks"])

    summary = {
        "version": "v7.8.0",
        "manifest_verified_files": n_verified,
        "neg_controls_total": len(neg_rows),
        "neg_single_false_AB": neg_single_ab,
        "neg_multi_false_breaks": neg_multi_fp,
        "neg_mv_false_confirmed": neg_mv_fp,
        "pos_total": len(pos_rows),
        "pos_mv_confirmed": pos_mv_tp,
        "pos_multi_exact_k": pos_multi_exact,
        "results": rows,
    }
    (OUT_DIR / "holdout_v780_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    md = [
        "# 8th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.8.0`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact",
        f"- **Multivariate Negative Controls (`n = {len(neg_rows)}`):** Single false Grade A/B = **`{neg_single_ab}/{len(neg_rows)}`** · Multi-regime false breaks = **`{neg_multi_fp}/{len(neg_rows)}`** · Multivariate false confirmed = **`{neg_mv_fp}/{len(neg_rows)}`**",
        f"- **Positive Controls (`n = {len(pos_rows)}`):** Multivariate confirmed = **`{pos_mv_tp}/{len(pos_rows)}`** · Multi-regime exact-`k` = **`{pos_multi_exact}/{len(pos_rows)}`**",
        "",
        "| Holdout Series (3-ch) | Role | Single Grade | Multi-Regime (`k` @ Breaks) | Multivariate Verdict (`p_perm` -> `p_surr`) |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        md.append(
            f"| `{r['id']}` | `{r['role']}` | **Grade {r['single_grade']}** (`{r['single_detector']}`) | "
            f"`{r['multi_verdict']}` (`k={r['multi_n_breaks']}` @ `{r['multi_breaks']}`) | "
            f"`{r['mv_verdict']}` (`{r['mv_p_perm']}` -> `{r['mv_p_surr']}`) |"
        )
    (OUT_DIR / "holdout_v780_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(
        f"[EVALUATE] NEG single false A/B={neg_single_ab}/{len(neg_rows)} | "
        f"NEG multi false breaks={neg_multi_fp}/{len(neg_rows)} | "
        f"NEG mv false confirmed={neg_mv_fp}/{len(neg_rows)} | "
        f"POS mv confirmed={pos_mv_tp}/{len(pos_rows)} | POS exact_k={pos_multi_exact}/{len(pos_rows)}"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="8th Pre-Committed SHA-256 Blind Holdout (v7.8.0)")
    ap.add_argument("--prepare", action="store_true", help="Generate unseen CSVs and lock SHA-256 manifest")
    ap.add_argument("--evaluate", action="store_true", help="Verify SHA-256 manifest and run single-look evaluation")
    args = ap.parse_args()
    if args.prepare:
        prepare_holdout()
    if args.evaluate:
        evaluate_holdout()
    if not args.prepare and not args.evaluate:
        ap.print_help()


if __name__ == "__main__":
    main()
