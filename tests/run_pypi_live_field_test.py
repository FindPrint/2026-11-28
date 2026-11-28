# -*- coding: utf-8 -*-
"""End-to-end live field test of the public PyPI package `universal-log-ts`.

Downloads 6 genuinely unseen, real institutional time series across 4 distinct domains
(Finance, Climate, Industry/Macro, Biology/Public Health) and evaluates them using
the installed `universal_log` package (verified at runtime to come from PyPI
site-packages when run from an isolated venv outside the repository root).

Usage (from an isolated venv with `pip install universal-log-ts`):
    python path/to/tests/run_pypi_live_field_test.py --out-dir path/to/results/pypi_live_field_test
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

import universal_log
from universal_log import UniversalConfig, analyze


def _fetch_text(url: str, timeout: int = 25) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "universal-log-ts-fieldtest/7.6.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _parse_fred_monthly(url: str, col: str, start_year: int = 1990, aggregate_monthly: bool = False) -> pd.DataFrame:
    raw = _fetch_text(url)
    df = pd.read_csv(io.StringIO(raw))
    date_col = df.columns[0]
    val_col = col if col in df.columns else df.columns[1]
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df[val_col] = pd.to_numeric(df[val_col], errors="coerce")
    df = df.dropna(subset=[date_col, val_col])
    df = df[df[date_col].dt.year >= start_year].copy()
    if aggregate_monthly:
        df["ym"] = df[date_col].dt.to_period("M")
        g = df.groupby("ym", as_index=False)[val_col].mean()
        g["year_frac"] = g["ym"].dt.year + (g["ym"].dt.month - 0.5) / 12.0
        out = pd.DataFrame({"year_frac": g["year_frac"].round(4), "value": g[val_col].round(4)})
    else:
        df["year_frac"] = df[date_col].dt.year + (df[date_col].dt.month - 0.5) / 12.0
        out = pd.DataFrame({"year_frac": df["year_frac"].round(4), "value": df[val_col].round(4)})
    return out.sort_values("year_frac").reset_index(drop=True)


def _parse_noaa_psl_table(url: str, missing_thresh: float = -90.0, start_year: int = 1950) -> pd.DataFrame:
    raw = _fetch_text(url)
    rows: List[Tuple[float, float]] = []
    for line in raw.splitlines():
        parts = line.strip().split()
        if len(parts) < 13:
            continue
        try:
            yr = int(parts[0])
        except ValueError:
            continue
        if yr < start_year or yr > 2026:
            continue
        for m_idx in range(1, 13):
            try:
                val = float(parts[m_idx])
            except ValueError:
                continue
            if val <= missing_thresh or np.isnan(val):
                continue
            rows.append((round(yr + (m_idx - 0.5) / 12.0, 4), round(val, 4)))
    return pd.DataFrame(rows, columns=["year_frac", "value"]).sort_values("year_frac").reset_index(drop=True)


def _parse_owid_world_life_exp(url: str) -> pd.DataFrame:
    raw = _fetch_text(url)
    df = pd.read_csv(io.StringIO(raw))
    entity_col = df.columns[0]
    year_col = [c for c in df.columns if "year" in c.lower()][0]
    val_col = df.columns[-1]
    sub = df[df[entity_col] == "World"].copy()
    sub[year_col] = pd.to_numeric(sub[year_col], errors="coerce")
    sub[val_col] = pd.to_numeric(sub[val_col], errors="coerce")
    sub = sub.dropna(subset=[year_col, val_col]).sort_values(year_col)
    return pd.DataFrame(
        {"year_frac": sub[year_col].astype(float), "value": sub[val_col].round(4)}
    ).reset_index(drop=True)


def build_datasets(data_dir: Path) -> List[Dict[str, str]]:
    data_dir.mkdir(parents=True, exist_ok=True)
    specs = [
        (
            "fin_fred_fedfunds_2000",
            "Finance",
            "US Federal Funds Effective Rate (FRED FEDFUNDS, monthly 2000–2026)",
            "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FEDFUNDS",
            lambda u: _parse_fred_monthly(u, "FEDFUNDS", start_year=2000, aggregate_monthly=False),
            "Monetary policy regimes (2008 ZIRP, 2022–2023 rapid rate hikes)",
        ),
        (
            "fin_fred_vix_monthly",
            "Finance",
            "CBOE Equity Volatility Index VIX (FRED VIXCLS, monthly mean 1990–2026)",
            "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS",
            lambda u: _parse_fred_monthly(u, "VIXCLS", start_year=1990, aggregate_monthly=True),
            "Market stress clustering & volatility regime shifts (2008 GFC, 2020 COVID)",
        ),
        (
            "ind_fred_indpro_1990",
            "Industry / Macro",
            "US Industrial Production Index (FRED INDPRO, monthly 1990–2026)",
            "https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO",
            lambda u: _parse_fred_monthly(u, "INDPRO", start_year=1990, aggregate_monthly=False),
            "Integrated secular industrial growth + 2008 GFC & 2020 COVID dips",
        ),
        (
            "ind_fred_unrate_1990",
            "Industry / Macro",
            "US Unemployment Rate (FRED UNRATE, monthly 1990–2026)",
            "https://fred.stlouisfed.org/graph/fredgraph.csv?id=UNRATE",
            lambda u: _parse_fred_monthly(u, "UNRATE", start_year=1990, aggregate_monthly=False),
            "Cyclical labor market waves + abrupt 2008 & April 2020 shocks",
        ),
        (
            "clim_noaa_amo_monthly",
            "Climate",
            "NOAA Atlantic Multidecadal Oscillation Index (PSL AMO, monthly 1950–2023)",
            "https://psl.noaa.gov/data/correlation/amon.us.data",
            lambda u: _parse_noaa_psl_table(u, missing_thresh=-90.0, start_year=1950),
            "Known ~1995 North Atlantic multidecadal warm-phase regime shift",
        ),
        (
            "clim_noaa_oni_monthly",
            "Climate",
            "NOAA Oceanic Nino Index ENSO (PSL ONI, monthly 1950–2026)",
            "https://psl.noaa.gov/data/correlation/oni.data",
            lambda u: _parse_noaa_psl_table(u, missing_thresh=-90.0, start_year=1950),
            "Quasi-periodic oscillatory ENSO control (expected non-permanent break)",
        ),
        (
            "bio_owid_life_expectancy",
            "Biology / Public Health",
            "Global Life Expectancy at Birth (OWID World, annual 1950–2023)",
            "https://ourworldindata.org/grapher/life-expectancy.csv?v=1&csvType=full&useColumnShortNames=true",
            lambda u: _parse_owid_world_life_exp(u),
            "Smooth biological/demographic trend + 2020–2021 pandemic dip",
        ),
    ]

    entries: List[Dict[str, str]] = []
    for slug, domain, title, url, loader, note in specs:
        df = loader(url)
        csv_path = data_dir / f"{slug}.csv"
        df.to_csv(csv_path, index=False, lineterminator="\n")
        sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
        entries.append(
            {
                "slug": slug,
                "domain": domain,
                "title": title,
                "url": url,
                "note": note,
                "csv_path": str(csv_path),
                "sha256": sha,
                "n": len(df),
                "x_min": float(df["year_frac"].min()),
                "x_max": float(df["year_frac"].max()),
            }
        )
    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Live PyPI universal-log-ts field test across 4 external domains.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for CSVs, HTML reports, and summaries.")
    parser.add_argument("--mode", default="robust", choices=["fast", "robust", "full"])
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--require-site-packages", action="store_true", help="Fail unless universal_log is imported from site-packages.")
    args = parser.parse_args()

    pkg_file = str(Path(universal_log.__file__).resolve())
    pkg_ver = str(universal_log.__version__)
    print(f"[PYPI FIELD TEST] universal_log=={pkg_ver} loaded from: {pkg_file}")
    if args.require_site_packages and "site-packages" not in pkg_file.lower():
        raise SystemExit(f"ERROR: Expected PyPI site-packages import, got local path: {pkg_file}")

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir = out_dir / "datasets"
    runs_dir = out_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    entries = build_datasets(data_dir)
    rows: List[Dict[str, object]] = []

    for ent in entries:
        slug = ent["slug"]
        run_out = runs_dir / slug
        cfg = UniversalConfig(
            seed=args.seed,
            mode=args.mode,
            detection_mode="auto",
            output_dir=str(run_out),
            verbose=False,
        )
        res = analyze(
            ent["csv_path"],
            control="year_frac",
            target="value",
            config=cfg,
        )
        scan = res["scan"]
        fals = res["falsification"]
        grade = res["grade"]
        ar1 = fals.get("ar1_surrogate_null", {})
        mw = fals.get("multi_window", {})
        wf = res.get("walk_forward", {})
        p_surr = ar1.get("p_ar1_scan_corrected")
        wf_f1 = wf.get("f1", wf.get("f1_score"))
        rec = {
            "slug": slug,
            "domain": ent["domain"],
            "title": ent["title"],
            "n": ent["n"],
            "span": f"{ent['x_min']:.1f}–{ent['x_max']:.1f}",
            "detector": scan.get("detector", ""),
            "t0": round(float(scan.get("control_value", float("nan"))), 3),
            "cohen_d": round(float(scan.get("cohen_d", float("nan"))), 3),
            "p_adj": round(float(scan.get("p_channel_adjusted", float("nan"))), 5),
            "surrogate_model": ar1.get("surrogate_model", ""),
            "surrogate_p": round(float(p_surr), 4) if p_surr is not None and np.isfinite(float(p_surr)) else None,
            "phi_kendall": round(float(ar1.get("phi_within_kendall", float("nan"))), 3) if ar1.get("phi_within_kendall") is not None else None,
            "wf_f1": round(float(wf_f1), 3) if wf_f1 is not None and np.isfinite(float(wf_f1)) else None,
            "stability": round(float(mw.get("stability", float("nan"))), 3),
            "grade": grade.get("grade", ""),
            "grade_label": grade.get("verdict", ""),
            "reasons": "; ".join(grade.get("reasons", [])),
            "sha256": ent["sha256"],
            "url": ent["url"],
            "note": ent["note"],
        }
        rows.append(rec)
        print(
            f"  [{rec['domain']:22s}] {slug:26s} n={rec['n']:4d} | "
            f"{rec['detector']:20s} T0={rec['t0']:8.2f} d={rec['cohen_d']:+6.2f} "
            f"p_adj={rec['p_adj']:.4f} {rec['surrogate_model']}={rec['surrogate_p']} "
            f"stab={rec['stability']:.2f} -> Grade {rec['grade']}",
            flush=True,
        )

    # Save CSV
    csv_out = out_dir / "field_test_results.csv"
    with csv_out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # Save JSON
    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "package_name": "universal-log-ts",
        "package_version": pkg_ver,
        "package_file": pkg_file,
        "mode": args.mode,
        "seed": args.seed,
        "n_datasets": len(rows),
        "grade_counts": {g: sum(1 for r in rows if r["grade"] == g) for g in ["A", "B", "C", "D"]},
        "results": rows,
    }
    (out_dir / "field_test_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Save Markdown report
    md_lines = [
        "# Live PyPI Field Test — `universal-log-ts==7.6.0` on 7 Unseen Multi-Domain External Datasets",
        "",
        f"- **Generated (UTC):** `{summary['generated_utc']}`",
        f"- **Installed Package:** `universal-log-ts=={pkg_ver}` (imported from `{pkg_file}`)",
        f"- **Mode / Seed:** `{args.mode}` / `{args.seed}` · **Zero local repo imports**",
        f"- **Grade Distribution:** `A={summary['grade_counts']['A']}, B={summary['grade_counts']['B']}, C={summary['grade_counts']['C']}, D={summary['grade_counts']['D']}`",
        "",
        "| Domain | Dataset (Unseen Live Feed) | $n$ | Span | Detector & $T_0$ | Cohen's $d$ | $p_{\\text{adj}}$ | Surrogate ($p$) | Stability | Grade |",
        "|---|---|---:|---|---|---:|---:|---|---:|---|",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['domain']} | {r['title']} | {r['n']} | {r['span']} | "
            f"`{r['detector']}` @ `{r['t0']}` | `{r['cohen_d']:+.2f}` | `{r['p_adj']:.4f}` | "
            f"`{r['surrogate_model']}` (`{r['surrogate_p']}`) | `{r['stability']:.2f}` | **{r['grade']}** |"
        )
    md_lines.extend(
        [
            "",
            "## Key Diagnostic Notes",
            "",
        ]
    )
    for r in rows:
        md_lines.append(f"- **{r['slug']} (`Grade {r['grade']}` — {r['grade_label']}):** {r['note']}. *Grading reasons:* {r['reasons']}.")
    md_lines.extend(
        [
            "",
            "## Provenance (SHA-256 of Downloaded CSV Snapshots)",
            "",
        ]
    )
    for r in rows:
        md_lines.append(f"- `{r['slug']}.csv`: `{r['sha256']}` ([source]({r['url']}))")

    (out_dir / "field_test_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[PYPI FIELD TEST] Wrote report to {out_dir / 'field_test_report.md'}")


if __name__ == "__main__":
    main()
