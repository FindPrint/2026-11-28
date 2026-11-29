# JOSS / arXiv / OSF Preprint Submission Readiness Checklist

This checklist audits `UNIVERSAL_LOG` (`universal-log-ts`) against the official review criteria of the **Journal of Open Source Software (JOSS)**, **arXiv (`stat.CO` / `stat.ME`)**, and **OSF Preprints**.

---

## 1. JOSS Eligibility & Repository Criteria

| Requirement | Status | Verification / Artifact |
|---|---|---|
| Public open-source repository | Ready | https://github.com/FindPrint/2026-11-28 |
| OSI-approved open-source license | Ready | MIT License ([LICENSE](../LICENSE), SPDX `license = "MIT"` in `pyproject.toml`) |
| Obvious research application & Statement of Need | Ready | [`paper/paper.md`](paper.md) (Sections *Summary* & *Statement of Need*) |
| Public package distribution | Ready | PyPI [`universal-log-ts`](https://pypi.org/project/universal-log-ts/) (`pip install universal-log-ts`, OIDC attested) |
| Permanent archival DOI | Ready | Zenodo Concept DOI [`10.5281/zenodo.24637051`](https://doi.org/10.5281/zenodo.24637051) (`CITATION.cff` + `.zenodo.json`) |
| Installation & usage documentation | Ready | [`README.md`](../README.md), [`docs/quickstart.md`](../docs/quickstart.md), [`docs/technical_documentation.md`](../docs/technical_documentation.md), [GitHub Pages Showcase](https://findprint.github.io/2026-11-28/) |
| Community guidelines | Ready | [`CONTRIBUTING.md`](../CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md) |
| Automated test suite & CI | Ready | `.github/workflows/ci.yml` (Python 3.10–3.12), `pytest` unit/integration tests, `--self-test`, flake8, package build |
| Paper format (`paper.md` + `paper.bib` + figures) | Ready | [`paper/paper.md`](paper.md), [`paper/paper.bib`](paper.bib), 300 DPI PNGs in `paper/figures/` |
| Author ORCID & 2026 AI Usage Disclosure | Ready | ORCID `0009-0001-0166-6264` + transparent `# AI Usage Disclosure` section in [`paper/paper.md`](paper.md) |
| Software-citation metadata | Ready | [`CITATION.cff`](../CITATION.cff) + [`.zenodo.json`](../.zenodo.json) |
| **JOSS 2026 Gate #1 (6+ months public repo history)** | **Wait until May–Jun 2027** | `FindPrint/2026-11-28` opened Nov 2026; submit preprint to **OSF Preprints** first (immediate DOI + satisfies Gate #2 *Demonstrated research impact*), then submit to JOSS after 6 months of iterative public commits |

---

## 2. Local Proofing & JOSS PDF Verification (`openjournals/inara`)

Before clicking **Submit** at https://joss.theoj.org/papers/new, you can optionally test JOSS's exact Pandoc/LaTeX compiler using Docker:

```bash
docker run --rm \
  --volume "$PWD/paper:/data" \
  --user "$(id -u):$(id -g)" \
  --env JOURNAL=joss \
  openjournals/inara
```

Alternatively, the local publication PDF is compiled deterministically without Docker via:

```bash
python tools/build_preprint_pdf.py
```

---

## 3. Direct Submission Links

1. **JOSS (`joss.theoj.org`):**
   - Portal: https://joss.theoj.org/papers/new
   - Repository URL: `https://github.com/FindPrint/2026-11-28`
   - Software Version: `v7.7.0`
   - Suggested Track / Subject: *Statistics, Data Science, & Time-Series Analysis*
2. **OSF Preprints (zero endorsement barrier, immediate public preprint DOI):**
   - Portal: https://osf.io/preprints/
   - Upload: `paper/UNIVERSAL_LOG_v7.7.0_preprint.pdf`
   - Link Zenodo Software DOI: `10.5281/zenodo.24637051` and PyPI `https://pypi.org/project/universal-log-ts/`
3. **arXiv (`stat.CO` — Computation, cross-list `stat.ME` — Methodology):**
   - Portal: https://arxiv.org/submit
   - Note: first-time arXiv authors in `stat.CO` may require an endorser; OSF Preprints + Zenodo DOI provide immediate citability in the meantime.
