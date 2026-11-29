# 8th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.8.0`)

- **SHA-256 Manifest verified before single-look evaluation:** `13/13` files intact
- **Multivariate Negative Controls (`n = 4`):** Single false Grade A/B = **`0/4`** · Multi-regime false breaks = **`0/4`** · Multivariate false confirmed = **`0/4`**
- **Positive Controls (`n = 2`):** Multivariate confirmed = **`2/2`** · Multi-regime exact-`k` = **`2/2`**

| Holdout Series (3-ch) | Role | Single Grade | Multi-Regime (`k` @ Breaks) | Multivariate Verdict (`p_perm` -> `p_surr`) |
|---|---|---|---|---|
| `holdout_v780_neg_mv_ar1_090_3ch` | `NEG-MV` | **Grade D** (`level_shift`) | `no_multi_regime_evidence` (`k=0` @ `[]`) | `rejected_autocorrelated_null` (`0.005` -> `0.9353`) |
| `holdout_v780_neg_mv_rw_3ch` | `NEG-MV` | **Grade D** (`volatility_shift`) | `no_multi_regime_evidence` (`k=0` @ `[]`) | `rejected_autocorrelated_null` (`0.005` -> `0.8358`) |
| `holdout_v780_neg_mv_arima110_3ch` | `NEG-MV` | **Grade D** (`level_shift`) | `no_multi_regime_evidence` (`k=0` @ `[]`) | `rejected_autocorrelated_null` (`0.005` -> `0.5572`) |
| `holdout_v780_neg_mv_ramp_3ch` | `NEG-MV` | **Grade C** (`level_shift`) | `no_multi_regime_evidence` (`k=0` @ `[]`) | `rejected_monotone_trend` (`0.005` -> `0.005`) |
| `holdout_v780_pos_mv_sync_step_3ch` | `POS-MV` | **Grade A** (`level_shift`) | `single_regime_confirmed` (`k=1` @ `[120.0]`) | `multivariate_break_confirmed` (`0.005` -> `0.005`) |
| `holdout_v780_pos_mv_boxcar_2break` | `POS-MULTI-MV` | **Grade D** (`level_shift`) | `multi_regime_confirmed` (`k=2` @ `[90.0, 190.0]`) | `multivariate_break_confirmed` (`0.005` -> `0.005`) |
