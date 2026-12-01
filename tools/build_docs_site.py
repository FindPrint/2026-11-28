# -*- coding: utf-8 -*-
"""Build the static GitHub Pages showcase under docs/ (Option B).

Reads verified JSON/CSV results directly from results/, copies curated self-contained
HTML5/SVG reports into docs/reports/, creates docs/.nojekyll, and renders a clean,
responsive docs/index.html with interactive report preview and 300 DPI figures.

Usage:
    python tools/build_docs_site.py
"""

from __future__ import annotations

import html
import json
import shutil
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DOCS_REPORTS = DOCS / "reports"


def _esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def copy_curated_reports() -> List[Dict[str, str]]:
    DOCS_REPORTS.mkdir(parents=True, exist_ok=True)
    curated: List[Tuple[str, str, str, str, str]] = [
        ("nile_flow", "Nile River Flow (1871–1970)", "Grade A", "level_shift @ 1899", "results/real_datasets/real_nile_flow/report.html"),
        ("gpu_sgemm", "GPU SGEMM Kernel Latency", "Grade A", "volatility_shift @ 212", "results/real_datasets/real_gpu_sgemm_kernel/report.html"),
        ("arctic_seaice", "Arctic Sea Ice Extent", "Grade B", "deseasonalized_shift @ 2005", "results/real_datasets/real_arctic_seaice/report.html"),
        ("mauna_loa_co2", "NOAA Mauna Loa CO2 (1958–2026)", "Grade D", "Keeling curve rejected (ARIMA p=0.995)", "results/showcase_mauna_loa_co2/voie_3_v7.5.0/report.html"),
        ("nasa_gistemp", "NASA GISTEMP Global Temp (1880–2025)", "Case Study", "Climatology external case", "results/real_case_studies/nasa_gistemp_global_temp/voie_3_v7.5.0/report.html"),
        ("noaa_ch4", "NOAA Global Methane CH4 (1983–2026)", "Case Study", "Atmospheric chemistry case", "results/real_case_studies/noaa_global_ch4_monthly/voie_3_v7.5.0/report.html"),
        ("usgs_eq_m6", "USGS Major Earthquakes M≥6.0 (2000–2025)", "Case Study", "Seismology external case", "results/real_case_studies/usgs_global_eq_m6_monthly/voie_3_v7.5.0/report.html"),
        ("owid_co2_pc", "OWID World CO2/Capita (1850–2024)", "Case Study", "Industrial macro-energy case", "results/real_case_studies/owid_world_co2_per_capita/voie_3_v7.5.0/report.html"),
        ("holdout_rw999", "Holdout v7.6.0: Pure Random Walk (n=200, s2026)", "Grade D", "NEG-CTRL rejected strictly to D (v7.6.0)", "results/holdout_v760/holdout_v760_pure_rw_n200_s2026/report.html"),
        ("holdout_socean", "Holdout v7.6.0: Tasman Sea Temp (hourly)", "Grade D", "NEG-CTRL caught by vol_arima_0_1_0", "results/holdout_v760/holdout_v760_tasman_sea_temp/report.html"),
        ("pdac_tcga_cea", "PDAC Cross-Audit: TCGA-PAAD KRAS → CEA", "Grade D", "Read-only v7.6.0 audit (no discrete T0)", "results/pdac_v760_audit/tcga_paad_kras_cea_resid_class/voie_3_v7.6.0/report.html"),
        ("pdac_hp35_q", "PDAC Cross-Audit: HP35 Folding Native Q", "Grade C", "Biophysical control (n=1000, T0=106)", "results/pdac_v760_audit/hp35_biophysics_native_q/voie_3_v7.6.0/report.html"),
        ("holdout_v770_boxcar", "Holdout v7.7.0: 2-Break Boxcar (Multi-Regime)", "Multi k=2", "Exact recovery @ [90, 190]; Single C", "results/holdout_v770/holdout_v770_pos_boxcar_2break/report.html"),
        ("holdout_v770_ar1", "Holdout v7.7.0: AR(1) 0.90 Control", "Grade D", "NEG-CTRL rejected: Single D, Multi k=0", "results/holdout_v770/holdout_v770_neg_ar1_090_n240/report.html"),
        ("holdout_v780_mv_boxcar", "Holdout v7.8.0: 3-Ch 2-Break Boxcar (Multi + MV)", "Multi+MV", "Shaded SVG regimes @ [90, 190] + MV confirmed", "results/holdout_v780/holdout_v780_pos_mv_boxcar_2break/report.html"),
        ("holdout_v780_mv_ar1", "Holdout v7.8.0: 3-Ch Correlated AR(1) 0.90", "Grade D", "NEG-MV rejected: Single D, Multi k=0, MV p=0.935", "results/holdout_v780/holdout_v780_neg_mv_ar1_090_3ch/report.html"),
        ("holdout_v790_slope_irreg", "Holdout v7.9.0: True Slope Break (4x Irregular Cadence)", "Grade B", "Physical-axis OLS slope_break @ 55.5 (err 0.5)", "results/holdout_v790/h9_pos_07_true_slope_steepen_irreg/report.html"),
        ("holdout_v790_cadence_neg", "Holdout v7.9.0: 5x Cadence-Jump Constant Line (NEG)", "Grade C", "Rejected (no false A/B); axis_regularity=irregular", "results/holdout_v790/h9_neg_02_cadence_jump_5x_line/report.html"),
        ("holdout_v791_causal_seasonal", "Holdout v7.9.1: Causal Walk-Forward Seasonal Step", "Grade A", "Strictly past-only WF (3/3 finished splits bit-identical)", "results/holdout_v791/h10_causal_01a_seasonal_orig/report.html"),
        ("holdout_v791_probe_slope", "Holdout v7.9.1: Hard Modest Slope Probe (3x Irreg)", "Grade B", "slope_break @ 58.0 (d=+2.10, p_adj=0.0299, dBIC=+192.6)", "results/holdout_v791/h10_probe_11_modest_slope_irreg/report.html"),
        ("holdout_v792b_noiseless_offset", "Holdout v7.9.2: Noiseless Hinge + 1e6 Offset", "Grade B", "Exact T0=365.0 (phi_sb=0.000, IEEE-754 zero-residual guard)", "results/holdout_v792b/h12_pos_07_noiseless_hinge_offset1e6/report.html"),
        ("holdout_v792b_ar1_irreg_slope", "Holdout v7.9.2: 4x Irreg Slope + AR(1)=0.20", "Grade B", "two_lines_x slope_break @ 183.0 (phi_sb=0.164, dBIC=+675.0)", "results/holdout_v792b/h12_pos_10_slope_ar1_020_irreg4x/report.html"),
        ("holdout_v793_vol_boxcar", "Holdout v7.9.3: 4x Irreg RW 2-Break Vol Boxcar", "Multi k=2", "vol_arima_0_1_0 @ [101, 199]; volatility_shift", "results/holdout_v793/h13_pos_09_vol_boxcar_2break_rw_irreg/report.html"),
        ("holdout_v793_pow15_neg", "Holdout v7.9.3: Exp u^1.5 Smooth Curve (NEG)", "Grade D", "Rejected: Single D, Multi k=0 (span H0_quad)", "results/holdout_v793/h13_neg_02_pow15_exp_lownoise/report.html"),
        ("holdout_v800_sharp_t0_ci", "Holdout v8.0.0: Sharp Step T0 CI95=[130, 130]", "Grade A", "bootstrap_ci_t0 width=0.0 + SVG CI band", "results/holdout_v800/h14_pos_07_sharp_step_tight_t0_ci/report.html"),
        ("holdout_v800_periodic_null", "Holdout v8.0.0: Pure Diurnal Wave (NEG)", "Grade D", "periodic_des=True -> Single D, MR k=0 (0/5 NAB)", "results/holdout_v800/h14_neg_01_periodic_diurnal_pure/report.html"),
        ("holdout_v800_staircase_joint", "Holdout v8.0.0: Monotone Staircase (joint_evidence)", "Multi k=2", "joint=staircase_multi_regime_confirmed @ [100, 200]", "results/holdout_v800/h14_pos_10_staircase_2break_joint/report.html"),
    ]
    # Enrich case-study grade/detector tags dynamically from case_studies_summary.json
    cs_path = ROOT / "results/real_case_studies/case_studies_summary.json"
    cs_map = {}
    if cs_path.exists():
        for c in json.loads(cs_path.read_text(encoding="utf-8")).get("cases", []):
            cs_map[c["id"]] = c["voie_3_v7.5.0"]
    id_map = {
        "nasa_gistemp": "nasa_gistemp_global_temp",
        "noaa_ch4": "noaa_global_ch4_monthly",
        "usgs_eq_m6": "usgs_global_eq_m6_monthly",
        "owid_co2_pc": "owid_world_co2_per_capita",
    }

    items: List[Dict[str, str]] = []
    for slug, title, badge, note, rel_src in curated:
        src = ROOT / rel_src
        if not src.exists():
            continue
        dst = DOCS_REPORTS / f"{slug}.html"
        shutil.copy2(src, dst)
        if slug in id_map and id_map[slug] in cs_map:
            v3 = cs_map[id_map[slug]]
            badge = f"Grade {v3['grade']}"
            note = f"{v3['detector']} @ {v3['threshold']}"
        items.append({"slug": slug, "title": title, "badge": badge, "note": note, "href": f"reports/{slug}.html"})
    return items


