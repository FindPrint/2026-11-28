# -*- coding: utf-8 -*-
"""10th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v7.9.1).

Strict 2-commit protocol:
  Commit 1 (--prepare):
    Freezes all finalized universal_log/ modules, generates 14 brand-new unseen
    CSV files across 11 scenarios (seeds 99101..99111, disjoint from all prior
    holdouts and development/audit seeds), writes PROTOCOL_v791.md and
    holdout_v791_metadata.json (tracked in Git!), and locks SHA-256 hashes in
    HOLDOUT_MANIFEST_v791.sha256 BEFORE single-look evaluation.
  Commit 2 (--evaluate):
    Verifies 100% of SHA-256 hashes intact with ZERO code edits since Commit 1,
    runs single-look evaluation once, and archives all outcomes transparently
    (including every failure or boundary miss) in results/holdout_v791/.

Usage:
    python tests/run_holdout_v791.py --prepare
    python tests/run_holdout_v791.py --evaluate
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

DATA_DIR = ROOT / "datasets_holdout_v791"
PROTOCOL_MD = DATA_DIR / "PROTOCOL_v791.md"
MANIFEST_TXT = DATA_DIR / "HOLDOUT_MANIFEST_v791.sha256"
MANIFEST_JSON = DATA_DIR / "HOLDOUT_MANIFEST.sha256"
META_PATH = DATA_DIR / "holdout_v791_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v791"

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


def _corr_innov(k: int, n: int, r: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    mat = np.full((k, k), r, dtype=float)
    np.fill_diagonal(mat, 1.0)
    chol = np.linalg.cholesky(mat)
    return chol @ rng.normal(0.0, 1.0, size=(k, n))


def _corr_arima110(k: int, n: int, phi_dy: float, r: float, seed: int) -> np.ndarray:
    burn = 50
    e = _corr_innov(k, n + burn, r, seed)
    dy = np.zeros((k, n + burn), dtype=float)
    for t in range(1, n + burn):
        dy[:, t] = phi_dy * dy[:, t - 1] + e[:, t]
    return np.cumsum(dy[:, burn:], axis=1)


def prepare_holdout() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    specs: List[Dict[str, Any]] = []

    # 1. Causal pair A: unseen seasonal + step (identical on 0..191, mutated on 192..239)
    rng1 = np.random.default_rng(99101)
    x240 = np.arange(240, dtype=float)
    y1 = 3.5 * np.sin(2.0 * np.pi * x240 / 16.0) + rng1.normal(0.0, 0.45, 240) + np.where(x240 >= 105.0, 2.8, 0.0)
    y1_mut = y1.copy()
    y1_mut[192:] += 5.0e3
    specs.append({
        "id": "h10_causal_01a_seasonal_orig",
        "role": "CAUSAL-WF-PAIR",
        "seed": 99101,
        "cutoff": 192,
        "pair_with": "h10_causal_01b_seasonal_future_mut",
        "criterion": "causal_wf_seasonal_a",
        "expected": "Grade A/B (deseasonalized_shift), strictly_causal=True, finished splits identical vs 01b",
        "description": "Unseen sine (A=3.5, T=16) + step +2.8 at t=105 (n=240)",
        "df": pd.DataFrame({"t": x240, "y": np.round(y1, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })
    specs.append({
        "id": "h10_causal_01b_seasonal_future_mut",
        "role": "CAUSAL-WF-PAIR",
        "seed": 99101,
        "cutoff": 192,
        "pair_with": "h10_causal_01a_seasonal_orig",
        "criterion": "causal_wf_pair_b",
        "expected": "Splits finished <= 192 bit-for-bit identical (detector, window, decisions) to 01a",
        "description": "Exact same past [0:192] as 01a with future [192:240] shifted +5000",
        "df": pd.DataFrame({"t": x240, "y": np.round(y1_mut, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 2. Causal pair B: unseen volatility shift (identical on 0..191, mutated on 192..239)
    rng2 = np.random.default_rng(99102)
    eps2 = np.concatenate([rng2.normal(0.0, 0.4, 105), rng2.normal(0.0, 2.8, 135)])
    y2 = np.cumsum(eps2)
    y2_mut = y2.copy()
    y2_mut[192:] -= 5.0e3
    specs.append({
        "id": "h10_causal_02a_vol_orig",
        "role": "CAUSAL-WF-PAIR",
        "seed": 99102,
        "cutoff": 192,
        "pair_with": "h10_causal_02b_vol_future_mut",
        "criterion": "causal_wf_pair_a",
        "expected": "strictly_causal=True, finished splits <= 192 bit-for-bit identical vs 02b",
        "description": "Unseen RW volatility jump (sigma 0.4 -> 2.8 at t=105, n=240)",
        "df": pd.DataFrame({"t": x240, "y": np.round(y2, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })
    specs.append({
        "id": "h10_causal_02b_vol_future_mut",
        "role": "CAUSAL-WF-PAIR",
        "seed": 99102,
        "cutoff": 192,
        "pair_with": "h10_causal_02a_vol_orig",
        "criterion": "causal_wf_pair_b",
        "expected": "Splits finished <= 192 bit-for-bit identical (detector, window, decisions) to 02a",
        "description": "Exact same past [0:192] as 02a with future [192:240] shifted -5000",
        "df": pd.DataFrame({"t": x240, "y": np.round(y2_mut, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 3. Pre-holdout L7 pair: identical on 0..199, mutated on held-out last segment 200..249
    rng3 = np.random.default_rng(99103)
    x250 = np.arange(250, dtype=float)
    y3 = np.concatenate([
        rng3.normal(0.0, 1.0, 115),
        4.0 + 1.8 * np.sin(np.linspace(0.0, 10.0 * np.pi, 135)) + rng3.normal(0.0, 0.25, 135),
    ])
    y3_mut = y3.copy()
    y3_mut[200:] = 800.0 + np.random.default_rng(99199).normal(0.0, 60.0, 50)
    specs.append({
        "id": "h10_l7_03a_orig",
        "role": "L7-PREHOLDOUT-PAIR",
        "seed": 99103,
        "cutoff": 200,
        "pair_with": "h10_l7_03b_last_seg_mut",
        "criterion": "l7_preholdout_a",
        "expected": "L7 segments, train_t0_idx, train_only_infos, and candidate pairs identical vs 03b; peaks < last",
        "description": "Unseen piecewise roughness + step at t=115 for L7 pre-holdout check (n=250)",
        "df": pd.DataFrame({"t": x250, "y": np.round(y3, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": True,
    })
    specs.append({
        "id": "h10_l7_03b_last_seg_mut",
        "role": "L7-PREHOLDOUT-PAIR",
        "seed": 99103,
        "cutoff": 200,
        "pair_with": "h10_l7_03a_orig",
        "criterion": "l7_preholdout_b",
        "expected": "Exact same L7 segment boundaries & candidate pairs as 03a; held-out scores differ",
        "description": "Exact same [0:200] as 03a with held-out last segment [200:250] violently mutated",
        "df": pd.DataFrame({"t": x250, "y": np.round(y3_mut, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": True,
    })

    # 4. NEG: 6x cadence-jump constant line
    rng4 = np.random.default_rng(99104)
    x4 = np.concatenate([np.arange(110, dtype=float) * 0.25, 27.5 + np.arange(110, dtype=float) * 1.5])
    y4 = 0.08 * x4 + rng4.normal(0.0, 0.06, 220)
    specs.append({
        "id": "h10_neg_04_cadence_6x_line",
        "role": "NEG-CADENCE",
        "seed": 99104,
        "criterion": "neg_not_ab_irregular",
        "expected": "Grade C or D (NOT A/B) & axis_regularity=irregular",
        "description": "Unseen constant slope y=0.08*x + N(0,0.06) under 6x cadence jump (dt=0.25 -> 1.5, n=220)",
        "df": pd.DataFrame({"t": np.round(x4, 6), "y": np.round(y4, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 5. NEG: smooth concave logarithmic curve (brand-new concave curvature family!)
    rng5 = np.random.default_rng(99105)
    x5 = np.arange(220, dtype=float)
    y5 = 4.0 * np.log1p(0.08 * x5) + rng5.normal(0.0, 0.08, 220)
    specs.append({
        "id": "h10_neg_05_smooth_log_curve",
        "role": "NEG-CURVATURE",
        "seed": 99105,
        "criterion": "neg_not_ab",
        "expected": "Grade C or D (NOT A/B)",
        "description": "Unseen smooth concave logarithmic curve y=4*log(1+0.08*x) + N(0,0.08), n=220",
        "df": pd.DataFrame({"t": x5, "y": np.round(y5, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 6. NEG: pure sine + noise (no shift)
    rng6 = np.random.default_rng(99106)
    y6 = 3.0 * np.sin(2.0 * np.pi * x240 / 18.0) + rng6.normal(0.0, 0.35, 240)
    specs.append({
        "id": "h10_neg_06_pure_sine_noise",
        "role": "NEG-SINE",
        "seed": 99106,
        "criterion": "neg_not_ab",
        "expected": "Grade C or D (NOT A/B)",
        "description": "Unseen pure periodic sine (A=3.0, T=18) + N(0,0.35), no regime break, n=240",
        "df": pd.DataFrame({"t": x240, "y": np.round(y6, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 7. NEG-MV: 3-ch correlated ARIMA(1,1,0)
    mat7 = _corr_arima110(3, 240, 0.60, 0.70, seed=99107)
    specs.append({
        "id": "h10_neg_07_arima110_corr_3ch",
        "role": "NEG-MV",
        "seed": 99107,
        "criterion": "neg_mv_all",
        "expected": "Single NOT A/B, Multi k=0, MV rejected",
        "description": "Unseen 3-ch correlated ARIMA(1,1,0) phi_dy=0.60, r=0.70, n=240",
        "df": pd.DataFrame({"t": x240, "y": np.round(mat7[0], 6), "ch1": np.round(mat7[1], 6), "ch2": np.round(mat7[2], 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 8. POS: true physical slope break under random irregular timestamps
    rng8 = np.random.default_rng(99108)
    dt8 = rng8.uniform(0.3, 2.2, size=219)
    x8 = np.concatenate([[0.0], np.cumsum(dt8)])
    x8_cut = float(x8[110])
    y8 = np.where(x8 < x8_cut, 0.03 * x8, 0.03 * x8_cut + 0.12 * (x8 - x8_cut)) + rng8.normal(0.0, 0.07, 220)
    specs.append({
        "id": "h10_pos_08_true_slope_irreg",
        "role": "POS-SLOPE-IRREG",
        "seed": 99108,
        "true_t0": round(x8_cut, 4),
        "tol_t0": round(0.15 * float(x8[-1] - x8[0]), 4),
        "criterion": "pos_slope_break",
        "expected": f"Grade A/B, detector=slope_break, |T0 - {x8_cut:.1f}| <= {0.15 * float(x8[-1] - x8[0]):.1f}",
        "description": f"Unseen true slope steepening (0.03 -> 0.12 / unit x) at x={x8_cut:.1f} under Uniform(0.3,2.2) spacing, n=220",
        "df": pd.DataFrame({"t": np.round(x8, 6), "y": np.round(y8, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 9. POS: clean step SNR=2.5
    rng9 = np.random.default_rng(99109)
    x220 = np.arange(220, dtype=float)
    y9 = rng9.normal(0.0, 1.0, 220) + np.where(x220 >= 110.0, 2.5, 0.0)
    specs.append({
        "id": "h10_pos_09_step_snr25",
        "role": "POS-STEP",
        "seed": 99109,
        "true_t0": 110.0,
        "tol_t0": 22.0,
        "criterion": "pos_step_ab",
        "expected": "Grade A/B, strictly_causal=True, |T0 - 110| <= 22",
        "description": "Unseen step shift +2.5 sigma at t=110, n=220",
        "df": pd.DataFrame({"t": x220, "y": np.round(y9, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 10. POS-MV: synchronized 3-ch step
    mat10 = _corr_innov(3, 240, 0.60, seed=99110) + np.where(x240 >= 120.0, 2.8, 0.0)[None, :]
    specs.append({
        "id": "h10_pos_10_sync_3ch_step",
        "role": "POS-MV",
        "seed": 99110,
        "true_t0": 120.0,
        "tol_t0": 24.0,
        "criterion": "pos_mv_sync",
        "expected": "Single Grade A/B, Multi k=1, MV multivariate_break_confirmed",
        "description": "Unseen 3-ch correlated synchronized step +2.8s at t=120 (r=0.60, n=240)",
        "df": pd.DataFrame({"t": x240, "y": np.round(mat10[0], 6), "ch1": np.round(mat10[1], 6), "ch2": np.round(mat10[2], 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    # 11. Tough boundary probe: modest slope break (0.04 -> 0.07) under 3x cadence jump + higher noise
    rng11 = np.random.default_rng(99111)
    x11 = np.concatenate([np.arange(110, dtype=float) * 0.5, 55.0 + np.arange(110, dtype=float) * 1.5])
    x11_cut = float(x11[110])
    y11 = np.where(x11 < x11_cut, 0.04 * x11, 0.04 * x11_cut + 0.07 * (x11 - x11_cut)) + rng11.normal(0.0, 0.15, 220)
    specs.append({
        "id": "h10_probe_11_modest_slope_irreg",
        "role": "POS-BOUNDARY",
        "seed": 99111,
        "true_t0": round(x11_cut, 4),
        "tol_t0": round(0.15 * float(x11[-1] - x11[0]), 4),
        "criterion": "pos_boundary_slope",
        "expected": "Grade A/B, slope_break (hard low-SNR irregular slope boundary probe; miss kept transparently)",
        "description": "Deliberately hard boundary probe: modest slope break (0.04 -> 0.07, sigma=0.15) under 3x cadence jump, n=220",
        "df": pd.DataFrame({"t": np.round(x11, 6), "y": np.round(y11, 6)}),
        "control": "t",
        "target": "y",
        "run_l7": False,
    })

    meta_list: List[Dict[str, Any]] = []
    for sp in specs:
        csv_p = DATA_DIR / f"{sp['id']}.csv"
        sp["df"].to_csv(csv_p, index=False, lineterminator="\n")
        rel_csv = f"datasets_holdout_v791/{csv_p.name}"
        meta_list.append({
            "id": sp["id"],
            "role": sp["role"],
            "seed": sp["seed"],
            "cutoff": sp.get("cutoff"),
            "pair_with": sp.get("pair_with"),
            "criterion": sp["criterion"],
            "expected": sp["expected"],
            "true_t0": sp.get("true_t0"),
            "tol_t0": sp.get("tol_t0"),
            "description": sp["description"],
            "control": sp["control"],
            "target": sp["target"],
            "run_l7": bool(sp["run_l7"]),
            "csv": rel_csv,
            "sha256": _sha256_lf(csv_p),
            "n_rows": len(sp["df"]),
        })

    # Write holdout_v791_metadata.json FIRST so it is ALSO locked in the SHA-256 manifest and tracked in Git!
    META_PATH.write_text(
        json.dumps({"version": f"v{__version__}", "datasets": meta_list}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    proto_lines = [
        f"# Pre-Registered Protocol — 10th Blind Holdout (`UNIVERSAL_LOG v{__version__}`)",
        "",
        f"- **Prepared UTC:** `{datetime.now(timezone.utc).isoformat()}`",
        "- **Two-Commit Guarantee:** This protocol, `holdout_v791_metadata.json` (tracked in Git!), all 11 frozen `universal_log/` modules, all 14 unseen CSVs (11 scenarios), and `HOLDOUT_MANIFEST_v791.sha256` are committed in **Commit 1** BEFORE running `--evaluate` in **Commit 2**. Zero edits to `universal_log/` are permitted between Commit 1 and Commit 2.",
        "- **Disjoint Seeds:** `99101..99111` (disjoint from all prior holdouts `v731..v790` and audit seeds `9000..9029`).",
        "- **Config:** `UniversalConfig(mode='fast', seed=42, verbose=False)` (plus `run_complexity_diagnostics=True` for the L7 pre-holdout pair `h10_l7_03a/b`).",
        "",
        "## Pre-Registered Success Criteria",
        "",
        "1. **Strictly Causal Walk-Forward Pairs (`h10_causal_01a/b` seasonal, `h10_causal_02a/b` volatility):**",
        "   - Through `analyze()`, mutating ONLY `t >= 192` must leave `detector_train`, `window_train`, `abstained`, `d_train`, and `success` **100% bit-for-bit identical** on every split finished before `192` (and training fit identical on the boundary split).",
        "   - `h10_causal_01a` must detect Grade A/B (`deseasonalized_shift`).",
        "2. **Pre-Holdout L7 Pair (`h10_l7_03a/b`):**",
        "   - Through `analyze(run_complexity_diagnostics=True)`, mutating ONLY the held-out last segment (`[200:250]`) must leave `segments`, `holdout_start_idx`, `train_t0_idx`, all `train_only_informativeness`, and `complementary_pairs` (with every `peak_segment_b < last`) **100% bit-for-bit identical**, while `heldout_segment_informativeness` reacts to the mutated last segment.",
        "3. **Negative Controls (`n = 4`: 6× cadence jump line, unseen smooth concave logarithmic curve, pure sine + noise, 3-ch correlated `ARIMA(1,1,0)`):**",
        "   - Target: **0/4** false Grade A/B (with 95% Wilson upper bound reported openly); 3-ch `ARIMA(1,1,0)` also `multi_n_breaks == 0` and MV rejected.",
        "4. **Core Positive Controls (`n = 3`: irregular true slope break, SNR 2.5 step, synchronized 3-ch step):**",
        "   - Target: **3/3** Grade A/B with localization within 15% span (and MV confirmed + Multi `k=1` on `h10_pos_10`).",
        "5. **Boundary Stress Probe (`h10_probe_11_modest_slope_irreg`, slope `0.04 -> 0.07`, `sigma=0.15`, 3× cadence jump):**",
        "   - Evaluated strictly against Grade A/B `slope_break`; any miss is recorded transparently without post-hoc tuning.",
        "",
        "## Frozen Scenario Table",
        "",
        "| ID | Role | Seed | Rows | Pre-Registered Expectation |",
        "|---|---|---:|---:|---|",
    ]
    for m in meta_list:
        proto_lines.append(f"| `{m['id']}` | `{m['role']}` | `{m['seed']}` | {m['n_rows']} | {m['expected']} |")
    PROTOCOL_MD.write_text("\n".join(proto_lines) + "\n", encoding="utf-8", newline="\n")

    manifest_lines: List[str] = [
        f"# UNIVERSAL_LOG v{__version__} 10th Pre-Committed Blind Holdout Manifest (UTC {datetime.now(timezone.utc).isoformat()})",
        "# Core code files hashed (canonical LF) BEFORE single-look evaluation:",
    ]
    frozen_code_json: Dict[str, str] = {}
    csv_hashes_json: Dict[str, str] = {}

    for rel in CORE_FILES:
        p = ROOT / rel
        h = _sha256_lf(p)
        manifest_lines.append(f"{h}  {rel}")
        frozen_code_json[rel] = h

    rel_proto = "datasets_holdout_v791/PROTOCOL_v791.md"
    rel_meta = "datasets_holdout_v791/holdout_v791_metadata.json"
    manifest_lines.append("# Pre-registered protocol & metadata hashed BEFORE single-look evaluation:")
    manifest_lines.append(f"{_sha256_lf(PROTOCOL_MD)}  {rel_proto}")
    manifest_lines.append(f"{_sha256_lf(META_PATH)}  {rel_meta}")

    manifest_lines.append("# Unseen holdout CSV files hashed BEFORE single-look evaluation:")
    for m in meta_list:
        manifest_lines.append(f"{m['sha256']}  {m['csv']}")
        csv_hashes_json[m["csv"]] = m["sha256"]

    MANIFEST_TXT.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8", newline="\n")
    MANIFEST_JSON.write_text(
        json.dumps(
            {
                "version": f"v{__version__}",
                "protocol_sha256": _sha256_lf(PROTOCOL_MD),
                "metadata_sha256": _sha256_lf(META_PATH),
                "frozen_code_sha256": frozen_code_json,
                "holdout_csv_sha256": csv_hashes_json,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        f"[PREPARE] Locked {len(CORE_FILES)} core files + PROTOCOL_v791.md + holdout_v791_metadata.json + {len(meta_list)} unseen CSVs in {MANIFEST_TXT}"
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
        actual = _sha256_lf(p)
        if actual != expected_hash:
            raise SystemExit(f"HASH MISMATCH on {rel}: expected {expected_hash}, got {actual}")
        checked += 1
    print(f"[VERIFY] {checked}/{checked} SHA-256 hashes verified intact BEFORE single-look evaluation.")
    return checked


def _check_wf_pair_causality(r_a: Dict[str, Any], r_b: Dict[str, Any], cutoff: int) -> tuple[bool, str]:
    wf_a, wf_b = r_a["walk_forward"], r_b["walk_forward"]
    if wf_a.get("strictly_causal") is not True or wf_a.get("detector_selection_scope") != "past_prefix_only":
        return False, "strictly_causal flag missing"
    if len(wf_a.get("details", [])) != len(wf_b.get("details", [])):
        return False, "split count mismatch"
    fin_ok, bnd_ok = 0, 0
    for d1, d2 in zip(wf_a["details"], wf_b["details"]):
        if d1["test_end"] <= cutoff:
            if d1 != d2:
                return False, f"split {d1['split']} leaked future"
            fin_ok += 1
        elif d1["train_end"] <= cutoff:
            for k in ("detector_train", "window_train", "abstained", "d_train", "t_train"):
                if d1.get(k) != d2.get(k):
                    return False, f"boundary split {d1['split']} {k} differed"
            bnd_ok += 1
    return (fin_ok >= 3 and bnd_ok >= 1), f"finished_identical={fin_ok}, boundary_train_identical={bnd_ok}"


def _check_l7_pair_preholdout(r_a: Dict[str, Any], r_b: Dict[str, Any]) -> tuple[bool, str]:
    l7_a = r_a["levels"]["L7_interactions"]
    l7_b = r_b["levels"]["L7_interactions"]
    if l7_a.get("segment_boundary_scope") != "pre_holdout_prefix_only":
        return False, "bad segment_boundary_scope"
    if l7_a.get("motif_selection_scope") != "pre_holdout_segments_only":
        return False, "bad motif_selection_scope"
    if l7_a["segments"] != l7_b["segments"] or l7_a["train_t0_idx"] != l7_b["train_t0_idx"]:
        return False, "segment boundaries changed on last-segment mutation"
    last = len(l7_a["segments"]) - 1
    pf_a = l7_a["per_flux"]["y"]
    pf_b = l7_b["per_flux"]["y"]
    if pf_a["complementary_pairs"] != pf_b["complementary_pairs"]:
        return False, "candidate pairs changed on last-segment mutation"
    if any(pr["peak_segment_b"] >= last for pr in pf_a["complementary_pairs"]):
        return False, "candidate pair peeked at last segment"
    for est in pf_a["profiles"]:
        t1 = pf_a["profiles"][est]["train_only_informativeness"]
        t2 = pf_b["profiles"][est]["train_only_informativeness"]
        if len(t1) != len(t2) or any((math.isnan(u) != math.isnan(v)) or (not math.isnan(u) and u != v) for u, v in zip(t1, t2)):
            return False, f"train_only_informativeness differed for {est}"
    ho_diff = any(
        math.isfinite(pf_a["profiles"][e]["heldout_segment_informativeness"])
        and math.isfinite(pf_b["profiles"][e]["heldout_segment_informativeness"])
        and abs(pf_a["profiles"][e]["heldout_segment_informativeness"] - pf_b["profiles"][e]["heldout_segment_informativeness"]) > 1e-6
        for e in pf_a["profiles"]
    )
    if not ho_diff:
        return False, "held-out segment did not react to mutation"
    return True, f"segs={len(l7_a['segments'])}, ho_start={l7_a['holdout_start_idx']}, pairs={len(pf_a['complementary_pairs'])} (0 leaks)"


def evaluate_holdout() -> None:
    n_verified = verify_manifest()
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    raw_by_id: Dict[str, Dict[str, Any]] = {}

    for ds in meta["datasets"]:
        csv_p = ROOT / ds["csv"]
        run_out = OUT_DIR / ds["id"]
        cfg = UniversalConfig(
            mode="fast",
            seed=42,
            output_dir=str(run_out),
            run_complexity_diagnostics=bool(ds.get("run_l7", False)),
            verbose=False,
        )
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
        if crit == "neg_not_ab":
            passed = grade not in ("A", "B")
            note = f"dBIC={sb.get('delta_bic_hinge_vs_quad')}, p_quad={sb.get('p_quadratic_null')}, wf_causal={wf.get('strictly_causal')}"
        elif crit == "neg_not_ab_irregular":
            passed = (grade not in ("A", "B")) and (uc.get("axis_regularity") == "irregular")
            note = f"axis={uc.get('axis_regularity')}, dt_cv={uc.get('dt_cv'):.2f}, dBIC={sb.get('delta_bic_hinge_vs_quad')}"
        elif crit == "neg_mv_all":
            passed = (grade not in ("A", "B")) and (int(mr.get("n_breaks", 0)) == 0) and (mv.get("verdict") != "multivariate_break_confirmed")
            note = f"MR k={mr.get('n_breaks')}, MV={mv.get('verdict')} (p_surr={mv.get('p_multivariate_surrogate')})"
        elif crit == "pos_slope_break":
            passed = (grade in ("A", "B")) and (det == "slope_break") and (sc.get("stat_kind") == "slope_per_control_unit") and (t0_err is not None and t0_err <= float(tol_t0))
            note = f"err={t0_err:.2f}/{tol_t0:.1f}, pre={sc.get('pre_stat'):.4f}, post={sc.get('post_stat'):.4f}, wf_pers={wf.get('persistence_rate')}"
        elif crit == "pos_step_ab":
            passed = (grade in ("A", "B")) and (wf.get("strictly_causal") is True) and (t0_err is not None and t0_err <= float(tol_t0))
            note = f"err={t0_err:.1f}/{tol_t0:.1f}, wf_pers={wf.get('persistence_rate')}, causal={wf.get('strictly_causal')}"
        elif crit == "pos_mv_sync":
            passed = (grade in ("A", "B")) and (int(mr.get("n_breaks", 0)) == 1) and (mv.get("verdict") == "multivariate_break_confirmed")
            note = f"MR k={mr.get('n_breaks')}, MV={mv.get('verdict')} (p_surr={mv.get('p_multivariate_surrogate')})"
        elif crit == "pos_boundary_slope":
            passed = (grade in ("A", "B")) and (det == "slope_break") and (t0_err is not None and t0_err <= float(tol_t0))
            note = f"boundary 0.04->0.07 sigma=0.15: det={det}, d={sc.get('cohen_d'):.2f}, p_adj={sc.get('p_channel_adjusted'):.4f}, dBIC={sb.get('delta_bic_hinge_vs_quad')}"
        else:
            passed = True  # pair criteria finalized below

        rows.append({
            "id": ds["id"],
            "role": ds["role"],
            "seed": ds["seed"],
            "n_valid": uc.get("n"),
            "axis_regularity": uc.get("axis_regularity"),
            "detector": det,
            "t0": round(float(t0), 3) if isinstance(t0, (int, float)) and math.isfinite(t0) else None,
            "t0_err": round(float(t0_err), 3) if t0_err is not None else None,
            "cohen_d": round(float(sc.get("cohen_d", float("nan"))), 4),
            "p_adj": round(float(sc.get("p_channel_adjusted", float("nan"))), 5),
            "p_surr": round(float(ar.get("p_ar1_scan_corrected", float("nan"))), 4),
            "wf_persistence": wf.get("persistence_rate"),
            "wf_strictly_causal": wf.get("strictly_causal"),
            "grade": grade,
            "expected": ds["expected"],
            "passed": bool(passed),
            "note": note,
        })

    # Finalize pair checks
    row_by_id = {r["id"]: r for r in rows}

    ok_c1, note_c1 = _check_wf_pair_causality(
        raw_by_id["h10_causal_01a_seasonal_orig"],
        raw_by_id["h10_causal_01b_seasonal_future_mut"],
        192,
    )
    c1a_det_ok = (
        row_by_id["h10_causal_01a_seasonal_orig"]["grade"] in ("A", "B")
        and row_by_id["h10_causal_01a_seasonal_orig"]["detector"] == "deseasonalized_shift"
    )
    row_by_id["h10_causal_01a_seasonal_orig"]["passed"] = bool(ok_c1 and c1a_det_ok)
    row_by_id["h10_causal_01a_seasonal_orig"]["note"] = f"det_ok={c1a_det_ok}, {note_c1}"
    row_by_id["h10_causal_01b_seasonal_future_mut"]["passed"] = bool(ok_c1)
    row_by_id["h10_causal_01b_seasonal_future_mut"]["note"] = note_c1

    ok_c2, note_c2 = _check_wf_pair_causality(
        raw_by_id["h10_causal_02a_vol_orig"],
        raw_by_id["h10_causal_02b_vol_future_mut"],
        192,
    )
    row_by_id["h10_causal_02a_vol_orig"]["passed"] = bool(ok_c2)
    row_by_id["h10_causal_02a_vol_orig"]["note"] = note_c2
    row_by_id["h10_causal_02b_vol_future_mut"]["passed"] = bool(ok_c2)
    row_by_id["h10_causal_02b_vol_future_mut"]["note"] = note_c2

    ok_l7, note_l7 = _check_l7_pair_preholdout(
        raw_by_id["h10_l7_03a_orig"],
        raw_by_id["h10_l7_03b_last_seg_mut"],
    )
    row_by_id["h10_l7_03a_orig"]["passed"] = bool(ok_l7)
    row_by_id["h10_l7_03a_orig"]["note"] = note_l7
    row_by_id["h10_l7_03b_last_seg_mut"]["passed"] = bool(ok_l7)
    row_by_id["h10_l7_03b_last_seg_mut"]["note"] = note_l7

    for rec in rows:
        tag = "PASS" if rec["passed"] else "FAIL"
        print(
            f"  [{tag:4s}] [{rec['role']:18s}] {rec['id']:35s} | Grade={rec['grade']} "
            f"({rec['detector']}, d={rec['cohen_d']:+.2f}, p_adj={rec['p_adj']:.4f}) | {rec['note']}"
        )

    neg_rows = [r for r in rows if r["role"].startswith("NEG")]
    pos_core_rows = [r for r in rows if r["role"].startswith("POS-") and r["role"] != "POS-BOUNDARY"]
    probe_rows = [r for r in rows if r["role"] == "POS-BOUNDARY"]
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
            "causal_wf_pairs_passed": int(ok_c1 and c1a_det_ok) + int(ok_c2),
            "l7_preholdout_pair_passed": bool(ok_l7),
            "neg_total": len(neg_rows),
            "neg_false_AB": neg_fp,
            "neg_passed": neg_pass,
            "neg_wilson95_upper": round(_wilson_upper_95(neg_fp, len(neg_rows)), 4),
            "pos_core_total": len(pos_core_rows),
            "pos_core_passed": pos_core_pass,
            "boundary_probe_total": len(probe_rows),
            "boundary_probe_passed": probe_pass,
        },
        "failures": [r for r in rows if not r["passed"]],
        "results": rows,
    }
    (OUT_DIR / "holdout_v791_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    md = [
        f"# 10th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v{__version__}`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact (code + `PROTOCOL_v791.md` + `holdout_v791_metadata.json` + 14 unseen CSVs)",
        f"- **Strictly Causal `analyze()` Walk-Forward Pairs (`n = 2`):** **`{int(ok_c1 and c1a_det_ok) + int(ok_c2)}/2`** passed (`seasonal`: {ok_c1 and c1a_det_ok}; `volatility`: {ok_c2})",
        f"- **Pre-Holdout L7 Segment & Motif Pair (`n = 1`):** **`{'PASS' if ok_l7 else 'FAIL'}`** ({note_l7})",
        f"- **Negative Controls (`n = {len(neg_rows)}`):** **`{neg_fp}/{len(neg_rows)}`** false Grade A/B (`{neg_pass}/{len(neg_rows)}` full criteria passed; one-sided 95% Wilson upper bound = `{100*_wilson_upper_95(neg_fp, len(neg_rows)):.1f}%`)",
        f"- **Core Positive Controls (`n = {len(pos_core_rows)}`):** **`{pos_core_pass}/{len(pos_core_rows)}`** passed",
        f"- **Boundary Stress Probe (`n = {len(probe_rows)}`):** **`{probe_pass}/{len(probe_rows)}`** passed",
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

    (OUT_DIR / "holdout_v791_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(
        f"\n[EVALUATE v{__version__}] Causal WF={int(ok_c1 and c1a_det_ok)+int(ok_c2)}/2 | L7={ok_l7} | "
        f"NEG false A/B={neg_fp}/{len(neg_rows)} | POS core={pos_core_pass}/{len(pos_core_rows)} | "
        f"Boundary={probe_pass}/{len(probe_rows)} | Total={total_pass}/{len(rows)}"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="10th Pre-Committed SHA-256 Blind Holdout (v7.9.1)")
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    args = ap.parse_args()
    if args.prepare:
        prepare_holdout()
    if args.evaluate:
        evaluate_holdout()
    if not args.prepare and not args.evaluate:
        ap.print_help()


if __name__ == "__main__":
    main()
