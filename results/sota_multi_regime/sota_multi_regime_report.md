# Multi-Regime SOTA Benchmark — `UNIVERSAL_LOG v8.0.0` vs `ruptures` (`PELT` / `Binseg` / `Window`)

- **Evaluated:** `160` null trajectories (`8` processes × `20`) + `80` multi-/single-regime signal trajectories (`4` regimes × `20`) in `138.32s`

| Method | Null FPR (`>= 1` break) | Null FPR (`>= 2` breaks) | Signal Exact-`k` Rate | Signal Mean F1 |
|---|---:|---:|---:|---:|
| **UNIVERSAL_LOG v8.0.0** | `5/160` (**3.1%**) | `0/160` (**0.0%**) | **96.2%** | **0.992** |
| **PELT-RBF (ruptures)** | `72/160` (**45.0%**) | `55/160` (**34.4%**) | **100.0%** | **1.000** |
| **Window-L2 (ruptures)** | `116/160` (**72.5%**) | `104/160` (**65.0%**) | **92.5%** | **0.935** |
| **Binseg-L2 (ruptures)** | `138/160` (**86.2%**) | `134/160` (**83.8%**) | **95.0%** | **0.989** |
| **PELT-L2 (ruptures)** | `139/160` (**86.9%**) | `136/160` (**85.0%**) | **95.0%** | **0.989** |