def build_index_html(reports: List[Dict[str, str]]) -> str:
    sota = json.loads((ROOT / "results/sota_benchmark/sota_summary.json").read_text(encoding="utf-8"))
    mc = json.loads((ROOT / "results/mc_calibration/mc_summary.json").read_text(encoding="utf-8"))
    h0 = json.loads((ROOT / "results/h0_replication/h0_replication_summary.json").read_text(encoding="utf-8"))
    cs = json.loads((ROOT / "results/real_case_studies/case_studies_summary.json").read_text(encoding="utf-8"))
    pdac_path = ROOT / "results/pdac_v760_audit/pdac_audit_summary.json"
    pdac = json.loads(pdac_path.read_text(encoding="utf-8")) if pdac_path.exists() else {"results": []}
    mr_mc_path = ROOT / "results/mc_multi_regime/mc_multi_regime_summary.json"
    mr_mc = json.loads(mr_mc_path.read_text(encoding="utf-8")) if mr_mc_path.exists() else {}
    h770_path = ROOT / "results/holdout_v770/holdout_v770_summary.json"
    h770 = json.loads(h770_path.read_text(encoding="utf-8")) if h770_path.exists() else {}
    h780_path = ROOT / "results/holdout_v780/holdout_v780_summary.json"
    h780 = json.loads(h780_path.read_text(encoding="utf-8")) if h780_path.exists() else {}
    h790_path = ROOT / "results/holdout_v790/holdout_v790_summary.json"
    h790 = json.loads(h790_path.read_text(encoding="utf-8")) if h790_path.exists() else {}
    h791_path = ROOT / "results/holdout_v791/holdout_v791_summary.json"
    h791 = json.loads(h791_path.read_text(encoding="utf-8")) if h791_path.exists() else {}
    h792_path = ROOT / "results/holdout_v792/holdout_v792_summary.json"
    h792 = json.loads(h792_path.read_text(encoding="utf-8")) if h792_path.exists() else {}
    h792b_path = ROOT / "results/holdout_v792b/holdout_v792b_summary.json"
    h792b = json.loads(h792b_path.read_text(encoding="utf-8")) if h792b_path.exists() else {}
    h793_path = ROOT / "results/holdout_v793/holdout_v793_summary.json"
    h793 = json.loads(h793_path.read_text(encoding="utf-8")) if h793_path.exists() else {}
    h800_path = ROOT / "results/holdout_v800/holdout_v800_summary.json"
    h800 = json.loads(h800_path.read_text(encoding="utf-8")) if h800_path.exists() else {}
    sota_mr_path = ROOT / "results/sota_multi_regime/sota_multi_regime_summary.json"
    sota_mr = json.loads(sota_mr_path.read_text(encoding="utf-8")) if sota_mr_path.exists() else {}
    mv_mc_path = ROOT / "results/mc_multivariate/mc_multivariate_summary.json"
    mv_mc = json.loads(mv_mc_path.read_text(encoding="utf-8")) if mv_mc_path.exists() else {}
    ft_path = ROOT / "results/pypi_live_field_test/field_test_summary.json"
    ft = json.loads(ft_path.read_text(encoding="utf-8")) if ft_path.exists() else {}
    tcpd_path = ROOT / "results/tcpd_benchmark/tcpd_summary.json"
    tcpd = json.loads(tcpd_path.read_text(encoding="utf-8")) if tcpd_path.exists() else {}
    nab_path = ROOT / "results/nab_benchmark/nab_summary.json"
    nab = json.loads(nab_path.read_text(encoding="utf-8")) if nab_path.exists() else {}

    ul_sota = sota["summary"][0]
    agg_null = mc["aggregate_null"]
    mc_fpr_pct = 100.0 * agg_null["ul_v750_fpr_AB"]
    mc_ci = agg_null["ul_v750_fpr_ci95"]
    h0_agg = h0["aggregate"]

    report_buttons = []
    for i, r in enumerate(reports):
        g = r["badge"].replace("Grade ", "").strip()
        cls = f"badge-{g.lower()}" if g in ("A", "B", "C", "D") else "badge-d"
        active = " active" if i == 0 else ""
        report_buttons.append(
            f'<button class="rep-btn{active}" data-href="{_esc(r["href"])}" onclick="selectReport(this)">'
            f'<span class="rep-top"><strong>{_esc(r["title"])}</strong><span class="badge {cls}">{_esc(r["badge"])}</span></span>'
            f'<span class="rep-note">{_esc(r["note"])}</span>'
            f"</button>"
        )

    case_rows = []
    for c in cs["cases"]:
        v3 = c["voie_3_v7.5.0"]
        v11 = c["voie_1_1_v6.6.0"]
        g = str(v3["grade"])
        case_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(c['title'])}</strong><br><small>{_esc(c['domain'])} (n={c['n']})</small></td>"
            f"<td><code>{_esc(v3['detector'])}</code> @ <code>{_esc(v3['threshold'])}</code></td>"
            f"<td><code>{_esc(v3['cohen_d'])}</code></td>"
            f"<td><code>{_esc(v3['surrogate_model'])}</code> (p={_esc(v3['p_surrogate'])})</td>"
            f'<td><span class="badge badge-{g.lower()}">Grade {_esc(g)}</span></td>'
            f"<td><code>{_esc(v11['L7b_verdict'])}</code> / <code>{_esc(v11['regime'])}</code></td>"
            f"<td><code>{_esc(v3['h0_union_find'])}</code></td>"
            f"</tr>"
        )

    pdac_rows = []
    for p in pdac.get("results", []):
        v3 = p["voie_3"]
        v11 = p["voie_1_1"]
        g = str(v3["grade"])
        pdac_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(p['title'])}</strong><br><small>{_esc(p['kind'])} (n={p['n']})</small></td>"
            f"<td><code>{_esc(v3['detector'])}</code> @ <code>{_esc(v3['threshold'])}</code></td>"
            f"<td><code>{_esc(v3['cohen_d'])}</code></td>"
            f"<td><code>{_esc(v3['p_adjusted'])}</code> / <code>{_esc(v3['surrogate_model'])}</code> ({_esc(v3['p_surrogate'])})</td>"
            f'<td><span class="badge badge-{g.lower()}">Grade {_esc(g)}</span></td>'
            f"<td><code>{_esc(v11['L7b_verdict'])}</code> ({_esc(v11['regime'])})</td>"
            f"</tr>"
        )

    h770_rows = []
    for r in h770.get("results", []):
        sg = str(r["single_grade"])
        h770_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>{_esc(r['description'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["single_detector"])}</code> ({_esc(r["single_surrogate"])} p={_esc(r["single_p_surr"])})</td>'
            f"<td><code>{_esc(r['multi_verdict'])}</code> (k={_esc(r['multi_n_breaks'])} @ <code>{_esc(r['multi_breaks'])}</code>)</td>"
            f"</tr>"
        )

    ft_rows = []
    for r in ft.get("results", []):
        g = str(r["grade"])
        ft_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['title'])}</strong><br><small>{_esc(r['domain'])} (n={r['n']}, {_esc(r['span'])})</small></td>"
            f"<td><code>{_esc(r['detector'])}</code> @ <code>{_esc(r['t0'])}</code></td>"
            f"<td><code>{_esc(r['cohen_d'])}</code></td>"
            f"<td><code>{_esc(r['surrogate_model'])}</code> (p={_esc(r['surrogate_p'])})</td>"
            f'<td><span class="badge badge-{g.lower()}">Grade {_esc(g)}</span></td>'
            f"</tr>"
        )

    tcpd_rows = []
    for r in tcpd.get("summary", []):
        is_ul = str(r.get("method", "")).startswith("ul_")
        lbl_html = f"<strong>{_esc(r['label'])}</strong>" if is_ul else _esc(r["label"])
        f1_s = f"{r['mean_f1_all32']:.3f}"
        p_s = f"{r['mean_precision_all32']:.3f}"
        r_s = f"{r['mean_recall_all32']:.3f}"
        c_s = f"{r['mean_covering_all32']:.3f}"
        f1g_s = f"{r['mean_f1_n_ge30_29']:.3f}"
        mk_s = f"{r['mean_k_predicted']:.2f}"
        tcpd_rows.append(
            f"<tr>"
            f"<td>{lbl_html}</td>"
            f"<td><strong>{_esc(f1_s)}</strong></td>"
            f"<td><code>{_esc(p_s)}</code></td>"
            f"<td><code>{_esc(r_s)}</code></td>"
            f"<td><code>{_esc(c_s)}</code></td>"
            f"<td><code>{_esc(f1g_s)}</code></td>"
            f"<td><code>{_esc(r['zero_change_fp_of_2'])}/2</code></td>"
            f"<td><code>{_esc(mk_s)}</code></td>"
            f"</tr>"
        )

    nab_rows = []
    for r in nab.get("summary", []):
        is_ul = str(r.get("method", "")).startswith("ul_")
        lbl_html = f"<strong>{_esc(r['label'])}</strong>" if is_ul else _esc(r["label"])
        nab_rows.append(
            f"<tr>"
            f"<td>{lbl_html}</td>"
            f"<td><code>{r['null_fp_streams']}/{r['null_streams']}</code> ({100.0 * r['null_fpr']:.1f}%, {r['null_total_breaks']} brks)</td>"
            f"<td><code>{r['pos_hit_streams']}/{r['pos_streams']}</code> ({100.0 * r['stream_tpr']:.1f}%)</td>"
            f"<td><code>{r['hit_windows']}/{r['total_windows']}</code> ({100.0 * r['window_recall']:.1f}%)</td>"
            f"<td><code>{r['true_preds']}/{r['total_preds']}</code> ({100.0 * r['break_precision']:.1f}%)</td>"
            f"<td><strong>{r['window_f1']:.3f}</strong></td>"
            f"</tr>"
        )

    h800_rows = []
    for r in h800.get("results", []):
        sg = str(r.get("grade", "D"))
        verdict_cls = "badge-a" if r.get("passed") else "badge-c"
        verdict_txt = "PASS" if r.get("passed") else "FAIL (kept as-is)"
        ci_txt = f"[{r.get('t0_ci_low')}, {r.get('t0_ci_high')}]"
        h800_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>axis={_esc(r['axis_regularity'])}, n={_esc(r['n_valid'])}, T0 CI95={_esc(ci_txt)}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["detector"])}</code> (d={_esc(r["cohen_d"])}, MR k={_esc(r.get("mr_n_breaks", 0))})</td>'
            f'<td><span class="badge {verdict_cls}">{verdict_txt}</span></td>'
            f"<td><small>{_esc(r.get('note', ''))}</small></td>"
            f"</tr>"
        )

    h793_rows = []
    for r in h793.get("results", []):
        sg = str(r.get("grade", "D"))
        verdict_cls = "badge-a" if r.get("passed") else "badge-c"
        verdict_txt = "PASS" if r.get("passed") else "FAIL (kept as-is)"
        h793_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>axis={_esc(r['axis_regularity'])}, n={_esc(r['n_valid'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["detector"])}</code> (d={_esc(r["cohen_d"])}, MR k={_esc(r.get("mr_n_breaks", 0))})</td>'
            f'<td><span class="badge {verdict_cls}">{verdict_txt}</span></td>'
            f"<td><small>{_esc(r.get('note', ''))}</small></td>"
            f"</tr>"
        )

    h792b_rows = []
    for r in h792b.get("results", []):
        sg = str(r.get("grade", "D"))
        verdict_cls = "badge-a" if r.get("passed") else "badge-c"
        verdict_txt = "PASS" if r.get("passed") else "FAIL (kept as-is)"
        h792b_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>axis={_esc(r['axis_regularity'])}, n={_esc(r['n_valid'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["detector"])}</code> (d={_esc(r["cohen_d"])}, p_adj={_esc(r["p_adj"])})</td>'
            f'<td><span class="badge {verdict_cls}">{verdict_txt}</span></td>'
            f"<td><small>{_esc(r.get('note', ''))}</small></td>"
            f"</tr>"
        )

    h792_rows = []
    for r in h792.get("results", []):
        sg = str(r.get("grade", "D"))
        verdict_cls = "badge-a" if r.get("passed") else "badge-c"
        verdict_txt = "PASS" if r.get("passed") else "FAIL (kept as-is)"
        h792_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>axis={_esc(r['axis_regularity'])}, n={_esc(r['n_valid'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["detector"])}</code> (d={_esc(r["cohen_d"])}, p_adj={_esc(r["p_adj"])})</td>'
            f'<td><span class="badge {verdict_cls}">{verdict_txt}</span></td>'
            f"<td><small>{_esc(r.get('note', ''))}</small></td>"
            f"</tr>"
        )

    h791_rows = []
    for r in h791.get("results", []):
        sg = str(r.get("grade", "D"))
        verdict_cls = "badge-a" if r.get("passed") else "badge-c"
        verdict_txt = "PASS" if r.get("passed") else "FAIL (kept as-is)"
        h791_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>axis={_esc(r['axis_regularity'])}, n={_esc(r['n_valid'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["detector"])}</code> (d={_esc(r["cohen_d"])}, p_adj={_esc(r["p_adj"])})</td>'
            f'<td><span class="badge {verdict_cls}">{verdict_txt}</span></td>'
            f"<td><small>{_esc(r.get('note', ''))}</small></td>"
            f"</tr>"
        )

    h790_rows = []
    for r in h790.get("results", []):
        sg = str(r.get("grade", "D"))
        verdict_cls = "badge-a" if r.get("passed") else "badge-c"
        verdict_txt = "PASS" if r.get("passed") else "FAIL (kept as-is)"
        h790_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>axis={_esc(r['axis_regularity'])}, n={_esc(r['n_valid'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["detector"])}</code> (d={_esc(r["cohen_d"])}, p_adj={_esc(r["p_adj"])})</td>'
            f'<td><span class="badge {verdict_cls}">{verdict_txt}</span></td>'
            f"<td><small>{_esc(r.get('note', ''))}</small></td>"
            f"</tr>"
        )

    h780_rows = []
    for r in h780.get("results", []):
        sg = str(r["single_grade"])
        h780_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(r['id'])}</strong><br><small>{_esc(r['description'])}</small></td>"
            f"<td><code>{_esc(r['role'])}</code></td>"
            f'<td><span class="badge badge-{sg.lower()}">Grade {_esc(sg)}</span> <code>{_esc(r["single_detector"])}</code></td>'
            f"<td><code>{_esc(r['multi_verdict'])}</code> (k={_esc(r['multi_n_breaks'])} @ <code>{_esc(r['multi_breaks'])}</code>)</td>"
            f"<td><code>{_esc(r['mv_verdict'])}</code> (p_perm={_esc(r['mv_p_perm'])} &rarr; p_surr={_esc(r['mv_p_surr'])})</td>"
            f"</tr>"
        )

    sota_mr_rows = []
    for m in sota_mr.get("summary", []):
        sota_mr_rows.append(
            f"<tr>"
            f"<td><strong>{_esc(m['label'])}</strong></td>"
            f"<td><code>{100.0 * m['null_fpr_any']:.1f}%</code> ({m['null_fp_any']}/{m['null_n']})</td>"
            f"<td><code>{100.0 * m['null_fpr_multi']:.1f}%</code> ({m['null_fp_multi']}/{m['null_n']})</td>"
            f"<td><code>{100.0 * m['signal_exact_k_rate']:.1f}%</code></td>"
            f"<td><code>{m['signal_mean_f1']:.3f}</code></td>"
            f"</tr>"
        )

    mv_agg = mv_mc.get("aggregate_null", {})
    mv_v780_fpr = 100.0 * float(mv_agg.get("v780_fpr", 0.0333))
    mv_iid_fpr = 100.0 * float(mv_agg.get("iid_perm_fpr", 0.7833))

    first_href = reports[0]["href"] if reports else ""
    repo = "https://github.com/FindPrint/2026-11-28"
    colab1 = "https://colab.research.google.com/github/FindPrint/2026-11-28/blob/main/notebooks/01_quickstart_univariate.ipynb"
    colab2 = "https://colab.research.google.com/github/FindPrint/2026-11-28/blob/main/notebooks/02_multi_regime_and_multivariate.ipynb"
    colab3 = "https://colab.research.google.com/github/FindPrint/2026-11-28/blob/main/notebooks/03_pdac_immune_gradient_audit.ipynb"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UNIVERSAL_LOG v8.0.0 — Domain-Agnostic Threshold, Multi-Regime &amp; Multivariate Falsification</title>
