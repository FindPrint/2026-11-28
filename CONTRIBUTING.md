# Contributing to UNIVERSAL_LOG (`universal-log-ts`)

Thank you for your interest in contributing to `UNIVERSAL_LOG`. This project follows a **falsification-first** scientific engineering discipline: every change must preserve domain neutrality (Principles P1–P8), deterministic reproducibility, and conservative false-positive control.

---

## Development Setup

```bash
git clone https://github.com/FindPrint/2026-11-28.git
cd 2026-11-28
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

pip install -e ".[dev]"
```

---

## Mandatory Verification Before Opening a Pull Request

Every pull request must pass the full local verification suite (mirrored by `.github/workflows/ci.yml`):

```bash
# 1. Unit and integration tests
pytest -v

# 2. Built-in non-regression self-tests
python -m universal_log --self-test

# 3. Inspect frozen gates and limits
python -m universal_log --describe-limits

# 4. Monolith, notebook, and living whitepaper parity checks
python tools/build_monolith.py --check
python tools/build_notebook.py --check
python tools/sync_whitepaper.py --check

# 5. Linting & packaging check
flake8 universal_log tests --count --select=E9,F63,F7,F82 --show-source --statistics
python -m build && twine check dist/*
```

If you modify files inside `universal_log/`, regenerate the synchronized single-file monoliths and SHA-256 manifest before committing:

```bash
python tools/build_monolith.py
python tools/build_notebook.py
python tools/sync_whitepaper.py
python tools/make_manifest.py
```

---

## Scientific Governance & Frozen-Gate Policy

1. **No domain priors (P1–P4):** Never add domain names, keyword heuristics, or hand-tuned domain weights to `universal_log/`. Column-rename invariance must pass on all changes.
2. **Frozen routing gates (`DEFAULT_ROUTING_GATES`):** The 13 channel-routing thresholds in `universal_log/pipeline.py` are **frozen**. Any proposal that changes routing or grading rules must:
   - justify the statistical mechanism first (e.g., finite-sample bias, surrogate mismatch),
   - maintain `< 5%` Monte Carlo null FPR across all stochastic null regimes (`tests/run_mc_calibration.py`, `tests/run_mc_multi_regime.py`), and
   - be validated on a **new pre-committed SHA-256 blind holdout** hashed before single-look evaluation.
3. **Deterministic randomness (P7):** Always derive random streams via `np.random.default_rng(np.random.SeedSequence([...]))` from explicit seeds; never mutate global NumPy RNG state.
4. **Honest non-claims:** Never weaken the disclaimer or promote Grade C/D outcomes to Grade A/B.

---

## Reporting Bugs or Suggesting Features

Open an issue at https://github.com/FindPrint/2026-11-28/issues including:
- `universal_log.__version__` and Python/NumPy/SciPy versions,
- a minimal reproducible script or CSV slice, and
- observed vs. expected output (`results.json` excerpt or traceback).

---

## Code of Conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
