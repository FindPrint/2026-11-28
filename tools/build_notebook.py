# -*- coding: utf-8 -*-
"""Build a single-file self-contained Jupyter notebook from the universal_log package.

Each module becomes a (markdown header + code) cell pair, so the notebook reads
as the pipeline sections and runs top-to-bottom in one shared namespace.
The fused code is identical to the .py monolith (same strip_imports logic).

Usage:
    python tools/build_notebook.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "universal_log"


def read_version() -> str:
    txt = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', txt, re.M)
    return m.group(1) if m else "7.8.1"


VER = read_version()
OUT = ROOT / "monoliths" / f"UNIVERSAL_LOG_v{VER}_universal.ipynb"

ORDER = [
    "config",
    "data",
    "stats",
    "detection",
    "estimators",
    "diagnostics",
    "falsification",
    "levels",
    "report_html",
    "prediction",
    "pipeline",
    "regression",
    "cli",
]


def strip_imports(src: str) -> str:
    lines = src.splitlines()
    out = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if s.startswith("# -*- coding"):
            i += 1
            continue
        if re.match(r"^from\s+__future__\s+import", s):
            i += 1
            continue
        if re.match(r"^from\s+\.", s) or re.match(
            r"^from\s+universal_log(\.|\s+import)", s
        ):
            depth = line.count("(") - line.count(")")
            i += 1
            while depth > 0 and i < n:
                depth += lines[i].count("(") - lines[i].count(")")
                i += 1
            continue
        out.append(line)
        i += 1
    return "\n".join(out).strip("\n")


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


def build_notebook() -> str:
    cells = []
    manifest = []
    for name in ORDER:
        raw = (PKG / f"{name}.py").read_text(encoding="utf-8")
        manifest.append((name, hashlib.sha256(raw.encode("utf-8")).hexdigest()))

    intro = [
        f"# UNIVERSAL_LOG v{VER} — Monolithe Jupyter",
        "",
        "Notebook auto-suffisant généré depuis le package modulaire `universal_log/`.",
        "Les 13 modules sont fusionnés dans un namespace unique (une cellule = une section du pipeline).",
        "Exécution de haut en bas : le code du package, puis une démo `analyze()` et le self-test.",
        "",
        "**SHA-256 des modules sources :**",
    ]
    intro += [f"- `{name}.py` — `{digest}`" for name, digest in manifest]
    intro.append("")
    intro.append("> T_log = diagnostic calibré, jamais une preuve (P8). Voir `theory/calibrated/TLOG_calibrated_v7.4.0.md` et `LIVRE_BLANC.md`.")
    cells.append(md("\n".join(intro)))

    cells.append(code("from __future__ import annotations"))

    for name in ORDER:
        raw = (PKG / f"{name}.py").read_text(encoding="utf-8")
        cells.append(md(f"## Module `{name}.py`"))
        cells.append(code(strip_imports(raw)))

    cells.append(md("## Démo — détection de seuil (step)"))
    cells.append(
        code(
            "cfg = UniversalConfig(mode='fast', verbose=False)\n"
            "res = analyze(demo_dataset('step', n=300), config=cfg, output_dir='./results_v7/notebook_demo')\n"
            "print('grade:', res['grade']['grade'], '| threshold T0:', res['scan']['control_value'])\n"
            "res['grade']['verdict']"
        )
    )

    cells.append(md("## Démo — série nulle (doit donner D)"))
    cells.append(
        code(
            "res_null = analyze(demo_dataset('null', n=300), config=cfg, output_dir='./results_v7/notebook_null')\n"
            "print('grade:', res_null['grade']['grade'])\n"
            "res_null['grade']['grade']"
        )
    )

    cells.append(md("## Non-régression (self-test intégré)"))
    cells.append(code("result = run_regression_tests()\nresult['all_passed']"))

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return json.dumps(nb, indent=1, ensure_ascii=False)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Verify notebook matches package without writing.")
    args = ap.parse_args()
    content = build_notebook()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != content:
            raise SystemExit(f"Notebook monolith out of date: {OUT}")
        print(f"OK: {OUT} matches package")
        return
    OUT.write_text(content, encoding="utf-8", newline="\n")
    n_cells = len(json.loads(content)["cells"])
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1024:.1f} KB, {n_cells} cells)")


if __name__ == "__main__":
    main()
