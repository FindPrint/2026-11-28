# Real Datasets Guide — UNIVERSAL_LOG (v7.4.0)

This guide explains how to prepare and analyze real-world datasets with `UNIVERSAL_LOG`.

---

## Supported Formats

`UNIVERSAL_LOG` accepts:
- **CSV** (`.csv`, recommended)
- **Parquet** (`.parquet`, `.pq`)
- **JSON** (`.json`)
- **In-memory `pandas.DataFrame`** via the Python API

### Minimum Schema

At least **2 numeric columns** (or 1 numeric target column with `--target` specified, using synthetic index control):

```csv
time,value
0,1.23
1,1.45
2,1.67
```

- **Control column:** Ordered numeric axis (time, sequence index, dosage, etc.). If omitted, `UNIVERSAL_LOG` selects the first strictly monotonic numeric column, or falls back to row index `__index__`.
- **Target column:** Primary numeric observable to scan for breaks. If omitted, selects the first numeric column distinct from control.
- **Flux columns:** All other numeric columns (excluding control) are analyzed for L1–L7 structural interactions.

---

## Data Preparation Best Practices

1. **Convert timestamps to numeric offsets** (e.g., elapsed seconds, hours, or days since start).
2. **Do not impute missing values silently:** `UNIVERSAL_LOG` explicitly drops rows with `NaN`/`Inf` in control or target and records `dropped_rows` in `universal_contract`.
3. **Recommended sample size:** Minimum `50` points; optimal `200–5000` points.
4. **Use neutral column names** (`time`, `value`, `aux_1`) or keep domain names — **Principle P3** guarantees results are numerically invariant to column names.

### Example Preparation Helper (Python)

```python
import numpy as np
import pandas as pd


def prepare_dataset(
    input_path: str,
    output_path: str,
    control_col: str | None = None,
    target_col: str | None = None,
) -> pd.DataFrame:
    df = pd.read_csv(input_path)
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(numeric_cols) < 2:
        raise ValueError("At least 2 numeric columns are required.")

    if control_col is None:
        control_col = next(
            (c for c in numeric_cols if df[c].is_monotonic_increasing),
            numeric_cols[0],
        )
    if target_col is None:
        target_col = next((c for c in numeric_cols if c != control_col), numeric_cols[1])

    df = df.sort_values(control_col).dropna(subset=[control_col, target_col])
    cols = [control_col, target_col] + [c for c in numeric_cols if c not in (control_col, target_col)]
    df = df[cols]
    df.to_csv(output_path, index=False)
    return df
```

---

## Running an Analysis

```bash
# Automatic mode (evaluates level shift, detrended jump, slope break, and volatility)
python -m universal_log --input prepared.csv --mode robust --output results/my_study

# Force classic mean-shift scan only
python -m universal_log --input prepared.csv --detection-mode mean --mode robust

# Enable heavy 3-cohort MC estimator validation
python -m universal_log --input prepared.csv --mode fast --full-validation
```

---

## Troubleshooting

- **`At least 2 numeric columns are required`**: Convert string/date columns to numeric values first or specify `--target` explicitly.
- **`insufficient_data`**: Series has fewer than `2 * min_group + 4` finite points.
- **Grade C on trending or random-walk series**: A raw level split may be confounded by autocorrelation or continuous drift; inspect `structural_scans` (`detrended_jump`, `slope_break`, `volatility_shift`) and `falsification.ar1_surrogate_null` in `results.json`.
