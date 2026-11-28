# -*- coding: utf-8 -*-
"""6th Pre-Committed SHA-256 Blind Holdout for UNIVERSAL_LOG v7.6.0.

Locks SHA-256 hashes of the 7 frozen v7.6.0 core modules and 7 brand-new unseen
external series (4 negative controls + 3 unlabeled real tests) in
datasets_holdout_v760/HOLDOUT_MANIFEST.sha256 BEFORE any call to analyze(),
then verifies all hashes and evaluates ONCE.

Usage:
    python tests/run_holdout_v760.py --all
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

HOLDOUT_DIR = ROOT / "datasets_holdout_v760"
RESULTS_DIR = ROOT / "results" / "holdout_v760"

CORE_FILES = [
    "universal_log/config.py",
    "universal_log/detection.py",
    "universal_log/falsification.py",
    "universal_log/pipeline.py",
    "universal_log/data.py",
    "universal_log/levels.py",
    "universal_log/stats.py",
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _sha256_text_lf(path: Path) -> str:
    return hashlib.sha256(
        path.read_text(encoding="utf-8").replace("\r\n", "\n").encode("utf-8")
    ).hexdigest()


def _fetch(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"UNIVERSAL_LOG/{__version__}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _specs() -> List[Dict[str, Any]]:
    return [
        {
            "file": "holdout_v760_norwegian_sea_pressure.csv",
            "kind": "openmeteo_hourly",
            "url": "https://archive-api.open-meteo.com/v1/archive?latitude=66&longitude=2&start_date=2024-03-01&end_date=2024-03-14&hourly=pressure_msl&timezone=UTC",
            "control": "hour_index",
            "target": "pressure_msl",
            "expected_negative_control": True,
            "description": "Negative control: two weeks hourly sea-level pressure Norwegian Sea 66N 2E (Mar 2024)",
        },
        {
            "file": "holdout_v760_tasman_sea_temp.csv",
            "kind": "openmeteo_hourly",
            "url": "https://archive-api.open-meteo.com/v1/archive?latitude=-38&longitude=160&start_date=2024-07-01&end_date=2024-07-14&hourly=temperature_2m&timezone=UTC",
            "control": "hour_index",
            "target": "temperature_2m",
            "expected_negative_control": True,
            "description": "Negative control: two weeks hourly 2m temperature Tasman Sea 38S 160E (Jul 2024)",
        },
        {
            "file": "holdout_v760_brain_net4_rh.csv",
            "kind": "seaborn_brain_4_1_rh",
            "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/brain_networks.csv",
            "control": "tr_index",
            "target": "bold_net4_node1_rh",
            "expected_negative_control": True,
            "description": "Negative control: resting-state human cortical fMRI BOLD network 4 node 1 right hemisphere",
        },
        {
            "file": "holdout_v760_pure_rw_n200_s2026.csv",
            "kind": "synthetic_rw_n200_s2026",
            "url": "deterministic://numpy.default_rng(2026).normal(0,1,200).cumsum()",
            "control": "step",
            "target": "walk_value",
            "expected_negative_control": True,
            "description": "Negative control: unseen finite-sample pure Gaussian random walk (n=200, seed=2026)",
        },
        {
            "file": "holdout_v760_capetown_solar_2023.csv",
            "kind": "openmeteo_daily",
            "url": "https://archive-api.open-meteo.com/v1/archive?latitude=-33.92&longitude=18.42&start_date=2023-01-01&end_date=2023-12-31&daily=shortwave_radiation_sum&timezone=UTC",
            "control": "day_index",
            "target": "shortwave_radiation_sum",
            "expected_negative_control": False,
            "description": "Unlabeled test: ERA5 daily shortwave solar radiation in Cape Town (2023)",
        },
        {
            "file": "holdout_v760_reykjavik_temp_2023.csv",
            "kind": "openmeteo_daily",
            "url": "https://archive-api.open-meteo.com/v1/archive?latitude=64.15&longitude=-21.94&start_date=2023-01-01&end_date=2023-12-31&daily=temperature_2m_mean&timezone=UTC",
            "control": "day_index",
            "target": "temperature_2m_mean",
            "expected_negative_control": False,
            "description": "Unlabeled test: ERA5 daily mean 2m temperature in Reykjavik (2023)",
        },
        {
            "file": "holdout_v760_usgs_eq_m45_2025.csv",
            "kind": "usgs_eq_daily_2025",
            "url": "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2025-01-01&endtime=2025-12-31&minmagnitude=4.5",
            "control": "day_index",
            "target": "n_events",
            "expected_negative_control": False,
            "description": "Unlabeled test: USGS global daily earthquake counts M>=4.5 (2025)",
        },
    ]


def prepare_holdout() -> None:
    HOLDOUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_code = {rel: _sha256_text_lf(ROOT / rel) for rel in CORE_FILES}
    manifest_datasets: List[Dict[str, Any]] = []

    for sp in _specs():
        kind = sp["kind"]
        if kind == "openmeteo_hourly":
            data = json.loads(_fetch(sp["url"]).decode("utf-8"))
            vals = data["hourly"][sp["target"]]
            df = pd.DataFrame({sp["control"]: np.arange(len(vals), dtype=float), sp["target"]: vals}).dropna()
        elif kind == "openmeteo_daily":
            data = json.loads(_fetch(sp["url"]).decode("utf-8"))
            vals = data["daily"][sp["target"]]
            df = pd.DataFrame({sp["control"]: np.arange(len(vals), dtype=float), sp["target"]: vals}).dropna()
        elif kind == "seaborn_brain_4_1_rh":
            raw = _fetch(sp["url"]).decode("utf-8")
            df_b = pd.read_csv(io.StringIO(raw), header=[0, 1, 2], index_col=0)
            col = ("4", "1", "rh")
            if col not in df_b.columns:
                col = [c for c in df_b.columns if c[0] == "4"][0]
            vals = pd.to_numeric(df_b[col], errors="coerce").dropna().values
            df = pd.DataFrame({sp["control"]: np.arange(len(vals), dtype=float), sp["target"]: vals})
        elif kind == "synthetic_rw_n200_s2026":
            rng = np.random.default_rng(2026)
            vals = np.cumsum(rng.normal(0.0, 1.0, size=200))
            df = pd.DataFrame({sp["control"]: np.arange(200, dtype=float), sp["target"]: vals})
        elif kind == "usgs_eq_daily_2025":
            raw = _fetch(sp["url"], timeout=45).decode("utf-8")
            df_q = pd.read_csv(io.StringIO(raw), usecols=["time"])
            days = pd.to_datetime(df_q["time"], utc=True, errors="coerce").dropna().dt.floor("D")
            all_days = pd.date_range("2025-01-01", "2025-12-31", freq="D", tz="UTC")
            cnt = days.value_counts().reindex(all_days, fill_value=0).values.astype(float)
            df = pd.DataFrame({sp["control"]: np.arange(len(cnt), dtype=float), sp["target"]: cnt})
        else:
            raise ValueError(kind)

        out_csv = HOLDOUT_DIR / sp["file"]
        df.to_csv(out_csv, index=False, lineterminator="\n")
        entry = dict(sp)
        entry["n_rows"] = int(len(df))
        entry["sha256"] = _sha256_file(out_csv)
        manifest_datasets.append(entry)
        print(f"[PREPARE v{__version__}] {sp['file']} (n={len(df)}, sha256={entry['sha256'][:12]})", flush=True)

    manifest = {
        "version": __version__,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "frozen_code_sha256": frozen_code,
        "protocol": "Columns, URLs, and negative-control flags fixed before download. analyze() NOT called during prepare. Any code/data hash mismatch aborts evaluation.",
        "datasets": manifest_datasets,
    }
    (HOLDOUT_DIR / "HOLDOUT_MANIFEST.sha256").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8", newline="\n"
    )
    print(f"Wrote {HOLDOUT_DIR / 'HOLDOUT_MANIFEST.sha256'}")


def evaluate_holdout() -> None:
    manifest_path = HOLDOUT_DIR / "HOLDOUT_MANIFEST.sha256"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for rel, expected in manifest["frozen_code_sha256"].items():
        actual_lf = _sha256_text_lf(ROOT / rel)
        actual_raw = _sha256_file(ROOT / rel)
        if expected not in (actual_lf, actual_raw):
            raise SystemExit(f"CODE FREEZE BREACH on {rel}")
    for ds in manifest["datasets"]:
        p = HOLDOUT_DIR / ds["file"]
        if _sha256_file(p) != ds["sha256"] and _sha256_text_lf(p) != ds["sha256"]:
            raise SystemExit(f"DATA HASH MISMATCH on {ds['file']}")
    print(f"[VERIFIED] 7/7 frozen core + {len(manifest['datasets'])}/{len(manifest['datasets'])} CSV hashes match.")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    rows: List[Dict[str, Any]] = []
    for ds in manifest["datasets"]:
        stem = Path(ds["file"]).stem
        out_dir = RESULTS_DIR / stem
        out_dir.mkdir(parents=True, exist_ok=True)
        cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)
        res = analyze(
            str(HOLDOUT_DIR / ds["file"]),
            control=ds["control"],
            target=ds["target"],
            config=cfg,
            output_dir=str(out_dir),
        )
        sc = res["scan"]
        gr = res["grade"]
        ar1 = res["falsification"].get("ar1_surrogate_null", {})
        wf = res["walk_forward"]
        mw = res["falsification"].get("multi_window", {})
        row = {
            "dataset": stem,
            "expected_negative_control": ds["expected_negative_control"],
            "n": ds["n_rows"],
            "detector": sc.get("detector"),
            "stat_kind": sc.get("stat_kind"),
            "threshold": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "p_screen": sc.get("p_screen"),
            "p_refined": sc.get("p_refined"),
            "p_channel_adjusted": sc.get("p_channel_adjusted"),
            "wf_f1": wf.get("mean_f1"),
            "mw_stability": mw.get("stability"),
            "surrogate_model": ar1.get("surrogate_model"),
            "p_surrogate": ar1.get("p_ar1_scan_corrected"),
            "grade": gr.get("grade"),
            "reasons": "; ".join(gr.get("reasons", [])),
        }
        rows.append(row)
        print(
            f"[EVAL v{__version__}] {stem:36s} | NEG={str(ds['expected_negative_control']):5s} | "
            f"det={str(row['detector']):16s} surr={str(row['surrogate_model']):15s} p_surr={row['p_surrogate']:.3f} | "
            f"T0={row['threshold']} d={row['cohen_d']:.2f} | GRADE={row['grade']}",
            flush=True,
        )

    out_csv = RESULTS_DIR / "holdout_blind_results.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out_csv}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.all or args.prepare:
        prepare_holdout()
    if args.all or args.evaluate:
        evaluate_holdout()


if __name__ == "__main__":
    main()
