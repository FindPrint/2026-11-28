# -*- coding: utf-8 -*-
"""v7.9.0 reliability, invariance, physical-axis, causality, and deduplication tests."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze, demo_dataset, predict_universal
from universal_log.data import load_universal_dataset
from universal_log.falsification import walk_forward


def test_p3_strict_csv_rename_and_dataframe_invariance(tmp_path: Path) -> None:
    """Renaming CSV headers or passing a DataFrame must keep grade & statistics identical (P3)."""
    # Exact audit probe (power_step_snr15, seed=130388) that flipped A -> C in v7.8.0/v7.8.1
    rng = np.random.default_rng(130388)
    t = np.arange(200, dtype=float)
    y = rng.normal(0.0, 1.0, 200)
    y[100:] += 1.5

    p1 = tmp_path / "ty.csv"
    p2 = tmp_path / "t1y1.csv"
    pd.DataFrame({"t": t, "y": y}).to_csv(p1, index=False, lineterminator="\n")
    pd.DataFrame({"t1": t, "y1": y}).to_csv(p2, index=False, lineterminator="\n")
    df_alt = pd.DataFrame({"alpha_axis": t, "beta_signal": y})

    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)
    r1 = analyze(p1, control="t", target="y", config=cfg, output_dir=tmp_path / "r1")
    r2 = analyze(p2, control="t1", target="y1", config=cfg, output_dir=tmp_path / "r2")
    r3 = analyze(df_alt, control="alpha_axis", target="beta_signal", config=cfg, output_dir=tmp_path / "r3")

    # File hashes differ when headers change, but canonical values_hash must match identically
    assert r1["manifest"]["data_hash_sha256"] != r2["manifest"]["data_hash_sha256"]
    assert r1["manifest"]["values_hash_sha256"] == r2["manifest"]["values_hash_sha256"]
    assert r1["manifest"]["values_hash_sha256"] == r3["manifest"]["values_hash_sha256"]
    assert r1["invariance_rename_test"]["passed"] is True
    assert r2["invariance_rename_test"]["passed"] is True

    # Exact equality across detector, cut, effect, p-value, null diagnostics, and grade
    for other in (r2, r3):
        assert other["scan"]["detector"] == r1["scan"]["detector"]
        assert other["scan"]["idx"] == r1["scan"]["idx"]
        assert other["scan"]["control_value"] == r1["scan"]["control_value"]
        assert other["scan"]["cohen_d"] == r1["scan"]["cohen_d"]
        assert other["scan"]["p_channel_adjusted"] == r1["scan"]["p_channel_adjusted"]
        assert other["falsification"]["white_noise_null"]["cohen_d"] == r1["falsification"]["white_noise_null"]["cohen_d"]
        assert other["falsification"]["shuffled_target_null"]["cohen_d"] == r1["falsification"]["shuffled_target_null"]["cohen_d"]
        assert other["falsification"]["ar1_surrogate_null"]["p_ar1_scan_corrected"] == r1["falsification"]["ar1_surrogate_null"]["p_ar1_scan_corrected"]
        assert other["grade"]["grade"] == r1["grade"]["grade"]
        assert other["grade"]["reasons"] == r1["grade"]["reasons"]


def test_irregular_cadence_constant_slope_rejected_and_true_break_detected(tmp_path: Path) -> None:
    """Audit regression: cadence-jump constant lines & smooth parabolas -> 0 A/B; true irregular slope break -> B/A."""
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)

    # 1. Constant physical slope with 4x cadence jump (audit seeds 9000..9004)
    x_jump = np.concatenate([np.arange(100, dtype=float) * 0.5, 50.0 + np.arange(100, dtype=float) * 2.0])
    for s in range(9000, 9005):
        rng = np.random.default_rng(s)
        y_line = 0.05 * x_jump + rng.normal(0.0, 0.05, len(x_jump))
        res = analyze(pd.DataFrame({"t": x_jump, "y": y_line}), config=cfg, output_dir=tmp_path / f"cj_{s}")
        assert res["grade"]["grade"] not in ("A", "B"), f"cadence jump line seed={s} got {res['grade']}"
        assert res["universal_contract"]["axis_regularity"] == "irregular"
        assert res["universal_contract"]["dt_max_min_ratio"] >= 3.5

    # 2. Smooth parabola (audit seeds 9000..9004)
    x_reg = np.arange(200, dtype=float)
    for s in range(9000, 9005):
        rng = np.random.default_rng(s)
        y_par = 0.0005 * (x_reg ** 2) + rng.normal(0.0, 0.10, len(x_reg))
        res = analyze(pd.DataFrame({"t": x_reg, "y": y_par}), config=cfg, output_dir=tmp_path / f"par_{s}")
        assert res["grade"]["grade"] not in ("A", "B"), f"smooth parabola seed={s} got {res['grade']}"

    # 3. True physical slope break under 4x irregular cadence MUST still be detected
    rng_tb = np.random.default_rng(7901)
    y_true_break = np.where(
        x_jump < x_jump[100],
        0.02 * x_jump,
        0.02 * x_jump[100] + 0.08 * (x_jump - x_jump[100]),
    ) + rng_tb.normal(0.0, 0.05, len(x_jump))
    res_tb = analyze(pd.DataFrame({"t": x_jump, "y": y_true_break}), config=cfg, output_dir=tmp_path / "true_sb_irreg")
    assert res_tb["scan"]["detector"] == "slope_break"
    assert res_tb["scan"]["stat_kind"] == "slope_per_control_unit"
    assert res_tb["grade"]["grade"] in ("A", "B")
    assert res_tb["scan"]["post_stat"] > 2.0 * res_tb["scan"]["pre_stat"]
    assert res_tb["scan"]["delta_bic_hinge_vs_quad"] > 0.0
    assert res_tb["scan"]["p_quadratic_null"] <= 0.05


def test_walk_forward_strictly_causal_no_future_leakage() -> None:
    """Mutating future observations must leave earlier walk-forward training prefix stats bit-for-bit unchanged."""
    n = 240
    x = np.arange(n, dtype=float)
    rng = np.random.default_rng(7902)
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)

    # Deseasonalized channel (n=240, n_splits=5 -> edges=[0, 48, 96, 144, 192, 240])
    y_seas = 3.0 * np.sin(2.0 * np.pi * x / 20.0) + rng.normal(0.0, 0.4, n)
    y_seas[100:] += 2.5
    y_seas_mut = y_seas.copy()
    y_seas_mut[192:] += 1.0e4  # massive future shock in last 20%

    ds_s1 = load_universal_dataset(pd.DataFrame({"t": x, "y": y_seas}))
    ds_s2 = load_universal_dataset(pd.DataFrame({"t": x, "y": y_seas_mut}))
    scan_s = {"status": "ok", "detector": "deseasonalized_shift", "window_used": 24}
    wf_s1 = walk_forward(ds_s1, scan_s, cfg, n_splits=5)
    wf_s2 = walk_forward(ds_s2, scan_s, cfg, n_splits=5)
    assert wf_s1["causal_prefix_preprocessing"] is True
    assert wf_s1["persistence_rate"] == wf_s1["mean_f1"]
    assert wf_s1["persistence_rate_conservative"] == wf_s1["mean_f1_conservative"]
    assert len(wf_s1["details"]) == len(wf_s2["details"]) and len(wf_s1["details"]) >= 3
    for sp1, sp2 in zip(wf_s1["details"], wf_s2["details"]):
        # All splits s=0..3 have train_end <= 192, so d_train MUST be bit-for-bit identical
        assert sp1["d_train"] == sp2["d_train"]
        if sp1["split"] < 3:
            assert sp1 == sp2

    # Volatility channel
    eps = np.concatenate([rng.normal(0.0, 0.5, 100), rng.normal(0.0, 2.5, 140)])
    y_vol = np.cumsum(eps)
    y_vol_mut = y_vol.copy()
    y_vol_mut[192:] += 1.0e4

    ds_v1 = load_universal_dataset(pd.DataFrame({"t": x, "y": y_vol}))
    ds_v2 = load_universal_dataset(pd.DataFrame({"t": x, "y": y_vol_mut}))
    scan_v = {"status": "ok", "detector": "volatility_shift", "window_used": 24}
    wf_v1 = walk_forward(ds_v1, scan_v, cfg, n_splits=5)
    wf_v2 = walk_forward(ds_v2, scan_v, cfg, n_splits=5)
    assert wf_v1["causal_prefix_preprocessing"] is True
    assert len(wf_v1["details"]) == len(wf_v2["details"]) and len(wf_v1["details"]) >= 3
    for sp1, sp2 in zip(wf_v1["details"], wf_v2["details"]):
        assert sp1["d_train"] == sp2["d_train"]
        if sp1["split"] < 3:
            assert sp1 == sp2


def test_predict_universal_rejects_duplicates_and_missing_hashes(tmp_path: Path) -> None:
    """5 copies of one analysis, deep copies with same hash, or duplicate replication_id must be refused."""
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False, run_complexity_diagnostics=True)
    r = analyze(demo_dataset("step", n=250, seed=42), config=cfg, output_dir=tmp_path / "rep0")
    r["prediction_metadata"] = {"question_id": "q_dup", "protocol_id": "p_dup", "replication_id": "r0"}
    tgt = r["universal_contract"]["target"]
    pf = r["levels"]["L7_interactions"]["per_flux"][tgt]
    pf["complementary_pairs"] = [{"estimator_a": "Higuchi", "estimator_b": "Skewness"}]
    last_seg = f"segment_{len(r['levels']['L7_interactions']['segments']) - 1}"
    pf["per_segment_top"][last_seg] = [{"estimator": "Skewness", "informativeness": 2.0}]
    n_segs = len(r["levels"]["L7_interactions"]["segments"])
    pf["profiles"]["Skewness"]["train_only_informativeness"] = [0.2] * max(1, n_segs - 2) + [25.0]
    pf["profiles"]["Skewness"]["heldout_segment_informativeness"] = 2.0
    pf["profiles"]["Higuchi"]["heldout_segment_informativeness"] = 0.1

    # 1. Exact same object repeated 5 times
    p_same = predict_universal([r] * 5, "Does Skewness peak late?")
    assert p_same["status"] == "refused"
    assert any("duplicate" in x for x in p_same["reasons"])

    # 2. Five deep copies with identical numeric values_hash
    copies = [copy.deepcopy(r) for _ in range(5)]
    for i, c in enumerate(copies):
        c["prediction_metadata"]["replication_id"] = f"copy_{i}"
    p_hash_dup = predict_universal(copies, "Does Skewness peak late?")
    assert p_hash_dup["status"] == "refused"
    assert any("duplicate" in x for x in p_hash_dup["reasons"])

    # 3. Missing data/values hash refused
    no_hash = [copy.deepcopy(r) for _ in range(5)]
    for i, c in enumerate(no_hash):
        c["manifest"].pop("values_hash_sha256", None)
        c["manifest"].pop("data_hash_sha256", None)
        c["prediction_metadata"]["replication_id"] = f"nh_{i}"
    p_no_hash = predict_universal(no_hash, "Does Skewness peak late?")
    assert p_no_hash["status"] == "refused"
    assert any("unidentifiable" in x or "distinct_data_hashes=0/5" in x for x in p_no_hash["reasons"])


def test_min_length_warning_propagated_quiet_mode(tmp_path: Path) -> None:
    """Series shorter than min_length must record warning across results.json, report.txt, report.html, thresholds.csv."""
    cfg = UniversalConfig.from_mode("fast", seed=42, min_length=50, verbose=False)
    out = tmp_path / "short_series"
    res = analyze(demo_dataset("step", n=36, seed=42), config=cfg, output_dir=out)

    lp = res["universal_contract"]["length_policy"]
    assert lp["below_min_length"] is True
    assert lp["n"] == 36
    assert lp["min_length"] == 50

    res_disk = json.loads((out / "results.json").read_text(encoding="utf-8"))
    assert res_disk["universal_contract"]["length_policy"]["below_min_length"] is True
    assert "Length warning: n=36 < min_length=50" in (out / "report.txt").read_text(encoding="utf-8")
    assert "Exploratory sample-size warning" in (out / "report.html").read_text(encoding="utf-8")
    thr = pd.read_csv(out / "thresholds.csv")
    assert "below_min_length" in thr.columns
    assert bool(thr.loc[0, "below_min_length"]) is True
