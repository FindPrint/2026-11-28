# -*- coding: utf-8 -*-
"""Option D — Multi-Domain External Real-World Case Studies (Voie 3 v7.5.0 + Voie 1.1 v6.6.0).

Downloads four iconic, unseen, publicly archived empirical datasets from distinct
scientific domains and analyzes each with both:
  - Voie 3 (UNIVERSAL_LOG v7.5.0, --complexity-diagnostics enabled)
  - Voie 1.1 (Calibrated Holographic v6.6.0)

Datasets:
  1. NASA GISS GISTEMP v4 Global Land-Ocean Temperature Anomaly (1880-2025, annual)
  2. NOAA GML Global Atmospheric Methane CH4 (1983-2026, monthly; famous 2007 post-plateau surge)
  3. USGS Global Major Earthquakes M >= 6.0 (2000-2025, monthly counts)
  4. OWID World CO2 Emissions per Capita (1850-2024, annual; industrial acceleration)

Usage:
    python tests/run_real_case_studies.py
"""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from universal_log import UniversalConfig, __version__, analyze  # noqa: E402

OUT_DIR = ROOT / "results" / "real_case_studies"


def _load_v660():
    p = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"
    spec = importlib.util.spec_from_file_location("v660_cal_optd", p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules["v660_cal_optd"] = mod
    spec.loader.exec_module(mod)
    return mod


def _fetch_text(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "UNIVERSAL_LOG/7.5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_all_case_datasets() -> List[Dict[str, Any]]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cases: List[Dict[str, Any]] = []

    # 1. NASA GISTEMP v4 Global Land-Ocean Temperature Anomaly (Annual J-D)
    url_giss = "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv"
    txt_giss = _fetch_text(url_giss)
    df_giss_raw = pd.read_csv(io.StringIO(txt_giss), skiprows=1)
    df_giss = df_giss_raw[["Year", "J-D"]].copy()
    df_giss["Year"] = pd.to_numeric(df_giss["Year"], errors="coerce")
    df_giss["temp_anomaly_c"] = pd.to_numeric(df_giss["J-D"], errors="coerce")
    df_giss = df_giss[["Year", "temp_anomaly_c"]].dropna().sort_values("Year").reset_index(drop=True)
    p_giss = OUT_DIR / "nasa_gistemp_global_temp.csv"
    df_giss.to_csv(p_giss, index=False, lineterminator="\n")
    cases.append(
        {
            "id": "nasa_gistemp_global_temp",
            "title": "NASA GISTEMP v4 Global Temperature Anomaly (1880-2025)",
            "domain": "Climatology",
            "source_url": url_giss,
            "csv_path": p_giss,
            "control": "Year",
            "target": "temp_anomaly_c",
            "n": len(df_giss),
            "span": [float(df_giss["Year"].iloc[0]), float(df_giss["Year"].iloc[-1])],
        }
    )

    # 2. NOAA GML Global Atmospheric Methane CH4 (monthly)
    url_ch4 = "https://gml.noaa.gov/webdata/ccgg/trends/ch4/ch4_mm_gl.csv"
    txt_ch4 = _fetch_text(url_ch4)
    lines_ch4 = [ln for ln in txt_ch4.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    df_ch4_raw = pd.read_csv(io.StringIO("\n".join(lines_ch4)))
    df_ch4 = df_ch4_raw[["decimal", "average"]].copy()
    df_ch4.columns = ["decimal_year", "ch4_ppb"]
    df_ch4["decimal_year"] = pd.to_numeric(df_ch4["decimal_year"], errors="coerce")
    df_ch4["ch4_ppb"] = pd.to_numeric(df_ch4["ch4_ppb"], errors="coerce")
    df_ch4 = df_ch4[df_ch4["ch4_ppb"] > 0].dropna().sort_values("decimal_year").reset_index(drop=True)
    p_ch4 = OUT_DIR / "noaa_global_ch4_monthly.csv"
    df_ch4.to_csv(p_ch4, index=False, lineterminator="\n")
    cases.append(
        {
            "id": "noaa_global_ch4_monthly",
            "title": "NOAA GML Global Atmospheric Methane CH4 (1983-2026)",
            "domain": "Atmospheric Chemistry",
            "source_url": url_ch4,
            "csv_path": p_ch4,
            "control": "decimal_year",
            "target": "ch4_ppb",
            "n": len(df_ch4),
            "span": [round(float(df_ch4["decimal_year"].iloc[0]), 2), round(float(df_ch4["decimal_year"].iloc[-1]), 2)],
        }
    )

    # 3. USGS Global Major Earthquakes M >= 6.0 (monthly counts, 2000-2025)
    url_eq = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query"
        "?format=csv&starttime=2000-01-01&endtime=2025-12-31&minmagnitude=6.0"
    )
    txt_eq = _fetch_text(url_eq)
    df_eq_raw = pd.read_csv(io.StringIO(txt_eq), usecols=["time", "mag"])
    dt = pd.to_datetime(df_eq_raw["time"], utc=True, errors="coerce").dropna()
    ym = dt.dt.to_period("M")
    all_months = pd.period_range("2000-01", "2025-12", freq="M")
    counts = ym.value_counts().reindex(all_months, fill_value=0)
    dec_years = [p.year + (p.month - 0.5) / 12.0 for p in all_months]
    df_eq = pd.DataFrame({"decimal_year": np.round(dec_years, 4), "eq_m6_count": counts.values.astype(float)})
    p_eq = OUT_DIR / "usgs_global_eq_m6_monthly.csv"
    df_eq.to_csv(p_eq, index=False, lineterminator="\n")
    cases.append(
        {
            "id": "usgs_global_eq_m6_monthly",
            "title": "USGS Global Major Earthquakes M>=6.0 Monthly (2000-2025)",
            "domain": "Seismology",
            "source_url": url_eq,
            "csv_path": p_eq,
            "control": "decimal_year",
            "target": "eq_m6_count",
            "n": len(df_eq),
            "span": [2000.0, 2025.96],
        }
    )

    # 4. OWID World CO2 Emissions per Capita (1850-2024)
    url_owid = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
    txt_owid = _fetch_text(url_owid, timeout=45)
    df_owid_raw = pd.read_csv(io.StringIO(txt_owid), usecols=["country", "year", "co2_per_capita"])
    df_w = df_owid_raw[df_owid_raw["country"] == "World"][["year", "co2_per_capita"]].copy()
    df_w["year"] = pd.to_numeric(df_w["year"], errors="coerce")
    df_w["co2_per_capita"] = pd.to_numeric(df_w["co2_per_capita"], errors="coerce")
    df_w = df_w[df_w["year"] >= 1850].dropna().sort_values("year").reset_index(drop=True)
    p_owid = OUT_DIR / "owid_world_co2_per_capita.csv"
    df_w.to_csv(p_owid, index=False, lineterminator="\n")
    cases.append(
        {
            "id": "owid_world_co2_per_capita",
            "title": "OWID World CO2 Emissions per Capita (1850-2024)",
            "domain": "Industrial Macro-Energy",
            "source_url": url_owid,
            "csv_path": p_owid,
            "control": "year",
            "target": "co2_per_capita",
            "n": len(df_w),
            "span": [float(df_w["year"].iloc[0]), float(df_w["year"].iloc[-1])],
        }
    )

    return cases


def main() -> None:
    v660 = _load_v660()
    cases = fetch_all_case_datasets()
    summary: List[Dict[str, Any]] = []

    for c in cases:
        cid = c["id"]
        print(f"\n=== Case Study: {c['title']} (n={c['n']}) ===", flush=True)
        out_v3 = OUT_DIR / cid / "voie_3_v7.5.0"
        out_v11 = OUT_DIR / cid / "voie_1_1_v6.6.0"
        out_v3.mkdir(parents=True, exist_ok=True)
        out_v11.mkdir(parents=True, exist_ok=True)

        t0 = time.perf_counter()
        cfg = UniversalConfig.from_mode(
            "fast", seed=42, run_complexity_diagnostics=True, verbose=False
        )
        res3 = analyze(
            c["csv_path"],
            control=c["control"],
            target=c["target"],
            config=cfg,
            output_dir=str(out_v3),
        )
        t3 = round(time.perf_counter() - t0, 2)

        t1 = time.perf_counter()
        res11 = v660.analyze_voie1_calibrated(
            str(c["csv_path"]),
            control=c["control"],
            target=c["target"],
            output_dir=str(out_v11),
            seed=42,
            n_null=39,
        )
        t11 = round(time.perf_counter() - t1, 2)

        scan3 = res3.get("scan", {})
        grade3 = res3.get("grade", {})
        tlog3 = res3.get("t_log_target", {})
        est3 = res3.get("estimators_by_flux", {}).get(c["target"], {})
        ar1_3 = res3.get("falsification", {}).get("ar1_surrogate_null", {})
        wf3 = res3.get("walk_forward", {})
        mw3 = res3.get("falsification", {}).get("multi_window", {})

        holo = res11.get("holographic_tension_calibrated", {})
        l7b = res11.get("L7b_robustesse", {})
        csd = res11.get("csd_consensus", {})

        rec = {
            "id": cid,
            "title": c["title"],
            "domain": c["domain"],
            "source_url": c["source_url"],
            "n": c["n"],
            "span": c["span"],
            "voie_3_v7.5.0": {
                "elapsed_s": t3,
                "detector": scan3.get("detector"),
                "threshold": round(float(scan3.get("control_value", float("nan"))), 3),
                "cohen_d": round(float(scan3.get("cohen_d", float("nan"))), 3),
                "p_adjusted": round(float(scan3.get("p_channel_adjusted", float("nan"))), 4),
                "surrogate_model": ar1_3.get("surrogate_model"),
                "p_surrogate": round(float(ar1_3.get("p_ar1_scan_corrected", float("nan"))), 4),
                "wf_f1": wf3.get("mean_f1"),
                "stability": round(float(mw3.get("stability", float("nan"))), 3) if mw3.get("stability") is not None else None,
                "grade": grade3.get("grade"),
                "reasons": grade3.get("reasons", []),
                "t_log": round(float(tlog3.get("t_log", float("nan"))), 3),
                "z_tlog": round(float(tlog3.get("z_score", float("nan"))), 2),
                "h0_union_find": round(float(est3.get("PersistentHomology", float("nan"))), 4),
            },
            "voie_1_1_v6.6.0": {
                "elapsed_s": t11,
                "T0_raw": res11.get("threshold", {}).get("T0_raw"),
                "L7b_verdict": l7b.get("verdict"),
                "regime": holo.get("dominant_regime"),
                "Delta_tension": holo.get("Delta_tension"),
                "Delta_p_ar1": holo.get("Delta_calibrated_ar1", {}).get("p"),
                "H0_UnionFind": holo.get("D_vector", {}).get("H0_UnionFind"),
                "csd_detected": csd.get("csd_detected"),
            },
        }
        summary.append(rec)
        print(
            f"  Voie 3 v{__version__} ({t3}s): Grade={rec['voie_3_v7.5.0']['grade']} "
            f"| det={rec['voie_3_v7.5.0']['detector']} | T0={rec['voie_3_v7.5.0']['threshold']} "
            f"| d={rec['voie_3_v7.5.0']['cohen_d']} | surr={rec['voie_3_v7.5.0']['surrogate_model']}(p={rec['voie_3_v7.5.0']['p_surrogate']}) "
            f"| T_log={rec['voie_3_v7.5.0']['t_log']} | H0={rec['voie_3_v7.5.0']['h0_union_find']}",
            flush=True,
        )
        print(
            f"  Voie 1.1 v6.6.0 ({t11}s): L7b={rec['voie_1_1_v6.6.0']['L7b_verdict']} "
            f"| regime={rec['voie_1_1_v6.6.0']['regime']} | H0={rec['voie_1_1_v6.6.0']['H0_UnionFind']} "
            f"| CSD={rec['voie_1_1_v6.6.0']['csd_detected']}",
            flush=True,
        )

    (OUT_DIR / "case_studies_summary.json").write_text(
        json.dumps({"version": __version__, "cases": summary}, indent=2),
        encoding="utf-8",
        newline="\n",
    )

    md = [
        f"# Option D — Multi-Domain External Real-World Case Studies (Voie 3 v{__version__} + Voie 1.1 v6.6.0)",
        "",
        "| Dataset | Domain | n | Voie 3 Detector & T0 | d | Surrogate (p) | **Voie 3 Grade** | T_log (z) | Voie 1.1 L7b & Regime | H0_UnionFind | CSD |",
        "|---|---|---:|---|---:|---|---:|---:|---|---:|---|",
    ]
    for r in summary:
        v3 = r["voie_3_v7.5.0"]
        v11 = r["voie_1_1_v6.6.0"]
        md.append(
            f"| `{r['id']}` | {r['domain']} | {r['n']} | `{v3['detector']}` (`{v3['threshold']}`) | "
            f"`{v3['cohen_d']}` | `{v3['surrogate_model']}` (`{v3['p_surrogate']}`) | **{v3['grade']}** | "
            f"`{v3['t_log']}` (`{v3['z_tlog']}`) | `{v11['L7b_verdict']}` / `{v11['regime']}` | "
            f"`{v3['h0_union_find']}` | `{v11['csd_detected']}` |"
        )
    (OUT_DIR / "case_studies_report.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\nSaved case study summary to", OUT_DIR)


if __name__ == "__main__":
    main()
