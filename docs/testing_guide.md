# Testing Guide — UNIVERSAL_LOG (v7.4.0)

## Test Layers

```text
tests/
├── test_basic_functions.py     # Unit tests for utilities, stats, and estimators
├── test_cli_and_diagnostics.py # CLI, edge cases, L5/L7 gating, predict_universal() locks
├── test_deseasonal_and_html.py # Deseasonalization, grading caps, HTML escaping
├── test_universal_log.py       # End-to-end integration, falsification, and reproducibility tests
├── generate_test_datasets.py   # Synthetic 9-domain benchmark dataset generator
├── run_tests.py                # Automated benchmark runner across all CSVs
├── run_multi_mode_tests.py     # Fast vs robust comparison runner
├── run_real_datasets.py        # 19 real empirical datasets + cohort prediction check
├── run_ablation.py             # Frozen gate ablation (+-10%, +-20%) & SHA-256 blind holdout
└── visualize_results.py        # Summary PNG chart generator
```

---

## 1. Unit & Integration Tests (`pytest`)

Run the full automated test suite:

```bash
pytest -v
```

With coverage against the `universal_log` package:

```bash
pytest -v --cov=universal_log --cov-report=term-missing
```

---

## 2. Built-in Non-Regression Suite

Verify core invariants directly from the CLI:

```bash
python -m universal_log --self-test
```

This checks threshold localization, scan-corrected *p*-values, Grade D on white noise, `LZ76` and `BoxCounting` discrimination, calibrated $T_{\log}$, `L5` single-pass contrast vs `L7` exploratory gating, `predict_universal()` default lock, config immutability, and 3-cohort estimator validation.

---

## 3. Benchmark Datasets & Integration Runner

Generate the 9 synthetic benchmark datasets in `datasets/`:

```bash
python tests/generate_test_datasets.py
```

Datasets included:
1. `demo_step.csv` — Abrupt mean step (`time=100`)
2. `demo_logistic.csv` — Smooth logistic transition (`time=100`)
3. `finance_stock.csv` — Random walk with volatility/drift change (`day=150`)
4. `medical_biomarker.csv` — Clinical intervention step (`visit=120`)
5. `sensor_temperature.csv` — Annual sine wave + `+5.0` step anomaly (`day=200`)
6. `web_traffic.csv` — Weekly cyclic traffic + `2.5x` campaign jump (`date=90`)
7. `null_data.csv` — Pure Gaussian white noise (negative control; must yield **Grade D**)
8. `trend_break.csv` — Continuous slope change `0.01 -> 0.03` (`time=150`)
9. `multivariate_system.csv` — 3-signal coupled system (`time=150`)

Run the benchmark suite:

```bash
python tests/run_tests.py
```

Reports are written to `results/reports/`:
- `test_report_YYYYMMDD_HHMMSS.json`
- `test_report_YYYYMMDD_HHMMSS.txt`
- `test_summary_YYYYMMDD_HHMMSS.csv`

---

## 4. Multi-Mode Comparison & Visualizations

Compare `fast` and `robust` modes:

```bash
python tests/run_multi_mode_tests.py
```

Run the real non-synthetic dataset benchmark (`datasets_real/`):

```bash
python tests/run_real_datasets.py
```

Generate summary PNG charts in `results/visualizations/`:

```bash
python tests/visualize_results.py
```
