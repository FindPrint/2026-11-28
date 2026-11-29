# Voie 3 — Instrument Statistique Conservateur Calibré (`v7.8.0`)

La **Voie 3** est la voie instrumentale canonique du projet. Pour éviter toute duplication de code source, son implémentation vit directement dans le package Python installable et ses monolithes générés :

- **Package modulaire (source de vérité) :** [`universal_log/`](../../universal_log/) (15 modules, 15 symboles publics dont `detect_multi_regime` et `scan_multivariate_channels`)
- **Monolithe Python autonome (généré par `tools/build_monolith.py`) :** [`monoliths/UNIVERSAL_LOG_v7.8.0_universal.py`](../../monoliths/UNIVERSAL_LOG_v7.8.0_universal.py)
- **Monolithe Notebook Jupyter (généré par `tools/build_notebook.py`) :** [`monoliths/UNIVERSAL_LOG_v7.8.0_universal.ipynb`](../../monoliths/UNIVERSAL_LOG_v7.8.0_universal.ipynb)
- **Spécification `T_log` calibré :** [`docs/tlog_spec.md`](../../docs/tlog_spec.md) & [`theory/calibrated/TLOG_calibrated_v7.4.0.md`](../../theory/calibrated/TLOG_calibrated_v7.4.0.md)
- **Synthèse complète du projet :** [`LIVRE_BLANC.md`](../../LIVRE_BLANC.md)

## Commandes principales

```bash
python -m universal_log --self-test
python -m universal_log --describe-limits
python -m universal_log --input datasets_real/real_nile_flow.csv --control year --target flow --mode fast
python monoliths/UNIVERSAL_LOG_v7.8.0_universal.py --self-test
```
