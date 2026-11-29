# -*- coding: utf-8 -*-
"""v7.9.1 strict causality (analyze() walk-forward) and pre-holdout L7 tests (TDD)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from universal_log import UniversalConfig, analyze, predict_universal


def _make_causal_cases(n: int = 240, cutoff: int = 192):
    x = np.arange(n, dtype=float)
    rng = np.random.default_rng(7902)

    # 1. Seasonal + step (exact audit case where full-series mutation flips deseasonalized -> level_shift)
    y_seas = 3.0 * np.sin(2.0 * np.pi * x / 20.0) + rng.normal(0.0, 0.4, n)
    y_seas[100:] += 2.5
    y_seas_mut = y_seas.copy()
    y_seas_mut[cutoff:] += 1.0e4

    # 2. Volatility shift
    rng_v = np.random.default_rng(7911)
    eps = np.concatenate([rng_v.normal(0.0, 0.5, 100), rng_v.normal(0.0, 2.5, n - 100)])
    y_vol = np.cumsum(eps)
    y_vol_mut = y_vol.copy()
    y_vol_mut[cutoff:] += 1.0e4

    # 3. Slope break
    rng_s = np.random.default_rng(7912)
    y_slope = np.where(x < 110.0, 0.02 * x, 0.02 * 110.0 + 0.09 * (x - 110.0)) + rng_s.normal(0.0, 0.08, n)
    y_slope_mut = y_slope.copy()
    y_slope_mut[cutoff:] -= 1.0e4

    # 4. Level shift
    rng_l = np.random.default_rng(7913)
    y_lvl = rng_l.normal(0.0, 1.0, n) + np.where(x >= 100.0, 3.0, 0.0)
    y_lvl_mut = y_lvl.copy()
    y_lvl_mut[cutoff:] += 1.0e4

    return [
        ("seasonal", x, y_seas, y_seas_mut),
        ("volatility", x, y_vol, y_vol_mut),
        ("slope_break", x, y_slope, y_slope_mut),
        ("level_shift", x, y_lvl, y_lvl_mut),
    ]


def test_analyze_walk_forward_strictly_causal_under_future_mutation(tmp_path: Path) -> None:
    """Through analyze(): mutating ONLY the future must leave detector, window, and decisions of finished splits bit-for-bit identical."""
    cutoff = 192
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False)

    for label, x, y_orig, y_mut in _make_causal_cases(n=240, cutoff=cutoff):
        r1 = analyze(pd.DataFrame({"t": x, "y": y_orig}), config=cfg, output_dir=tmp_path / f"{label}_orig")
        r2 = analyze(pd.DataFrame({"t": x, "y": y_mut}), config=cfg, output_dir=tmp_path / f"{label}_mut")

        wf1 = r1["walk_forward"]
        wf2 = r2["walk_forward"]

        assert wf1.get("strictly_causal") is True, f"{label}: strictly_causal not True"
        assert wf1.get("detector_selection_scope") == "past_prefix_only", f"{label}: bad detector scope"
        assert wf1.get("window_selection_scope") == "past_prefix_only", f"{label}: bad window scope"
        assert len(wf1["details"]) == len(wf2["details"]) and len(wf1["details"]) >= 4

        finished_checked = 0
        boundary_checked = 0
        for d1, d2 in zip(wf1["details"], wf2["details"]):
            assert "detector_train" in d1 and "window_train" in d1, f"{label}: missing split detector/window metadata"
            assert "train_end" in d1 and "test_end" in d1, f"{label}: missing split bounds"

            if d1["test_end"] <= cutoff:
                # Entire split (train + test) finished strictly before mutation -> 100% identical!
                assert d1 == d2, f"{label} split {d1['split']} leaked future: {d1} != {d2}"
                finished_checked += 1
            elif d1["train_end"] <= cutoff:
                # Training prefix finished before mutation -> detector, window, and training decision identical!
                assert d1["detector_train"] == d2["detector_train"], f"{label} boundary split detector changed"
                assert d1["window_train"] == d2["window_train"], f"{label} boundary split window changed"
                assert d1.get("abstained", False) == d2.get("abstained", False), f"{label} boundary abstention changed"
                for key in ("d_train", "t_train", "b_pre", "b_post"):
                    if key in d1 or key in d2:
                        assert d1.get(key) == d2.get(key), f"{label} boundary {key} changed: {d1} vs {d2}"
                boundary_checked += 1

        assert finished_checked >= 3, f"{label}: expected >= 3 finished splits before cutoff"
        assert boundary_checked >= 1, f"{label}: expected boundary split with train_end <= cutoff"


def test_analyze_l7_freezes_segments_and_candidate_pairs_before_last_segment(tmp_path: Path) -> None:
    """Through analyze(run_complexity_diagnostics=True): mutating ONLY the held-out last segment must not change L7 segment bounds, train scores, or candidate pairs."""
    n = 250
    x = np.arange(n, dtype=float)
    rng = np.random.default_rng(7921)
    # Piecewise signal with distinct early roughness vs late oscillation + step at 120
    y1 = np.concatenate([
        rng.normal(0.0, 1.0, 120),
        3.5 + 1.5 * np.sin(np.linspace(0.0, 12.0 * np.pi, 130)) + rng.normal(0.0, 0.2, 130),
    ])

    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False, run_complexity_diagnostics=True)
    r1 = analyze(pd.DataFrame({"t": x, "y": y1}), config=cfg, output_dir=tmp_path / "l7_orig")
    l7_1 = r1["levels"]["L7_interactions"]
    assert l7_1["status"] == "ok"
    assert l7_1.get("segment_boundary_scope") == "pre_holdout_prefix_only"
    assert l7_1.get("motif_selection_scope") == "pre_holdout_segments_only"

    ho_start = int(l7_1["holdout_start_idx"])
    last_idx = len(l7_1["segments"]) - 1
    assert 0 < ho_start < n
    assert l7_1["segments"][last_idx]["start_idx"] == ho_start
    assert l7_1["segments"][last_idx]["end_idx"] == n

    # Mutate ONLY the held-out last segment [ho_start:n] violently!
    rng_m = np.random.default_rng(7922)
    y2 = y1.copy()
    y2[ho_start:] = 500.0 + rng_m.normal(0.0, 80.0, n - ho_start)

    r2 = analyze(pd.DataFrame({"t": x, "y": y2}), config=cfg, output_dir=tmp_path / "l7_mut")
    l7_2 = r2["levels"]["L7_interactions"]
    assert l7_2["status"] == "ok"

    # 1. Segment boundaries & training T0 anchor MUST be 100% identical
    assert l7_1["holdout_start_idx"] == l7_2["holdout_start_idx"]
    assert l7_1["train_t0_idx"] == l7_2["train_t0_idx"]
    assert l7_1["segments"] == l7_2["segments"]

    pf1 = l7_1["per_flux"]["y"]
    pf2 = l7_2["per_flux"]["y"]

    # 2. Candidate complementary pairs MUST be frozen strictly before opening last segment
    assert pf1["complementary_pairs"] == pf2["complementary_pairs"]
    for pr in pf1["complementary_pairs"]:
        assert pr["peak_segment_a"] < pr["peak_segment_b"] < last_idx, (
            f"Candidate pair peeked into held-out last segment {last_idx}: {pr}"
        )

    # 3. All training-segment informativeness scores & top lists MUST be bit-for-bit identical
    for est_name in pf1["profiles"]:
        tr1 = pf1["profiles"][est_name]["train_only_informativeness"]
        tr2 = pf2["profiles"][est_name]["train_only_informativeness"]
        assert len(tr1) == len(tr2) == last_idx
        for v1, v2 in zip(tr1, tr2):
            assert (math.isnan(v1) and math.isnan(v2)) or v1 == v2, (
                f"Estimator {est_name} train_only_informativeness leaked held-out segment: {tr1} vs {tr2}"
            )
    for s in range(last_idx):
        assert pf1["per_segment_top"][f"segment_{s}"] == pf2["per_segment_top"][f"segment_{s}"]

    # 4. Held-out segment IS genuinely evaluated (scores differ when last segment is violently mutated)
    ho1 = [pf1["profiles"][e]["heldout_segment_informativeness"] for e in pf1["profiles"]]
    ho2 = [pf2["profiles"][e]["heldout_segment_informativeness"] for e in pf2["profiles"]]
    assert any(
        (math.isfinite(a) and math.isfinite(b) and abs(a - b) > 1e-6) for a, b in zip(ho1, ho2)
    ), "Held-out segment did not reflect mutated final segment"


def test_predict_universal_reports_pre_holdout_scope_and_rejects_leaky_pair(tmp_path: Path) -> None:
    """predict_universal() confirms pre_holdout_segments_only scope and refuses motifs peaking in the held-out segment."""
    cfg = UniversalConfig.from_mode("fast", seed=42, verbose=False, run_complexity_diagnostics=True)
    analyses = []
    for i in range(5):
        rng = np.random.default_rng(7930 + i)
        x = np.arange(250, dtype=float)
        y = rng.normal(0.0, 1.0, 250) + np.where(x >= 120, 4.0, 0.0)
        r = analyze(pd.DataFrame({"t": x, "y": y}), config=cfg, output_dir=tmp_path / f"pu_{i}")
        r["prediction_metadata"] = {"question_id": "q791", "protocol_id": "p791", "replication_id": f"rep_{i}"}
        pf = r["levels"]["L7_interactions"]["per_flux"]["y"]
        last = len(r["levels"]["L7_interactions"]["segments"]) - 1
        pf["complementary_pairs"] = [
            {"estimator_a": "Higuchi", "estimator_b": "Skewness", "peak_segment_a": 0, "peak_segment_b": last - 1}
        ]
        pf["per_segment_top"][f"segment_{last}"] = [{"estimator": "Skewness", "informativeness": 2.2}]
        pf["profiles"]["Skewness"]["train_only_informativeness"] = [0.2] * max(1, last - 1) + [15.0]
        pf["profiles"]["Skewness"]["heldout_segment_informativeness"] = 2.2
        pf["profiles"]["Higuchi"]["heldout_segment_informativeness"] = 0.1
        analyses.append(r)

    res_ok = predict_universal(analyses, "Does pre-holdout motif replicate on held-out segment?")
    assert res_ok["status"] == "allowed"
    assert res_ok.get("motif_selection_scope") == "pre_holdout_segments_only"

    # Injecting a leaky pair whose peak_segment_b == last MUST be ignored/refused!
    last = len(analyses[0]["levels"]["L7_interactions"]["segments"]) - 1
    for r in analyses:
        r["levels"]["L7_interactions"]["per_flux"]["y"]["complementary_pairs"] = [
            {"estimator_a": "Higuchi", "estimator_b": "Skewness", "peak_segment_a": 0, "peak_segment_b": last}
        ]
    res_leaky = predict_universal(analyses, "Should reject pair peaking in held-out segment")
    assert res_leaky["status"] == "refused"
