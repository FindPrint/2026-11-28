#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Gate sensitivity ablation (+-10%, +-20%) and blind SHA-256 holdout runner (v7.3.1)."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from universal_log.config import UniversalConfig  # noqa: E402
from universal_log.data import load_universal_dataset  # noqa: E402
from universal_log.detection import scan_structural_channels, scan_threshold  # noqa: E402
from universal_log.falsification import falsification_suite, grade_evidence, walk_forward  # noqa: E402
from universal_log.pipeline import (  # noqa: E402
    DEFAULT_ROUTING_GATES,
    _apply_channel_multiplicity,
    _auto_select_primary_scan,
    analyze,
)

CORE_FILES = [
    "universal_log/config.py",
    "universal_log/detection.py",
    "universal_log/falsification.py",
    "universal_log/pipeline.py",
    "universal_log/data.py",
    "universal_log/levels.py",
    "universal_log/stats.py",
]

# Unseen non-Rdatasets v7.3.1 holdout cohort committed (URL, control, target, no-break flag) before any fetch/plot/analysis
# Tuple format: (local_csv, kind, url, control, target, expected_negative_control, description)
HOLDOUT_SPECS_V731: List[Tuple[str, str, str, str, str, bool, str]] = [
    (
        "holdout_pacific_pressure.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=0.0&longitude=-140.0&start_date=2023-01-01&end_date=2023-12-31&daily=pressure_msl_mean&timezone=UTC",
        "day_index",
        "pressure_msl_mean",
        True,
        "Negative control: ERA5 daily mean sea-level pressure in equatorial central Pacific 0N 140W (2023, n=365)",
    ),
    (
        "holdout_brain_bold_1_1_lh.csv",
        "seaborn_brain",
        "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/brain_networks.csv",
        "tr_index",
        "bold_net1_node1_lh",
        True,
        "Negative control: resting-state human cortical fMRI BOLD signal network 1 node 1 left hemisphere",
    ),
    (
        "holdout_oslo_solar.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=59.91&longitude=10.75&start_date=2023-01-01&end_date=2023-12-31&daily=shortwave_radiation_sum&timezone=UTC",
        "day_index",
        "shortwave_radiation_sum",
        False,
        "ERA5 daily shortwave solar radiation in Oslo Norway (2023, n=365)",
    ),
    (
        "holdout_phoenix_temp.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=33.45&longitude=-112.07&start_date=2023-01-01&end_date=2023-12-31&daily=temperature_2m_mean&timezone=UTC",
        "day_index",
        "temperature_2m_mean",
        False,
        "ERA5 daily mean air temperature in Phoenix Arizona (2023, n=365)",
    ),
    (
        "holdout_usgs_eq_m5.csv",
        "usgs_eq_daily",
        "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2023-01-01&endtime=2023-12-31&minmagnitude=5.0",
        "day_index",
        "n_events",
        False,
        "USGS global daily earthquake counts M>=5.0 (2023, n=365)",
    ),
    (
        "holdout_uci_bike_day.csv",
        "uci_bike_day",
        "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip",
        "instant",
        "cnt",
        False,
        "UCI Bike Sharing daily total rentals in Washington DC (n=731)",
    ),
    (
        "holdout_uci_energy_t1.csv",
        "uci_energy_t1",
        "https://archive.ics.uci.edu/ml/machine-learning-databases/00374/energydata_complete.csv",
        "step_10min",
        "T1",
        False,
        "UCI Appliances Energy kitchen temperature T1 first 500 10-minute intervals",
    ),
    (
        "holdout_uci_air_no2.csv",
        "uci_air_no2",
        "https://archive.ics.uci.edu/static/public/360/air+quality.zip",
        "hour_index",
        "NO2(GT)",
        False,
        "UCI Air Quality hourly reference NO2(GT) first 500 valid readings",
    ),
]


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seen_datasets() -> List[Tuple[str, Path, Optional[str], Optional[str]]]:
    items: List[Tuple[str, Path, Optional[str], Optional[str]]] = []
    for p in sorted((PROJECT_ROOT / "datasets").glob("*.csv")):
        items.append((p.stem, p, None, None))
    meta_path = PROJECT_ROOT / "datasets_real" / "real_datasets_metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    for fname, info in sorted(meta.items()):
        p = PROJECT_ROOT / "datasets_real" / fname
        if p.exists():
            items.append((p.stem, p, info.get("control"), info.get("target")))
    return items


