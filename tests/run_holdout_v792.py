# -*- coding: utf-8 -*-
"""11th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v7.9.2).

Strict 2-commit protocol:
  Commit 1 (--prepare):
    Freezes all finalized universal_log/ modules (v7.9.2 physical-axis two_lines_x
    within_regime_ar1), generates 12 brand-new unseen CSV files (seeds 99201..99212,
    disjoint from all prior holdouts and development/audit seeds), writes
    PROTOCOL_v792.md and holdout_v792_metadata.json (tracked in Git!), and locks
    all 25 SHA-256 hashes in HOLDOUT_MANIFEST_v792.sha256 BEFORE single-look evaluation.
  Commit 2 (--evaluate):
    Verifies 25/25 SHA-256 hashes intact with ZERO code edits since Commit 1,
    runs single-look evaluation once, and archives all outcomes transparently
    (including any failure or boundary miss) in results/holdout_v792/.

Usage:
    python tests/run_holdout_v792.py --prepare
    python tests/run_holdout_v792.py --evaluate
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

DATA_DIR = ROOT / "datasets_holdout_v792"
PROTOCOL_MD = DATA_DIR / "PROTOCOL_v792.md"
MANIFEST_TXT = DATA_DIR / "HOLDOUT_MANIFEST_v792.sha256"
MANIFEST_JSON = DATA_DIR / "HOLDOUT_MANIFEST.sha256"
META_PATH = DATA_DIR / "holdout_v792_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v792"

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

    # --- NEGATIVE CONTROLS (n=6) ---
    # 1. 5x cadence jump constant-slope line
    rng1 = np.random.default_rng(99201)
    x1 = _irreg_jump(220, 100, 5.0)
    y1 = 0.07 * x1 + rng1.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h11_neg_01_cadence_5x_line",
        "role": "NEG-CADENCE",
        "seed": 99201,
        "criterion": "neg_cadence_irreg",
        "expected": "Grade C or D (NOT A/B) & axis_regularity=irregular",
        "description": "Unseen constant-slope line with 5x cadence jump at idx=100 (n=220)",
        "df": pd.DataFrame({"t": np.round(x1, 6), "y": np.round(y1, 6)}),
        "control": "t",
        "target": "y",
    })

    # 2. 4x irregular-cadence smooth parabola
    rng2 = np.random.default_rng(99202)
    x2 = _irreg_jump(220, 95, 4.0)
    u2 = x2 / x2[-1] * 10.0
    y2 = 0.5 * u2 + 0.25 * (u2 ** 2) + rng2.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h11_neg_02_parabola_irreg4x",
        "role": "NEG-CURVATURE",
        "seed": 99202,
        "criterion": "neg_not_ab",
        "expected": "Grade C or D (NOT A/B)",
        "description": "Unseen 4x irregular-cadence smooth parabola (n=220)",
        "df": pd.DataFrame({"t": np.round(x2, 6), "y": np.round(y2, 6)}),
        "control": "t",
        "target": "y",
    })

    # 3. Random exponential-spacing smooth power-law u^1.5
    rng3 = np.random.default_rng(99203)
    x3 = _irreg_exp(220, rng3)
    u3 = x3 / x3[-1] * 10.0
    y3 = (u3 ** 1.5) + rng3.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h11_neg_03_power15_exp_grid",
        "role": "NEG-CURVATURE",
        "seed": 99203,
        "criterion": "neg_not_ab",
        "expected": "Grade C or D (NOT A/B)",
        "description": "Unseen random exponential-spacing smooth u^1.5 curve (n=220)",
        "df": pd.DataFrame({"t": np.round(x3, 6), "y": np.round(y3, 6)}),
        "control": "t",
        "target": "y",
    })

    # 4. 4x irregular-cadence smooth concave log curve
    rng4 = np.random.default_rng(99204)
    x4 = _irreg_jump(220, 90, 4.0) + 1.0
    y4 = 7.0 * np.log(x4) + rng4.normal(0.0, 0.22, 220)
    specs.append({
        "id": "h11_neg_04_log_irreg4x",
        "role": "NEG-CURVATURE",
        "seed": 99204,
        "criterion": "neg_not_ab",
        "expected": "Grade C or D (NOT A/B)",
        "description": "Unseen 4x irregular-cadence smooth concave log(x) curve (n=220)",
        "df": pd.DataFrame({"t": np.round(x4, 6), "y": np.round(y4, 6)}),
        "control": "t",
        "target": "y",
    })

    # 5. 4x irregular-cadence linear drift + AR(1) phi=0.85
    rng5 = np.random.default_rng(99205)
    x5 = _irreg_jump(220, 95, 4.0)
    y5 = 0.05 * x5 + _ar1_noise(220, 0.85, 1.0, rng5)
    specs.append({
        "id": "h11_neg_05_ar1_085_drift_irreg",
        "role": "NEG-AUTOCORR",
        "seed": 99205,
        "criterion": "neg_not_ab",
        "expected": "Grade C or D (NOT A/B)",
        "description": "Unseen 4x irregular-cadence linear drift + stationary AR(1) phi=0.85 (n=220)",
        "df": pd.DataFrame({"t": np.round(x5, 6), "y": np.round(y5, 6)}),
        "control": "t",
        "target": "y",
    })

    # 6. 4x irregular-cadence 3-channel correlated random walk ARIMA(0,1,0)
    x6 = _irreg_jump(240, 100, 4.0)
    e6 = _corr_innov(3, 240, 0.70, 99206)
    rw6 = np.cumsum(e6, axis=1)
    specs.append({
        "id": "h11_neg_06_rw_corr_3ch_irreg",
        "role": "NEG-MV",
        "seed": 99206,
        "criterion": "neg_mv",
        "expected": "Single NOT A/B, Multi k=0, MV rejected",
        "description": "Unseen 4x irregular-cadence 3-channel correlated random walk r=0.70 (n=240)",
        "df": pd.DataFrame({
            "t": np.round(x6, 6),
            "c1": np.round(rw6[0], 6),
            "c2": np.round(rw6[1], 6),
            "c3": np.round(rw6[2], 6),
        }),
        "control": "t",
        "target": "c1",
    })

    # --- CORE POSITIVE CONTROLS (n=5) ---
    # 7. 4x irregular-cadence flattening slope break (exact v7.9.1 failure geometry)
    rng7 = np.random.default_rng(99207)
    x7 = _irreg_jump(220, 80, 4.0)
    t0_7 = float(x7[115])
    y7 = 0.15 * x7 - 0.11 * np.maximum(x7 - t0_7, 0.0) + rng7.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h11_pos_07_slope_flatten_irreg4x",
        "role": "POS-SLOPE-IRREG",
        "seed": 99207,
        "criterion": "pos_slope_irreg",
        "true_t0": round(t0_7, 4),
        "tol": round(0.10 * float(x7[-1] - x7[0]), 2),
        "expected": f"Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - {t0_7:.1f}| <= {0.10 * float(x7[-1] - x7[0]):.1f}",
        "description": "Unseen 4x irregular-cadence flattening slope break 0.15->0.04 (jump=80, knot=115, n=220)",
        "df": pd.DataFrame({"t": np.round(x7, 6), "y": np.round(y7, 6)}),
        "control": "t",
        "target": "y",
    })

    # 8. 6x irregular-cadence steepening slope break
    rng8 = np.random.default_rng(99208)
    x8 = _irreg_jump(220, 90, 6.0)
    t0_8 = float(x8[115])
    y8 = 0.03 * x8 + 0.08 * np.maximum(x8 - t0_8, 0.0) + rng8.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h11_pos_08_slope_steepen_irreg6x",
        "role": "POS-SLOPE-IRREG",
        "seed": 99208,
        "criterion": "pos_slope_irreg",
        "true_t0": round(t0_8, 4),
        "tol": round(0.10 * float(x8[-1] - x8[0]), 2),
        "expected": f"Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - {t0_8:.1f}| <= {0.10 * float(x8[-1] - x8[0]):.1f}",
        "description": "Unseen 6x irregular-cadence steepening slope break 0.03->0.11 (jump=90, knot=115, n=220)",
        "df": pd.DataFrame({"t": np.round(x8, 6), "y": np.round(y8, 6)}),
        "control": "t",
        "target": "y",
    })

    # 9. 4x irregular-cadence slope break with mild AR(1)=0.25 noise
    rng9 = np.random.default_rng(99209)
    x9 = _irreg_jump(220, 95, 4.0)
    t0_9 = float(x9[115])
    y9 = 0.04 * x9 + 0.09 * np.maximum(x9 - t0_9, 0.0) + _ar1_noise(220, 0.25, 0.22, rng9)
    specs.append({
        "id": "h11_pos_09_slope_ar1_025_irreg4x",
        "role": "POS-SLOPE-IRREG",
        "seed": 99209,
        "criterion": "pos_slope_irreg",
        "true_t0": round(t0_9, 4),
        "tol": round(0.10 * float(x9[-1] - x9[0]), 2),
        "expected": f"Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - {t0_9:.1f}| <= {0.10 * float(x9[-1] - x9[0]):.1f}",
        "description": "Unseen 4x irregular-cadence slope break 0.04->0.13 + mild AR(1) phi=0.25 noise (n=220)",
        "df": pd.DataFrame({"t": np.round(x9, 6), "y": np.round(y9, 6)}),
        "control": "t",
        "target": "y",
    })

    # 10. Random exponential-spacing true slope break
    rng10 = np.random.default_rng(99210)
    x10 = _irreg_exp(220, rng10)
    t0_10 = float(x10[110])
    y10 = 0.05 * x10 + 0.11 * np.maximum(x10 - t0_10, 0.0) + rng10.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h11_pos_10_slope_exp_grid",
        "role": "POS-SLOPE-IRREG",
        "seed": 99210,
        "criterion": "pos_slope_irreg",
        "true_t0": round(t0_10, 4),
        "tol": round(0.10 * float(x10[-1] - x10[0]), 2),
        "expected": f"Grade A/B, detector=slope_break, phi_within_model=two_lines_x, |T0 - {t0_10:.1f}| <= {0.10 * float(x10[-1] - x10[0]):.1f}",
        "description": "Unseen random exponential-spacing true slope break 0.05->0.16 (n=220)",
        "df": pd.DataFrame({"t": np.round(x10, 6), "y": np.round(y10, 6)}),
        "control": "t",
        "target": "y",
    })

    # 11. 3x irregular-cadence 3-channel synchronized step
    x11 = _irreg_jump(240, 85, 3.0)
    t0_11 = float(x11[120])
    e11 = _corr_innov(3, 240, 0.50, 99211)
    step11 = np.where(np.arange(240) >= 120, 2.6, 0.0)
    specs.append({
        "id": "h11_pos_11_sync_3ch_step_irreg",
        "role": "POS-MV",
        "seed": 99211,
        "criterion": "pos_mv",
        "true_t0": round(t0_11, 4),
        "tol": round(0.10 * float(x11[-1] - x11[0]), 2),
        "expected": "Single Grade A/B, Multi k=1, MV multivariate_break_confirmed",
        "description": "Unseen 3x irregular-cadence 3-channel synchronized step +2.6 sigma at idx=120 (n=240)",
        "df": pd.DataFrame({
            "t": np.round(x11, 6),
            "c1": np.round(e11[0] + step11, 6),
            "c2": np.round(e11[1] + step11, 6),
            "c3": np.round(e11[2] + step11, 6),
        }),
        "control": "t",
        "target": "c1",
    })

    # --- HARD BOUNDARY STRESS PROBE (n=1) ---
    # 12. 4x irregular cadence + modest slope break + AR(1) phi=0.30 noise (near phi=0.45 gate)
    rng12 = np.random.default_rng(99212)
    x12 = _irreg_jump(220, 95, 4.0)
    t0_12 = float(x12[115])
    y12 = 0.04 * x12 + 0.04 * np.maximum(x12 - t0_12, 0.0) + _ar1_noise(220, 0.30, 0.22, rng12)
    specs.append({
        "id": "h11_probe_12_weak_slope_ar1_030_irreg",
        "role": "POS-BOUNDARY",
        "seed": 99212,
        "criterion": "boundary_probe",
        "true_t0": round(t0_12, 4),
        "tol": round(0.12 * float(x12[-1] - x12[0]), 2),
        "expected": "Grade A/B, slope_break (hard irregular modest slope + AR(1)=0.30 probe; miss kept transparently)",
        "description": "Hard boundary probe: 4x irregular modest slope 0.04->0.08 + AR(1) phi=0.30 noise (n=220)",
        "df": pd.DataFrame({"t": np.round(x12, 6), "y": np.round(y12, 6)}),
        "control": "t",
        "target": "y",
    })

    # Write CSVs and metadata
    meta_entries = []
    for sp in specs:
        csv_path = DATA_DIR / f"{sp['id']}.csv"
        sp["df"].to_csv(csv_path, index=False, lineterminator="\n")
        entry = {k: v for k, v in sp.items() if k != "df"}
        entry["csv"] = csv_path.relative_to(ROOT).as_posix()
        meta_entries.append(entry)

    meta_payload = {
        "protocol_version": "v7.9.2",
        "package_version_at_freeze": __version__,
        "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "n_csvs": len(meta_entries),
        "selected_phi_within_model": "two_lines_x",
        "entries": meta_entries,
    }
    META_PATH.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8", newline="\n")

    # Write PROTOCOL_v792.md
    plines = [
        "# Pre-Committed Protocol — 11th Blind SHA-256 Holdout (`UNIVERSAL_LOG v7.9.2`)",
        "",
        f"- **Frozen UTC:** `{meta_payload['frozen_utc']}`",
        f"- **Package version at freeze:** `v{__version__}` (`within_regime_ar1` physical-axis `two_lines_x`)",
        "- **Rule:** Zero edits to `universal_log/` or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 12 outcomes—including any failure on core positives or the hard boundary probe—will be archived verbatim without post-hoc retuning.",
        "- **Seeds:** `99201..99212` (strictly disjoint from all prior holdouts and development/comparison seeds).",
        "",
        "## Pre-Registered Acceptance Criteria (12 Unseen Series)",
        "",
        "| ID | Role | Seed | Expected Outcome | Description |",
        "|---|---|---:|---|---|",
    ]
    for e in meta_entries:
        plines.append(f"| `{e['id']}` | `{e['role']}` | `{e['seed']}` | {e['expected']} | {e['description']} |")
    plines += [
        "",
        "## Statistical Power Disclosure",
        "",
        "- On `n = 6` unseen negative controls, observing `0/6` false Grade A/B gives a one-sided 95% Wilson upper bound of **`31.1%`** (extending cumulative post-v7.3.1 holdout negative controls from `0/33` to `0/39` across 10 cohorts if all 6 pass).",
        "- `h11_probe_12_weak_slope_ar1_030_irreg` is an intentionally tough boundary stress test near the `phi_within < 0.45` gate; any miss will be reported openly without parameter tuning.",
    ]
    PROTOCOL_MD.write_text("\n".join(plines) + "\n", encoding="utf-8", newline="\n")

    # Lock SHA-256 hashes (11 core files + PROTOCOL + metadata + 12 CSVs = 25 files)
    manifest_files: List[str] = list(CORE_FILES) + [
        PROTOCOL_MD.relative_to(ROOT).as_posix(),
        META_PATH.relative_to(ROOT).as_posix(),
    ] + [e["csv"] for e in meta_entries]

    lines_sha = [
        "# UNIVERSAL_LOG v7.9.2 — 11th Blind Holdout SHA-256 Manifest (canonical LF)",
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
                "version": "v7.9.2",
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
        d_val = float(sc["cohen_d"])
        p_adj = float(sc["p_channel_adjusted"])
        sb = res.get("structural_scans", {}).get("slope_break", {})
        phi_sb = float(sb.get("phi_within", float("nan")))
        phi_model = sb.get("phi_within_model")
        surr = res["falsification"]["ar1_surrogate_null"]
        p_surr = float(surr["p_ar1_scan_corrected"])
        axis_reg = res["universal_contract"]["axis_regularity"]
        n_valid = int(res["universal_contract"]["n"])

        crit = e["criterion"]
        passed = False
        note = ""
        t0_err = None

        if crit == "neg_cadence_irreg":
            passed = (gr not in ("A", "B")) and (axis_reg == "irregular")
            note = f"axis={axis_reg}, phi_sb={phi_sb:.3f}, dBIC={sb.get('delta_bic_hinge_vs_quad')}"
        elif crit == "neg_not_ab":
            passed = gr not in ("A", "B")
            note = f"phi_sb={phi_sb:.3f}, dBIC={sb.get('delta_bic_hinge_vs_quad')}, p_quad={sb.get('p_quadratic_null')}"
        elif crit == "neg_mv":
            mr_k = int(res.get("multi_regime", {}).get("n_breaks", 0))
            mv_v = str(res.get("multivariate_scan", {}).get("verdict", ""))
            mv_p = res.get("multivariate_scan", {}).get("p_multivariate_surrogate")
            passed = (gr not in ("A", "B")) and (mr_k == 0) and (mv_v != "multivariate_break_confirmed")
            note = f"MR k={mr_k}, MV={mv_v} (p_surr={mv_p})"
        elif crit in ("pos_slope_irreg", "boundary_probe"):
            true_t0 = float(e["true_t0"])
            tol = float(e["tol"])
            t0_err = round(abs(t0 - true_t0), 3)
            passed = (
                (gr in ("A", "B"))
                and (det == "slope_break")
                and (phi_model == "two_lines_x")
                and (t0_err <= tol)
            )
            note = f"err={t0_err:.2f}/{tol:.1f}, phi_sb={phi_sb:.3f} ({phi_model}), dBIC={sb.get('delta_bic_hinge_vs_quad')}"
        elif crit == "pos_mv":
            true_t0 = float(e["true_t0"])
            tol = float(e["tol"])
            t0_err = round(abs(t0 - true_t0), 3)
            mr_k = int(res.get("multi_regime", {}).get("n_breaks", 0))
            mv_v = str(res.get("multivariate_scan", {}).get("verdict", ""))
            mv_p = res.get("multivariate_scan", {}).get("p_multivariate_surrogate")
            passed = (gr in ("A", "B")) and (mr_k == 1) and (mv_v == "multivariate_break_confirmed") and (t0_err <= tol)
            note = f"err={t0_err:.2f}/{tol:.1f}, MR k={mr_k}, MV={mv_v} (p_surr={mv_p})"

        row = {
            "id": cid,
            "role": e["role"],
            "seed": int(e["seed"]),
            "n_valid": n_valid,
            "axis_regularity": axis_reg,
            "detector": det,
            "t0": round(t0, 2),
            "t0_err": t0_err,
            "cohen_d": round(d_val, 4),
            "p_adj": round(p_adj, 4),
            "phi_sb": round(phi_sb, 4) if math.isfinite(phi_sb) else None,
            "phi_within_model": phi_model,
            "p_surr": round(p_surr, 4) if math.isfinite(p_surr) else None,
            "grade": gr,
            "expected": e["expected"],
            "passed": bool(passed),
            "note": note,
        }
        rows.append(row)
        if not passed:
            failures.append(row)
        print(f"  [{'PASS' if passed else 'FAIL'}] {cid:38s} -> Grade {gr} ({det:20s}) T0={t0:7.2f} d={d_val:+6.2f} | {note}")

    neg_rows = [r for r in rows if r["role"].startswith("NEG")]
    pos_core_rows = [r for r in rows if r["role"].startswith("POS") and r["role"] != "POS-BOUNDARY"]
    probe_rows = [r for r in rows if r["role"] == "POS-BOUNDARY"]
    neg_ab = sum(1 for r in neg_rows if r["grade"] in ("A", "B"))

    summary = {
        "version": "v7.9.2",
        "evaluated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_verified_files": n_verified,
        "counts": {
            "total_csvs": len(rows),
            "total_passed": sum(1 for r in rows if r["passed"]),
            "neg_total": len(neg_rows),
            "neg_false_AB": neg_ab,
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
    (OUT_DIR / "holdout_v792_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 11th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.2`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact (11 core code files + `PROTOCOL_v792.md` + `holdout_v792_metadata.json` + 12 unseen CSVs)",
        f"- **Negative Controls (`n = {len(neg_rows)}`):** **`{neg_ab}/{len(neg_rows)}`** false Grade A/B (`{summary['counts']['neg_passed']}/{len(neg_rows)}` full criteria passed; one-sided 95% Wilson upper bound = `{100 * summary['counts']['neg_wilson95_upper']:.1f}%`)",
        f"- **Core Positive Controls (`n = {len(pos_core_rows)}`):** **`{summary['counts']['pos_core_passed']}/{len(pos_core_rows)}`** passed",
        f"- **Boundary Stress Probe (`n = {len(probe_rows)}`):** **`{summary['counts']['boundary_probe_passed']}/{len(probe_rows)}`** passed",
        f"- **Overall Pre-Registered Criteria:** **`{summary['counts']['total_passed']}/{len(rows)}`** passed (**{len(failures)} failure(s) reported transparently below**)",
        "",
        "| ID | Role | Axis | Detector | T0 (err) | $d$ | $p_{\\text{adj}}$ | $\\phi_{\\text{sb}}$ | Grade | Verdict | Détails |",
        "|---|---|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for r in rows:
        t_str = f"`{r['t0']}`" + (f" (Δ={r['t0_err']})" if r["t0_err"] is not None else "")
        phi_str = f"`{r['phi_sb']:.3f}`" if r["phi_sb"] is not None else "—"
        md.append(
            f"| `{r['id']}` | `{r['role']}` | `{r['axis_regularity']}` | `{r['detector']}` | {t_str} | "
            f"`{r['cohen_d']:+.2f}` | `{r['p_adj']:.4f}` | {phi_str} | **{r['grade']}** | "
            f"**{'PASS' if r['passed'] else 'FAIL'}** | {r['note']} |"
        )
    md += ["", "## Failures / Misses (Reported Without Post-Hoc Tuning)", ""]
    if failures:
        for f in failures:
            md.append(
                f"- **`{f['id']}`** (`{f['role']}`): expected _{f['expected']}_, obtained **Grade {f['grade']}** "
                f"(`{f['detector']}`, `d={f['cohen_d']:+.2f}`, `p_adj={f['p_adj']:.4f}`) — {f['note']}"
            )
    else:
        md.append("- None (`12/12` pre-registered criteria passed on single-look evaluation).")

    (OUT_DIR / "holdout_v792_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\n[EVALUATE] Done: {summary['counts']['total_passed']}/{len(rows)} passed -> {OUT_DIR / 'holdout_v792_report.md'}")


def main() -> None:
    ap = argparse.ArgumentParser(description="11th Pre-Committed Blind Holdout (v7.9.2)")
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