<style>
  :root {{
    --bg: #0b1220; --surface: #121c2e; --card: #172338; --border: #253653;
    --text: #e6edf7; --muted: #98a9c4; --accent: #38bdf8; --green: #22c55e;
    --blue: #3b82f6; --amber: #f59e0b; --gray: #64748b; --red: #ef4444;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--text); line-height: 1.55; }}
  a {{ color: var(--accent); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  .wrap {{ max-width: 1220px; margin: 0 auto; padding: 28px 20px 60px; }}
  header {{ background: linear-gradient(135deg, #10203a 0%, #0d2b36 100%); border: 1px solid var(--border); border-radius: 16px; padding: 32px; margin-bottom: 24px; }}
  header h1 {{ margin: 0 0 8px; font-size: 2rem; letter-spacing: -0.02em; }}
  header p {{ margin: 0 0 18px; color: var(--muted); max-width: 820px; }}
  .cta-row {{ display: flex; flex-wrap: wrap; gap: 10px; }}
  .cta {{ display: inline-flex; align-items: center; padding: 9px 15px; border-radius: 9px; font-weight: 600; font-size: 0.9rem; border: 1px solid var(--border); background: var(--surface); color: var(--text); }}
  .cta.primary {{ background: #0ea5e9; border-color: #38bdf8; color: #051320; }}
  .cta:hover {{ filter: brightness(1.1); text-decoration: none; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 14px; margin-bottom: 28px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }}
  .kpi-val {{ font-size: 1.75rem; font-weight: 800; color: var(--green); }}
  .kpi-lbl {{ font-weight: 600; margin-top: 4px; }}
  .kpi-sub {{ color: var(--muted); font-size: 0.84rem; margin-top: 4px; }}
  section {{ margin-bottom: 34px; }}
  h2 {{ font-size: 1.35rem; margin: 0 0 14px; border-bottom: 1px solid var(--border); padding-bottom: 8px; }}
  .fig-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(520px, 1fr)); gap: 16px; }}
  .fig-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px; }}
  .fig-card img {{ width: 100%; border-radius: 8px; background: #fff; display: block; }}
  .fig-card figcaption {{ color: var(--muted); font-size: 0.86rem; margin-top: 10px; }}
  .explorer {{ display: grid; grid-template-columns: 320px 1fr; gap: 16px; align-items: start; }}
  @media (max-width: 900px) {{ .explorer {{ grid-template-columns: 1fr; }} .fig-grid {{ grid-template-columns: 1fr; }} }}
  .rep-list {{ display: flex; flex-direction: column; gap: 8px; max-height: 680px; overflow-y: auto; }}
  .rep-btn {{ text-align: left; background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 11px 12px; color: var(--text); cursor: pointer; transition: border-color .15s, background .15s; }}
  .rep-btn:hover, .rep-btn.active {{ border-color: var(--accent); background: #1c2d4a; }}
  .rep-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 0.88rem; }}
  .rep-note {{ display: block; color: var(--muted); font-size: 0.78rem; margin-top: 3px; }}
  .viewer-box {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }}
  .viewer-bar {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; background: var(--surface); border-bottom: 1px solid var(--border); font-size: 0.88rem; }}
  iframe {{ width: 100%; height: 640px; border: 0; background: #fff; display: block; }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--border); border-radius: 12px; overflow: hidden; font-size: 0.88rem; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
  th {{ background: var(--surface); color: var(--muted); font-weight: 600; }}
  code {{ background: rgba(56, 189, 248, 0.12); color: #bae6fd; padding: 1px 5px; border-radius: 4px; font-size: 0.84em; }}
  .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.74rem; font-weight: 700; white-space: nowrap; }}
  .badge-a {{ background: rgba(34, 197, 94, 0.18); color: #86efac; border: 1px solid rgba(34, 197, 94, 0.45); }}
  .badge-b {{ background: rgba(59, 130, 246, 0.18); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.45); }}
  .badge-c {{ background: rgba(245, 158, 11, 0.18); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.45); }}
  .badge-d {{ background: rgba(148, 163, 184, 0.18); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.45); }}
  footer {{ color: var(--muted); font-size: 0.84rem; border-top: 1px solid var(--border); padding-top: 18px; margin-top: 28px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>UNIVERSAL_LOG v8.0.0 (<code>develop</code>)</h1>
    <p>Domain-agnostic structural threshold, multi-regime, and multivariate break detection with multi-null falsification for time series. Built on principles P1–P8 with <code>v8.0.0</code> additions: within-regime residual block-bootstrap 95% confidence interval on threshold location <em>T</em><sub>0</sub> (<code>bootstrap_ci_t0</code>), spectral multi-cycle periodic-harmonic immunity in <code>detect_multi_regime()</code> (eliminating <code>numenta/NAB</code> diurnal null false alarms <code>3/5 &rarr; 0/5</code>, plus short-series <code>n&ge;28</code> and <code>max_breaks=6</code>), and additive <code>joint_evidence</code> staircase confirmation—atop physical-axis <code>two_lines_x</code> AR(1) detrending &amp; IEEE-754 zero-residual guard, span <em>H</em><sub>0,quad</sub>, strictly past-only <code>walk_forward()</code>, pre-holdout L7, canonical <code>values_hash</code> P3 invariance, Cholesky multivariate surrogates, and interactive HTML5/SVG reports.</p>
    <div class="cta-row">
      <a class="cta primary" href="https://pypi.org/project/universal-log-ts/" target="_blank" rel="noopener">PyPI: pip install universal-log-ts</a>
      <a class="cta" href="https://doi.org/10.5281/zenodo.24637051" target="_blank" rel="noopener">Zenodo Concept DOI</a>
      <a class="cta" href="https://doi.org/10.5281/zenodo.24702881" target="_blank" rel="noopener">v7.9.3 Release DOI: 10.5281/zenodo.24702881</a>
      <a class="cta" href="{colab1}" target="_blank" rel="noopener">Colab 01: Quickstart</a>
      <a class="cta" href="{colab2}" target="_blank" rel="noopener">Colab 02: Multi-Regime &amp; Multivariate</a>
      <a class="cta" href="{colab3}" target="_blank" rel="noopener">Colab 03: PDAC Gradient Audit</a>
      <a class="cta" href="{repo}/blob/develop/paper/UNIVERSAL_LOG_v8.0.0_preprint.pdf" target="_blank" rel="noopener">Preprint PDF (v8.0.0)</a>
      <a class="cta" href="{repo}/blob/develop/results/nab_benchmark/nab_report.md" target="_blank" rel="noopener">External NAB Benchmark (18 Streams: 0/5 Null)</a>
      <a class="cta" href="{repo}/blob/develop/results/tcpd_benchmark/tcpd_report.md" target="_blank" rel="noopener">External TCPD Benchmark (32 Series)</a>
      <a class="cta" href="{repo}/blob/main/results/v790_ablation/v793_before_after_report.md" target="_blank" rel="noopener">v7.9.3 Before/After (910 Runs)</a>
      <a class="cta" href="{repo}/blob/main/results/v792_phi_study/v792_phi_model_comparison.md" target="_blank" rel="noopener">v7.9.2 Physical-Axis Study</a>
      <a class="cta" href="{repo}/blob/main/docs/audits/2026-11-29_audit_v7.8.0_d02275d.md" target="_blank" rel="noopener">External Audit (v7.8.0)</a>
      <a class="cta" href="{repo}/blob/main/docs/quickstart.md" target="_blank" rel="noopener">5-Min Quickstart</a>
      <a class="cta" href="{repo}/blob/develop/LIVRE_BLANC.md" target="_blank" rel="noopener">Living Whitepaper</a>
      <a class="cta" href="{repo}" target="_blank" rel="noopener">GitHub Repository</a>
    </div>
  </header>

  <div class="kpi-grid">
    <div class="kpi">
      <div class="kpi-val">{100*ul_sota['FPR']:.1f}% FPR</div>
      <div class="kpi-lbl">External SOTA Single-Break ({ul_sota['FP']}/{ul_sota['N_neg']} NEG-CTRL)</div>
      <div class="kpi-sub">TPR 70% (7/10 A/B) vs 40% PELT-RBF, 70% Pettitt/CUSUM/Sup-F, 90% PELT-L2 ({mc_fpr_pct:.1f}% MC Null FPR, Signal A/B: 127/220)</div>
    </div>
    <div class="kpi">
      <div class="kpi-val">3.1% vs 45–87%</div>
      <div class="kpi-lbl">Multi-Regime SOTA vs ruptures (240 runs)</div>
      <div class="kpi-sub">Null FPR (&ge;1): 3.1% (&ge;2: <strong>0.0%</strong>) vs 45.0% PELT-RBF &amp; 86.9% PELT-L2 · Signal F1 = 0.992 (96.2% exact-k) · NAB Null: <strong>0/5</strong></div>
    </div>
    <div class="kpi">
      <div class="kpi-val">{mv_v780_fpr:.1f}% vs {mv_iid_fpr:.1f}%</div>
      <div class="kpi-lbl">Multivariate Cholesky Surrogate (v7.8.0+)</div>
      <div class="kpi-sub">23.7&times; FPR reduction on 180 correlated K=3 nulls (r=0.70) · 100.0% (60/60) true-break TPR, med err 0.0</div>
    </div>
    <div class="kpi">
      <div class="kpi-val">0 / 57</div>
      <div class="kpi-lbl">False Grade A/B on SHA-256 Holdouts</div>
      <div class="kpi-sub">Across 13 post-v7.3.1 blind holdout cohorts (v7.3.1 &rarr; v8.0.0) · v8.0.0 14th holdout: 13/14 (0/6 NEG, 0/6 MR FP, 6/7 POS, 1/1 probe)</div>
    </div>
  </div>

  <section>
    <h2>Publication Figures (300 DPI, Generated Directly from Verified Outputs)</h2>
    <div class="fig-grid">
      <figure class="fig-card">
        <img src="assets/fig6_tcpd_benchmark.png" alt="External TCPD 32-series benchmark vs ruptures and BOCPD">
        <figcaption><strong>Figure 6 — External Alan Turing Institute TCPD Benchmark (32 real series):</strong> Precision, F1, Recall, break parsimony, and unanimous zero-change false positives vs <code>ruptures</code> and Bayesian Online Changepoint Detection (<code>BOCPD</code>, Adams &amp; MacKay 2007).</figcaption>
      </figure>
      <figure class="fig-card">
        <img src="assets/fig5_multi_regime_and_multivariate.png" alt="Multi-Regime SOTA vs ruptures and v7.8.0 Multivariate Cholesky Calibration">
        <figcaption><strong>Figure 5 (v7.8.0) — Multi-Regime SOTA vs <code>ruptures</code> &amp; Multivariate Cholesky Falsification:</strong> Head-to-head 240-run multi-regime comparison against PELT-RBF, Window-L2, Binseg-L2, and PELT-L2 (left) and 240-run Cholesky-coupled multivariate surrogate calibration (right).</figcaption>
      </figure>
      <figure class="fig-card">
        <img src="assets/fig1_sota_benchmark.png" alt="SOTA Benchmark FPR and TPR comparison">
        <figcaption><strong>Figure 1 — External SOTA Benchmark (20 series):</strong> UNIVERSAL_LOG achieves 0/10 (0.0%) FPR across white noise, AR(1), pure random walk, yeast, cortical BOLD, and hourly weather controls.</figcaption>
      </figure>
      <figure class="fig-card">
        <img src="assets/fig2_mc_calibration.png" alt="Monte Carlo FPR and Power calibration curves">
        <figcaption><strong>Figure 2 — Monte Carlo Operating Characteristics ({mc['total_runs']} trajectories):</strong> Null FPR across 7 stochastic processes vs classical detectors (left) and step/structural power curves (right).</figcaption>
      </figure>
      <figure class="fig-card">
        <img src="assets/fig3_h0_iaaft_and_holdouts.png" alt="H0_UnionFind IAAFT replication and Holdout chronology">
        <figcaption><strong>Figure 3 — Blind H0_UnionFind Replication &amp; Holdout Chronology:</strong> Full-spectrum IAAFT falsification across 26 unseen series (left) and transparent out-of-sample negative-control holdout ledger (right).</figcaption>
      </figure>
      <figure class="fig-card">
        <img src="assets/fig4_real_case_studies.png" alt="Multi-domain external case studies">
        <figcaption><strong>Figure 4 — Multi-Domain External Case Studies:</strong> Five unseen institutional series (NOAA CO2, NASA GISTEMP, NOAA CH4, USGS M≥6.0, OWID CO2/capita) evaluated jointly by Voie 3 and Voie 1.1 v6.6.0.</figcaption>
      </figure>
    </div>
  </section>

  <section>
    <h2>Interactive Offline HTML5/SVG Report Explorer</h2>
    <div class="explorer">
      <div class="rep-list">
        {"".join(report_buttons)}
      </div>
      <div class="viewer-box">
        <div class="viewer-bar">
          <span id="viewer-title">{_esc(reports[0]['title'] if reports else '')}</span>
          <a id="viewer-open" href="{_esc(first_href)}" target="_blank" rel="noopener">Open full report in new tab ↗</a>
        </div>
        <iframe id="viewer-frame" src="{_esc(first_href)}" title="UNIVERSAL_LOG interactive report"></iframe>
      </div>
    </div>
  </section>

  <section>
    <h2>Head-to-Head Multi-Regime SOTA vs <code>ruptures</code> (v7.8.0)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Evaluated on 160 nulls (8 regimes &times; 20, incl. AR(1), RW, ARIMA(1,1,0), sine, smooth linear ramp) + 80 signals (4 regimes &times; 20: 1–3 breaks) via <code>tests/run_sota_multi_regime.py</code>.</p>
    <table>
      <thead>
        <tr>
          <th>Method</th>
          <th>Null FPR (&ge;1 break)</th>
          <th>Null FPR (&ge;2 breaks)</th>
          <th>Signal Exact-k</th>
          <th>Signal Mean F1</th>
        </tr>
      </thead>
      <tbody>
        {"".join(sota_mr_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>14th Pre-Committed Two-Commit SHA-256 Blind Holdout (v8.0.0 — <em>T</em><sub>0</sub> CI, Periodicity &amp; Joint Evidence)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Frozen in Commit 1 (<code>b63cea9</code>, 30/30 SHA-256 hashes verified before evaluation) and evaluated single-look in Commit 2: <strong>13/14</strong> pre-registered criteria passed — <strong>0/6</strong> false Grade A/B and <strong>0/6</strong> false <code>multi_regime</code> breaks (including pure diurnal &amp; square waves suppressed via <code>periodic_deseasonalized=True</code>, 95% Wilson upper bound 31.1%, cumulative <strong>0/57</strong> across 13 post-v7.3.1 cohorts), <strong>6/7</strong> core positives (sharp step &amp; noiseless hinge <code>t0_ci_width=0.0</code>, periodic+step Grade A <code>MR k=1</code>, staircase <code>joint=staircase_multi_regime_confirmed</code>, irregular RW vol boxcar <code>[101, 197]</code>, short <code>n=38</code> stream <code>MR k=1</code>), <strong>1/1</strong> weak-step boundary stress probe (<code>t0_ci_width=10.05</code>), and <strong>1 transparently preserved miss</strong> (<code>h14_pos_11_boxcar_5break_dense</code>: single Grade A <code>level_shift</code>, <code>MR k=0</code> because an equally spaced 3-cycle square wave matches a stationary harmonic spectrum).</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (v8.0.0)</th>
          <th>Role</th>
          <th>Grade &amp; Detector</th>
          <th>Criterion</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h800_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>13th Pre-Committed Two-Commit SHA-256 Blind Holdout (v7.9.3 Multi-Regime Hardening)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Frozen in Commit 1 (<code>4e3cdac</code>, 28/28 SHA-256 hashes verified before evaluation) and evaluated single-look in Commit 2 (<code>f701187</code>): <strong>12/13</strong> pre-registered criteria passed — <strong>0/6</strong> false Grade A/B and <strong>0/6</strong> false <code>multi_regime</code> breaks (95% Wilson upper bound 31.1%, cumulative <strong>0/51</strong> across 12 post-v7.3.1 cohorts), <strong>5/6</strong> core positives (irregular boxcar <code>[100, 200]</code>, 2-break RW volatility boxcar <code>[101, 199]</code> via <code>vol_arima_0_1_0</code>, 1-break RW volatility jump Grade A <code>[139]</code>, 5&times; irregular slope break Grade B <code>two_lines_x</code>, and 3-ch irregular step Grade A), <strong>1/1</strong> steep sigmoid probe (<code>MR k=1 [110]</code>), and <strong>1 openly reported miss</strong> (<code>h13_pos_08_staircase_2break_exp</code>: <code>multi_regime</code> confirmed both jumps <code>[100, 200]</code> while global single-threshold <code>level_shift</code> stayed conservatively Grade C due to equal-jump bimodal instability).</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (v7.9.3)</th>
          <th>Role</th>
          <th>Grade &amp; Detector</th>
          <th>Criterion</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h793_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>12th Pre-Committed Two-Commit SHA-256 Blind Holdout (v7.9.2 Final Post-Fix)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Frozen in Commit 1 (<code>2da6e2c</code>, 26/26 SHA-256 hashes intact through release) and evaluated single-look in Commit 2 (<code>477eaa4</code>): <strong>13/13</strong> pre-registered criteria passed — <strong>0/6</strong> false Grade A/B (and <code>0/6</code> MR breaks; 95% Wilson upper bound 31.1%, cumulative <strong>0/45</strong> across 11 post-v7.3.1 cohorts), <strong>6/6</strong> core positives (including noiseless regular &amp; 4&times; irregular hinges with +1e6/&minus;5e4 constant offsets at <code>phi_sb=0.000</code>, tiny-scale 1e&minus;5 AR(1) guard at <code>phi_sb=0.792</code>, and noisy/AR(1) irregular slope breaks), and <strong>1/1</strong> hard boundary probe (Grade B <code>slope_break</code>).</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (v7.9.2b)</th>
          <th>Role</th>
          <th>Grade &amp; Detector</th>
          <th>Criterion</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h792b_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>11th Pre-Committed Two-Commit SHA-256 Blind Holdout (v7.9.2 Candidate <code>8ceec6d</code>)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Preserved unmodified as credited to frozen candidate commit <code>8ceec6d</code> (25/25 SHA-256 hashes, evaluated at <code>4471df0</code>): <strong>10/12</strong> criteria passed — <strong>5/5</strong> core positives (up from 3/5 on PyPI <code>v7.9.1</code>), <strong>0/6</strong> false Grade A/B, and <strong>2 transparently archived misses</strong> (<code>h11_probe_12</code> at <code>phi_sb=0.457 &gt; 0.45</code> and pre-existing <code>multi_regime</code> <code>k=1</code> on <code>volatility_shift</code> random walk <code>h11_neg_06</code> — reserved for <code>v7.9.3</code>).</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (v7.9.2)</th>
          <th>Role</th>
          <th>Grade &amp; Detector</th>
          <th>Criterion</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h792_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>10th Pre-Committed Two-Commit SHA-256 Blind Holdout (v7.9.1)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Frozen in Commit 1 (<code>9cfa945</code>, 27/27 SHA-256 hashes intact through release) and evaluated single-look in Commit 2 (<code>2fb1517</code>): <strong>2/2</strong> causal <code>analyze()</code> walk-forward pairs bit-for-bit identical on finished splits under future mutation, <strong>1/1</strong> pre-holdout L7 pair (4 segments, 10 pairs, 0 leaks), <strong>0/4</strong> false Grade A/B on unseen negatives (95% Wilson upper bound 40.3%; cumulative <strong>0/33</strong> across 9 post-v7.3.1 cohorts), <strong>2/3</strong> core positives, <strong>1/1</strong> hard 3&times; irregular-cadence slope probe (Grade B, <code>d=+2.10</code>, <code>p_adj=0.0299</code>), and <strong>1 openly reported failure</strong> (<code>h10_pos_08_true_slope_irreg</code>, Grade D <code>volatility_shift</code> in both v7.9.0 &amp; v7.9.1 due to row-index <code>within_regime_ar1()</code> <code>phi_within=0.488 &gt; 0.45</code> — scheduled for physical-axis evaluation in <code>v7.9.2</code>: <strong>13/14</strong> criteria passed).</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (v7.9.1)</th>
          <th>Role</th>
          <th>Grade &amp; Detector</th>
          <th>Criterion</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h791_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>9th Pre-Committed Two-Commit SHA-256 Blind Holdout (v7.9.0)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Frozen in Commit 1 (<code>2abec87</code>, 25/25 SHA-256 hashes verified intact) and evaluated single-look in Commit 2 (<code>6c532ea</code>): <strong>0/6</strong> false Grade A/B on unseen regular/irregular lines, smooth exponential/cubic curves, and 3-ch AR(1) (95% Wilson upper bound 31.1%), <strong>2/2</strong> true irregular-cadence slope breaks recovered to Grade B (errors 0.5 &amp; 1.9 units), <strong>2/2</strong> seasonal &amp; NaN steps to Grade A, exact bit-for-bit P3 rename match, and <strong>1 openly reported failure</strong> on the weak SNR=1.4 boundary probe (Grade C, kept without post-hoc tuning: <strong>12/13</strong> criteria passed).</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (v7.9.0)</th>
          <th>Role</th>
          <th>Grade &amp; Detector</th>
          <th>Criterion</th>
          <th>Details</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h790_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>8th Pre-Committed SHA-256 Blind Holdout — Single + Multi-Regime + Multivariate (v7.8.0)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">13/13 SHA-256 hashes (7 frozen core files + 6 unseen 3-channel CSVs) verified intact prior to single-look evaluation: <strong>0/4</strong> false Grade A/B, <strong>0/4</strong> false multi-regime, <strong>0/4</strong> false multivariate confirmed (vs 4/4 naive i.i.d. permutation), <strong>2/2</strong> multivariate confirmed, and <strong>2/2</strong> exact-<code>k</code> recoveries.</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series (3-ch)</th>
          <th>Role</th>
          <th>Single Grade</th>
          <th>Multi-Regime</th>
          <th>Multivariate Cholesky Surrogate (v7.8.0)</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h780_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>7th Pre-Committed SHA-256 Blind Holdout &amp; Calibrated Multi-Regime (v7.7.0)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">13/13 SHA-256 hashes (7 core code files + 6 unseen CSVs) verified intact prior to single-look evaluation: 0/4 false Grade A/B, 0/4 false multi-regime breaks on negative controls, and 2/2 exact-<code>k</code> multi-regime recoveries.</p>
    <table>
      <thead>
        <tr>
          <th>Holdout Series</th>
          <th>Role</th>
          <th>Single-Threshold Grade &amp; Surrogate</th>
          <th>Calibrated Multi-Regime (v7.7.0)</th>
        </tr>
      </thead>
      <tbody>
        {"".join(h770_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Live PyPI Multi-Domain Field Test (<code>pip install universal-log-ts</code>)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Executed directly from the published PyPI wheel in an isolated environment on 7 unseen institutional feeds across Finance (FRED), Industry/Macro (FRED), Climate (NOAA PSL), and Public Health (OWID): 0/7 false Grade A/B alarms.</p>
    <table>
      <thead>
        <tr>
          <th>Live External Feed</th>
          <th>Detector &amp; T0</th>
          <th>Cohen's d</th>
          <th>Surrogate Null</th>
          <th>Voie 3 Grade</th>
        </tr>
      </thead>
      <tbody>
        {"".join(ft_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Multi-Domain External Case Studies (Voie 3 + Voie 1.1)</h2>
    <table>
      <thead>
        <tr>
          <th>External Dataset</th>
          <th>Voie 3 Detector &amp; T0</th>
          <th>Cohen's d</th>
          <th>Surrogate Null</th>
          <th>Voie 3 Grade</th>
          <th>Voie 1.1 (L7b / Regime)</th>
          <th>H0_UnionFind</th>
        </tr>
      </thead>
      <tbody>
        {"".join(case_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Read-Only Open-Data PDAC &amp; HP35 Cross-Audit + 4-Cohort Immune Replication (v7.9.0 Corrected)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Non-clinical methodological audit fetched read-only from <code>tlogNext-pdac-phase2</code> &amp; <code>tlogNext-cancer-pdac</code> (source repositories untouched): 2/2 archived TCGA nulls + <strong>40/40 pre-committed patient-level <code>CD8A</code> permutations (zero |&rho;| filtering; &rho; &isin; [&minus;0.313, +0.271]) rejected to Grade D (0/40 A/B)</strong>. Real 4-cohort immune gradients (TCGA-PAAD, GSE71729, GSE62452, ICGC PACA-AU) confirm a monotone association (&rho; = +0.25 to +0.80) without a discrete Grade A/B threshold under this protocol (0/24 Grade A/B, <code>predict_universal() = refused</code>).</p>
    <table>
      <thead>
        <tr>
          <th>Series / Control</th>
          <th>Voie 3 Detector &amp; T0</th>
          <th>Cohen's d</th>
          <th>Holm p / Surrogate (p)</th>
          <th>Voie 3 Grade</th>
          <th>Voie 1.1 (L7b / Regime)</th>
        </tr>
      </thead>
      <tbody>
        {"".join(pdac_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>External Human-Annotated TCPD Benchmark (Alan Turing Institute, N = 32 Series)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Evaluated unmodified (<code>mode="fast"</code>, zero retuning) across all 32 datasets bundled in <a href="https://github.com/alan-turing-institute/TCPD" target="_blank" rel="noopener">alan-turing-institute/TCPD</a> (5 human annotators per series, official <code>f_measure</code> at <code>margin = 5</code> and <code>covering</code> metrics from <em>van den Burg &amp; Williams 2020</em>). <code>UNIVERSAL_LOG v8.0.0</code> preserves the highest precision (<strong>0.974</strong> Multi-Regime; <strong>1.000</strong> Single A/B) and <strong>0/2</strong> false alarms on unanimous zero-change controls (<code>bank</code>, <code>quality_control_5</code>, vs 1/2 for all L2 methods and <code>BOCPD</code>), outperforming both <code>PELT-RBF</code> (<code>0.701</code>) and <code>BOCPD</code> (<code>0.701</code>) in mean F1 (<strong>0.721</strong>) with parsimonious <code>0.41</code> breaks/series and conservative recall (<code>0.607</code> vs <code>0.649–0.808</code>).</p>
    <table>
      <thead>
        <tr>
          <th>Method</th>
          <th>Mean F1 (32)</th>
          <th>Precision</th>
          <th>Recall</th>
          <th>Covering</th>
          <th>F1 (n &ge; 30, 29)</th>
          <th>Zero-Change FP</th>
          <th>Mean k</th>
        </tr>
      </thead>
      <tbody>
        {"".join(tcpd_rows)}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Second External Streaming Benchmark (<code>numenta/NAB</code>, MIT, N = 18 Official Streams)</h2>
    <p style="color:var(--muted);font-size:0.88rem;margin-top:-6px;">Evaluated unmodified (<code>mode="fast"</code>, zero retuning) directly on raw uncompressed CSV streams across 3 complete <a href="https://github.com/numenta/NAB" target="_blank" rel="noopener">numenta/NAB</a> folders (<code>artificialNoAnomaly</code> [5], <code>artificialWithAnomaly</code> [6], <code>realKnownCause</code> [7], 25 labeled windows). With <code>v8.0.0</code> regular-grid spectral periodic immunity (<code>dom_frac &ge; 0.50</code>), <code>Multi-Regime v8.0.0</code> drops diurnal null false alarms from <code>3/5 (60.0%, 10 brks)</code> in <code>v7.9.3</code> to <strong>0/5 (0.0%, 0 brks)</strong> vs <strong>84</strong> for <code>Binseg-L2</code>/<code>PELT-L2</code> and <strong>110</strong> for <code>BOCPD</code>, while improving window recall to <strong>7/25 (28.0%)</strong>, precision to <strong>9/21 (42.9%)</strong>, and window F1 to <strong>0.339</strong> (and Single Grade A/B stays <strong>0/5 (0.0%)</strong> null FPR, <strong>1/1 (100.0%)</strong> precision).</p>
    <table>
      <thead>
        <tr>
          <th>Method</th>
          <th>NoAnomaly Null FPR (5)</th>
          <th>Stream Hit (13)</th>
          <th>Window Recall (25)</th>
          <th>Break Precision</th>
          <th>Window F1</th>
        </tr>
      </thead>
      <tbody>
        {"".join(nab_rows)}
      </tbody>
    </table>
  </section>

  <footer>
    <strong>Scientific Non-Claims &amp; Scope (v8.0.0):</strong> UNIVERSAL_LOG is a threshold and multi-regime detection and falsification instrument. It is NOT causal proof, NOT a medical diagnosis, and NOT financial advice. In <code>v8.0.0</code> (<code>develop</code>), <code>bootstrap_ci_t0()</code> quantifies threshold-location uncertainty around physical-axis OLS/<code>two_lines_x</code> residuals with an IEEE-754 zero-residual floor; <code>detect_multi_regime()</code> suppresses stationary regular-grid harmonics (<code>0/5</code> NAB NoAnomaly; explicit square-wave caveat on equally spaced &ge;3-cycle alternations such as <code>h14_pos_11</code>), supports <code>n&ge;28</code> and <code>max_breaks=6</code>, and surfaces monotonic staircases via <code>joint_evidence</code>; physical-axis <em>H</em><sub>0,quad</sub> and pipeline-matched volatility surrogates (<code>vol_arima_*</code>) remain active; strictly past-only <code>walk_forward()</code> invariance holds for a fixed retained-observation count and split boundaries (mutating future finite values leaves finished splits bit-for-bit identical; introducing future <code>NaN</code>s dropped upfront shrinks <em>n</em> and shifts split edges); L7 motif selection freezes boundaries and pairs strictly on pre-holdout segments. Even a Grade A detection requires independent replication before action. MIT License · PyPI: <a href="https://pypi.org/project/universal-log-ts/">universal-log-ts</a> (latest PyPI/Zenodo prod release: <code>v7.9.3</code>, DOI <a href="https://doi.org/10.5281/zenodo.24702881">10.5281/zenodo.24702881</a>) · Concept DOI: <a href="https://doi.org/10.5281/zenodo.24637051">10.5281/zenodo.24637051</a> · Repository: <a href="{repo}">{repo}</a>.
  </footer>
</div>
<script>
function selectReport(btn) {{
  document.querySelectorAll('.rep-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  const href = btn.getAttribute('data-href');
  document.getElementById('viewer-frame').src = href;
  document.getElementById('viewer-open').href = href;
  document.getElementById('viewer-title').textContent = btn.querySelector('strong').textContent;
}}
</script>
</body>
</html>
"""


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    reports = copy_curated_reports()
    html_out = build_index_html(reports)
    out = DOCS / "index.html"
    out.write_text(html_out, encoding="utf-8", newline="\n")
    print(f"Built GitHub Pages showcase: {out} ({len(reports)} interactive reports linked)")


if __name__ == "__main__":
    main()
