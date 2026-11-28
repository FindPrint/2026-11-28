# -*- coding: utf-8 -*-
"""Generate a complete SHA-256 manifest for the whole project (P0.3 / P7).

Hashes every source file that affects the result, plus build/config files and the
theory documents, and records the Python version, key dependency versions and the
current git commit (if any). Output: MANIFEST.sha256 at the project root.

Usage:
    python tools/make_manifest.py
"""

from __future__ import annotations

import hashlib
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Everything that can change a number in results.json / report.html, plus all 3 tracks and the root whitepaper.
INCLUDE_GLOBS = [
    "universal_log/*.py",
    "tests/*.py",
    "tools/*.py",
    "tracks/**/*.py",
    "tracks/README.md",
    "pyproject.toml",
    "requirements.txt",
    "uv.lock",
    "pytest.ini",
    "LIVRE_BLANC.md",
    "theory/**/*.md",
    "theory/**/*.txt",
    "docs/tlog_spec.md",
    "monoliths/*",
]
OUT = ROOT / "MANIFEST.sha256"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except Exception:
        return "(no git commit yet)"


def dep_versions() -> str:
    try:
        import numpy, pandas, scipy

        return f"numpy={numpy.__version__} pandas={pandas.__version__} scipy={scipy.__version__}"
    except Exception:
        return "(deps unavailable)"


def main() -> None:
    files = []
    for pat in INCLUDE_GLOBS:
        files.extend(sorted(p for p in ROOT.glob(pat) if p.is_file()))
    files = sorted(set(files))

    lines = [
        f"# UNIVERSAL_LOG complete manifest (P7)",
        f"# generated_by: tools/make_manifest.py",
        f"# python: {sys.version.split()[0]} ({platform.platform()})",
        f"# deps: {dep_versions()}",
        f"# git_commit: {git_commit()}",
        f"# files: {len(files)}",
        "",
    ]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        lines.append(f"{sha256(p)}  {rel}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(files)} files hashed)")


if __name__ == "__main__":
    main()