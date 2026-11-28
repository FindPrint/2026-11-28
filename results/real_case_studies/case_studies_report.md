# Option D — Multi-Domain External Real-World Case Studies (Voie 3 v7.5.0 + Voie 1.1 v6.6.0)

| Dataset | Domain | n | Voie 3 Detector & T0 | d | Surrogate (p) | **Voie 3 Grade** | T_log (z) | Voie 1.1 L7b & Regime | H0_UnionFind | CSD |
|---|---|---:|---|---:|---|---:|---:|---|---:|---|
| `nasa_gistemp_global_temp` | Climatology | 146 | `level_shift` (`2001.0`) | `3.007` | `ar1` (`0.01`) | **C** | `-2.383` (`-4.95`) | `MODERE_EXPLORATOIRE` / `null_indistinguishable` | `1.9476` | `False` |
| `noaa_global_ch4_monthly` | Atmospheric Chemistry | 518 | `level_shift` (`2021.708`) | `4.134` | `arima_1_1_0` (`0.8458`) | **D** | `-4.697` (`-16.81`) | `REJETE_NUL` / `null_indistinguishable` | `0.9769` | `False` |
| `usgs_global_eq_m6_monthly` | Seismology | 312 | `level_shift` (`2022.458`) | `-0.509` | `ar1` (`0.9751`) | **D** | `0.022` (`0.2`) | `REJETE_NUL` / `null_indistinguishable` | `1.5403` | `False` |
| `owid_world_co2_per_capita` | Industrial Macro-Energy | 176 | `volatility_shift` (`1957.0`) | `-1.109` | `vol_ar1` (`0.005`) | **C** | `-3.499` (`-9.22`) | `FRAGILE` / `null_indistinguishable` | `1.5858` | `False` |
