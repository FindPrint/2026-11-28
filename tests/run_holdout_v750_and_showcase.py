# -*- coding: utf-8 -*-
"""Pre-committed SHA-256 Blind Holdout v7.5.0 (7 unseen series) + External Mauna Loa CO2 Showcase.

Stage 1 (--prepare): Downloads 7 brand-new unseen series (4 negative controls including
an unseen pure random walk seed=999 + 3 unlabeled real test series), hashes all 7 frozen
v7.5.0 core code files and all 7 CSV files into datasets_holdout_v750/HOLDOUT_MANIFEST.sha256
BEFORE any analyze() call.

Stage 2 (--evaluate): Verifies 100% code/data hash integrity, evaluates each series ONCE
with UNIVERSAL_LOG v7.5.0 (mode="fast"), and writes results/holdout_v750/holdout_blind_results.csv.

Stage 3 (--showcase): Downloads NOAA GML Mauna Loa monthly atmospheric CO2 (1958-2024)
and analyzes it side-by-side with Voie 3 (v7.5.0) and Voie 1.1 (v6.6.0 calibrated).

Usage:
    python tests/run_holdout_v750_and_showcase.py --all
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

from universal_log import UniversalConfig, analyze  # noqa: E402

HOLDOUT_DIR = ROOT / "datasets_holdout_v750"
MANIFEST_PATH = HOLDOUT_DIR / "HOLDOUT_MANIFEST.sha256"
RESULTS_DIR = ROOT / "results" / "holdout_v750"
SHOWCASE_DIR = ROOT / "results" / "showcase_mauna_loa_co2"

CORE_CODE_FILES = [
    "universal_log/config.py",
    "universal_log/detection.py",
    "universal_log/falsification.py",
    "universal_log/pipeline.py",
    "universal_log/data.py",
    "universal_log/levels.py",
    "universal_log/stats.py",
]

COHORT_V750: List[Dict[str, Any]] = [
    {
        "file": "holdout_v750_north_pacific_pressure.csv",
        "kind": "openmeteo_hourly",
        "url": "https://archive-api.open-meteo.com/v1/archive?latitude=40&longitude=-170&start_date=2024-10-01&end_date=2024-10-14&hourly=pressure_msl&timezone=UTC",
        "control": "hour_index",
        "target": "pressure_msl",
        "expected_negative_control": True,
        "description": "Negative control: two weeks hourly sea-level pressure North Pacific 40N 170W (Oct 2024)",
    },
    {
        "file": "holdout_v750_southern_ocean_temp.csv",
        "kind": "openmeteo_hourly",
        "url": "https://archive-api.open-meteo.com/v1/archive?latitude=-50&longitude=10&start_date=2024-02-01&end_date=2024-02-14&hourly=temperature_2m&timezone=UTC",
        "control": "hour_index",
        "target": "temperature_2m",
        "expected_negative_control": True,
        "description": "Negative control: two weeks hourly 2m temperature Southern Ocean 50S 10E (Feb 2024)",
    },
    {
        "file": "holdout_v750_brain_net3_lh.csv",
        "kind": "seaborn_brain_3_1_lh",
        "url": "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/brain_networks.csv",
        "control": "tr_index",
        "target": "bold_net3_node1_lh",
        "expected_negative_control": True,
        "description": "Negative control: resting-state human cortical fMRI BOLD network 3 node 1 left hemisphere",
    },
    {
        "file": "holdout_v750_pure_random_walk_s999.csv",
        "kind": "synthetic_rw_seed999",
        "url": "deterministic://numpy.default_rng(999).normal(0,1,300).cumsum()",
        "control": "step",
        "target": "walk_value",
        "expected_negative_control": True,
        "description": "Negative control: unseen pure Gaussian unit-root random walk (seed=999, n=300)",
    },
    {
        "file": "holdout_v750_sydney_solar_2022.csv",
        "kind": "openmeteo_daily",
        "url": "https://archive-api.open-meteo.com/v1/archive?latitude=-33.87&longitude=151.21&start_date=2022-01-01&end_date=2022-12-31&daily=shortwave_radiation_sum&timezone=UTC",
        "control": "day_index",
        "target": "shortwave_radiation_sum",
        "expected_negative_control": False,
        "description": "Unlabeled test: ERA5 daily shortwave solar radiation in Sydney (2022)",
    },
    {
        "file": "holdout_v750_lima_temp_2022.csv",
        "kind": "openmeteo_daily",
        "url": "https://archive-api.open-meteo.com/v1/archive?latitude=-12.05&longitude=-77.04&start_date=2022-01-01&end_date=2022-12-31&daily=temperature_2m_mean&timezone=UTC",
        "control": "day_index",
        "target": "temperature_2m_mean",
        "expected_negative_control": False,
        "description": "Unlabeled test: ERA5 daily mean 2m temperature in Lima (2022)",
    },
    {
        "file": "holdout_v750_usgs_eq_m45_2024.csv",
        "kind": "usgs_eq_daily_2024",
        "url": "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2024-01-01&endtime=2024-12-31&minmagnitude=4.5",
        "control": "day_index",
        "target": "n_events",
        "expected_negative_control": False,
        "description": "Unlabeled test: USGS global daily earthquake counts M>=4.5 (2024)",
    },
]


def _sha256_lf(path: Path) -> str:
    txt = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()


def _fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "universal-log-v750-holdout"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def prepare_holdout_v750() -> None:
    HOLDOUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_code = {rel: _sha256_lf(ROOT / rel) for rel in CORE_CODE_FILES}
    ds_entries = []

    for spec in COHORT_V750:
        out_csv = HOLDOUT_DIR / spec["file"]
        kind = spec["kind"]
        if kind == "openmeteo_hourly":
            j = json.loads(_fetch(spec["url"]).decode("utf-8"))
            vals = j["hourly"][spec["target"]]
            df = pd.DataFrame({spec["control"]: np.arange(len(vals)), spec["target"]: vals}).dropna()
        elif kind == "openmeteo_daily":
            j = json.loads(_fetch(spec["url"]).decode("utf-8"))
            vals = j["daily"][spec["target"]]
            df = pd.DataFrame({spec["control"]: np.arange(len(vals)), spec["target"]: vals}).dropna()
        elif kind == "seaborn_brain_3_1_lh":
            raw = _fetch(spec["url"]).decode("utf-8")
            bdf = pd.read_csv(io.StringIO(raw), header=[0, 1, 2], index_col=0)
            col = next(c for c in bdf.columns if str(c[0]) == "3" and str(c[1]) == "1" and str(c[2]) == "lh")
            vals = pd.to_numeric(bdf[col], errors="coerce").dropna().to_numpy(dtype=float)
            df = pd.DataFrame({spec["control"]: np.arange(len(vals)), spec["target"]: vals})
        elif kind == "synthetic_rw_seed999":
            rng = np.random.default_rng(999)
            vals = np.cumsum(rng.normal(0.0, 1.0, size=300))
            df = pd.DataFrame({spec["control"]: np.arange(300), spec["target"]: vals})
        elif kind == "usgs_eq_daily_2024":
            raw = _fetch(spec["url"]).decode("utf-8")
            edf = pd.read_csv(io.StringIO(raw))
            days = pd.to_datetime(edf["time"]).dt.date
            all_days = pd.date_range("2024-01-01", "2024-12-31", freq="D").date
            counts = days.value_counts()
            vals = [int(counts.get(d, 0)) for d in all_days]
            df = pd.DataFrame({spec["control"]: np.arange(len(vals)), spec["target"]: vals})
        else:
            raise ValueError(f"Unknown kind: {kind}")

        df.to_csv(out_csv, index=False, lineterminator="\n")
        entry = dict(spec)
        entry["n_rows"] = int(len(df))
        entry["sha256"] = _sha256_lf(out_csv)
        ds_entries.append(entry)
        print(f"[PREP v7.5.0] {spec['file']:44s} n={len(df):4d} sha={entry['sha256'][:12]}", flush=True)

    manifest = {
        "version": "7.5.0",
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "frozen_code_sha256": frozen_code,
        "protocol": "Columns, URLs, and negative-control flags fixed before download. analyze() NOT called during prepare. Any code/data hash mismatch aborts evaluation.",
        "datasets": ds_entries,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8", newline="\n")
    print(f"Wrote {MANIFEST_PATH} ({len(ds_entries)} datasets locked)")


def evaluate_holdout_v750() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for rel, expected in manifest["frozen_code_sha256"].items():
        actual = _sha256_lf(ROOT / rel)
        if actual != expected:
            raise SystemExit(f"CODE FREEZE BREACH on {rel}: {actual} != {expected}")
    print("Code freeze integrity v7.5.0: VERIFIED (7/7 core files match)")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for ds in manifest["datasets"]:
        csv_path = HOLDOUT_DIR / ds["file"]
        if _sha256_lf(csv_path) != ds["sha256"]:
            raise SystemExit(f"DATA HASH BREACH on {ds['file']}")
        stem = csv_path.stem
        cfg = UniversalConfig(mode="fast", seed=42, verbose=False)
        res = analyze(str(csv_path), control=ds["control"], target=ds["target"], config=cfg, output_dir=str(RESULTS_DIR / stem))
        sc = res.get("scan", {})
        gr = res.get("grade", {})
        wf = res.get("walk_forward", {})
        mw = res.get("falsification", {}).get("multi_window", {})
        ar = res.get("falsification", {}).get("ar1_surrogate_null", {})
        row = {
            "dataset": stem,
            "expected_negative_control": ds["expected_negative_control"],
            "n": res["universal_contract"]["n"],
            "detector": sc.get("detector"),
            "stat_kind": sc.get("stat_kind"),
            "threshold": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "p_screen": sc.get("p_screen"),
            "p_refined": sc.get("p_refined"),
            "p_channel_adjusted": sc.get("p_channel_adjusted"),
            "wf_f1": wf.get("mean_f1"),
            "mw_stability": mw.get("stability"),
            "surrogate_model": ar.get("surrogate_model"),
            "p_surrogate": ar.get("p_ar1_scan_corrected"),
            "grade": gr.get("grade"),
            "reasons": "; ".join(gr.get("reasons", [])),
        }
        rows.append(row)
        print(
            f"[EVAL v7.5.0] {stem:38s} | NEG={str(ds['expected_negative_control']):5s} | "
            f"det={str(row['detector']):16s} surr={str(row['surrogate_model']):15s} p_surr={row['p_surrogate']} | "
            f"T0={row['threshold']} d={row['cohen_d']:.2f} | GRADE={row['grade']}",
            flush=True,
        )

    out_csv = RESULTS_DIR / "holdout_blind_results.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {out_csv}")


def run_mauna_loa_showcase() -> None:
    """Option 3: Real-world external dataset showcase (NOAA GML Mauna Loa monthly CO2 1958-2024)."""
    import importlib.util

    SHOWCASE_DIR.mkdir(parents=True, exist_ok=True)
    url = "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv"
    raw = _fetch(url).decode("utf-8")
    lines = [ln for ln in raw.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    df_raw = pd.read_csv(io.StringIO("\n".join(lines)))
    df = df_raw[["decimal date", "average"]].rename(columns={"decimal date": "year_frac", "average": "co2_ppm"})
    df = df[df["co2_ppm"] > 0].dropna().reset_index(drop=True)
    csv_path = SHOWCASE_DIR / "mauna_loa_co2_monthly.csv"
    df.to_csv(csv_path, index=False, lineterminator="\n")
    print(f"\n[SHOWCASE] Downloaded NOAA Mauna Loa CO2: n={len(df)} ({df['year_frac'].iloc[0]:.2f} -> {df['year_frac'].iloc[-1]:.2f})")

    # Voie 3 (v7.5.0) with exploratory complexity diagnostics
    cfg = UniversalConfig(mode="fast", seed=42, verbose=False, run_complexity_diagnostics=True)
    res_v3 = analyze(str(csv_path), control="year_frac", target="co2_ppm", config=cfg, output_dir=str(SHOWCASE_DIR / "voie_3_v7.5.0"))

    # Voie 1.1 (v6.6.0 calibrated)
    v660_path = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"
    spec = importlib.util.spec_from_file_location("v660_show", v660_path)
    v660 = importlib.util.module_from_spec(spec)
    sys.modules["v660_show"] = v660
    spec.loader.exec_module(v660)
    res_v1b = v660.analyze_voie1_calibrated(
        str(csv_path), control="year_frac", target="co2_ppm", n_null=39, seed=42, output_dir=str(SHOWCASE_DIR / "voie_1_1_v6.6.0")
    )

    sc = res_v3["scan"]
    gr = res_v3["grade"]
    tl = res_v3["t_log_target"]
    h1b = res_v1b["holographic_tension_calibrated"]
    summary = {
        "dataset": "NOAA GML Mauna Loa Monthly CO2 (1958-2026)",
        "source_url": url,
        "n_months": int(len(df)),
        "span_years": [float(df["year_frac"].iloc[0]), float(df["year_frac"].iloc[-1])],
        "voie_3_v7.5.0": {
            "detector": sc.get("detector"),
            "threshold_year": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "p_adjusted": sc.get("p_channel_adjusted"),
            "grade": gr.get("grade"),
            "reasons": gr.get("reasons"),
            "t_log": tl.get("t_log"),
            "z_tlog": tl.get("z_score"),
            "p_tlog": tl.get("p_permutation"),
            "persistent_homology_h0": res_v3["estimators_by_flux"]["co2_ppm"].get("PersistentHomology"),
        },
        "voie_1_1_v6.6.0": {
            "elapsed_s": res_v1b.get("elapsed_seconds"),
            "T0_raw": res_v1b["threshold"]["T0_raw"],
            "L7b_verdict": res_v1b["L7b_robustesse"]["verdict"],
            "regime": h1b["dominant_regime"],
            "Delta_tension": h1b["Delta_tension"],
            "Delta_p_perm": h1b["Delta_calibrated_perm"]["p"],
            "Delta_p_ar1": h1b["Delta_calibrated_ar1"]["p"],
            "H0_UnionFind": h1b["D_vector"]["H0_UnionFind"],
            "csd_detected": res_v1b["csd_consensus"]["csd_detected"],
        },
    }
    (SHOWCASE_DIR / "showcase_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8", newline="\n")
    print("[SHOWCASE SUMMARY]", json.dumps(summary, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--evaluate", action="store_true")
    ap.add_argument("--showcase", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.all or args.prepare:
        prepare_holdout_v750()
    if args.all or args.evaluate:
        evaluate_holdout_v750()
    if args.all or args.showcase:
        run_mauna_loa_showcase()


if __name__ == "__main__":
    main()
