# -*- coding: utf-8 -*-
"""14th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v8.0.0).

Validates v8.0.0 enhancements alongside strict non-regression across:
- periodic multi-cycle harmonic immunity in detect_multi_regime() (sinusoid & square waves),
- physical-axis irregular cadence/curvature/ARIMA(1,1,0)/MV Cholesky negative controls,
- within-regime residual block-bootstrap T0 localization 95% CI (tight on sharp steps,
  exact zero-width on noiseless hinges with +1e6 offset, wider under weak noisy probes),
- seasonal+step recovery, staircase joint_evidence confirmation, dense 5-break alternating
  regimes (max_breaks=6), irregular volatility boxcars, and short n=38 multi-regime series.

Strict 2-commit protocol:
  Commit 1 (--prepare):
    Freezes all 13 universal_log/*.py modules + pyproject.toml, generates 14 brand-new
    unseen CSVs (seeds 99401..99414, strictly disjoint from all prior holdouts/tests),
    writes PROTOCOL_v800.md and holdout_v800_metadata.json, and locks 30 SHA-256 hashes
    in HOLDOUT_MANIFEST_v800.sha256 BEFORE single-look evaluation.
  Commit 2 (--evaluate):
    Verifies 30/30 SHA-256 hashes intact with ZERO code edits since Commit 1, runs
    single-look evaluation ONCE, and archives all outcomes verbatim in results/holdout_v800/.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

DATA_DIR = ROOT / "datasets_holdout_v800"
PROTOCOL_MD = DATA_DIR / "PROTOCOL_v800.md"
MANIFEST_TXT = DATA_DIR / "HOLDOUT_MANIFEST_v800.sha256"
MANIFEST_JSON = DATA_DIR / "HOLDOUT_MANIFEST.sha256"
META_PATH = DATA_DIR / "holdout_v800_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v800"

CORE_FILES = [
    "pyproject.toml",
    "universal_log/__init__.py",
    "universal_log/config.py",
    "universal_log/data.py",
    "universal_log/stats.py",
    "universal_log/detection.py",
    "universal_log/falsification.py",
    "universal_log/levels.py",
    "universal_log/prediction.py",
    "universal_log/pipeline.py",
    "universal_log/estimators.py",
    "universal_log/report_html.py",
    "universal_log/regression.py",
    "universal_log/cli.py",
]


def _sha256_lf(p: Path) -> str:
    raw = p.read_bytes()
    if b"\x00" not in raw:
        raw = raw.replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def _wilson_upper_95(k: int, n: int) -> float:
    if n <= 0:
        return 1.0
    z = 1.6448536269514722
    phat = k / n
    denom = 1.0 + (z * z) / n
    center = phat + (z * z) / (2.0 * n)
    rad = z * math.sqrt((phat * (1.0 - phat) + (z * z) / (4.0 * n)) / n)
    return min(1.0, (center + rad) / denom)


def _irreg_jump(n: int, jump_idx: int, ratio: float) -> np.ndarray:
    dx = np.ones(n - 1, dtype=float)
    dx[jump_idx:] = ratio
    return np.concatenate([[0.0], np.cumsum(dx)])


def _irreg_exp(n: int, rng: np.random.Generator) -> np.ndarray:
    dx = rng.exponential(scale=1.0, size=n - 1) + 0.05
    return np.concatenate([[0.0], np.cumsum(dx)])


def _ar1_noise(n: int, phi: float, sd: float, rng: np.random.Generator) -> np.ndarray:
    e = np.zeros(n, dtype=float)
    for i in range(1, n):
        e[i] = phi * e[i - 1] + rng.normal(0.0, sd)
    return e


def _corr_innov(k: int, n: int, r: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    mat = np.full((k, k), r, dtype=float)
    np.fill_diagonal(mat, 1.0)
    chol = np.linalg.cholesky(mat)
    return chol @ rng.normal(0.0, 1.0, size=(k, n))


def prepare_holdout() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    specs: List[Dict[str, Any]] = []

    # --- NEGATIVE CONTROLS (n=6; require single NOT A/B AND multi_regime n_breaks == 0) ---
    # 1. Pure multi-harmonic periodic wave (NAB-style diurnal cycle, zero anomaly)
    rng1 = np.random.default_rng(99401)
    t1 = np.arange(720, dtype=float)
    y1 = 12.0 * np.sin(2.0 * math.pi * t1 / 24.0) + 3.0 * np.cos(4.0 * math.pi * t1 / 24.0) + rng1.normal(0.0, 0.2, 720)
    specs.append({
        "id": "h14_neg_01_periodic_diurnal_pure",
        "role": "NEG-PERIODIC",
        "seed": 99401,
        "criterion": "neg_periodic_mr0",
        "expected": "Grade C/D (NOT A/B), periodic_deseasonalized=True AND multi_regime n_breaks=0",
        "description": "Unseen pure multi-harmonic diurnal curve (period=24, n=720)",
        "df": pd.DataFrame({"t": t1, "y": y1}),
        "control": "t",
        "target": "y",
    })

    # 2. Pure noisy periodic square wave (high-harmonic cycle)
    rng2 = np.random.default_rng(99402)
    t2 = np.arange(540, dtype=float)
    y2 = np.where((t2 % 36.0) < 18.0, 4.0, -4.0) + rng2.normal(0.0, 0.25, 540)
    specs.append({
        "id": "h14_neg_02_periodic_square_wave",
        "role": "NEG-PERIODIC-SQ",
        "seed": 99402,
        "criterion": "neg_periodic_mr0",
        "expected": "Grade C/D (NOT A/B), periodic_deseasonalized=True AND multi_regime n_breaks=0",
        "description": "Unseen periodic square wave with Gaussian noise (period=36, n=540)",
        "df": pd.DataFrame({"t": t2, "y": y2}),
        "control": "t",
        "target": "y",
    })

    # 3. 5x cadence jump constant-slope line + 1e6 offset
    rng3 = np.random.default_rng(99403)
    x3 = _irreg_jump(240, 100, 5.0)
    y3 = 1e6 + 0.06 * x3 + rng3.normal(0.0, 0.20, 240)
    specs.append({
        "id": "h14_neg_03_cadence5x_line_offset",
        "role": "NEG-CADENCE",
        "seed": 99403,
        "criterion": "neg_cadence_irreg_mr0",
        "expected": "Grade C/D (NOT A/B), axis_regularity=irregular, multi_regime n_breaks=0",
        "description": "Unseen 5x cadence-jump constant linear slope + 1e6 offset (n=240)",
        "df": pd.DataFrame({"t": x3, "y": y3}),
        "control": "t",
        "target": "y",
    })

    # 4. Random exponential-spacing low-noise smooth convex curve u^1.5
    rng4 = np.random.default_rng(99404)
    x4 = _irreg_exp(240, rng4)
    u4 = x4 / x4[-1] * 10.0
    y4 = (u4 ** 1.5) + rng4.normal(0.0, 0.05, 240)
    specs.append({
        "id": "h14_neg_04_pow15_exp_lownoise",
        "role": "NEG-CURVATURE",
        "seed": 99404,
        "criterion": "neg_not_ab_mr0",
        "expected": "Grade C/D (NOT A/B) AND multi_regime n_breaks=0",
        "description": "Unseen exponential-spacing low-noise smooth convex u^1.5 curve (n=240)",
        "df": pd.DataFrame({"t": x4, "y": y4}),
        "control": "t",
        "target": "y",
    })

    # 5. Irregular ARIMA(1,1,0) phi_dy=0.55
    rng5 = np.random.default_rng(99405)
    x5 = _irreg_exp(260, rng5)
    w5 = np.zeros(260, dtype=float)
    e5 = rng5.normal(0.0, 1.0, 260)
    for i in range(1, 260):
        w5[i] = 0.55 * w5[i - 1] + e5[i]
    y5 = np.cumsum(w5)
    specs.append({
        "id": "h14_neg_05_arima110_irreg",
        "role": "NEG-ARIMA",
        "seed": 99405,
        "criterion": "neg_not_ab_mr0",
        "expected": "Grade C/D (NOT A/B) AND multi_regime n_breaks=0",
        "description": "Unseen exponential-spacing integrated ARIMA(1,1,0) phi_dy=0.55 null (n=260)",
        "df": pd.DataFrame({"t": x5, "y": y5}),
        "control": "t",
        "target": "y",
    })

    # 6. 3-channel correlated AR(1) phi=0.88 null
    t6 = np.arange(240, dtype=float)
    e6 = _corr_innov(3, 240, 0.70, 99406)
    mv6 = np.zeros_like(e6)
    for i in range(1, 240):
        mv6[:, i] = 0.88 * mv6[:, i - 1] + e6[:, i]
    specs.append({
        "id": "h14_neg_06_mv3_correlated_ar1",
        "role": "NEG-MV-AR1",
        "seed": 99406,
        "criterion": "neg_mv_and_mr0",
        "expected": "Grade C/D (NOT A/B), MV rejected_autocorrelated_null, multi_regime n_breaks=0",
        "description": "Unseen 3-channel correlated AR(1) phi=0.88 (r=0.70) null (n=240)",
        "df": pd.DataFrame({"t": t6, "y": mv6[0], "c1": mv6[1], "c2": mv6[2]}),
        "control": "t",
        "target": "y",
    })

    # --- CORE POSITIVES (n=7) ---
    # 7. Sharp step with tight T0 localization CI
    rng7 = np.random.default_rng(99407)
    t7 = np.arange(260, dtype=float)
    y7 = rng7.normal(0.0, 0.6, 260) + np.where(t7 >= 130.0, 3.5, 0.0)
    specs.append({
        "id": "h14_pos_07_sharp_step_tight_t0_ci",
        "role": "POS-T0-CI",
        "seed": 99407,
        "criterion": "pos_step_tight_ci",
        "true_t0": 130.0,
        "tol": 4.0,
        "max_ci_width": 12.0,
        "expected": "Grade A level_shift near 130 with tight T0 CI95% width <= 12 covering T0",
        "description": "Unseen sharp mean step (+3.5, sd=0.6) at t=130 for T0 CI tightness verification (n=260)",
        "df": pd.DataFrame({"t": t7, "y": y7}),
        "control": "t",
        "target": "y",
    })

    # 8. Noiseless hinge with +1e6 offset -> exact zero-width T0 CI
    x8 = 2.0 * np.arange(240, dtype=float) + 20.0
    y8 = 1e6 + 0.5 * x8 + np.maximum(0.0, x8 - 320.0)
    specs.append({
        "id": "h14_pos_08_noiseless_hinge_offset_t0",
        "role": "POS-IEEE-T0-CI",
        "seed": 99408,
        "criterion": "pos_noiseless_hinge_ci0",
        "true_t0": 320.0,
        "expected": "Grade B slope_break at x0=320.0 with t0_ci_width == 0.0",
        "description": "Unseen noiseless slope hinge at x=320.0 shifted by +1e6 offset (n=240)",
        "df": pd.DataFrame({"t": x8, "y": y8}),
        "control": "t",
        "target": "y",
    })

    # 9. Strong periodic cycle + true discrete step
    rng9 = np.random.default_rng(99409)
    t9 = np.arange(480, dtype=float)
    y9 = (
        6.0 * np.sin(2.0 * math.pi * t9 / 32.0)
        + np.where(t9 >= 240.0, 5.0, 0.0)
        + rng9.normal(0.0, 0.5, 480)
    )
    specs.append({
        "id": "h14_pos_09_periodic_plus_step",
        "role": "POS-PERIODIC-STEP",
        "seed": 99409,
        "criterion": "pos_periodic_step",
        "true_t0": 240.0,
        "expected": "Single deseasonalized_shift Grade A/B AND multi_regime k=1 near 240",
        "description": "Unseen multi-cycle harmonic curve + discrete +5.0 step at t=240 (n=480)",
        "df": pd.DataFrame({"t": t9, "y": y9}),
        "control": "t",
        "target": "y",
    })

    # 10. 2-break upward staircase across 3.5x irregular cadence jump -> joint_evidence staircase
    rng10 = np.random.default_rng(99410)
    x10 = _irreg_jump(300, 120, 3.5)
    i10 = np.arange(300)
    y10 = rng10.normal(0.0, 0.85, 300) + np.where(i10 >= 100, 3.2, 0.0) + np.where(i10 >= 200, 3.2, 0.0)
    specs.append({
        "id": "h14_pos_10_staircase_2break_joint",
        "role": "POS-STAIRCASE",
        "seed": 99410,
        "criterion": "pos_staircase_joint",
        "expected": "MR k=2 at [100, 200] AND joint_evidence=staircase_multi_regime_confirmed",
        "description": "Unseen equal-jump 2-break staircase at idx 100 & 200 across 3.5x cadence jump (n=300)",
        "df": pd.DataFrame({"t": x10, "y": y10}),
        "control": "t",
        "target": "y",
    })

    # 11. 5-break alternating regime dense boxcar testing max_breaks=6
    rng11 = np.random.default_rng(99411)
    i11 = np.arange(420)
    alt = np.where(
        ((i11 >= 70) & (i11 < 140)) | ((i11 >= 210) & (i11 < 280)) | (i11 >= 350),
        3.6,
        0.0,
    )
    y11 = rng11.normal(0.0, 0.8, 420) + alt
    specs.append({
        "id": "h14_pos_11_boxcar_5break_dense",
        "role": "POS-MR-5BREAK",
        "seed": 99411,
        "criterion": "pos_mr5_dense",
        "expected": "MR exact k=5 near [70, 140, 210, 280, 350]",
        "description": "Unseen 5-break alternating regime stream (n=420) exercising v8.0.0 max_breaks=6",
        "df": pd.DataFrame({"t": i11.astype(float), "y": y11}),
        "control": "t",
        "target": "y",
    })

    # 12. 2-break RW volatility boxcar on 4x irregular grid
    rng12 = np.random.default_rng(99412)
    x12 = _irreg_jump(300, 115, 4.0)
    i12 = np.arange(300)
    sd12 = np.where((i12 >= 100) & (i12 < 200), 2.8, 0.4)
    y12 = np.cumsum(rng12.normal(0.0, sd12, 300))
    specs.append({
        "id": "h14_pos_12_vol_boxcar_irreg",
        "role": "POS-VOL-MR",
        "seed": 99412,
        "criterion": "pos_vol_mr2",
        "expected": "volatility_shift, MR k=2 near [100, 200] using vol_* surrogates",
        "description": "Unseen 2-break RW volatility boxcar [100, 200] on 4x irregular grid (n=300)",
        "df": pd.DataFrame({"t": x12, "y": y12}),
        "control": "t",
        "target": "y",
    })

    # 13. Short series n=38 discrete step (exercising v8.0.0 n<72 MR support)
    rng13 = np.random.default_rng(99413)
    t13 = np.arange(38, dtype=float)
    y13 = rng13.normal(0.0, 0.6, 38) + np.where(t13 >= 19.0, 4.0, 0.0)
    specs.append({
        "id": "h14_pos_13_short_step_n38",
        "role": "POS-SHORT-MR",
        "seed": 99413,
        "criterion": "pos_short_mr1",
        "expected": "MR k=1 near idx 19 on short n=38 stream",
        "description": "Unseen short n=38 discrete shift (+4.0 at idx 19) exercising v8.0.0 n<72 seg_min",
        "df": pd.DataFrame({"t": t13, "y": y13}),
        "control": "t",
        "target": "y",
    })

    # --- BOUNDARY STRESS PROBE (n=1) ---
    # 14. Weak/moderate noisy step probing wider T0 CI relative to h14_pos_07
    rng14 = np.random.default_rng(99414)
    t14 = np.arange(260, dtype=float)
    y14 = rng14.normal(0.0, 1.0, 260) + np.where(t14 >= 130.0, 1.4, 0.0)
    specs.append({
        "id": "h14_probe_14_weak_step_t0_ci",
        "role": "POS-BOUNDARY",
        "seed": 99414,
        "criterion": "probe_weak_ci_wider",
        "expected": "t0_ci covers T0 and t0_ci_width > sharp h14_pos_07 width (uncertainty calibration)",
        "description": "Weak SNR=1.4 step probing wider bootstrap T0 localization CI than sharp h14_pos_07",
        "df": pd.DataFrame({"t": t14, "y": y14}),
        "control": "t",
        "target": "y",
    })

    meta_entries = []
    for sp in specs:
        csv_path = DATA_DIR / f"{sp['id']}.csv"
        sp["df"].to_csv(csv_path, index=False, lineterminator="\n")
        entry = {k: v for k, v in sp.items() if k != "df"}
        entry["csv"] = csv_path.relative_to(ROOT).as_posix()
        meta_entries.append(entry)

    meta_payload = {
        "protocol_version": "v8.0.0",
        "package_version_at_freeze": __version__,
        "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "n_csvs": len(meta_entries),
        "entries": meta_entries,
    }
    META_PATH.write_text(json.dumps(meta_payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    plines = [
        "# Pre-Committed Protocol — 14th Blind SHA-256 Holdout (`UNIVERSAL_LOG v8.0.0`)",
        "",
        f"- **Frozen UTC:** `{meta_payload['frozen_utc']}`",
        f"- **Package version at freeze:** `v{__version__}` (`bootstrap_ci_t0()` within-regime residual block-bootstrap CI, spectral `dom_frac >= 0.50` periodic-harmonic immunity in `detect_multi_regime()`, `max_breaks = 6`, `n < 72` MR `seg_min`, and additive `joint_evidence` staircase confirmation)",
        "- **Rule:** Zero edits to `universal_log/`, `pyproject.toml`, or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 14 outcomes will be archived verbatim without post-hoc retuning.",
        "- **Seeds:** `99401..99414` (strictly disjoint from all prior 13 holdouts and dev/test seeds).",
        "",
        "## Pre-Registered Acceptance Criteria (14 Unseen Series)",
        "",
        "| ID | Role | Seed | Expected Outcome | Description |",
        "|---|---|---:|---|---|",
    ]
    for e in meta_entries:
        plines.append(f"| `{e['id']}` | `{e['role']}` | `{e['seed']}` | {e['expected']} | {e['description']} |")
    plines += [
        "",
        "## Statistical Power",
        "",
        f"- On `n = 6` unseen negative controls requiring BOTH single-channel non-A/B AND `multi_regime.n_breaks == 0`, observing `0/6` false positives gives a one-sided 95% Wilson upper bound of **`{100 * _wilson_upper_95(0, 6):.1f}%`**.",
    ]
    PROTOCOL_MD.write_text("\n".join(plines) + "\n", encoding="utf-8", newline="\n")

    manifest_files: List[str] = list(CORE_FILES) + [
        PROTOCOL_MD.relative_to(ROOT).as_posix(),
        META_PATH.relative_to(ROOT).as_posix(),
    ] + [e["csv"] for e in meta_entries]

    lines_sha = [
        "# UNIVERSAL_LOG v8.0.0 — 14th Blind Holdout SHA-256 Manifest (canonical LF)",
        f"# frozen_utc: {meta_payload['frozen_utc']}",
        f"# total_files: {len(manifest_files)}",
    ]
    code_hashes: Dict[str, str] = {}
    data_hashes: Dict[str, str] = {}
    for rel in manifest_files:
        h = _sha256_lf(ROOT / rel)
        lines_sha.append(f"{h}  {rel}")
        if rel in CORE_FILES:
            code_hashes[rel] = h
        else:
            data_hashes[rel] = h

    MANIFEST_TXT.write_text("\n".join(lines_sha) + "\n", encoding="utf-8", newline="\n")
    MANIFEST_JSON.write_text(
        json.dumps(
            {
                "version": "v8.0.0",
                "frozen_utc": meta_payload["frozen_utc"],
                "total_files": len(manifest_files),
                "frozen_code_sha256": code_hashes,
                "frozen_data_sha256": data_hashes,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"[PREPARE] Wrote {len(meta_entries)} unseen CSVs + PROTOCOL + metadata + {len(manifest_files)}-file SHA-256 manifest in {DATA_DIR}")


def verify_manifest() -> int:
    if not MANIFEST_TXT.exists():
        raise SystemExit(f"Missing manifest: {MANIFEST_TXT}")
    checked = 0
    mismatches = []
    for line in MANIFEST_TXT.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        exp, rel = s.split(None, 1)
        p = ROOT / rel.strip()
        if not p.exists():
            mismatches.append(f"MISSING: {rel}")
            continue
        got = _sha256_lf(p)
        if got != exp.strip():
            mismatches.append(f"DRIFT: {rel} expected={exp[:12]} got={got[:12]}")
        checked += 1
    if mismatches:
        raise SystemExit("SHA-256 MANIFEST VERIFICATION FAILED:\n  " + "\n  ".join(mismatches))
    print(f"[VERIFY] {checked}/{checked} SHA-256 hashes verified intact BEFORE single-look evaluation.")
    return checked


def evaluate_holdout() -> None:
    n_verified = verify_manifest()
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    failures: List[Dict[str, Any]] = []
    sharp_ci_width: float | None = None

    for e in meta["entries"]:
        cid = e["id"]
        csv_path = ROOT / e["csv"]
        out_sub = OUT_DIR / cid
        out_sub.mkdir(parents=True, exist_ok=True)
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(out_sub), verbose=False)
        res = analyze(str(csv_path), control=e["control"], target=e["target"], config=cfg)

        sc = res["scan"]
        gr = res["grade"]["grade"]
        det = sc["detector"]
        t0 = float(sc["control_value"])
        t0_lo = sc.get("t0_ci_low")
        t0_hi = sc.get("t0_ci_high")
        t0_w = sc.get("t0_ci_width")
        d_val = float(sc["cohen_d"])
        p_adj = float(sc["p_channel_adjusted"])
        surr = res["falsification"]["ar1_surrogate_null"]
        p_surr = float(surr["p_ar1_scan_corrected"])
        axis_reg = res["universal_contract"]["axis_regularity"]
        n_valid = int(res["universal_contract"]["n"])
        mr = res.get("multi_regime", {})
        mr_k = int(mr.get("n_breaks", 0))
        mr_bps = mr.get("breakpoints", [])
        mr_idxs = [int(b["idx"]) for b in mr_bps]
        mr_models = [str(b.get("surrogate_model", "")) for b in mr_bps]
        mr_per = bool(mr.get("periodic_deseasonalized", False))
        je = res.get("joint_evidence", {})

        crit = e["criterion"]
        passed = False
        note = ""
        t0_err = None

        if crit == "neg_periodic_mr0":
            passed = (gr not in ("A", "B")) and mr_per and (mr_k == 0)
            note = f"periodic_des={mr_per}, MR_k={mr_k}, p_surr={p_surr:.4f}"
        elif crit == "neg_cadence_irreg_mr0":
            passed = (gr not in ("A", "B")) and (axis_reg == "irregular") and (mr_k == 0)
            note = f"axis={axis_reg}, MR_k={mr_k}"
        elif crit == "neg_not_ab_mr0":
            passed = (gr not in ("A", "B")) and (mr_k == 0)
            note = f"MR_k={mr_k}, surr={surr.get('surrogate_model')}, p_surr={p_surr:.4f}"
        elif crit == "neg_mv_and_mr0":
            mv_v = str(res.get("multivariate_scan", {}).get("verdict", ""))
            mv_p = res.get("multivariate_scan", {}).get("p_multivariate_surrogate")
            passed = (gr not in ("A", "B")) and (mv_v != "multivariate_break_confirmed") and (mr_k == 0)
            note = f"MV={mv_v} (p_surr={mv_p}), MR_k={mr_k}"
        elif crit == "pos_step_tight_ci":
            true_t0 = float(e["true_t0"])
            tol = float(e["tol"])
            t0_err = round(abs(t0 - true_t0), 3)
            cov_ok = (t0_lo is not None and t0_hi is not None and float(t0_lo) <= t0 <= float(t0_hi))
            w_ok = (t0_w is not None and float(t0_w) <= float(e["max_ci_width"]))
            sharp_ci_width = float(t0_w) if t0_w is not None else None
            passed = (gr == "A") and (t0_err <= tol) and cov_ok and w_ok
            note = f"err={t0_err:.1f}, t0_ci=[{t0_lo}, {t0_hi}], width={t0_w}"
        elif crit == "pos_noiseless_hinge_ci0":
            true_t0 = float(e["true_t0"])
            t0_err = round(abs(t0 - true_t0), 3)
            passed = (gr == "B") and (det == "slope_break") and (t0_err == 0.0) and (t0_w == 0.0)
            note = f"err={t0_err:.1f}, t0_ci_width={t0_w}"
        elif crit == "pos_periodic_step":
            true_t0 = float(e["true_t0"])
            t0_err = round(abs(t0 - true_t0), 3)
            ok_240 = (mr_k == 1) and (abs(mr_idxs[0] - 240) <= 12)
            passed = (det == "deseasonalized_shift") and (gr in ("A", "B")) and ok_240 and (t0_err <= 10.0)
            note = f"err={t0_err:.1f}, MR_k={mr_k} idxs={mr_idxs}"
        elif crit == "pos_staircase_joint":
            ok_100 = any(abs(b - 100) <= 12 for b in mr_idxs)
            ok_200 = any(abs(b - 200) <= 12 for b in mr_idxs)
            passed = (mr_k == 2) and ok_100 and ok_200 and (je.get("overall_status") == "staircase_multi_regime_confirmed")
            note = f"MR_k={mr_k} idxs={mr_idxs}, joint={je.get('overall_status')}"
        elif crit == "pos_mr5_dense":
            targets = [70, 140, 210, 280, 350]
            all_hit = all(any(abs(b - tgt) <= 12 for b in mr_idxs) for tgt in targets)
            passed = (mr_k == 5) and all_hit
            note = f"MR_k={mr_k}, idxs={mr_idxs}"
        elif crit == "pos_vol_mr2":
            ok_100 = any(abs(b - 100) <= 15 for b in mr_idxs)
            ok_200 = any(abs(b - 200) <= 15 for b in mr_idxs)
            vol_m = bool(mr_models) and all(m.startswith("vol_") for m in mr_models)
            passed = (det == "volatility_shift") and (mr_k == 2) and ok_100 and ok_200 and vol_m
            note = f"MR_k={mr_k}, idxs={mr_idxs}, models={mr_models}"
        elif crit == "pos_short_mr1":
            passed = (mr_k == 1) and (abs(mr_idxs[0] - 19) <= 5)
            note = f"MR_k={mr_k}, idxs={mr_idxs}"
        elif crit == "probe_weak_ci_wider":
            cov_ok = (t0_lo is not None and t0_hi is not None and float(t0_lo) <= t0 <= float(t0_hi))
            wider_ok = (t0_w is not None and sharp_ci_width is not None and float(t0_w) > float(sharp_ci_width))
            passed = cov_ok and wider_ok
            note = f"t0_ci=[{t0_lo}, {t0_hi}], width={t0_w} vs sharp={sharp_ci_width}"

        row = {
            "id": cid,
            "role": e["role"],
            "seed": int(e["seed"]),
            "n_valid": n_valid,
            "axis_regularity": axis_reg,
            "detector": det,
            "t0": round(t0, 2),
            "t0_ci_low": round(float(t0_lo), 2) if t0_lo is not None else None,
            "t0_ci_high": round(float(t0_hi), 2) if t0_hi is not None else None,
            "t0_ci_width": round(float(t0_w), 2) if t0_w is not None else None,
            "t0_err": t0_err,
            "cohen_d": round(d_val, 4),
            "p_adj": round(p_adj, 4),
            "p_surr": round(p_surr, 4) if math.isfinite(p_surr) else None,
            "mr_n_breaks": mr_k,
            "mr_indices": mr_idxs,
            "mr_periodic_des": mr_per,
            "joint_status": je.get("overall_status"),
            "grade": gr,
            "expected": e["expected"],
            "passed": bool(passed),
            "note": note,
        }
        rows.append(row)
        if not passed:
            failures.append(row)
        print(f"  [{'PASS' if passed else 'FAIL'}] {cid:38s} -> Grade {gr} ({det:18s}) MR={mr_k} | {note}")

    neg_rows = [r for r in rows if r["role"].startswith("NEG")]
    pos_core_rows = [r for r in rows if r["role"].startswith("POS") and r["role"] != "POS-BOUNDARY"]
    probe_rows = [r for r in rows if r["role"] == "POS-BOUNDARY"]
    neg_ab = sum(1 for r in neg_rows if r["grade"] in ("A", "B"))
    neg_mr_fp = sum(1 for r in neg_rows if r["mr_n_breaks"] > 0)

    summary = {
        "version": "v8.0.0",
        "evaluated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_verified_files": n_verified,
        "counts": {
            "total_csvs": len(rows),
            "total_passed": sum(1 for r in rows if r["passed"]),
            "neg_total": len(neg_rows),
            "neg_false_AB": neg_ab,
            "neg_mr_false_breaks": neg_mr_fp,
            "neg_passed": sum(1 for r in neg_rows if r["passed"]),
            "neg_wilson95_upper": round(_wilson_upper_95(neg_ab, len(neg_rows)), 4),
            "pos_core_total": len(pos_core_rows),
            "pos_core_passed": sum(1 for r in pos_core_rows if r["passed"]),
            "boundary_probe_total": len(probe_rows),
            "boundary_probe_passed": sum(1 for r in probe_rows if r["passed"]),
        },
        "failures": failures,
        "results": rows,
    }
    (OUT_DIR / "holdout_v800_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 14th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v8.0.0`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact (`pyproject.toml` + 13 `universal_log/*.py` modules + `PROTOCOL_v800.md` + `holdout_v800_metadata.json` + 14 unseen CSVs)",
        f"- **Negative Controls (`n = {len(neg_rows)}`):** **`{neg_ab}/{len(neg_rows)}`** false Grade A/B and **`{neg_mr_fp}/{len(neg_rows)}`** false multi-regime breaks (`{summary['counts']['neg_passed']}/{len(neg_rows)}` full criteria passed; one-sided 95% Wilson upper bound = `{100 * summary['counts']['neg_wilson95_upper']:.1f}%`)",
        f"- **Core Positive Controls (`n = {len(pos_core_rows)}`):** **`{summary['counts']['pos_core_passed']}/{len(pos_core_rows)}`** passed",
        f"- **Boundary Stress Probe (`n = {len(probe_rows)}`):** **`{summary['counts']['boundary_probe_passed']}/{len(probe_rows)}`** passed",
        f"- **Overall Pre-Registered Criteria:** **`{summary['counts']['total_passed']}/{len(rows)}`** passed (**{len(failures)} failure(s) reported transparently below**)",
        "",
        "| ID | Role | Detector | T0 (`95% CI`) | $d$ | Grade | MR `k` | Verdict | Details |",
        "|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for r in rows:
        t_str = f"`{r['t0']}` [`{r['t0_ci_low']}`, `{r['t0_ci_high']}`]"
        md.append(
            f"| `{r['id']}` | `{r['role']}` | `{r['detector']}` | {t_str} | "
            f"`{r['cohen_d']:+.2f}` | **{r['grade']}** | `{r['mr_n_breaks']}` | "
            f"**{'PASS' if r['passed'] else 'FAIL'}** | {r['note']} |"
        )
    md += ["", "## Failures / Misses (Reported Without Post-Hoc Tuning)", ""]
    if failures:
        for f in failures:
            md.append(
                f"- **`{f['id']}`** (`{f['role']}`): expected _{f['expected']}_, obtained **Grade {f['grade']}** "
                f"(`{f['detector']}`, `MR_k={f['mr_n_breaks']}`, `d={f['cohen_d']:+.2f}`) — {f['note']}"
            )
    else:
        md.append("- None (`14/14` pre-registered criteria passed on single-look evaluation).")

    (OUT_DIR / "holdout_v800_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\n[EVALUATE] Done: {summary['counts']['total_passed']}/{len(rows)} passed -> {OUT_DIR / 'holdout_v800_report.md'}")


def main() -> None:
    ap = argparse.ArgumentParser(description="14th Pre-Committed Blind Holdout (v8.0.0)")
    ap.add_argument("--prepare", action="store_true", help="Commit 1: generate unseen CSVs + SHA-256 manifest (NO evaluation).")
    ap.add_argument("--evaluate", action="store_true", help="Commit 2: verify SHA-256 manifest then evaluate ONCE.")
    args = ap.parse_args()
    if args.prepare:
        prepare_holdout()
    if args.evaluate:
        evaluate_holdout()
    if not (args.prepare or args.evaluate):
        ap.error("Specify --prepare or --evaluate")


if __name__ == "__main__":
    main()
