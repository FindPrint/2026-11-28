# Quickstart Guide — `UNIVERSAL_LOG` (`universal-log-ts` v7.9.3)

Get from installation to your first falsified threshold, multi-regime, and multivariate report in under 5 minutes.
*(Parquet input files require `pyarrow` or `fastparquet`; install `pip install "universal-log-ts[bench]"` to include both `pyarrow` and `ruptures` for benchmark reproduction.)*

---

## 0. Try Immediately in Google Colab (Zero Local Setup)

| Interactive Notebook | Topic | Launch |
|---|---|---|
| **01 — Quickstart Univariate** | Step vs Random Walk vs Smooth Ramp + Inline HTML5/SVG Report | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FindPrint/2026-11-28/blob/main/notebooks/01_quickstart_univariate.ipynb) |
| **02 — Multi-Regime & Multivariate (`v7.8.0`)** | `detect_multi_regime()` + Cholesky Multivariate Surrogate + SVG Bands | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FindPrint/2026-11-28/blob/main/notebooks/02_multi_regime_and_multivariate.ipynb) |
| **03 — PDAC Immune Gradient Audit** | Continuous Biological Gradients vs Discrete Molecular Subtypes (4 Cohorts) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FindPrint/2026-11-28/blob/main/notebooks/03_pdac_immune_gradient_audit.ipynb) |

---

## 1. Install from PyPI

```bash
pip install universal-log-ts
```

Verify your installation with the built-in non-regression test suite and frozen limits printout:

```bash
universal-log --self-test
universal-log --describe-limits
```

*(Note: the PyPI distribution name is `universal-log-ts`, while the Python import module is `universal_log`.)*

---

## 2. Run from the Command Line

Analyze any ordered CSV, Parquet, or JSON series:

```bash
# Built-in synthetic demos (step, logistic, or null)
universal-log --demo step --output results_step
universal-log --demo null --output results_null

# Your own CSV file (auto-infers control and target columns, or specify explicitly)
universal-log --input my_series.csv --control time --target signal --mode fast --output results_my_series
```

Every run produces four self-contained artifacts in `--output`:
1. **`report.html`** — interactive offline HTML5/SVG report (open directly in any browser)
2. **`report.txt`** — concise plain-text statistical verdict
3. **`thresholds.csv`** — primary threshold $T_0$ and 5-point derivative cascade ($T_{-2}, T_{-1}, T_0, T_{+1}, T_{+2}$)
4. **`results.json`** — complete structured output including `scan`, `falsification`, `walk_forward`, `grade`, `multi_regime`, `levels`, and SHA-256 `manifest`

---

## 3. Use the Python API

### Single-Threshold Detection & Multi-Null Falsification

```python
import numpy as np
import pandas as pd
from universal_log import UniversalConfig, analyze

rng = np.random.default_rng(42)
n = 240
df = pd.DataFrame({
    "time": np.arange(n, dtype=float),
    "signal": rng.normal(0.0, 1.0, n) + np.where(np.arange(n) >= 120, 3.0, 0.0),
})

cfg = UniversalConfig(mode="fast", seed=42, output_dir="./demo_out", verbose=False)
res = analyze(df, control="time", target="signal", config=cfg)

print("Grade:", res["grade"]["grade"], "-", res["grade"]["verdict"])
print("Detector:", res["scan"]["detector"], "@ T0 =", res["scan"]["control_value"])
print("Cohen's d:", round(res["scan"]["cohen_d"], 3), "Holm p_adj:", res["scan"]["p_channel_adjusted"])
print("Surrogate:", res["falsification"]["ar1_surrogate_null"]["surrogate_model"],
      "p =", res["falsification"]["ar1_surrogate_null"]["p_ar1_scan_corrected"])
```

### Calibrated Falsified Multi-Regime Detection (`v7.7.0`)

When a time series undergoes **multiple distinct regime shifts** (such as a reversible boxcar or alternating macro regimes), the single-threshold grader conservatively refuses to announce one permanent global break. Use `detect_multi_regime()` (also automatically populated under `res["multi_regime"]`) to test each candidate break strictly on its isolated adjacent regimes with Kendall bias-corrected `AR(1)` / `ARIMA(1,1,0)` surrogates and Holm–Bonferroni multiplicity control:

```python
import numpy as np
from universal_log import detect_multi_regime

rng = np.random.default_rng(7)
t = np.arange(300, dtype=float)
y = rng.normal(0.0, 1.0, 300)
y[100:200] += 3.5  # Two genuine regime transitions (reversible boxcar)

mr = detect_multi_regime(t, y, seed=42)
print("Verdict:", mr["verdict"], "| Breaks:", mr["n_breaks"], "| Regimes:", mr["n_regimes"])
for bp in mr["breakpoints"]:
    print(f"  T0={bp['control_value']:.1f}  d={bp['cohen_d']:+.2f}  "
          f"surrogate={bp['surrogate_model']} (p_holm={bp['p_surrogate_holm']:.4f})")
```

