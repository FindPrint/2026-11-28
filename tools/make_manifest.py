# -*- coding: utf-8 -*-
"""Generate and verify a complete Git-consistent SHA-256 manifest (P0.3 / P7).

Hashes every source file that affects results, plus build/config files and
theory documents, using canonical LF line endings for text files so that
hashes match Git commit blobs and Linux CI checkouts 100% identically across
Windows, macOS, and Linux.

Usage:
    python tools/make_manifest.py          # regenerate MANIFEST.sha256
    python tools/make_manifest.py --check  # verify MANIFEST.sha256 (non-zero on drift)
"""

from __future__ import annotations

import argparse
import hashlib
import platform
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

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


def sha256_canonical(path: Path) -> str:
    """SHA-256 over canonical LF bytes (matching Git commit blobs and Linux checkouts)."""
    raw = path.read_bytes()
    # Normalize CRLF -> LF for non-binary text files so Windows and Git/Linux blobs match bit-for-bit
    if b"\x00" not in raw:
        raw = raw.replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def collect_files() -> List[Path]:
    files: List[Path] = []
    for pat in INCLUDE_GLOBS:
        files.extend(sorted(p for p in ROOT.glob(pat) if p.is_file()))
    return sorted(set(files))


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


def check_manifest() -> int:
    if not OUT.exists():
        print(f"FAIL: missing {OUT}", file=sys.stderr)
        return 1

    expected: Dict[str, str] = {}
    for line in OUT.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split(None, 1)
        if len(parts) != 2:
            print(f"FAIL: malformed line in {OUT}: {line}", file=sys.stderr)
            return 1
        expected[parts[1].strip()] = parts[0].strip()

    actual_files = {p.relative_to(ROOT).as_posix(): p for p in collect_files()}
    errors: List[str] = []

    missing_in_manifest = sorted(set(actual_files) - set(expected))
    extra_in_manifest = sorted(set(expected) - set(actual_files))
    for rel in missing_in_manifest:
        errors.append(f"Missing from MANIFEST.sha256: {rel}")
    for rel in extra_in_manifest:
        errors.append(f"Listed in MANIFEST.sha256 but absent on disk: {rel}")

    for rel, exp_hash in sorted(expected.items()):
        p = actual_files.get(rel)
        if p is None:
            continue
        got = sha256_canonical(p)
        if got != exp_hash:
            errors.append(f"Hash mismatch for {rel}: expected {exp_hash}, got {got}")

    if errors:
        print(f"FAIL: {len(errors)} manifest verification error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"OK: MANIFEST.sha256 verified ({len(expected)}/{len(expected)} files intact).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate or verify MANIFEST.sha256")
    ap.add_argument("--check", action="store_true", help="Verify MANIFEST.sha256 against current tree")
    args = ap.parse_args()

    if args.check:
        return check_manifest()

    files = collect_files()
    lines = [
        "# UNIVERSAL_LOG complete manifest (P7, canonical LF hashes matching Git blobs)",
        "# generated_by: tools/make_manifest.py",
        f"# python: {sys.version.split()[0]} ({platform.platform()})",
        f"# deps: {dep_versions()}",
        f"# git_commit: {git_commit()}",
        f"# files: {len(files)}",
        "",
    ]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        lines.append(f"{sha256_canonical(p)}  {rel}")

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {OUT} ({len(files)} files hashed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
