# 7th Pre-Committed SHA-256 Blind Holdout (`UNIVERSAL_LOG v7.7.0`)

- **SHA-256 Manifest verified before single-look evaluation:** `13/13` files intact
- **Negative Controls (`n = 4`):** Single-threshold false Grade A/B = **`0/4`** · Multi-regime false breaks = **`0/4`**
- **Multi-Regime Positive Controls (`n = 2`):** Exact-`k` recovery = **`2/2`**

| Holdout Series | Role | Single-Threshold Grade (Surrogate) | Multi-Regime Verdict (`k` @ Breaks) |
|---|---|---|---|
| `holdout_v770_neg_ar1_090_n240` | `NEG-CTRL` | **Grade D** (`level_shift`, `ar1` `p=0.8905`) | `no_multi_regime_evidence` (`k=0` @ `[]`) |
| `holdout_v770_neg_rw_n240` | `NEG-CTRL` | **Grade C** (`volatility_shift`, `vol_arima_0_1_0` `p=0.5373`) | `no_multi_regime_evidence` (`k=0` @ `[]`) |
| `holdout_v770_neg_arima110_n240` | `NEG-CTRL` | **Grade D** (`level_shift`, `arima_1_1_0` `p=0.1144`) | `no_multi_regime_evidence` (`k=0` @ `[]`) |
| `holdout_v770_neg_ramp_n240` | `NEG-CTRL` | **Grade C** (`level_shift`, `ar1` `p=0.005`) | `no_multi_regime_evidence` (`k=0` @ `[]`) |
| `holdout_v770_pos_boxcar_2break` | `POS-MULTI` | **Grade C** (`level_shift`, `ar1` `p=0.005`) | `multi_regime_confirmed` (`k=2` @ `[90.0, 190.0]`) |
| `holdout_v770_pos_alt_3break` | `POS-MULTI` | **Grade C** (`level_shift`, `ar1` `p=0.005`) | `multi_regime_confirmed` (`k=3` @ `[70.0, 140.0, 210.0]`) |
