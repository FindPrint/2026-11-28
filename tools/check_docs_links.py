# -*- coding: utf-8 -*-
"""Verify local Markdown links, canonical version parity, and key release artifacts.

Intended for local pre-commit checks and CI (`.github/workflows/ci.yml`).
Exits non-zero on any broken relative file link or version mismatch across
`pyproject.toml`, `universal_log/__init__.py`, `universal_log/config.py`,
`CITATION.cff`, monoliths, and compiled preprint PDF.

Usage:
    python tools/check_docs_links.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent.parent

MD_FILES = [
    ROOT / "README.md",
    ROOT / "LIVRE_BLANC.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "tracks" / "README.md",
    ROOT / "paper" / "paper.md",
    ROOT / "paper" / "JOSS_CHECKLIST.md",
    ROOT / "docs" / "quickstart.md",
    ROOT / "docs" / "technical_documentation.md",
    ROOT / "docs" / "testing_guide.md",
    ROOT / "docs" / "real_datasets_guide.md",
    ROOT / "docs" / "tlog_spec.md",
]

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def read_pyproject_version() -> str:
    txt = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', txt, re.M)
    if not m:
        raise RuntimeError("Could not read version from pyproject.toml")
    return m.group(1)


def check_version_parity(ver: str) -> List[str]:
    errors: List[str] = []

    init_txt = (ROOT / "universal_log" / "__init__.py").read_text(encoding="utf-8")
    m_init = re.search(r'^__version__\s*=\s*"([^"]+)"', init_txt, re.M)
    if not m_init or m_init.group(1) != ver:
        errors.append(f"universal_log/__init__.py version mismatch: {m_init.group(1) if m_init else None} != {ver}")

    cfg_txt = (ROOT / "universal_log" / "config.py").read_text(encoding="utf-8")
    m_cfg = re.search(r'^VERSION\s*=\s*"v([^"-]+)', cfg_txt, re.M)
    if not m_cfg or m_cfg.group(1) != ver:
        errors.append(f"universal_log/config.py VERSION mismatch: {m_cfg.group(1) if m_cfg else None} != {ver}")

    cff_txt = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    m_cff = re.search(r'^version:\s*([0-9]+\.[0-9]+\.[0-9]+[^\s]*)', cff_txt, re.M)
    if not m_cff or m_cff.group(1) != ver:
        errors.append(f"CITATION.cff version mismatch: {m_cff.group(1) if m_cff else None} != {ver}")

    expected_artifacts = [
        ROOT / "monoliths" / f"UNIVERSAL_LOG_v{ver}_universal.py",
        ROOT / "monoliths" / f"UNIVERSAL_LOG_v{ver}_universal.ipynb",
        ROOT / "paper" / f"UNIVERSAL_LOG_v{ver}_preprint.pdf",
    ]
    for p in expected_artifacts:
        if not p.exists():
            errors.append(f"Missing canonical version artifact: {p.relative_to(ROOT).as_posix()}")

    return errors


def check_markdown_links() -> List[str]:
    errors: List[str] = []
    all_md = list(MD_FILES) + sorted((ROOT / "docs" / "audits").glob("*.md"))
    for md_path in all_md:
        if not md_path.exists():
            continue
        text = md_path.read_text(encoding="utf-8", errors="replace")
        # Strip fenced code blocks to avoid matching example syntax
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for m in LINK_RE.finditer(text):
            raw_target = m.group(1).strip()
            if not raw_target or raw_target.startswith(("#", "http://", "https://", "mailto:", "file://")):
                continue
            # Strip optional title or anchor fragment
            target_no_title = raw_target.split()[0].strip("<>")
            target_path = target_no_title.split("#", 1)[0]
            if not target_path:
                continue
            resolved = (md_path.parent / target_path).resolve()
            if not resolved.exists():
                errors.append(
                    f"Broken link in {md_path.relative_to(ROOT).as_posix()}: ({raw_target}) -> {target_path}"
                )
    return errors


def main() -> int:
    ver = read_pyproject_version()
    errors = check_version_parity(ver) + check_markdown_links()
    if errors:
        print(f"FAIL: {len(errors)} documentation/version check error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"OK: version v{ver} parity, canonical artifacts, and local Markdown links verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
