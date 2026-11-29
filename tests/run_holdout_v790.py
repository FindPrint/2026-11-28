# -*- coding: utf-8 -*-
"""9th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v7.9.0).

Strict 2-commit protocol:
  Commit 1 (--prepare):
    Freezes all finalized universal_log/ modules, generates 12 brand-new unseen
    holdout series (seeds 99001..99012, disjoint from all development & 90 audit
    regression seeds), writes PROTOCOL_v790.md with pre-registered pass/fail
    criteria, and locks SHA-256 hashes in HOLDOUT_MANIFEST_v790.sha256.
  Commit 2 (--evaluate):
    Verifies 100% of SHA-256 hashes intact with ZERO code edits since Commit 1,
    runs a single-look evaluation once, and archives all outcomes transparently
    (including every failure or boundary miss) in results/holdout_v790/.

Usage:
    python tests/run_holdout_v790.py --prepare
    python tests/run_holdout_v790.py --evaluate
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

DATA_DIR = ROOT / "datasets_holdout_v790"
PROTOCOL_MD = DATA_DIR / "PROTOCOL_v790.md"
MANIFEST_TXT = DATA_DIR / "HOLDOUT_MANIFEST_v790.sha256"
MANIFEST_JSON = DATA_DIR / "HOLDOUT_MANIFEST.sha256"
META_PATH = DATA_DIR / "holdout_v790_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v790"

CORE_FILES = [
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
    "universal_log/cli.py",
]


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _sha256_lf(p: Path) -> str:
    norm = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def _wilson_upper_95(k: int, n: int) -> float:
    """One-sided 95% Wilson upper bound (z=1.6448536) for k/n."""
    if n <= 0:
        return 1.0
    z = 1.6448536269514722
    phat = k / n
    denom = 1.0 + (z * z) / n
    center = phat + (z * z) / (2.0 * n)
    rad = z * math.sqrt((phat * (1.0 - phat) + (z * z) / (4.0 * n)) / n)
    return min(1.0, (center + rad) / denom)


def _corr_ar1(k: int, n: int, phi: float, r: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    mat = np.full((k, k), r, dtype=float)
    np.fill_diagonal(mat, 1.0)
    chol = np.linalg.cholesky(mat)
    e = chol @ rng.normal(0.0, 1.0, size=(k, n))
    out = np.zeros((k, n), dtype=float)
    out[:, 0] = e[:, 0] / math.sqrt(max(1.0 - phi * phi, 0.05))
    for t in range(1, n):
        out[:, t] = phi * out[:, t - 1] + e[:, t]
    return out


def prepare_holdout() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    specs: List[Dict[str, Any]] = []

    # 1. Smooth regular linear trend (NEG)
    rng1 = np.random.default_rng(99001)
    x1 = np.arange(220, dtype=float)
    y1 = 0.04 * x1 + rng1.normal(0.0, 0.08, 220)
    specs.append({
        "id": "h9_neg_01_smooth_linear_regular",
        "role": "NEG-SMOOTH",
        "seed": 99001,
        "expected": "Grade C or D (NOT A/B)",
        "criterion": "single_not_AB",
        "description": "Unseen constant-slope regular line y=0.04*x + N(0,0.08), dt=1.0, n=220",
        "df": pd.DataFrame({"t": x1, "y": np.round(y1, 6)}),
        "control": "t",
        "target": "y",
    })

    # 2. Constant physical slope with abrupt 5x cadence jump (NEG)
    rng2 = np.random.default_rng(99002)
    x2 = np.concatenate([np.arange(110, dtype=float) * 0.4, 44.0 + np.arange(110, dtype=float) * 2.0])
    y2 = 0.06 * x2 + rng2.normal(0.0, 0.06, 220)
    specs.append({
        "id": "h9_neg_02_cadence_jump_5x_line",
        "role": "NEG-CADENCE",
        "seed": 99002,
        "expected": "Grade C or D (NOT A/B) & axis_regularity=irregular",
        "criterion": "single_not_AB_and_irregular",
        "description": "Unseen constant physical slope y=0.06*x + N(0,0.06) with 5x cadence jump (dt=0.4 -> 2.0), n=220",
        "df": pd.DataFrame({"t": np.round(x2, 6), "y": np.round(y2, 6)}),
        "control": "t",
        "target": "y",
    })

    # 3. Constant physical slope on random exponential timestamps (NEG)
    rng3 = np.random.default_rng(99003)
    dt3 = np.clip(rng3.exponential(1.0, size=219), 0.1, 6.0)
    x3 = np.concatenate([[0.0], np.cumsum(dt3)])
    y3 = 0.05 * x3 + rng3.normal(0.0, 0.06, 220)
    specs.append({
        "id": "h9_neg_03_random_exp_spacing_line",
        "role": "NEG-CADENCE",
        "seed": 99003,
        "expected": "Grade C or D (NOT A/B) & axis_regularity=irregular",
        "criterion": "single_not_AB_and_irregular",
        "description": "Unseen constant physical slope y=0.05*x + N(0,0.06) on random Exp(1) spacing, n=220",
        "df": pd.DataFrame({"t": np.round(x3, 6), "y": np.round(y3, 6)}),
        "control": "t",
        "target": "y",
    })

    # 4. Unseen smooth exponential convex curve on regular grid (NEG)
    rng4 = np.random.default_rng(99004)
    x4 = np.arange(220, dtype=float)
    y4 = np.exp(0.015 * x4) + rng4.normal(0.0, 0.12, 220)
    specs.append({
        "id": "h9_neg_04_smooth_exponential_curve",
        "role": "NEG-CURVATURE",
        "seed": 99004,
        "expected": "Grade C or D (NOT A/B)",
        "criterion": "single_not_AB",
        "description": "Unseen smooth exponential curve y=exp(0.015*x) + N(0,0.12), non-quadratic smooth curvature, n=220",
        "df": pd.DataFrame({"t": x4, "y": np.round(y4, 6)}),
        "control": "t",
        "target": "y",
    })

    # 5. Unseen smooth cubic curve on irregular cadence grid (NEG)
    rng5 = np.random.default_rng(99005)
    x5 = np.concatenate([np.arange(110, dtype=float) * 0.6, 66.0 + np.arange(110, dtype=float) * 1.8])
    y5 = 1.5e-6 * (x5 ** 3) + 0.01 * x5 + rng5.normal(0.0, 0.12, 220)
    specs.append({
        "id": "h9_neg_05_smooth_cubic_irregular",
        "role": "NEG-CURVATURE",
        "seed": 99005,
        "expected": "Grade C or D (NOT A/B) & axis_regularity=irregular",
        "criterion": "single_not_AB_and_irregular",
        "description": "Unseen smooth cubic curve y=1.5e-6*x^3 + 0.01*x + N(0,0.12) under 3x cadence jump, n=220",
        "df": pd.DataFrame({"t": np.round(x5, 6), "y": np.round(y5, 6)}),
        "control": "t",
        "target": "y",
    })

    # 6. Correlated 3-ch AR(1) phi=0.92, r=0.75 (NEG-MV)
    mat6 = _corr_ar1(3, 240, 0.92, 0.75, seed=99006)
    specs.append({
        "id": "h9_neg_06_corr_ar1_092_3ch",
        "role": "NEG-MV",
        "seed": 99006,
        "expected": "Single NOT A/B, Multi k=0, MV rejected",
        "criterion": "neg_mv_all_layers",
        "description": "Unseen 3-ch correlated AR(1) phi=0.92, r=0.75, n=240",
        "df": pd.DataFrame({
            "t": np.arange(240, dtype=float),
            "y": np.round(mat6[0], 6),
            "ch1": np.round(mat6[1], 6),
            "ch2": np.round(mat6[2], 6),
        }),
        "control": "t",
        "target": "y",
    })

    # 7. True physical slope steepening 4x under 4x cadence jump (POS-SLOPE-IRREG)
    rng7 = np.random.default_rng(99007)
    x7 = np.concatenate([np.arange(110, dtype=float) * 0.5, 55.0 + np.arange(110, dtype=float) * 2.0])
    x7_cut = float(x7[110])  # 55.0
    y7 = np.where(x7 < x7_cut, 0.02 * x7, 0.02 * x7_cut + 0.08 * (x7 - x7_cut)) + rng7.normal(0.0, 0.06, 220)
    specs.append({
        "id": "h9_pos_07_true_slope_steepen_irreg",
        "role": "POS-SLOPE-IRREG",
        "seed": 99007,
        "expected": "Grade A or B, detector=slope_break, |T0 - 55.0| <= 40.0",
        "criterion": "pos_slope_break",
        "true_t0": x7_cut,
        "tol_t0": 0.15 * float(x7[-1] - x7[0]),
        "description": "Unseen true physical slope steepening (0.02 -> 0.08 / unit x) at x=55.0 under 4x cadence jump, n=220",
        "df": pd.DataFrame({"t": np.round(x7, 6), "y": np.round(y7, 6)}),
        "control": "t",
        "target": "y",
    })

    # 8. True physical slope flattening 4x under random irregular spacing (POS-SLOPE-IRREG)
    rng8 = np.random.default_rng(99008)
    dt8 = rng8.uniform(0.2, 2.5, size=219)
    x8 = np.concatenate([[0.0], np.cumsum(dt8)])
    x8_cut = float(x8[110])
    y8 = np.where(x8 < x8_cut, 0.10 * x8, 0.10 * x8_cut + 0.025 * (x8 - x8_cut)) + rng8.normal(0.0, 0.08, 220)
    specs.append({
        "id": "h9_pos_08_true_slope_flatten_rand_spacing",
        "role": "POS-SLOPE-IRREG",
        "seed": 99008,
        "expected": f"Grade A or B, detector=slope_break, |T0 - {x8_cut:.1f}| <= {0.15 * float(x8[-1] - x8[0]):.1f}",
        "criterion": "pos_slope_break",
        "true_t0": round(x8_cut, 4),
        "tol_t0": round(0.15 * float(x8[-1] - x8[0]), 4),
        "description": f"Unseen true physical slope flattening (0.10 -> 0.025 / unit x) at x={x8_cut:.1f} under random Uniform(0.2,2.5) spacing, n=220",
        "df": pd.DataFrame({"t": np.round(x8, 6), "y": np.round(y8, 6)}),
        "control": "t",
        "target": "y",
    })

    # 9. Seasonal sine + step under causal walk-forward (POS-CAUSAL-WF)
    rng9 = np.random.default_rng(99009)
    x9 = np.arange(240, dtype=float)
    y9 = 3.0 * np.sin(2.0 * np.pi * x9 / 20.0) + rng9.normal(0.0, 0.5, 240) + np.where(x9 >= 120.0, 3.0, 0.0)
    specs.append({
        "id": "h9_pos_09_seasonal_step_causal_wf",
        "role": "POS-SEASONAL",
        "seed": 99009,
        "expected": "Grade A or B, detector=deseasonalized_shift, causal WF active",
        "criterion": "pos_seasonal_causal",
        "true_t0": 120.0,
        "tol_t0": 24.0,
        "description": "Unseen sine (A=3, T=20) + step +3.0 at t=120 (sigma=0.5), testing causal walk-forward, n=240",
        "df": pd.DataFrame({"t": x9, "y": np.round(y9, 6)}),
        "control": "t",
        "target": "y",
    })

    # 10. Irregular timestamps + 18 missing NaN rows + true step (POS-NAN-IRREG)
    rng10 = np.random.default_rng(99010)
    dt10 = rng10.uniform(0.3, 2.0, size=219)
    x10 = np.concatenate([[0.0], np.cumsum(dt10)])
    x10_cut = float(x10[110])
    y10 = rng10.normal(0.0, 1.0, 220) + np.where(x10 >= x10_cut, 2.6, 0.0)
    nan_idx = rng10.choice(np.arange(5, 215), size=18, replace=False)
    y10_nan = y10.copy()
    y10_nan[nan_idx] = np.nan
    specs.append({
        "id": "h9_pos_10_step_with_nans_irreg",
        "role": "POS-NAN-IRREG",
        "seed": 99010,
        "expected": f"Grade A or B, dropped_rows=18, |T0 - {x10_cut:.1f}| <= {0.15 * float(x10[-1] - x10[0]):.1f}",
        "criterion": "pos_nan_step",
        "true_t0": round(x10_cut, 4),
        "tol_t0": round(0.15 * float(x10[-1] - x10[0]), 4),
        "expected_dropped": 18,
        "description": f"Unseen irregular timestamps + 18 NaN rows + step +2.6s at x={x10_cut:.1f}, n_raw=220 (n_valid=202)",
        "df": pd.DataFrame({"t": np.round(x10, 6), "y": np.round(y10_nan, 6)}),
        "control": "t",
        "target": "y",
    })

    # 11. Deliberately hard boundary probe: weak step SNR=1.4 (PROBE-BOUNDARY)
    rng11 = np.random.default_rng(99011)
    x11 = np.arange(200, dtype=float)
    y11 = rng11.normal(0.0, 1.0, 200) + np.where(x11 >= 100.0, 1.4, 0.0)
    specs.append({
        "id": "h9_probe_11_weak_step_snr14",
        "role": "POS-BOUNDARY",
        "seed": 99011,
        "expected": "Grade A or B (strict power-boundary probe SNR=1.4; miss reported transparently)",
        "criterion": "pos_boundary_ab",
        "true_t0": 100.0,
        "tol_t0": 25.0,
        "description": "Deliberately hard boundary probe: weak step SNR=1.4 at t=100, sigma=1.0, n=200",
        "df": pd.DataFrame({"t": x11, "y": np.round(y11, 6)}),
        "control": "t",
        "target": "y",
    })

    # 12. P3 Rename-invariance pair on borderline SNR=1.6 step (INVARIANCE)
    rng12 = np.random.default_rng(99012)
    x12 = np.arange(200, dtype=float)
    y12 = rng12.normal(0.0, 1.0, 200) + np.where(x12 >= 100.0, 1.6, 0.0)
    specs.append({
        "id": "h9_inv_12a_headers_t_y",
        "role": "INVARIANCE-PAIR",
        "seed": 99012,
        "expected": "Bit-for-bit identical grade/detector/idx/d/p_adj vs h9_inv_12b (file SHA differs, values SHA identical)",
        "criterion": "invariance_pair_a",
        "pair_with": "h9_inv_12b_headers_renamed",
        "description": "Unseen borderline step SNR=1.6 (headers t,y) paired with renamed CSV (obs_time,obs_val), n=200",
        "df": pd.DataFrame({"t": x12, "y": np.round(y12, 6)}),
        "control": "t",
        "target": "y",
    })
    specs.append({
        "id": "h9_inv_12b_headers_renamed",
        "role": "INVARIANCE-PAIR",
        "seed": 99012,
        "expected": "Bit-for-bit identical grade/detector/idx/d/p_adj vs h9_inv_12a (file SHA differs, values SHA identical)",
        "criterion": "invariance_pair_b",
        "pair_with": "h9_inv_12a_headers_t_y",
        "description": "Exact same numeric values as h9_inv_12a with renamed columns (obs_time, obs_val), n=200",
        "df": pd.DataFrame({"obs_time": x12, "obs_val": np.round(y12, 6)}),
        "control": "obs_time",
        "target": "obs_val",
    })

    # Write CSVs first
    meta_list: List[Dict[str, Any]] = []
    for sp in specs:
        csv_p = DATA_DIR / f"{sp['id']}.csv"
        sp["df"].to_csv(csv_p, index=False, lineterminator="\n")
        rel_csv = f"datasets_holdout_v790/{csv_p.name}"
        meta_list.append({
            "id": sp["id"],
            "role": sp["role"],
            "seed": sp["seed"],
            "expected": sp["expected"],
            "criterion": sp["criterion"],
            "true_t0": sp.get("true_t0"),
            "tol_t0": sp.get("tol_t0"),
            "expected_dropped": sp.get("expected_dropped"),
            "pair_with": sp.get("pair_with"),
            "description": sp["description"],
            "control": sp["control"],
            "target": sp["target"],
            "csv": rel_csv,
            "sha256": _sha256(csv_p),
            "n_rows": len(sp["df"]),
        })

    # Write pre-registered PROTOCOL_v790.md BEFORE hashing it into the manifest!
    proto_lines = [
        f"# Pre-Registered Protocol — 9th Blind Holdout (`UNIVERSAL_LOG v{__version__}`)",
        "",
        f"- **Prepared UTC:** `{datetime.now(timezone.utc).isoformat()}`",
        "- **Two-Commit Guarantee:** This protocol, all frozen `universal_log/` modules, all 13 unseen CSVs (12 scenarios including 1 rename pair), and `HOLDOUT_MANIFEST_v790.sha256` are committed in **Commit 1** BEFORE running `--evaluate` in **Commit 2**. Zero edits to `universal_log/` are permitted between Commit 1 and Commit 2.",
        "- **Disjoint Seeds:** `99001..99012` (completely disjoint from development tests and the 90 audit regression trials `9000..9029`).",
        "- **Analysis Config (fixed before look):** `UniversalConfig(mode='fast', seed=42, verbose=False)`.",
        "",
        "## Pre-Registered Success Criteria",
        "",
        "1. **Negative Controls (`n = 6`: regular line, 5× cadence jump line, random Exp spacing line, unseen smooth exponential curve, unseen smooth cubic on 3× cadence jump, 3-ch correlated AR(1) φ=0.92):**",
        "   - Target: **0/6** false Grade A/B (noting honestly that 0/6 still corresponds to a one-sided 95% Wilson upper bound of `31.1%` on `n=6`, complementing the `3/210` Monte Carlo calibration).",
        "   - All irregular-cadence series must report `axis_regularity == 'irregular'`.",
        "   - Correlated 3-ch AR(1) must also yield `multi_n_breaks == 0` and `mv_verdict != 'multivariate_break_confirmed'`.",
        "2. **True Irregular-Cadence Slope Breaks (`n = 2`: 4× steepening under 4× cadence jump; 4× flattening under random Uniform spacing):**",
        "   - Target: **2/2** Grade A or B, `detector == 'slope_break'`, `stat_kind == 'slope_per_control_unit'`, and `|T0 - true_t0| <= 15%` of physical span.",
        "3. **Causal Seasonal Step & Irregular NaN Step (`n = 2`):**",
        "   - `h9_pos_09_seasonal_step_causal_wf`: Grade A or B, `detector == 'deseasonalized_shift'`, `causal_prefix_preprocessing == True`.",
        "   - `h9_pos_10_step_with_nans_irreg`: Grade A or B, `dropped_rows == 18`, `|T0 - true_t0| <= 15%` of span.",
        "4. **Power-Boundary Stress Probe (`n = 1`, `h9_probe_11_weak_step_snr14`, SNR=1.4):**",
        "   - Evaluated strictly against `Grade A or B`; because `power_step_snr15` empirical power at `n=200` is ~45%, a miss (`Grade C/D`) is expected to be possible and **must be reported openly as a failure/miss** without tuning.",
        "5. **P3 Exact Column-Rename Invariance Pair (`h9_inv_12a` vs `h9_inv_12b`):**",
        "   - File `data_hash_sha256` MUST differ, while `values_hash_sha256`, `detector`, `idx`, `control_value`, `cohen_d`, `p_channel_adjusted`, `grade`, and `reasons` MUST be **100% bit-for-bit identical**.",
        "",
        "## Frozen Scenario Table",
        "",
        "| ID | Role | Seed | Rows | Pre-Registered Expectation |",
        "|---|---|---:|---:|---|",
    ]
    for m in meta_list:
        proto_lines.append(f"| `{m['id']}` | `{m['role']}` | `{m['seed']}` | {m['n_rows']} | {m['expected']} |")
    PROTOCOL_MD.write_text("\n".join(proto_lines) + "\n", encoding="utf-8", newline="\n")

    # Build manifest locking code + protocol + all CSVs
    manifest_lines: List[str] = [
        f"# UNIVERSAL_LOG v{__version__} 9th Pre-Committed Blind Holdout Manifest (UTC {datetime.now(timezone.utc).isoformat()})",
        "# Core code files hashed BEFORE single-look evaluation:",
    ]
    frozen_code_json: Dict[str, str] = {}
    csv_hashes_json: Dict[str, str] = {}

    for rel in CORE_FILES:
        p = ROOT / rel
        manifest_lines.append(f"{_sha256(p)}  {rel}")
        frozen_code_json[rel] = _sha256_lf(p)

    rel_proto = "datasets_holdout_v790/PROTOCOL_v790.md"
    manifest_lines.append("# Pre-registered protocol hashed BEFORE single-look evaluation:")
    manifest_lines.append(f"{_sha256(PROTOCOL_MD)}  {rel_proto}")

    manifest_lines.append("# Unseen holdout CSV files hashed BEFORE single-look evaluation:")
    for m in meta_list:
        p = ROOT / m["csv"]
        manifest_lines.append(f"{m['sha256']}  {m['csv']}")
        csv_hashes_json[m["csv"]] = _sha256_lf(p)

    MANIFEST_TXT.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8", newline="\n")
    MANIFEST_JSON.write_text(
        json.dumps(
            {
                "version": f"v{__version__}",
                "protocol_sha256": _sha256_lf(PROTOCOL_MD),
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
        json.dumps({"version": f"v{__version__}", "datasets": meta_list}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"[PREPARE] Locked {len(CORE_FILES)} core files + PROTOCOL_v790.md + {len(meta_list)} unseen CSVs in {MANIFEST_TXT}"
    )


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
    print(f"[VERIFY] {checked}/{checked} SHA-256 hashes verified intact BEFORE single-look evaluation.")
    return checked


def evaluate_holdout() -> None:
    n_verified = verify_manifest()
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    raw_by_id: Dict[str, Dict[str, Any]] = {}

    for ds in meta["datasets"]:
        csv_p = ROOT / ds["csv"]
        run_out = OUT_DIR / ds["id"]
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(run_out), verbose=False)
        res = analyze(csv_p, control=ds["control"], target=ds["target"], config=cfg)
        raw_by_id[ds["id"]] = res

        sc = res["scan"]
        gr = res["grade"]
        uc = res["universal_contract"]
        ar = res["falsification"].get("ar1_surrogate_null", {})
        wf = res["walk_forward"]
        mr = res["multi_regime"]
        mv = res["multivariate_scan"]
        sb = res["structural_scans"].get("slope_break", {})

        grade = gr.get("grade", "D")
        det = sc.get("detector", "none")
        t0 = sc.get("control_value")
        true_t0 = ds.get("true_t0")
        tol_t0 = ds.get("tol_t0")
        t0_err = abs(float(t0) - float(true_t0)) if (t0 is not None and true_t0 is not None) else None

        crit = ds["criterion"]
        passed = False
        note = ""
        if crit == "single_not_AB":
            passed = grade not in ("A", "B")
            note = f"dBIC={sb.get('delta_bic_hinge_vs_quad')}, p_quad={sb.get('p_quadratic_null')}"
        elif crit == "single_not_AB_and_irregular":
            passed = (grade not in ("A", "B")) and (uc.get("axis_regularity") == "irregular")
            note = f"axis={uc.get('axis_regularity')}, dt_cv={uc.get('dt_cv'):.2f}, dBIC={sb.get('delta_bic_hinge_vs_quad')}"
        elif crit == "neg_mv_all_layers":
            passed = (
                (grade not in ("A", "B"))
                and (int(mr.get("n_breaks", 0)) == 0)
                and (mv.get("verdict") != "multivariate_break_confirmed")
            )
            note = f"MR k={mr.get('n_breaks')}, MV={mv.get('verdict')} (p_surr={mv.get('p_multivariate_surrogate')})"
        elif crit == "pos_slope_break":
            passed = (
                (grade in ("A", "B"))
                and (det == "slope_break")
                and (sc.get("stat_kind") == "slope_per_control_unit")
                and (t0_err is not None and t0_err <= float(tol_t0))
            )
            note = f"err={t0_err:.2f}/{tol_t0:.1f}, pre={sc.get('pre_stat'):.4f}, post={sc.get('post_stat'):.4f}, dBIC={sc.get('delta_bic_hinge_vs_quad')}"
        elif crit == "pos_seasonal_causal":
            passed = (
                (grade in ("A", "B"))
                and (det == "deseasonalized_shift")
                and (wf.get("causal_prefix_preprocessing") is True)
                and (t0_err is not None and t0_err <= float(tol_t0))
            )
            note = f"err={t0_err:.1f}/{tol_t0:.1f}, wf_pers={wf.get('persistence_rate')}, causal={wf.get('causal_prefix_preprocessing')}"
        elif crit == "pos_nan_step":
            passed = (
                (grade in ("A", "B"))
                and (uc.get("dropped_rows") == ds.get("expected_dropped"))
                and (t0_err is not None and t0_err <= float(tol_t0))
            )
            note = f"dropped={uc.get('dropped_rows')}, axis={uc.get('axis_regularity')}, err={t0_err:.2f}/{tol_t0:.1f}"
        elif crit == "pos_boundary_ab":
            passed = (grade in ("A", "B")) and (t0_err is not None and t0_err <= float(tol_t0))
            note = f"boundary SNR=1.4: d={sc.get('cohen_d'):.2f}, p_adj={sc.get('p_channel_adjusted'):.4f}, reasons={gr.get('reasons')}"
        elif crit in ("invariance_pair_a", "invariance_pair_b"):
            passed = True  # finalized after pair comparison below
            note = f"file_sha={res['manifest']['data_hash_sha256'][:12]}, val_sha={res['manifest']['values_hash_sha256'][:12]}"

        rec = {
            "id": ds["id"],
            "role": ds["role"],
            "seed": ds["seed"],
            "n_valid": uc.get("n"),
            "dropped_rows": uc.get("dropped_rows"),
            "axis_regularity": uc.get("axis_regularity"),
            "detector": det,
            "t0": round(float(t0), 3) if isinstance(t0, (int, float)) and math.isfinite(t0) else None,
            "t0_err": round(float(t0_err), 3) if t0_err is not None else None,
            "cohen_d": round(float(sc.get("cohen_d", float("nan"))), 4),
            "p_adj": round(float(sc.get("p_channel_adjusted", float("nan"))), 5),
            "p_surr": round(float(ar.get("p_ar1_scan_corrected", float("nan"))), 4),
            "wf_persistence": wf.get("persistence_rate"),
            "grade": grade,
            "expected": ds["expected"],
            "passed": bool(passed),
            "note": note,
            "file_sha": res["manifest"]["data_hash_sha256"],
            "values_sha": res["manifest"]["values_hash_sha256"],
        }
        rows.append(rec)

    # Finalize P3 rename-pair exact invariance comparison
    ra = raw_by_id["h9_inv_12a_headers_t_y"]
    rb = raw_by_id["h9_inv_12b_headers_renamed"]
    pair_ok = (
        ra["manifest"]["data_hash_sha256"] != rb["manifest"]["data_hash_sha256"]
        and ra["manifest"]["values_hash_sha256"] == rb["manifest"]["values_hash_sha256"]
        and ra["scan"]["detector"] == rb["scan"]["detector"]
        and ra["scan"]["idx"] == rb["scan"]["idx"]
        and ra["scan"]["control_value"] == rb["scan"]["control_value"]
        and ra["scan"]["cohen_d"] == rb["scan"]["cohen_d"]
        and ra["scan"]["p_channel_adjusted"] == rb["scan"]["p_channel_adjusted"]
        and ra["grade"]["grade"] == rb["grade"]["grade"]
        and ra["grade"]["reasons"] == rb["grade"]["reasons"]
    )
    for rec in rows:
        if rec["role"] == "INVARIANCE-PAIR":
            rec["passed"] = bool(pair_ok)
            rec["note"] += f", pair_exact_match={pair_ok}"

    for rec in rows:
        tag = "PASS" if rec["passed"] else "FAIL"
        print(
            f"  [{tag:4s}] [{rec['role']:15s}] {rec['id']:41s} | Grade={rec['grade']} "
            f"({rec['detector']}, d={rec['cohen_d']:+.2f}, p_adj={rec['p_adj']:.4f}) | {rec['note']}"
        )

    neg_rows = [r for r in rows if r["role"].startswith("NEG")]
    pos_core_rows = [r for r in rows if r["role"].startswith("POS-") and r["role"] != "POS-BOUNDARY"]
    probe_rows = [r for r in rows if r["role"] == "POS-BOUNDARY"]
    inv_rows = [r for r in rows if r["role"] == "INVARIANCE-PAIR"]

    neg_fp = sum(1 for r in neg_rows if r["grade"] in ("A", "B"))
    neg_pass = sum(1 for r in neg_rows if r["passed"])
    pos_core_pass = sum(1 for r in pos_core_rows if r["passed"])
    probe_pass = sum(1 for r in probe_rows if r["passed"])
    total_pass = sum(1 for r in rows if r["passed"])

    summary = {
        "version": f"v{__version__}",
        "evaluated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_verified_files": n_verified,
        "counts": {
            "total_csvs": len(rows),
            "total_passed": total_pass,
            "neg_total": len(neg_rows),
            "neg_false_AB": neg_fp,
            "neg_passed": neg_pass,
            "neg_wilson95_upper": round(_wilson_upper_95(neg_fp, len(neg_rows)), 4),
            "pos_core_total": len(pos_core_rows),
            "pos_core_passed": pos_core_pass,
            "boundary_probe_total": len(probe_rows),
            "boundary_probe_passed": probe_pass,
            "invariance_pair_exact_match": bool(pair_ok),
        },
        "failures": [r for r in rows if not r["passed"]],
        "results": rows,
    }
    (OUT_DIR / "holdout_v790_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    md = [
        f"# 9th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v{__version__}`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact (code + `PROTOCOL_v790.md` + 13 unseen CSVs)",
        f"- **Negative Controls (`n = {len(neg_rows)}`):** **`{neg_fp}/{len(neg_rows)}`** false Grade A/B (`{neg_pass}/{len(neg_rows)}` full criteria passed; one-sided 95% Wilson upper bound = `{100*_wilson_upper_95(neg_fp, len(neg_rows)):.1f}%`)",
        f"- **Core Positive Controls (`n = {len(pos_core_rows)}`, incl. 2 irregular-cadence true slope breaks + causal seasonal + irregular NaN step):** **`{pos_core_pass}/{len(pos_core_rows)}`** passed",
        f"- **Power-Boundary Stress Probe (`SNR = 1.4`, `n = {len(probe_rows)}`):** **`{probe_pass}/{len(probe_rows)}`** passed",
        f"- **P3 Rename-Invariance Pair (`h9_inv_12a` vs `h9_inv_12b`):** **`{'EXACT MATCH' if pair_ok else 'MISMATCH'}`**",
        f"- **Overall Pre-Registered Criteria:** **`{total_pass}/{len(rows)}`** passed (**{len(rows) - total_pass} failure(s) reported transparently below**)",
        "",
        "| ID | Role | Axis | Detector | T0 (err) | $d$ | $p_{\\text{adj}}$ | Grade | Verdict | Détails |",
        "|---|---|---|---|---|---:|---:|---:|---|---|",
    ]
    for r in rows:
        t0_str = f"`{r['t0']}`" + (f" (Δ={r['t0_err']})" if r["t0_err"] is not None else "")
        md.append(
            f"| `{r['id']}` | `{r['role']}` | `{r['axis_regularity']}` | `{r['detector']}` | {t0_str} | "
            f"`{r['cohen_d']:+.2f}` | `{r['p_adj']:.4f}` | **{r['grade']}** | "
            f"**{'PASS' if r['passed'] else 'FAIL'}** | {r['note']} |"
        )

    if summary["failures"]:
        md += ["", "## Failures / Misses (Reported Without Post-Hoc Tuning)", ""]
        for f in summary["failures"]:
            md.append(f"- **`{f['id']}`** (`{f['role']}`): expected _{f['expected']}_, obtained **Grade {f['grade']}** (`{f['detector']}`, `d={f['cohen_d']:+.2f}`, `p_adj={f['p_adj']:.4f}`) — {f['note']}")
    else:
        md += ["", "## Failures / Misses", "", "- None (all pre-registered criteria passed on single-look evaluation)."]

    (OUT_DIR / "holdout_v790_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(
        f"\n[EVALUATE v{__version__}] NEG false A/B={neg_fp}/{len(neg_rows)} ({neg_pass}/{len(neg_rows)} pass) | "
        f"POS core={pos_core_pass}/{len(pos_core_rows)} | Boundary={probe_pass}/{len(probe_rows)} | "
        f"Invariance={pair_ok} | Total={total_pass}/{len(rows)}"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="9th Pre-Committed SHA-256 Blind Holdout (v7.9.0)")
    ap.add_argument("--prepare", action="store_true", help="Generate unseen CSVs, protocol, and lock SHA-256 manifest (Commit 1)")
    ap.add_argument("--evaluate", action="store_true", help="Verify SHA-256 manifest and run single-look evaluation (Commit 2)")
    args = ap.parse_args()
    if args.prepare:
        prepare_holdout()
    if args.evaluate:
        evaluate_holdout()
    if not args.prepare and not args.evaluate:
        ap.print_help()


if __name__ == "__main__":
    main()
