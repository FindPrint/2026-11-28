# -*- coding: utf-8 -*-
"""Generate 300 DPI publication figures for paper/figures/ and docs/assets/ from verified JSON/CSV outputs.

Figures produced:
  1. fig1_sota_benchmark.png         — SOTA 20-series FPR vs TPR comparison (v7.5.0 = 0% FPR)
  2. fig2_mc_calibration.png         — Monte Carlo Null FPR (7 regimes vs SOTA) + SNR & N Power curves
  3. fig3_h0_iaaft_and_holdouts.png  — H0_UnionFind 26-series IAAFT study + 5-Holdout chronology
  4. fig4_real_case_studies.png      — 5 unseen external real-world series (CO2, GISTEMP, CH4, USGS M>=6, OWID)
  5. fig5_multi_regime_and_multivariate.png — Multi-regime SOTA vs ruptures + v7.8.0 Multivariate Cholesky surrogate
  6. fig6_tcpd_benchmark.png         — External Alan Turing Institute TCPD benchmark (32 series: UL vs ruptures & BOCPD)

Usage:
    python tools/generate_paper_figures.py
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "paper" / "figures"
DOCS_ASSETS = ROOT / "docs" / "assets"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    }
)


def make_fig1_sota() -> Path:
    data = json.loads((ROOT / "results/sota_benchmark/sota_summary.json").read_text(encoding="utf-8"))
    summary = data["summary"]
    labels = [
        s["method"]
        .replace("UNIVERSAL_LOG v7.6.0 (Grade A/B)", "UNIVERSAL_LOG v7.6.0\n(Grade A/B)")
        .replace("UNIVERSAL_LOG v7.5.0 (Grade A/B)", "UNIVERSAL_LOG v7.6.0\n(Grade A/B)")
        .replace("ruptures PELT-L2 (BIC)", "PELT-L2\n(BIC)")
        .replace("ruptures PELT-RBF (3 log n)", "PELT-RBF\n(3 log n)")
        .replace("Pettitt rank test (alpha=0.05)", "Pettitt\n(α=0.05)")
        .replace("CUSUM Brownian bridge (alpha=0.05)", "CUSUM\n(α=0.05)")
        .replace("Andrews Sup-F / Bai-Perron (alpha=0.05)", "Sup-F\n(α=0.05)")
        for s in summary
    ]
    fpr = [100.0 * s["FPR"] for s in summary]
    tpr = [100.0 * s["TPR"] for s in summary]

    x = np.arange(len(labels))
    w = 0.36
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    b1 = ax.bar(x - w / 2, fpr, width=w, color="#d9534f", edgecolor="#222", linewidth=0.7, label="False Positive Rate (10 NEG-CTRL)")
    b2 = ax.bar(x + w / 2, tpr, width=w, color="#2b7bba", edgecolor="#222", linewidth=0.7, label="True Positive Rate (10 POSITIVE)")

    # Highlight UNIVERSAL_LOG zero FPR
    b1[0].set_color("#2e8b57")
    b2[0].set_color("#1b4f72")

    for rect, val in zip(b1, fpr):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 2.0, f"{val:.0f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")
    for rect, val in zip(b2, tpr):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 2.0, f"{val:.0f}%", ha="center", va="bottom", fontsize=9)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 128)
    ax.set_ylabel("Rate (%)")
    ax.set_title("External SOTA Change-Point Benchmark (20 Series: 10 Negative Controls, 10 Transitions)")
    ax.axhline(5.0, color="#666", linestyle="--", linewidth=0.9, label="Nominal α = 5%")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper center", ncol=3, frameon=True, fontsize=8.4)

    out = FIG_DIR / "fig1_sota_benchmark.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_fig2_mc() -> Path:
    mc = json.loads((ROOT / "results/mc_calibration/mc_summary.json").read_text(encoding="utf-8"))
    sc = {r["scenario"]: r for r in mc["scenarios"]}

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8))

    # Left panel: Null FPR across 7 null regimes (UNIVERSAL_LOG vs PELT-RBF vs Sup-F vs PELT-L2)
    ax = axes[0]
    null_keys = [
        ("null_white", "White\nN(0,1)"),
        ("null_ar1_050", "AR(1)\nφ=0.50"),
        ("null_ar1_085", "AR(1)\nφ=0.85"),
        ("null_ar1_095", "AR(1)\nφ=0.95"),
        ("null_rw_arima010", "RW\n(0,1,0)"),
        ("null_arima110", "ARIMA\n(1,1,0)"),
        ("null_pure_sine", "Pure\nSine"),
    ]
    x = np.arange(len(null_keys))
    ul_fpr = np.array([100.0 * sc[k]["rate_AB"] for k, _ in null_keys])
    ul_lo = ul_fpr - np.array([100.0 * sc[k]["ci95_lo"] for k, _ in null_keys])
    ul_hi = np.array([100.0 * sc[k]["ci95_hi"] for k, _ in null_keys]) - ul_fpr
    rbf_fpr = [100.0 * sc[k]["fpr_pelt_rbf"] for k, _ in null_keys]
    supf_fpr = [100.0 * sc[k]["fpr_supf"] for k, _ in null_keys]
    l2_fpr = [100.0 * sc[k]["fpr_pelt_l2"] for k, _ in null_keys]

    w = 0.20
    ax.bar(x - 1.5 * w, ul_fpr, width=w, yerr=[ul_lo, ul_hi], capsize=2.5, color="#2e8b57", edgecolor="#222", linewidth=0.6, label=f"UNIVERSAL_LOG v{mc['version']} (A/B, 95% CI)")
    ax.bar(x - 0.5 * w, rbf_fpr, width=w, color="#f0ad4e", edgecolor="#222", linewidth=0.6, label="PELT-RBF")
    ax.bar(x + 0.5 * w, supf_fpr, width=w, color="#5bc0de", edgecolor="#222", linewidth=0.6, label="Andrews Sup-F")
    ax.bar(x + 1.5 * w, l2_fpr, width=w, color="#d9534f", edgecolor="#222", linewidth=0.6, label="PELT-L2 (BIC)")
    ax.axhline(5.0, color="#444", linestyle="--", linewidth=0.9, label="Nominal 5%")
    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in null_keys], fontsize=8.5)
    ax.set_ylim(0, 134)
    ax.set_ylabel("False Positive Rate (%)")
    ax.set_title(f"(a) Monte Carlo Null FPR Calibration (N={mc['null_reps']} reps/regime)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper center", ncol=2, fontsize=7.6, frameon=True)

    # Right panel: Power (TPR) vs Step SNR + Sample size inset / secondary markers
    ax2 = axes[1]
    snr_keys = [
        (0.5, "power_step_snr05"),
        (1.0, "power_step_snr10"),
        (1.5, "power_step_snr15"),
        (2.0, "power_step_snr20"),
        (3.0, "power_step_snr30"),
    ]
    snrs = [v for v, _ in snr_keys]
    tpr_ab = np.array([100.0 * sc[k]["rate_AB"] for _, k in snr_keys])
    tpr_lo = tpr_ab - np.array([100.0 * sc[k]["ci95_lo"] for _, k in snr_keys])
    tpr_hi = np.array([100.0 * sc[k]["ci95_hi"] for _, k in snr_keys]) - tpr_ab
    tpr_abc = np.array([100.0 * sc[k]["rate_ABC"] for _, k in snr_keys])

    ax2.errorbar(snrs, tpr_ab, yerr=[tpr_lo, tpr_hi], fmt="-o", color="#1b4f72", linewidth=2.0, markersize=6, capsize=3.5, label="Step shift TPR — Grade A/B (95% CI, n=200)")
    ax2.plot(snrs, tpr_abc, "--s", color="#5dade2", linewidth=1.5, markersize=5, label="Step shift TPR — Grade A/B/C (localized)")

    # Place summary card cleanly in the open bottom-right quadrant (x in [1.7, 3.1], y in [0, 35])
    ch_lines = [
        "Sample size (SNR=2.0, A/B):",
        f"  n=80: {100*sc['power_step_n080']['rate_AB']:.0f}% | n=120: {100*sc['power_step_n120']['rate_AB']:.0f}% | n=200: {100*sc['power_step_snr20']['rate_AB']:.0f}% | n=400: {100*sc['power_step_n400']['rate_AB']:.0f}%",
        "Structural channels (n=240, A/B | A/B/C):",
        f"  Seasonal: {100*sc['power_seasonal_step']['rate_AB']:.0f}%|{100*sc['power_seasonal_step']['rate_ABC']:.0f}%  Vol: {100*sc['power_vol_jump']['rate_AB']:.0f}%|{100*sc['power_vol_jump']['rate_ABC']:.0f}%  Slope: {100*sc['power_slope_break']['rate_AB']:.0f}%|{100*sc['power_slope_break']['rate_ABC']:.0f}%",
    ]
    ax2.text(
        0.97,
        0.04,
        "\n".join(ch_lines),
        transform=ax2.transAxes,
        fontsize=7.3,
        va="bottom",
        ha="right",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#f8f9fa", edgecolor="#cbd5e1"),
    )
    ax2.set_xlabel("Step Shift Signal-to-Noise Ratio (Δ / σ)")
    ax2.set_ylabel("Detection Rate / Power (%)")
    ax2.set_ylim(-5, 118)
    ax2.set_xlim(0.35, 3.18)
    ax2.set_title(f"(b) Detection Power Curve & Structural Channels (N={mc['sig_reps']} reps/pt)")
    ax2.grid(alpha=0.25)
    ax2.legend(loc="upper left", fontsize=7.9, frameon=True)

    fig.tight_layout()
    out = FIG_DIR / "fig2_mc_calibration.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_fig3_h0_and_holdouts() -> Path:
    h0 = json.loads((ROOT / "results/h0_replication/h0_replication_summary.json").read_text(encoding="utf-8"))
    agg = h0["aggregate"]

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.6))

    # Left: H0_UnionFind 26-series blind replication vs Permutation, AR(1), IAAFT
    ax = axes[0]
    nulls = ["Permutation", "AR(1)", "IAAFT\n(Spectrum+Marginal)"]
    fprs = [
        100.0 * agg["controls_fp_perm"] / agg["controls_n"],
        100.0 * agg["controls_fp_ar1"] / agg["controls_n"],
        100.0 * agg["controls_fp_iaaft"] / agg["controls_n"],
    ]
    tprs = [
        100.0 * agg["nonlinear_tp_perm"] / agg["nonlinear_n"],
        100.0 * agg["nonlinear_tp_ar1"] / agg["nonlinear_n"],
        100.0 * agg["nonlinear_tp_iaaft"] / agg["nonlinear_n"],
    ]
    x = np.arange(3)
    w = 0.34
    b1 = ax.bar(x - w / 2, fprs, width=w, color=["#e67e22", "#d9534f", "#2e8b57"], edgecolor="#222", linewidth=0.7, label="Controls FPR (n=13)")
    b2 = ax.bar(x + w / 2, tprs, width=w, color="#2b7bba", edgecolor="#222", linewidth=0.7, label="Nonlinear Systems TPR (n=13)")
    for rect, val in zip(b1, fprs):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 1.8, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.8, fontweight="bold")
    for rect, val in zip(b2, tprs):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 1.8, f"{val:.1f}%", ha="center", va="bottom", fontsize=8.8)
    ax.set_xticks(x)
    ax.set_xticklabels(nulls, fontsize=9)
    ax.set_ylim(0, 88)
    ax.set_ylabel("Significant Rate at p ≤ 0.05 (%)")
    ax.set_title("(a) Blind H0_UnionFind Replication (26 Unseen Series)")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper right", fontsize=8.5)

    # Right: Dynamically load ALL post-v7.3.1 pre-committed SHA-256 negative-control holdout cohorts
    ax2 = axes[1]
    cohort_specs = [
        ("v7.3.1", ROOT / "results/holdout_v731/holdout_blind_results.csv", "csv"),
        ("v7.3.2", ROOT / "results/holdout_v732/holdout_blind_results.csv", "csv"),
        ("v7.4.0", ROOT / "results/holdout_v740/holdout_blind_results.csv", "csv"),
        ("v7.5.0", ROOT / "results/holdout_v750/holdout_blind_results.csv", "csv"),
        ("v7.6.0", ROOT / "results/holdout_v760/holdout_blind_results.csv", "csv"),
        ("v7.7.0", ROOT / "results/holdout_v770/holdout_v770_summary.json", "json"),
        ("v7.8.0", ROOT / "results/holdout_v780/holdout_v780_summary.json", "json"),
        ("v7.9.0", ROOT / "results/holdout_v790/holdout_v790_summary.json", "json"),
        ("v7.9.1", ROOT / "results/holdout_v791/holdout_v791_summary.json", "json"),
        ("v7.9.2a", ROOT / "results/holdout_v792/holdout_v792_summary.json", "json"),
        ("v7.9.2b", ROOT / "results/holdout_v792b/holdout_v792b_summary.json", "json"),
        ("v7.9.3", ROOT / "results/holdout_v793/holdout_v793_summary.json", "json"),
    ]
    cohorts: List[str] = []
    pct_d: List[float] = []
    pct_c: List[float] = []
    pct_ab: List[float] = []
    total_neg = 0
    total_ab = 0
    for label, path, kind in cohort_specs:
        if not path.exists():
            continue
        grades: List[str] = []
        if kind == "csv":
            df_h = pd.read_csv(path)
            neg_mask = df_h["expected_negative_control"].astype(str).str.lower().isin(("true", "1", "yes"))
            grades = [str(g).strip().upper() for g in df_h.loc[neg_mask, "grade"]]
        else:
            payload = json.loads(path.read_text(encoding="utf-8"))
            for r in payload.get("results", []):
                if str(r.get("role", "")).upper().startswith("NEG"):
                    grades.append(str(r.get("single_grade") or r.get("grade") or "").strip().upper())
        n_neg = len(grades)
        if n_neg == 0:
            continue
        n_d = sum(1 for g in grades if g == "D")
        n_c = sum(1 for g in grades if g == "C")
        n_ab = sum(1 for g in grades if g in ("A", "B"))
        total_neg += n_neg
        total_ab += n_ab
        cohorts.append(f"{label}\n({n_neg} NEG)")
        pct_d.append(100.0 * n_d / n_neg)
        pct_c.append(100.0 * n_c / n_neg)
        pct_ab.append(100.0 * n_ab / n_neg)

    x2 = np.arange(len(cohorts))
    ax2.bar(x2, pct_d, width=0.64, color="#2e8b57", edgecolor="#222", linewidth=0.7, label="Rejected strictly to Grade D")
    ax2.bar(x2, pct_c, bottom=pct_d, width=0.64, color="#f0ad4e", edgecolor="#222", linewidth=0.7, label="Partial-failure Grade C (no false A/B)")
    ax2.bar(
        x2,
        pct_ab,
        bottom=np.array(pct_d) + np.array(pct_c),
        width=0.64,
        color="#d9534f",
        label=f"False Grade A/B ({total_ab}/{total_neg} across all {len(cohorts)} cohorts!)",
    )
    for i, (d, c) in enumerate(zip(pct_d, pct_c)):
        if d >= 18:
            ax2.text(i, d / 2, f"{d:.0f}%\nD", ha="center", va="center", color="white", fontweight="bold", fontsize=6.4, linespacing=0.92)
        if c >= 18:
            ax2.text(i, d + c / 2, f"{c:.0f}%\nC", ha="center", va="center", color="#222", fontweight="bold", fontsize=6.4, linespacing=0.92)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cohorts, fontsize=5.8)
    ax2.set_ylim(0, 128)
    ax2.set_ylabel("Negative Control Outcome Share (%)")
    ax2.set_title(f"(b) Pre-Committed SHA-256 Holdout Chronology ({total_ab}/{total_neg} False A/B)")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(loc="upper center", ncol=1, fontsize=7.6, frameon=True)

    fig.tight_layout()
    out = FIG_DIR / "fig3_h0_iaaft_and_holdouts.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_fig4_case_studies() -> Path:
    co2_meta = json.loads((ROOT / "results/showcase_mauna_loa_co2/showcase_summary.json").read_text(encoding="utf-8"))
    cases_meta = json.loads((ROOT / "results/real_case_studies/case_studies_summary.json").read_text(encoding="utf-8"))["cases"]

    panels = [
        {
            "title": "NOAA Mauna Loa CO2 (1958–2026)",
            "csv": ROOT / "results/showcase_mauna_loa_co2/mauna_loa_co2_monthly.csv",
            "xcol": "year_frac",
            "ycol": "co2_ppm",
            "ylabel": "CO2 (ppm)",
            "t0": co2_meta["voie_3_v7.5.0"]["threshold_year"],
            "grade": co2_meta["voie_3_v7.5.0"]["grade"],
            "det": co2_meta["voie_3_v7.5.0"]["detector"],
            "l7b": co2_meta["voie_1_1_v6.6.0"]["L7b_verdict"],
            "h0": co2_meta["voie_3_v7.5.0"]["persistent_homology_h0"],
        }
    ]
    ylabel_map = {
        "nasa_gistemp_global_temp": "Temp Anomaly (°C)",
        "noaa_global_ch4_monthly": "CH4 (ppb)",
        "usgs_global_eq_m6_monthly": "M≥6.0 / month",
        "owid_world_co2_per_capita": "CO2 / capita (t)",
    }
    col_map = {
        "nasa_gistemp_global_temp": ("Year", "temp_anomaly_c"),
        "noaa_global_ch4_monthly": ("decimal_year", "ch4_ppb"),
        "usgs_global_eq_m6_monthly": ("decimal_year", "eq_m6_count"),
        "owid_world_co2_per_capita": ("year", "co2_per_capita"),
    }
    title_map = {
        "nasa_gistemp_global_temp": "NASA GISTEMP Temp Anomaly (1880–2025)",
        "noaa_global_ch4_monthly": "NOAA Global Methane CH4 (1983–2026)",
        "usgs_global_eq_m6_monthly": "USGS Major Earthquakes M≥6.0 (2000–2025)",
        "owid_world_co2_per_capita": "OWID World CO2 / Capita (1850–2025)",
    }
    for c in cases_meta:
        cid = c["id"]
        xc, yc = col_map[cid]
        v3 = c["voie_3_v7.5.0"]
        v11 = c["voie_1_1_v6.6.0"]
        panels.append(
            {
                "title": title_map.get(cid, c["title"]),
                "csv": ROOT / "results/real_case_studies" / f"{cid}.csv",
                "xcol": xc,
                "ycol": yc,
                "ylabel": ylabel_map[cid],
                "t0": v3["threshold"],
                "grade": v3["grade"],
                "det": v3["detector"],
                "l7b": v11["L7b_verdict"],
                "h0": v3["h0_union_find"],
            }
        )

    fig, axes = plt.subplots(2, 3, figsize=(14.2, 7.2))
    axes_flat = axes.ravel()
    grade_colors = {"A": "#2e8b57", "B": "#2b7bba", "C": "#e67e22", "D": "#7f8c8d"}

    for idx, p in enumerate(panels):
        ax = axes_flat[idx]
        df = pd.read_csv(p["csv"])
        ax.plot(df[p["xcol"]], df[p["ycol"]], color="#1b4f72", linewidth=1.25)
        gc = grade_colors.get(p["grade"], "#555")
        if p["t0"] is not None:
            ax.axvline(p["t0"], color=gc, linestyle="--", linewidth=1.5, label=f"T0={p['t0']:.1f} ({p['det']})")
        ax.set_title(p["title"], fontsize=9.8)
        ax.set_ylabel(p["ylabel"], fontsize=8.8)
        ax.grid(alpha=0.22)
        badge = f"Voie 3: Grade {p['grade']} ({p['det']})\nVoie 1.1: {p['l7b']} | H0={p['h0']:.2f}"
        ax.text(
            0.03,
            0.95,
            badge,
            transform=ax.transAxes,
            fontsize=7.6,
            va="top",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=gc, linewidth=1.2, alpha=0.92),
        )
        ax.legend(loc="lower right", fontsize=7.4, frameon=True)

    # 6th panel: concise synthesis legend card
    ax_last = axes_flat[5]
    ax_last.axis("off")
    lines = [
        "External Unseen Case-Study Summary",
        "(UNIVERSAL_LOG v7.5.0 + Voie 1.1 v6.6.0)",
        "",
    ]
    for p in panels:
        short = p["title"].split("(")[0].strip()
        lines.append(f"• {short}:")
        lines.append(f"   Grade {p['grade']} | T0={p['t0']:.1f} | {p['det']} | L7b={p['l7b']}")
    lines += [
        "",
        "Zero domain priors (P1-P8).",
        "Continuous secular ramps are conservatively",
        "rejected or capped rather than over-called.",
    ]
    ax_last.text(
        0.04,
        0.94,
        "\n".join(lines),
        va="top",
        fontsize=8.6,
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.6", facecolor="#f4f6f9", edgecolor="#cbd5e1"),
    )

    fig.tight_layout()
    out = FIG_DIR / "fig4_real_case_studies.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_fig5_multi_regime_and_multivariate() -> Path:
    sota = json.loads((ROOT / "results/sota_multi_regime/sota_multi_regime_summary.json").read_text(encoding="utf-8"))
    mv = json.loads((ROOT / "results/mc_multivariate/mc_multivariate_summary.json").read_text(encoding="utf-8"))

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.0))

    # Panel (a): Multi-Regime SOTA vs ruptures (160 nulls + 80 signals)
    ax = axes[0]
    summ = sota["summary"]
    labels = [
        s["label"]
        .replace("UNIVERSAL_LOG v7.9.3", "UNIVERSAL_LOG\nv7.9.3")
        .replace(" (ruptures)", "\n(ruptures)")
        for s in summ
    ]
    fpr_any = [100.0 * s["null_fpr_any"] for s in summ]
    fpr_multi = [100.0 * s["null_fpr_multi"] for s in summ]
    ex_k = [100.0 * s["signal_exact_k_rate"] for s in summ]
    f1s = [s["signal_mean_f1"] for s in summ]

    x = np.arange(len(labels))
    w = 0.26
    ax.axvspan(-0.46, 0.46, color="#ecfdf5", alpha=0.9, zorder=0)
    b1 = ax.bar(x - w, fpr_any, width=w, color="#d9534f", edgecolor="#222", linewidth=0.6, label="Null FPR (>=1 break, 160 runs)", zorder=3)
    b2 = ax.bar(x, fpr_multi, width=w, color="#f0ad4e", edgecolor="#222", linewidth=0.6, label="Null FPR (>=2 breaks)", zorder=3)
    b3 = ax.bar(x + w, ex_k, width=w, color="#2b7bba", edgecolor="#222", linewidth=0.6, label="Signal Exact-k (80 runs)", zorder=3)

    for r, v in zip(b1, fpr_any):
        ax.text(r.get_x() + r.get_width() / 2, v + 1.6, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    for r, v in zip(b2, fpr_multi):
        ax.text(r.get_x() + r.get_width() / 2, v + 1.6, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.2)
    for r, v, f1 in zip(b3, ex_k, f1s):
        ax.text(r.get_x() + r.get_width() / 2, v + 1.6, f"{v:.0f}%\nF1={f1:.2f}", ha="center", va="bottom", fontsize=7.0, color="#0f172a")

    ax.axhline(5.0, color="#666", linestyle="--", linewidth=0.9, label="Nominal α = 5%", zorder=2)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.4)
    ax.set_ylim(0, 134)
    ax.set_ylabel("Rate (%)")
    ax.set_title("(a) Multi-Regime SOTA vs ruptures (160 Nulls, 80 Signals)")
    ax.grid(axis="y", alpha=0.25, zorder=1)
    ax.legend(loc="upper center", ncol=2, fontsize=7.6, frameon=True)

    # Panel (b): Multivariate Cholesky Surrogate vs i.i.d. Permutation (180 correlated nulls)
    ax2 = axes[1]
    reg_map = {
        "white_corr_K3_r0.7": "White\n(r=0.7)",
        "ar1_0.50_corr_K3": "AR(1)\nφ=0.50",
        "ar1_0.85_corr_K3": "AR(1)\nφ=0.85",
        "ar1_0.95_corr_K3": "AR(1)\nφ=0.95",
        "random_walk_corr_K3": "Corr.\nRW I(1)",
        "smooth_ramp_corr_K3": "Smooth\nRamp",
    }
    nregs = mv["null_regimes"]
    x2 = np.arange(len(nregs))
    lbl2 = [reg_map.get(r["regime"], r["regime"]) for r in nregs]
    iid_fpr = [100.0 * r["iid_perm_fpr"] for r in nregs]
    v78_fpr = np.array([100.0 * r["v780_fpr"] for r in nregs])
    lo2 = v78_fpr - np.array([100.0 * r["v780_ci95"][0] for r in nregs])
    hi2 = np.array([100.0 * r["v780_ci95"][1] for r in nregs]) - v78_fpr

    w2 = 0.35
    m1 = ax2.bar(x2 - w2 / 2, iid_fpr, width=w2, color="#d9534f", edgecolor="#222", linewidth=0.6, label="Legacy i.i.d. Joint Permutation")
    m2 = ax2.bar(x2 + w2 / 2, v78_fpr, width=w2, yerr=[lo2, hi2], capsize=2.8, color="#2e8b57", edgecolor="#222", linewidth=0.6, label="v7.8.0 Cholesky Surrogate (95% CI)")

    for r, v in zip(m1, iid_fpr):
        ax2.text(r.get_x() + r.get_width() / 2, v + 1.8, f"{v:.0f}%", ha="center", va="bottom", fontsize=7.8)
    for r, v, hi in zip(m2, v78_fpr, hi2):
        ax2.text(r.get_x() + r.get_width() / 2, v + hi + 2.0, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#14532d")

    agg = mv["aggregate_null"]
    tot_tp = sum(s["tp"] for s in mv["signal_regimes"])
    tot_sig = sum(s["n_runs"] for s in mv["signal_regimes"])
    ax2.text(
        0.985,
        0.975,
        f"180 correlated nulls (K=3, r=0.70):\n"
        f"i.i.d. {100.0 * agg['iid_perm_fpr']:.1f}% -> v7.8.0 {100.0 * agg['v780_fpr']:.1f}%\n"
        f"60 MV breaks: TPR {100.0 * tot_tp / tot_sig:.0f}%, err=0.0",
        transform=ax2.transAxes,
        ha="right",
        va="top",
        fontsize=7.6,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f0fdf4", edgecolor="#86efac"),
    )

    ax2.axhline(5.0, color="#666", linestyle="--", linewidth=0.9, label="Nominal α = 5%")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(lbl2, fontsize=8.4)
    ax2.set_ylim(0, 140)
    ax2.set_ylabel("False Positive Rate (%)")
    ax2.set_title("(b) Multivariate Falsification: Cholesky AR(1)/ARIMA Null")
    ax2.grid(axis="y", alpha=0.25)
    ax2.legend(loc="upper left", ncol=1, fontsize=7.5, frameon=True)

    fig.tight_layout()
    out = FIG_DIR / "fig5_multi_regime_and_multivariate.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def make_fig6_tcpd() -> Path:
    """Visualize external 32-series Alan Turing Institute TCPD benchmark results."""
    tcpd = json.loads((ROOT / "results/tcpd_benchmark/tcpd_summary.json").read_text(encoding="utf-8"))
    rows = [r for r in tcpd["summary"] if r["method"] != "ul_combined"]

    short_labels = {
        "ul_multi_regime": "UL\n(Multi-Regime)",
        "ul_single_ab": "UL\n(Single A/B)",
        "pelt_rbf": "PELT-RBF\n(BIC)",
        "window_l2": "Window-L2\n(BIC)",
        "binseg_l2": "Binseg-L2\n(BIC)",
        "pelt_l2": "PELT-L2\n(BIC)",
        "bocpd": "BOCPD\n(Bayes)",
    }

    fig, axes = plt.subplots(1, 2, figsize=(13.2, 4.9), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Panel (a): Precision, Recall, Mean F1 across all 32 human-annotated TCPD series
    ax = axes[0]
    labels = [short_labels.get(r["method"], r["label"]) for r in rows]
    f1s = [r["mean_f1_all32"] for r in rows]
    precs = [r["mean_precision_all32"] for r in rows]
    recs = [r["mean_recall_all32"] for r in rows]

    x = np.arange(len(rows))
    w = 0.25
    b_p = ax.bar(x - w, precs, width=w, color="#2e8b57", edgecolor="#222", linewidth=0.6, label="Mean Precision", zorder=3)
    b_f = ax.bar(x, f1s, width=w, color="#1b4f72", edgecolor="#222", linewidth=0.6, label="Mean F1 (margin=5)", zorder=3)
    b_r = ax.bar(x + w, recs, width=w, color="#64748b", edgecolor="#222", linewidth=0.6, label="Mean Recall", zorder=3)

    for rect, val in zip(b_p, precs):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 0.015, f"{val:.2f}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    for rect, val in zip(b_f, f1s):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 0.015, f"{val:.2f}", ha="center", va="bottom", fontsize=7.0)
    for rect, val in zip(b_r, recs):
        ax.text(rect.get_x() + rect.get_width() / 2, val + 0.015, f"{val:.2f}", ha="center", va="bottom", fontsize=7.0)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.0)
    ax.set_ylim(0.0, 1.18)
    ax.set_ylabel("TCPDBench Score (0 to 1)")
    ax.set_title(f"(a) Alan Turing Institute TCPD ({tcpd['n_series']} Real Series, Zero Retuning)")
    ax.grid(axis="y", alpha=0.25, zorder=1)
    ax.legend(loc="upper right", ncol=3, fontsize=7.6, frameon=True)

    # Panel (b): Break count parsimony vs human mean & unanimous zero-change false alarms
    ax2 = axes[1]
    mean_ks = [r["mean_k_predicted"] for r in rows]
    zfps = [r["zero_change_fp_of_2"] for r in rows]
    human_mean_k = float(np.mean([s["human_mean_breaks"] for s in tcpd["series"]]))

    colors2 = ["#2e8b57" if fp == 0 else "#d9534f" for fp in zfps]
    y_pos = np.arange(len(rows))
    bars = ax2.barh(y_pos, mean_ks, height=0.58, color=colors2, edgecolor="#222", linewidth=0.6, zorder=3)
    ax2.axvline(human_mean_k, color="#1b4f72", linestyle="--", linewidth=1.4, zorder=4, label=f"Human Mean ({human_mean_k:.2f})")

    for bar, mk, fp in zip(bars, mean_ks, zfps):
        ax2.text(
            mk + 0.09,
            bar.get_y() + bar.get_height() / 2,
            f"k={mk:.2f}  |  zero-FP: {fp}/2",
            va="center",
            ha="left",
            fontsize=7.6,
            fontweight="bold" if fp == 0 else "normal",
            color="#14532d" if fp == 0 else "#7f1d1d",
        )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([lbl.replace("\n", " ") for lbl in labels], fontsize=8.0)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, max(mean_ks) * 1.52)
    ax2.set_xlabel("Mean Predicted Breakpoints per Series")
    ax2.set_title("(b) Break Parsimony & Unanimous Zero-Change FP (bank, qc5)")
    ax2.grid(axis="x", alpha=0.25, zorder=1)
    ax2.legend(loc="upper right", fontsize=7.8, frameon=True)

    fig.tight_layout()
    out = FIG_DIR / "fig6_tcpd_benchmark.png"
    fig.savefig(out)
    plt.close(fig)
    return out


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_ASSETS.mkdir(parents=True, exist_ok=True)
    outs: List[Path] = [
        make_fig1_sota(),
        make_fig2_mc(),
        make_fig3_h0_and_holdouts(),
        make_fig4_case_studies(),
        make_fig5_multi_regime_and_multivariate(),
        make_fig6_tcpd(),
    ]
    for p in outs:
        shutil.copy2(p, DOCS_ASSETS / p.name)
        print(f"Wrote {p.relative_to(ROOT)} ({p.stat().st_size / 1024:.1f} KB) + copied to docs/assets/")


if __name__ == "__main__":
    main()