### Multivariate Cholesky Surrogate Falsification (`v7.8.0`)

When analyzing **multi-channel time series** (e.g., multiple correlated sensors, biomarkers, or macro indicators), naive joint-time i.i.d. permutation triggers false alarms on **78.3%** of correlated autocorrelated/random-walk controls. Use `scan_multivariate_channels()` (also automatically populated under `res["multivariate_scan"]` whenever your DataFrame has `>= 2` flux columns) to test against a Cholesky-coupled Marriott–Pope `AR(1)` / `ARIMA(0,1,0)` / `ARIMA(1,1,0)` surrogate null preserving both per-channel temporal persistence and the instantaneous $K \times K$ cross-channel innovation covariance matrix:

```python
import numpy as np
from universal_log import scan_multivariate_channels

rng = np.random.default_rng(78)
t = np.arange(240, dtype=float)
step = np.where(t >= 120.0, 3.0, 0.0)
mv = scan_multivariate_channels(
    t,
    {"sensor_a": rng.normal(size=240) + step, "sensor_b": rng.normal(size=240) + step},
    seed=42,
)
print(mv["verdict"], "@ T0 =", mv["control_value"], "| p_surr =", mv["p_multivariate_surrogate"])
```

---

## 4. Interpreting Evidence Grades (`A`–`D`)

| Grade | Meaning | Operational Rule |
|---|---|---|
| **A** | Strong evidence under the protocol (passes effect size, Holm scan null, white-noise/shuffled/AR/ARIMA surrogates, multi-window stability, split-half consistency, and walk-forward validation) | Candidate for independent replication on unseen data |
| **B** | Moderate evidence (passes core falsification with minor boundary caveats, e.g., shape break on monotone axis) | Worth further domain verification |
| **C** | Weak / exploratory evidence (e.g., reversible shock, low walk-forward persistence rate, or borderline surrogate) | **Do not base decisions on this threshold** |
| **D** | No evidence (rejected by Holm scan null or compound autocorrelation/drift falsification) | **Do not announce a threshold** |

---

## 5. Scientific Non-Claims & Known Scope (`v7.9.3`)

`UNIVERSAL_LOG` is strictly a statistical detection and falsification instrument. It is **not** causal proof, **not** a medical diagnostic tool, and **not** financial advice. Even a Grade A detection requires independent replication before any decision or claim.

- **Hardened `detect_multi_regime()` (`v7.9.3`):** Uses physical-axis `control=x_span` inside `_local_linear_at_cut(..., "detrended_jump")`, a competing centered smooth quadratic curvature null ($H_{0,\text{quad}}$) on monotonic spans, and pipeline-matched raw-to-volatility surrogates (`vol_arima_0_1_0` / `vol_arima_1_1_0` / `vol_ar1`) when `volatility_shift` is active (`3.1%` null FPR `>=1` and **`0.0%` `>=2`** on 160 SOTA nulls; **`0/6` false A/B & `0/6` false MR breaks** on the 13th SHA-256 blind holdout). Note that multi-break monotonic staircases (e.g., `h13_pos_08`) confirm all breakpoints in `multi_regime` while remaining conservatively Grade C on global single-threshold `level_shift`.
- **Physical-axis `within_regime_ar1()` (`v7.9.2`+):** Detrends each regime separately against physical `x` (`two_lines_x`) with centering and an IEEE-754 relative roundoff floor (`1000 * eps * scale`), eliminating cadence-jump autocorrelation artifacts and noiseless constant-offset roundoff while preserving small-amplitude noisy signals.
- **Walk-forward scope (`v7.9.1+`):** `walk_forward()` performs strictly past-only window sizing, detector selection, preprocessing, and threshold refitting on each prefix (`detector_selection_scope = "past_prefix_only"`). Because non-finite rows are dropped upfront and split boundaries are indexed by retained observation count (`edges = np.linspace(0, n, n_splits + 1)`), strict past-only invariance holds **for a fixed retained-observation count and split boundaries** (mutating future finite values leaves finished splits bit-for-bit identical; introducing future `NaN`s shrinks `n` and shifts earlier split boundaries).
- **Pre-holdout L7 motifs (`v7.9.1+`):** `L7` complementary estimator motifs in `predict_universal()` freeze segment boundaries and candidate pairs strictly on pre-holdout segments before opening the last segment (`segment_boundary_scope = "pre_holdout_prefix_only"`, `motif_selection_scope = "pre_holdout_segments_only"`), while remaining gated behind `--complexity-diagnostics` and `>= 5` distinct Grade A/B replications.