def run_ablation() -> None:
    """Vary every routing gate by -20%, -10%, +10%, +20% without modifying frozen pipeline."""
    out_dir = PROJECT_ROOT / "results" / "ablation"
    out_dir.mkdir(parents=True, exist_ok=True)
    datasets = _seen_datasets()
    print(f"Running frozen-code gate ablation across {len(datasets)} seen datasets...")

    # Precompute detector scans once per dataset (gates only change selection + falsif/grade)
    precomputed: Dict[str, Dict[str, Any]] = {}
    grade_cache: Dict[Tuple[str, str], Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]] = {}

    def _eval_with_gates(name: str, gates: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        st = precomputed[name]
        ds = st["ds"]
        cfg = st["cfg"]
        lvl = {k: (list(v) if isinstance(v, list) else v) for k, v in st["level_scan"].items()}
        struc = {
            ck: ({k: (list(v) if isinstance(v, list) else v) for k, v in cv.items()} if isinstance(cv, dict) else cv)
            for ck, cv in st["structural"].items()
        }
        best = _auto_select_primary_scan(ds, lvl, struc, cfg, gates=gates)
        _apply_channel_multiplicity(best, lvl, struc, cfg.detection_mode)
        det = str(best.get("detector", "level_shift"))
        cache_key = (name, det)
        if cache_key not in grade_cache:
            falsif = falsification_suite(ds, best, cfg)
            wf = walk_forward(ds, best, cfg)
            grade_cache[cache_key] = (falsif, wf, grade_evidence(best, falsif, wf, cfg))
        falsif, wf, grade = grade_cache[cache_key]
        # Re-evaluate grade if best['p_channel_adjusted'] differs from cached scan
        grade = grade_evidence(best, falsif, wf, cfg)
        return {
            "detector": det,
            "threshold": best.get("control_value"),
            "grade": grade["grade"],
            "p_adj": best.get("p_channel_adjusted"),
        }

    for name, path, ctrl_col, tgt_col in datasets:
        cfg = UniversalConfig(mode="fast", seed=42, verbose=False)
        df = pd.read_csv(path)
        src_hash = _sha256_file(path)
        ds = load_universal_dataset(df, control=ctrl_col, target=tgt_col, source_name=str(path), source_hash=src_hash)
        if cfg.use_relative_windows:
            ws = sorted({
                max(cfg.min_group * 2, ds.n // 10),
                max(cfg.min_group * 2, ds.n // 5),
                max(cfg.min_group * 2, ds.n // 3),
            })
            ws = [w for w in ws if w < ds.n // 2]
            if ws:
                cfg.window_sizes = ws
        w_sm = cfg.window_sizes[0] if cfg.window_sizes else 80
        w_lg = cfg.window_sizes[-1] if cfg.window_sizes else max(w_sm, ds.n // 3)
        lvl = scan_threshold(
            ds.control, ds.target, window=w_sm, min_group=cfg.min_group,
            seed=cfg.seed, n_boot=cfg.n_bootstrap, n_perm=cfg.n_permutations,
            n_scan_perm=cfg.n_scan_permutations, compute_scan_p=True,
            n_refined_perm=int(cfg.n_scan_refined_permutations),
        )
        struc = scan_structural_channels(
            ds.control, ds.target, w_small=w_sm, w_large=w_lg,
            min_group=cfg.min_group, n_perm=int(cfg.n_scan_permutations), seed=cfg.seed,
            n_refined_perm=int(cfg.n_scan_refined_permutations),
        )
        precomputed[name] = {"ds": ds, "cfg": cfg, "level_scan": lvl, "structural": struc}

    baselines = {name: _eval_with_gates(name, gates=None) for name, _, _, _ in datasets}
    detailed_rows: List[Dict[str, Any]] = []
    summary_rows: List[Dict[str, Any]] = []

    for gate_name, base_val in DEFAULT_ROUTING_GATES.items():
        for pct in (-20, -10, 10, 20):
            new_val = base_val * (1.0 + pct / 100.0)
            switches, loc_changes, grade_changes, drops, rises = 0, 0, 0, 0, 0
            affected: List[str] = []
            rank_map = {"A": 4, "B": 3, "C": 2, "D": 1}
            for name, _, _, _ in datasets:
                base = baselines[name]
                pert = _eval_with_gates(name, gates={gate_name: new_val})
                det_changed = pert["detector"] != base["detector"]
                bt, pt = base["threshold"], pert["threshold"]
                loc_same = (
                    (bt is None and pt is None)
                    or (isinstance(bt, (int, float)) and isinstance(pt, (int, float)) and math.isclose(float(bt), float(pt), rel_tol=1e-9, abs_tol=1e-9))
                )
                g_changed = pert["grade"] != base["grade"]
                switches += int(det_changed)
                loc_changes += int(not loc_same)
                grade_changes += int(g_changed)
                if rank_map[pert["grade"]] < rank_map[base["grade"]]:
                    drops += 1
                elif rank_map[pert["grade"]] > rank_map[base["grade"]]:
                    rises += 1
                if det_changed or not loc_same or g_changed:
                    affected.append(f"{name}:{base['detector']}({base['grade']})->{pert['detector']}({pert['grade']})")
                detailed_rows.append({
                    "gate": gate_name,
                    "pct_delta": pct,
                    "base_val": base_val,
                    "perturbed_val": round(new_val, 6),
                    "dataset": name,
                    "det_before": base["detector"],
                    "det_after": pert["detector"],
                    "thr_before": bt,
                    "thr_after": pt,
                    "loc_unchanged": loc_same,
                    "grade_before": base["grade"],
                    "grade_after": pert["grade"],
                    "grade_unchanged": not g_changed,
                })
            summary_rows.append({
                "gate": gate_name,
                "pct_delta": pct,
                "base_val": base_val,
                "perturbed_val": round(new_val, 6),
                "n_datasets": len(datasets),
                "n_detector_switches": switches,
                "n_loc_changed": loc_changes,
                "n_grade_changed": grade_changes,
                "n_grade_dropped": drops,
                "n_grade_rose": rises,
                "affected": "; ".join(affected),
            })

    pd.DataFrame(detailed_rows).to_csv(out_dir / "gate_ablation_detailed.csv", index=False)
    df_sum = pd.DataFrame(summary_rows)
    df_sum.to_csv(out_dir / "gate_ablation_summary.csv", index=False)
    print(df_sum.to_string(index=False))


def _fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "universal-log-v731-holdout"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP {resp.status} fetching {url}")
        return resp.read()


def _extract_holdout_df(kind: str, url: str, ctrl: str, tgt: str) -> pd.DataFrame:
    raw = _fetch_bytes(url)
    if kind == "openmeteo_json":
        payload = json.loads(raw.decode("utf-8"))
        daily = payload["daily"]
        vals = np.asarray(daily[tgt], dtype=float)
        df = pd.DataFrame({ctrl: np.arange(len(vals), dtype=float), tgt: vals})
        return df.dropna().reset_index(drop=True)
    if kind == "seaborn_brain":
        df_b = pd.read_csv(io.BytesIO(raw), header=[0, 1, 2], index_col=0)
        vals = pd.to_numeric(df_b[("1", "1", "lh")], errors="coerce")
        df = pd.DataFrame({ctrl: np.arange(len(vals), dtype=float), tgt: vals.to_numpy(dtype=float)})
        return df.dropna().reset_index(drop=True)
    if kind == "usgs_eq_daily":
        df_eq = pd.read_csv(io.BytesIO(raw))
        df_eq["day"] = pd.to_datetime(df_eq["time"], utc=True).dt.strftime("%Y-%m-%d")
        counts = df_eq.groupby("day").size()
        idx_days = pd.date_range("2023-01-01", "2023-12-31", freq="D").strftime("%Y-%m-%d")
        daily_counts = np.array([float(counts.get(d, 0)) for d in idx_days], dtype=float)
        return pd.DataFrame({ctrl: np.arange(len(idx_days), dtype=float), tgt: daily_counts})
    if kind == "uci_bike_day":
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            df_d = pd.read_csv(zf.open("day.csv"))
        return df_d[[ctrl, tgt]].dropna().reset_index(drop=True)
    if kind == "uci_energy_t1":
        df_e = pd.read_csv(io.BytesIO(raw)).iloc[:500].copy()
        df_e[ctrl] = np.arange(len(df_e), dtype=float)
        return df_e[[ctrl, tgt]].dropna().reset_index(drop=True)
    if kind == "uci_air_no2":
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            df_a = pd.read_csv(zf.open("AirQualityUCI.csv"), sep=";", decimal=",")
        s = pd.to_numeric(df_a[tgt], errors="coerce").replace(-200.0, np.nan).dropna().iloc[:500]
        return pd.DataFrame({ctrl: np.arange(len(s), dtype=float), tgt: s.to_numpy(dtype=float)})
    raise ValueError(f"Unknown holdout extractor kind: {kind}")


# v7.3.2 cohort. URLs, columns, and negative-control flags are fixed here before any fetch or grade.
# None of these series appear in datasets_holdout/ or datasets_holdout_v731/.
HOLDOUT_SPECS_V732: List[Tuple[str, str, str, str, str, bool, str]] = [
    (
        "holdout_hourly_pressure_midatlantic.csv",
        "openmeteo_hourly",
        "https://archive-api.open-meteo.com/v1/archive?latitude=35&longitude=-40&start_date=2024-06-01&end_date=2024-06-14&hourly=pressure_msl&timezone=UTC",
        "hour_index",
        "pressure_msl",
        True,
        "Negative control: two weeks of hourly sea-level pressure at 35N 40W (2024-06-01 to 2024-06-14), a short weather window with no multi-year regime",
    ),
    (
        "holdout_hourly_temp_central_pacific.csv",
        "openmeteo_hourly",
        "https://archive-api.open-meteo.com/v1/archive?latitude=10&longitude=160&start_date=2024-03-01&end_date=2024-03-14&hourly=temperature_2m&timezone=UTC",
        "hour_index",
        "temperature_2m",
        True,
        "Negative control: two weeks of hourly 2 m temperature at 10N 160E (2024-03-01 to 2024-03-14). FRED DEXUSEU did not answer; this series replaces it before any grade was read. A 14-day tropical window has no seasonal swing inside the file.",
    ),
    (
        "holdout_reykjavik_sunshine_2019.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=64.15&longitude=-21.94&start_date=2019-01-01&end_date=2019-12-31&daily=sunshine_duration&timezone=UTC",
        "day_index",
        "sunshine_duration",
        False,
        "Unlabeled test: ERA5 daily sunshine duration in Reykjavik during 2019",
    ),
    (
        "holdout_manaus_precip_2022.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=-3.12&longitude=-60.02&start_date=2022-01-01&end_date=2022-12-31&daily=precipitation_sum&timezone=UTC",
        "day_index",
        "precipitation_sum",
        False,
        "Unlabeled test: ERA5 daily precipitation sum in Manaus during 2022",
    ),
]


HOLDOUT_SPECS_V740: List[Tuple[str, str, str, str, str, bool, str]] = [
    (
        "holdout_v740_south_atlantic_pressure.csv",
        "openmeteo_hourly",
        "https://archive-api.open-meteo.com/v1/archive?latitude=-30&longitude=-20&start_date=2024-08-01&end_date=2024-08-14&hourly=pressure_msl&timezone=UTC",
        "hour_index",
        "pressure_msl",
        True,
        "Negative control: two weeks hourly sea-level pressure in South Atlantic 30S 20W (Aug 2024)",
    ),
    (
        "holdout_v740_indian_ocean_temp.csv",
        "openmeteo_hourly",
        "https://archive-api.open-meteo.com/v1/archive?latitude=-15&longitude=75&start_date=2024-05-01&end_date=2024-05-14&hourly=temperature_2m&timezone=UTC",
        "hour_index",
        "temperature_2m",
        True,
        "Negative control: two weeks hourly 2m temperature in Indian Ocean 15S 75E (May 2024)",
    ),
    (
        "holdout_v740_brain_net2_rh.csv",
        "seaborn_brain_2_1_rh",
        "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/brain_networks.csv",
        "tr_index",
        "bold_net2_node1_rh",
        True,
        "Negative control: resting-state human cortical fMRI BOLD network 2 node 1 right hemisphere",
    ),
    (
        "holdout_v740_tokyo_solar_2021.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=35.68&longitude=139.77&start_date=2021-01-01&end_date=2021-12-31&daily=shortwave_radiation_sum&timezone=UTC",
        "day_index",
        "shortwave_radiation_sum",
        False,
        "Unlabeled test: ERA5 daily shortwave solar radiation in Tokyo (2021)",
    ),
    (
        "holdout_v740_nairobi_rain_2021.csv",
        "openmeteo_json",
        "https://archive-api.open-meteo.com/v1/archive?latitude=-1.29&longitude=36.82&start_date=2021-01-01&end_date=2021-12-31&daily=precipitation_sum&timezone=UTC",
        "day_index",
        "precipitation_sum",
        False,
        "Unlabeled test: ERA5 daily precipitation sum in Nairobi (2021)",
    ),
    (
        "holdout_v740_usgs_eq_m45_2022.csv",
        "usgs_eq_daily_2022",
        "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=2022-01-01&endtime=2022-12-31&minmagnitude=4.5",
        "day_index",
        "n_events",
        False,
        "Unlabeled test: USGS global daily earthquake counts M>=4.5 (2022)",
    ),
]


def _extract_holdout_df_v732(kind: str, url: str, ctrl: str, tgt: str) -> pd.DataFrame:
    raw = _fetch_bytes(url)
    if kind == "openmeteo_hourly":
        payload = json.loads(raw.decode("utf-8"))
        hourly = payload["hourly"]
        vals = np.asarray(hourly[tgt], dtype=float)
        df = pd.DataFrame({ctrl: np.arange(len(vals), dtype=float), tgt: vals})
        return df.dropna().reset_index(drop=True)
    if kind == "seaborn_brain_2_1_rh":
        df_b = pd.read_csv(io.BytesIO(raw), header=[0, 1, 2], index_col=0)
        vals = pd.to_numeric(df_b[("2", "1", "rh")], errors="coerce")
        df = pd.DataFrame({ctrl: np.arange(len(vals), dtype=float), tgt: vals.to_numpy(dtype=float)})
        return df.dropna().reset_index(drop=True)
    if kind == "usgs_eq_daily_2022":
        df_eq = pd.read_csv(io.BytesIO(raw))
        df_eq["day"] = pd.to_datetime(df_eq["time"], utc=True).dt.strftime("%Y-%m-%d")
        counts = df_eq.groupby("day").size()
        idx_days = pd.date_range("2022-01-01", "2022-12-31", freq="D").strftime("%Y-%m-%d")
        daily_counts = np.array([float(counts.get(d, 0)) for d in idx_days], dtype=float)
        return pd.DataFrame({ctrl: np.arange(len(idx_days), dtype=float), tgt: daily_counts})
    if kind == "fred_log_return":
        df_f = pd.read_csv(io.BytesIO(raw))
        value_col = [c for c in df_f.columns if c != "DATE"][0]
        level = pd.to_numeric(df_f[value_col], errors="coerce").dropna()
        log_ret = np.diff(np.log(level.to_numpy(dtype=float)))
        log_ret = log_ret[np.isfinite(log_ret)]
        return pd.DataFrame({ctrl: np.arange(len(log_ret), dtype=float), tgt: log_ret})
    return _extract_holdout_df(kind, url, ctrl, tgt)


def prepare_blind_holdout_v740() -> None:
    """Lock v7.4.0 code hashes and download a fresh unseen cohort without reading grades."""
    hdir = PROJECT_ROOT / "datasets_holdout_v740"
    hdir.mkdir(parents=True, exist_ok=True)
    manifest: Dict[str, Any] = {
        "version": "7.4.0",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "frozen_code_sha256": {f: _sha256_file(PROJECT_ROOT / f) for f in CORE_FILES},
        "protocol": (
            "Columns, URLs, and negative-control flags were fixed before any download. "
            "analyze() is not called here. Any code/data hash mismatch aborts evaluation."
        ),
        "datasets": [],
    }
    for fname, kind, url, ctrl, tgt, is_neg, desc in HOLDOUT_SPECS_V740:
        sub = _extract_holdout_df_v732(kind, url, ctrl, tgt)
        fpath = hdir / fname
        sub.to_csv(fpath, index=False)
        manifest["datasets"].append({
            "file": fname,
            "kind": kind,
            "url": url,
            "control": ctrl,
            "target": tgt,
            "expected_negative_control": bool(is_neg),
            "n_rows": int(len(sub)),
            "description": desc,
            "sha256": _sha256_file(fpath),
        })
    mpath = hdir / "HOLDOUT_MANIFEST.sha256"
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Pre-committed {len(manifest['datasets'])} blind v7.4.0 holdout files & code hashes -> {mpath}")


def evaluate_blind_holdout_v740() -> None:
    """Verify the v7.4.0 code/data SHA-256 freeze, then evaluate the fresh cohort once."""
    hdir = PROJECT_ROOT / "datasets_holdout_v740"
    mpath = hdir / "HOLDOUT_MANIFEST.sha256"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    if manifest.get("version") != "7.4.0":
        raise RuntimeError(f"Refusing to evaluate manifest version {manifest.get('version')}")

    for f, expected in manifest["frozen_code_sha256"].items():
        actual = _sha256_file(PROJECT_ROOT / f)
        if actual != expected:
            raise RuntimeError(f"Code freeze violated on {f}: {actual} != {expected}")
    for entry in manifest["datasets"]:
        actual = _sha256_file(hdir / entry["file"])
        if actual != entry["sha256"]:
            raise RuntimeError(f"Holdout tamper mismatch on {entry['file']}")

    out_root = PROJECT_ROOT / "results" / "holdout_v740"
    out_root.mkdir(parents=True, exist_ok=True)
    rows: List[Dict[str, Any]] = []
    for entry in manifest["datasets"]:
        fpath = hdir / entry["file"]
        odir = out_root / fpath.stem
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(odir), verbose=False)
        res = analyze(fpath, control=entry["control"], target=entry["target"], config=cfg)
        sc = res["scan"]
        gr = res["grade"]
        rows.append({
            "dataset": fpath.stem,
            "expected_negative_control": bool(entry.get("expected_negative_control", False)),
            "url": entry["url"],
            "control": entry["control"],
            "target": entry["target"],
            "n": res["universal_contract"]["n"],
            "detector": sc.get("detector"),
            "stat_kind": sc.get("stat_kind"),
            "threshold": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "null_model": sc.get("null_model"),
            "n_channels_family": sc.get("n_channels_family"),
            "p_screen": sc.get("p_screen"),
            "p_refined": sc.get("p_refined"),
            "n_scan_perm_used": sc.get("n_scan_perm_used"),
            "p_channel_raw": sc.get("p_channel_raw"),
            "p_channel_adjusted": sc.get("p_channel_adjusted"),
            "wf_f1": res["walk_forward"].get("mean_f1"),
            "mw_stability": res["falsification"]["multi_window"]["stability"],
            "surrogate_model": res["falsification"].get("ar1_surrogate_null", {}).get("surrogate_model", "ar1"),
            "grade": gr["grade"],
            "reasons": "; ".join(gr.get("reasons", [])),
        })
        neg_tag = "NEG-CTRL" if entry.get("expected_negative_control") else "TEST    "
        _f = lambda v: float(v) if v is not None else float("nan")
        print(
            f"[{gr['grade']}] ({neg_tag}) {fpath.stem:40s} | n={res['universal_contract']['n']:4d} | "
            f"det={str(sc.get('detector')):18s} | thr={_f(sc.get('control_value')):8.2f} | "
            f"d={_f(sc.get('cohen_d')):6.2f} | p_adj={_f(sc.get('p_channel_adjusted')):.4f}"
        )

    df_out = pd.DataFrame(rows)
    df_out.to_csv(out_root / "holdout_blind_results.csv", index=False)
    print(f"Blind v7.4.0 holdout results written once -> {out_root / 'holdout_blind_results.csv'}")


def prepare_blind_holdout_v732() -> None:
    """Lock v7.3.2 code hashes and download a fresh cohort without reading any grade."""
    hdir = PROJECT_ROOT / "datasets_holdout_v732"
    hdir.mkdir(parents=True, exist_ok=True)
    manifest: Dict[str, Any] = {
        "version": "7.3.2",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "frozen_code_sha256": {f: _sha256_file(PROJECT_ROOT / f) for f in CORE_FILES},
        "protocol": (
            "Columns, URLs, and negative-control flags were written before this download. "
            "analyze() is not called here. A later hash mismatch must abort evaluation."
        ),
        "datasets": [],
    }
    for fname, kind, url, ctrl, tgt, is_neg, desc in HOLDOUT_SPECS_V732:
        sub = _extract_holdout_df_v732(kind, url, ctrl, tgt)
        fpath = hdir / fname
        sub.to_csv(fpath, index=False)
        manifest["datasets"].append({
            "file": fname,
            "kind": kind,
            "url": url,
            "control": ctrl,
            "target": tgt,
            "expected_negative_control": bool(is_neg),
            "n_rows": int(len(sub)),
            "description": desc,
            "sha256": _sha256_file(fpath),
        })
    mpath = hdir / "HOLDOUT_MANIFEST.sha256"
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Pre-committed {len(manifest['datasets'])} blind v7.3.2 holdout files & code hashes -> {mpath}")


def evaluate_blind_holdout_v732() -> None:
    """Verify the v7.3.2 freeze, then evaluate the fresh cohort once."""
    hdir = PROJECT_ROOT / "datasets_holdout_v732"
    mpath = hdir / "HOLDOUT_MANIFEST.sha256"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    if manifest.get("version") != "7.3.2":
        raise RuntimeError(f"Refusing to evaluate manifest version {manifest.get('version')}")

    for f, expected in manifest["frozen_code_sha256"].items():
        actual = _sha256_file(PROJECT_ROOT / f)
        if actual != expected:
            raise RuntimeError(f"Code freeze violated on {f}: {actual} != {expected}")
    for entry in manifest["datasets"]:
        actual = _sha256_file(hdir / entry["file"])
        if actual != entry["sha256"]:
            raise RuntimeError(f"Holdout tamper mismatch on {entry['file']}")

    out_root = PROJECT_ROOT / "results" / "holdout_v732"
    out_root.mkdir(parents=True, exist_ok=True)
    rows: List[Dict[str, Any]] = []
    for entry in manifest["datasets"]:
        fpath = hdir / entry["file"]
        odir = out_root / fpath.stem
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(odir), verbose=False)
        res = analyze(fpath, control=entry["control"], target=entry["target"], config=cfg)
        sc = res["scan"]
        gr = res["grade"]
        rows.append({
            "dataset": fpath.stem,
            "expected_negative_control": bool(entry.get("expected_negative_control", False)),
            "url": entry["url"],
            "control": entry["control"],
            "target": entry["target"],
            "n": res["universal_contract"]["n"],
            "detector": sc.get("detector"),
            "stat_kind": sc.get("stat_kind"),
            "threshold": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "null_model": sc.get("null_model"),
            "n_channels_family": sc.get("n_channels_family"),
            "p_screen": sc.get("p_screen"),
            "p_refined": sc.get("p_refined"),
            "n_scan_perm_used": sc.get("n_scan_perm_used"),
            "p_channel_raw": sc.get("p_channel_raw"),
            "p_channel_adjusted": sc.get("p_channel_adjusted"),
            "wf_f1": res["walk_forward"].get("mean_f1"),
            "mw_stability": res["falsification"]["multi_window"]["stability"],
            "grade": gr["grade"],
            "reasons": "; ".join(gr.get("reasons", [])),
        })
        neg_tag = "NEG-CTRL" if entry.get("expected_negative_control") else "TEST    "
        _f = lambda v: float(v) if v is not None else float("nan")
        print(
            f"[{gr['grade']}] ({neg_tag}) {fpath.stem:40s} | n={res['universal_contract']['n']:4d} | "
            f"det={str(sc.get('detector')):18s} | thr={_f(sc.get('control_value')):8.2f} | "
            f"d={_f(sc.get('cohen_d')):6.2f} | p_adj={_f(sc.get('p_channel_adjusted')):.4f}"
        )

    df_out = pd.DataFrame(rows)
    df_out.to_csv(out_root / "holdout_blind_results.csv", index=False)
    print(f"Blind v7.3.2 holdout results written once -> {out_root / 'holdout_blind_results.csv'}")


def prepare_blind_holdout() -> None:
    """Lock code SHA-256 hashes and download non-Rdatasets holdout series WITHOUT reading grades."""
    hdir = PROJECT_ROOT / "datasets_holdout_v731"
    hdir.mkdir(parents=True, exist_ok=True)
    manifest: Dict[str, Any] = {
        "version": "7.3.1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "frozen_code_sha256": {f: _sha256_file(PROJECT_ROOT / f) for f in CORE_FILES},
        "datasets": [],
    }
    for fname, kind, url, ctrl, tgt, is_neg, desc in HOLDOUT_SPECS_V731:
        sub = _extract_holdout_df(kind, url, ctrl, tgt)
        fpath = hdir / fname
        sub.to_csv(fpath, index=False)
        manifest["datasets"].append({
            "file": fname,
            "kind": kind,
            "url": url,
            "control": ctrl,
            "target": tgt,
            "expected_negative_control": bool(is_neg),
            "n_rows": int(len(sub)),
            "description": desc,
            "sha256": _sha256_file(fpath),
        })
    mpath = hdir / "HOLDOUT_MANIFEST.sha256"
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Pre-committed {len(manifest['datasets'])} blind v7.3.1 holdout files & code hashes -> {mpath}")


def evaluate_blind_holdout() -> None:
    """Verify code/data SHA-256 integrity, then evaluate unseen v7.3.1 holdout cohort ONCE."""
    hdir = PROJECT_ROOT / "datasets_holdout_v731"
    mpath = hdir / "HOLDOUT_MANIFEST.sha256"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))

    for f, expected in manifest["frozen_code_sha256"].items():
        actual = _sha256_file(PROJECT_ROOT / f)
        if actual != expected:
            raise RuntimeError(f"Code freeze violated on {f}: {actual} != {expected}")
    for entry in manifest["datasets"]:
        actual = _sha256_file(hdir / entry["file"])
        if actual != entry["sha256"]:
            raise RuntimeError(f"Holdout tamper mismatch on {entry['file']}")

    out_root = PROJECT_ROOT / "results" / "holdout_v731"
    out_root.mkdir(parents=True, exist_ok=True)
    rows: List[Dict[str, Any]] = []
    for entry in manifest["datasets"]:
        fpath = hdir / entry["file"]
        odir = out_root / fpath.stem
        cfg = UniversalConfig(mode="fast", seed=42, output_dir=str(odir), verbose=False)
        res = analyze(fpath, control=entry["control"], target=entry["target"], config=cfg)
        sc = res["scan"]
        gr = res["grade"]
        rows.append({
            "dataset": fpath.stem,
            "expected_negative_control": bool(entry.get("expected_negative_control", False)),
            "url": entry["url"],
            "control": entry["control"],
            "target": entry["target"],
            "n": res["universal_contract"]["n"],
            "detector": sc.get("detector"),
            "stat_kind": sc.get("stat_kind"),
            "threshold": sc.get("control_value"),
            "cohen_d": sc.get("cohen_d"),
            "null_model": sc.get("null_model"),
            "n_channels_family": sc.get("n_channels_family"),
            "p_screen": sc.get("p_screen"),
            "p_refined": sc.get("p_refined"),
            "n_scan_perm_used": sc.get("n_scan_perm_used"),
            "p_channel_raw": sc.get("p_channel_raw"),
            "p_channel_adjusted": sc.get("p_channel_adjusted"),
            "wf_f1": res["walk_forward"].get("mean_f1"),
            "mw_stability": res["falsification"]["multi_window"]["stability"],
            "grade": gr["grade"],
            "reasons": "; ".join(gr.get("reasons", [])),
        })
        neg_tag = "NEG-CTRL" if entry.get("expected_negative_control") else "TEST    "
        _f = lambda v: float(v) if v is not None else float("nan")
        print(
            f"[{gr['grade']}] ({neg_tag}) {fpath.stem:28s} | n={res['universal_contract']['n']:3d} | "
            f"det={str(sc.get('detector')):18s} | thr={_f(sc.get('control_value')):8.2f} | "
            f"d={_f(sc.get('cohen_d')):6.2f} | p_scr={_f(sc.get('p_screen')):.4f} | "
            f"p_ref={_f(sc.get('p_refined')):.4f} | p_adj={_f(sc.get('p_channel_adjusted')):.4f}"
        )

    df_out = pd.DataFrame(rows)
    df_out.to_csv(out_root / "holdout_blind_results.csv", index=False)
    print(f"Blind holdout results written cleanly once -> {out_root / 'holdout_blind_results.csv'}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ablation", action="store_true")
    ap.add_argument("--prepare-holdout", action="store_true")
    ap.add_argument("--evaluate-holdout", action="store_true")
    ap.add_argument("--prepare-holdout-v732", action="store_true")
    ap.add_argument("--evaluate-holdout-v732", action="store_true")
    ap.add_argument("--prepare-holdout-v740", action="store_true")
    ap.add_argument("--evaluate-holdout-v740", action="store_true")
    args = ap.parse_args()
    if args.ablation:
        run_ablation()
    if args.prepare_holdout:
        prepare_blind_holdout()
    if args.evaluate_holdout:
        evaluate_blind_holdout()
    if args.prepare_holdout_v732:
        prepare_blind_holdout_v732()
    if args.evaluate_holdout_v732:
        evaluate_blind_holdout_v732()
    if args.prepare_holdout_v740:
        prepare_blind_holdout_v740()
    if args.evaluate_holdout_v740:
        evaluate_blind_holdout_v740()
