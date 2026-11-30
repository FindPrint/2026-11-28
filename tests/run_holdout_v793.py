# -*- coding: utf-8 -*-
"""13th Pre-Committed SHA-256 Blind Holdout Protocol (UNIVERSAL_LOG v7.9.3).

Validates the v7.9.3 hardening of detect_multi_regime() against:
- smooth convex/concave curves & irregular-cadence ramps (physical-axis local linear + span H0_quad),
- integrated random walk, AR(1)+drift, and ARIMA(1,1,0) volatility_shift nulls (vol_arima_0_1_0 / vol_arima_1_1_0 / vol_ar1),
- while preserving true discrete multi-regime level/volatility shifts, irregular slope breaks, and multivariate steps.

Strict 2-commit protocol:
  Commit 1 (--prepare):
    Freezes all 13 universal_log/*.py modules, generates 13 brand-new unseen CSVs
    (seeds 99301..99313, strictly disjoint from all prior holdouts and dev/test seeds),
    writes PROTOCOL_v793.md and holdout_v793_metadata.json, and locks 28 SHA-256 hashes in
    HOLDOUT_MANIFEST_v793.sha256 BEFORE single-look evaluation.
  Commit 2 (--evaluate):
    Verifies 28/28 SHA-256 hashes intact with ZERO code edits since Commit 1, runs
    single-look evaluation once, and archives all outcomes transparently in
    results/holdout_v793/.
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

DATA_DIR = ROOT / "datasets_holdout_v793"
PROTOCOL_MD = DATA_DIR / "PROTOCOL_v793.md"
MANIFEST_TXT = DATA_DIR / "HOLDOUT_MANIFEST_v793.sha256"
MANIFEST_JSON = DATA_DIR / "HOLDOUT_MANIFEST.sha256"
META_PATH = DATA_DIR / "holdout_v793_metadata.json"
OUT_DIR = ROOT / "results" / "holdout_v793"

CORE_FILES = [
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

    # --- NEGATIVE CONTROLS (n=6; ALL require single NOT A/B AND MR n_breaks == 0) ---
    # 1. 5x cadence jump constant-slope line + 1e5 offset
    rng1 = np.random.default_rng(99301)
    x1 = _irreg_jump(220, 95, 5.0)
    y1 = 1e5 + 0.08 * x1 + rng1.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h13_neg_01_cadence5x_line",
        "role": "NEG-CADENCE",
        "seed": 99301,
        "criterion": "neg_cadence_irreg_mr0",
        "expected": "Grade C/D (NOT A/B), axis_regularity=irregular, multi_regime n_breaks=0",
        "description": "Unseen 5x cadence-jump constant-slope line + 1e5 offset (n=220)",
        "df": pd.DataFrame({"t": x1, "y": y1}),
        "control": "t",
        "target": "y",
    })

    # 2. Random exponential-spacing low-noise smooth convex curve u^1.5
    rng2 = np.random.default_rng(99302)
    x2 = _irreg_exp(220, rng2)
    u2 = x2 / x2[-1] * 10.0
    y2 = (u2 ** 1.5) + rng2.normal(0.0, 0.05, 220)
    specs.append({
        "id": "h13_neg_02_pow15_exp_lownoise",
        "role": "NEG-CURVATURE",
        "seed": 99302,
        "criterion": "neg_not_ab_mr0",
        "expected": "Grade C/D (NOT A/B) AND multi_regime n_breaks=0",
        "description": "Unseen exponential-spacing low-noise u^1.5 convex curve (n=220)",
        "df": pd.DataFrame({"t": x2, "y": y2}),
        "control": "t",
        "target": "y",
    })

    # 3. 4x irregular low-noise logarithmic concave curve
    rng3 = np.random.default_rng(99303)
    x3 = _irreg_jump(220, 95, 4.0) + 1.0
    y3 = 8.0 * np.log(x3) + rng3.normal(0.0, 0.05, 220)
    specs.append({
        "id": "h13_neg_03_log_irreg4x_lownoise",
        "role": "NEG-CURVATURE",
        "seed": 99303,
        "criterion": "neg_not_ab_mr0",
        "expected": "Grade C/D (NOT A/B) AND multi_regime n_breaks=0",
        "description": "Unseen 4x irregular low-noise 8*log(x) smooth concave curve (n=220)",
        "df": pd.DataFrame({"t": x3, "y": y3}),
        "control": "t",
        "target": "y",
    })

    # 4. Random exponential-spacing pure integrated random walk
    rng4 = np.random.default_rng(99304)
    x4 = _irreg_exp(240, rng4)
    y4 = np.cumsum(rng4.normal(0.0, 0.85, 240))
    specs.append({
        "id": "h13_neg_04_rw_exp_irreg",
        "role": "NEG-VOL-RW",
        "seed": 99304,
        "criterion": "neg_not_ab_mr0",
        "expected": "Grade C/D (NOT A/B) AND multi_regime n_breaks=0",
        "description": "Unseen exponential-spacing pure integrated random walk (n=240)",
        "df": pd.DataFrame({"t": x4, "y": y4}),
        "control": "t",
        "target": "y",
    })

    # 5. 4x irregular AR(1) phi=0.85 + linear drift
    rng5 = np.random.default_rng(99305)
    x5 = _irreg_jump(240, 100, 4.0)
    y5 = 0.04 * x5 + _ar1_noise(240, 0.85, 1.0, rng5)
    specs.append({
        "id": "h13_neg_05_ar1_085_drift_irreg",
        "role": "NEG-VOL-AR1",
        "seed": 99305,
        "criterion": "neg_not_ab_mr0",
        "expected": "Grade C/D (NOT A/B) AND multi_regime n_breaks=0",
        "description": "Unseen 4x irregular linear drift + AR(1) phi=0.85 (n=240)",
        "df": pd.DataFrame({"t": x5, "y": y5}),
        "control": "t",
        "target": "y",
    })

    # 6. 4x irregular 3-channel correlated ARIMA(1,1,0)
    x6 = _irreg_jump(240, 100, 4.0)
    ar6 = _corr_arima110(3, 240, 0.60, 0.70, 99306)
    specs.append({
        "id": "h13_neg_06_arima110_corr_3ch_irreg",
        "role": "NEG-MV-MR",
        "seed": 99306,
        "criterion": "neg_mv_and_mr0",
        "expected": "Single NOT A/B, MV rejected, AND multi_regime n_breaks=0",
        "description": "Unseen 4x irregular 3-channel correlated ARIMA(1,1,0) r=0.70 (n=240)",
        "df": pd.DataFrame({"t": x6, "c1": ar6[0], "c2": ar6[1], "c3": ar6[2]}),
        "control": "t",
        "target": "c1",
    })

    # --- CORE POSITIVE CONTROLS (n=6) ---
    # 7. 4x irregular 2-break boxcar
    rng7 = np.random.default_rng(99307)
    x7 = _irreg_jump(300, 120, 4.0)
    idx7 = np.arange(300)
    y7 = rng7.normal(0.0, 1.0, 300) + np.where((idx7 >= 100) & (idx7 < 200), 3.0, 0.0)
    specs.append({
        "id": "h13_pos_07_boxcar_2break_irreg",
        "role": "POS-MR",
        "seed": 99307,
        "criterion": "pos_mr_exact2",
        "expected": "multi_regime n_breaks=2 near indices [100, 200]",
        "description": "Unseen 4x irregular 2-break +3.0 sigma boxcar on [100, 200) (n=300)",
        "df": pd.DataFrame({"t": x7, "y": y7}),
        "control": "t",
        "target": "y",
    })

    # 8. Exponential-spacing 2-break staircase
    rng8 = np.random.default_rng(99308)
    x8 = _irreg_exp(300, rng8)
    idx8 = np.arange(300)
    y8 = rng8.normal(0.0, 1.0, 300) + np.where(idx8 >= 100, 3.0, 0.0) + np.where(idx8 >= 200, 3.0, 0.0)
    specs.append({
        "id": "h13_pos_08_staircase_2break_exp",
        "role": "POS-MR",
        "seed": 99308,
        "criterion": "pos_mr_exact2_plus_ab",
        "expected": "Grade A/B AND multi_regime n_breaks=2 near indices [100, 200]",
        "description": "Unseen exponential-spacing 2-break +3/+3 sigma staircase (n=300)",
        "df": pd.DataFrame({"t": x8, "y": y8}),
        "control": "t",
        "target": "y",
    })

    # 9. 4x irregular 2-break RW volatility boxcar
    rng9 = np.random.default_rng(99309)
    x9 = _irreg_jump(300, 120, 4.0)
    idx9 = np.arange(300)
    y9 = np.cumsum(rng9.normal(0.0, np.where((idx9 >= 100) & (idx9 < 200), 2.8, 0.4), 300))
    specs.append({
        "id": "h13_pos_09_vol_boxcar_2break_rw_irreg",
        "role": "POS-VOL-MR",
        "seed": 99309,
        "criterion": "pos_vol_mr2",
        "expected": "detector=volatility_shift, multi_regime n_breaks=2 near [100, 200] (vol_ surrogates)",
        "description": "Unseen 4x irregular RW 2-break volatility boxcar sigma 0.4->2.8->0.4 (n=300)",
        "df": pd.DataFrame({"t": x9, "y": y9}),
        "control": "t",
        "target": "y",
    })

    # 10. Exponential-spacing 1-break RW volatility jump
    rng10 = np.random.default_rng(99310)
    x10 = _irreg_exp(260, rng10)
    idx10 = np.arange(260)
    y10 = np.cumsum(rng10.normal(0.0, np.where(idx10 >= 140, 2.8, 0.35), 260))
    specs.append({
        "id": "h13_pos_10_vol_1break_rw_irreg",
        "role": "POS-VOL-1BRK",
        "seed": 99310,
        "criterion": "pos_vol_1brk",
        "expected": "Grade A/B, detector=volatility_shift, multi_regime n_breaks=1 near idx=140",
        "description": "Unseen exponential-spacing RW 1-break volatility jump sigma 0.35->2.8 at 140 (n=260)",
        "df": pd.DataFrame({"t": x10, "y": y10}),
        "control": "t",
        "target": "y",
    })

    # 11. 5x irregular noisy slope break (0.03 -> 0.14)
    rng11 = np.random.default_rng(99311)
    x11 = _irreg_jump(220, 85, 5.0)
    t0_11 = float(x11[115])
    y11 = 0.03 * x11 + 0.11 * np.maximum(0.0, x11 - t0_11) + rng11.normal(0.0, 0.25, 220)
    specs.append({
        "id": "h13_pos_11_slope_irreg5x",
        "role": "POS-SLOPE-IRREG",
        "seed": 99311,
        "criterion": "pos_slope_irreg",
        "true_t0": round(t0_11, 4),
        "tol": round(0.10 * float(x11[-1] - x11[0]), 2),
        "expected": f"Grade A/B, detector=slope_break, two_lines_x, |T0 - {t0_11:.1f}| <= {0.10 * float(x11[-1] - x11[0]):.1f}",
        "description": "Unseen 5x irregular noisy slope break 0.03->0.14 (n=220)",
        "df": pd.DataFrame({"t": x11, "y": y11}),
        "control": "t",
        "target": "y",
    })

    # 12. 4x irregular 3-channel synchronized step
    x12 = _irreg_jump(240, 85, 4.0)
    t0_12 = float(x12[120])
    e12 = _corr_innov(3, 240, 0.50, 99312)
    step12 = np.where(np.arange(240) >= 120, 2.6, 0.0)
    specs.append({
        "id": "h13_pos_12_sync_3ch_step_irreg",
        "role": "POS-MV",
        "seed": 99312,
        "criterion": "pos_mv",
        "true_t0": round(t0_12, 4),
        "tol": round(0.10 * float(x12[-1] - x12[0]), 2),
        "expected": "Single Grade A/B, Multi k=1, MV multivariate_break_confirmed",
        "description": "Unseen 4x irregular 3-channel synchronized step +2.6 sigma at idx=120 (n=240)",
        "df": pd.DataFrame({"t": x12, "c1": e12[0] + step12, "c2": e12[1] + step12, "c3": e12[2] + step12}),
        "control": "t",
        "target": "c1",
    })

    # --- HARD BOUNDARY STRESS PROBE (n=1) ---
    # 13. Steep logistic transition sigmoid (sharp step-like switch vs rejected smooth convex curves)
    rng13 = np.random.default_rng(99313)
    x13 = np.linspace(-6.0, 6.0, 220)
    y13 = 6.0 / (1.0 + np.exp(-2.5 * x13)) + rng13.normal(0.0, 0.30, 220)
    specs.append({
        "id": "h13_probe_13_steep_sigmoid_vs_smooth",
        "role": "POS-BOUNDARY",
        "seed": 99313,
        "criterion": "boundary_probe",
        "true_t0": 0.0,
        "expected": "multi_regime n_breaks=1 near idx=110 (sharp transition preserved under H0_quad)",
        "description": "Hard boundary probe: steep sigmoid 6/(1+exp(-2.5x)) vs smooth quadratic guard (n=220)",
        "df": pd.DataFrame({"t": x13, "y": y13}),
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
        "protocol_version": "v7.9.3",
        "package_version_at_freeze": __version__,
        "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "n_csvs": len(meta_entries),
        "entries": meta_entries,
    }
    META_PATH.write_text(json.dumps(meta_payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    plines = [
        "# Pre-Committed Protocol — 13th Blind SHA-256 Holdout (`UNIVERSAL_LOG v7.9.3`)",
        "",
        f"- **Frozen UTC:** `{meta_payload['frozen_utc']}`",
        f"- **Package version at freeze:** `v{__version__}` (`detect_multi_regime()` hardened with physical-axis `_local_linear_at_cut` + span `H0_quad` + pipeline-matched `vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1` raw-to-volatility surrogates)",
        "- **Rule:** Zero edits to `universal_log/` or any CSV/protocol/metadata file between Commit 1 (freeze) and Commit 2 (single-look evaluation). All 13 outcomes will be archived verbatim without post-hoc retuning.",
        "- **Seeds:** `99301..99313` (strictly disjoint from all prior holdouts and dev/test seeds).",
        "",
        "## Pre-Registered Acceptance Criteria (13 Unseen Series)",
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
        "# UNIVERSAL_LOG v7.9.3 — 13th Blind Holdout SHA-256 Manifest (canonical LF)",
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
                "version": "v7.9.3",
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
        mr = res.get("multi_regime", {})
        mr_k = int(mr.get("n_breaks", 0))
        mr_bps = mr.get("breakpoints", [])
        mr_idxs = [int(b["idx"]) for b in mr_bps]
        mr_models = [str(b.get("surrogate_model", "")) for b in mr_bps]

        crit = e["criterion"]
        passed = False
        note = ""
        t0_err = None

        if crit == "neg_cadence_irreg_mr0":
            passed = (gr not in ("A", "B")) and (axis_reg == "irregular") and (mr_k == 0)
            note = f"axis={axis_reg}, MR_k={mr_k}, phi_sb={phi_sb:.3f}"
        elif crit == "neg_not_ab_mr0":
            passed = (gr not in ("A", "B")) and (mr_k == 0)
            note = f"MR_k={mr_k}, surr={surr.get('surrogate_model')}, p_surr={p_surr:.4f}"
        elif crit == "neg_mv_and_mr0":
            mv_v = str(res.get("multivariate_scan", {}).get("verdict", ""))
            mv_p = res.get("multivariate_scan", {}).get("p_multivariate_surrogate")
            passed = (gr not in ("A", "B")) and (mv_v != "multivariate_break_confirmed") and (mr_k == 0)
            note = f"MV={mv_v} (p_surr={mv_p}), MR_k={mr_k}"
        elif crit == "pos_mr_exact2":
            ok_100 = any(abs(b - 100) <= 12 for b in mr_idxs)
            ok_200 = any(abs(b - 200) <= 12 for b in mr_idxs)
            passed = (mr_k == 2) and ok_100 and ok_200
            note = f"MR_k={mr_k}, idxs={mr_idxs}"
        elif crit == "pos_mr_exact2_plus_ab":
            ok_100 = any(abs(b - 100) <= 12 for b in mr_idxs)
            ok_200 = any(abs(b - 200) <= 12 for b in mr_idxs)
            passed = (gr in ("A", "B")) and (mr_k == 2) and ok_100 and ok_200
            note = f"MR_k={mr_k}, idxs={mr_idxs}"
        elif crit == "pos_vol_mr2":
            ok_100 = any(abs(b - 100) <= 15 for b in mr_idxs)
            ok_200 = any(abs(b - 200) <= 15 for b in mr_idxs)
            vol_m = bool(mr_models) and all(m.startswith("vol_") for m in mr_models)
            passed = (det == "volatility_shift") and (mr_k == 2) and ok_100 and ok_200 and vol_m
            note = f"MR_k={mr_k}, idxs={mr_idxs}, models={mr_models}"
        elif crit == "pos_vol_1brk":
            ok_140 = len(mr_idxs) == 1 and abs(mr_idxs[0] - 140) <= 15
            passed = (det == "volatility_shift") and (gr in ("A", "B")) and ok_140
            note = f"MR_k={mr_k}, idxs={mr_idxs}, models={mr_models}"
        elif crit == "pos_slope_irreg":
            true_t0 = float(e["true_t0"])
            tol = float(e["tol"])
            t0_err = round(abs(t0 - true_t0), 3)
            passed = (gr in ("A", "B")) and (det == "slope_break") and (phi_model == "two_lines_x") and (t0_err <= tol)
            note = f"err={t0_err:.2f}/{tol:.1f}, phi_sb={phi_sb:.3f} ({phi_model}), MR_k={mr_k}"
        elif crit == "pos_mv":
            true_t0 = float(e["true_t0"])
            tol = float(e["tol"])
            t0_err = round(abs(t0 - true_t0), 3)
            mv_v = str(res.get("multivariate_scan", {}).get("verdict", ""))
            mv_p = res.get("multivariate_scan", {}).get("p_multivariate_surrogate")
            passed = (gr in ("A", "B")) and (mr_k == 1) and (mv_v == "multivariate_break_confirmed") and (t0_err <= tol)
            note = f"err={t0_err:.2f}/{tol:.1f}, MR_k={mr_k}, MV={mv_v} (p_surr={mv_p})"
        elif crit == "boundary_probe":
            ok_110 = len(mr_idxs) == 1 and abs(mr_idxs[0] - 110) <= 12
            passed = ok_110
            note = f"MR_k={mr_k}, idxs={mr_idxs}, single={det}/{gr}"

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
            "p_surr": round(p_surr, 4) if math.isfinite(p_surr) else None,
            "mr_n_breaks": mr_k,
            "mr_indices": mr_idxs,
            "mr_surrogate_models": mr_models,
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
        "version": "v7.9.3",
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
    (OUT_DIR / "holdout_v793_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")

    md = [
        "# 13th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.9.3`)",
        "",
        f"- **SHA-256 Manifest verified before single-look evaluation:** `{n_verified}/{n_verified}` files intact (13 `universal_log/*.py` modules + `PROTOCOL_v793.md` + `holdout_v793_metadata.json` + 13 unseen CSVs)",
        f"- **Negative Controls (`n = {len(neg_rows)}`):** **`{neg_ab}/{len(neg_rows)}`** false Grade A/B and **`{neg_mr_fp}/{len(neg_rows)}`** false multi-regime breaks (`{summary['counts']['neg_passed']}/{len(neg_rows)}` full criteria passed; one-sided 95% Wilson upper bound = `{100 * summary['counts']['neg_wilson95_upper']:.1f}%`)",
        f"- **Core Positive Controls (`n = {len(pos_core_rows)}`):** **`{summary['counts']['pos_core_passed']}/{len(pos_core_rows)}`** passed",
        f"- **Boundary Stress Probe (`n = {len(probe_rows)}`):** **`{summary['counts']['boundary_probe_passed']}/{len(probe_rows)}`** passed",
        f"- **Overall Pre-Registered Criteria:** **`{summary['counts']['total_passed']}/{len(rows)}`** passed (**{len(failures)} failure(s) reported transparently below**)",
        "",
        "| ID | Role | Axis | Detector | T0 | $d$ | Grade | MR breaks | Verdict | Détails |",
        "|---|---|---|---|---:|---:|---:|---:|---|---|",
    ]
    for r in rows:
        t_str = f"`{r['t0']}`" + (f" (Δ={r['t0_err']})" if r["t0_err"] is not None else "")
        md.append(
            f"| `{r['id']}` | `{r['role']}` | `{r['axis_regularity']}` | `{r['detector']}` | {t_str} | "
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
        md.append("- None (`13/13` pre-registered criteria passed on single-look evaluation).")

    (OUT_DIR / "holdout_v793_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(f"\n[EVALUATE] Done: {summary['counts']['total_passed']}/{len(rows)} passed -> {OUT_DIR / 'holdout_v793_report.md'}")


def main() -> None:
    ap = argparse.ArgumentParser(description="13th Pre-Committed Blind Holdout (v7.9.3)")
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
