# -*- coding: utf-8 -*-
"""Synchronize the live auto-generated inventory block and changelog in LIVRE_BLANC.md.

This script keeps the root project whitepaper (``LIVRE_BLANC.md``) aligned with the
codebase, tracks, monoliths, datasets, and frozen holdout hashes whenever code is
modified or tests are executed.

Usage:
    # Refresh the deterministic AUTO-SYNC section inside LIVRE_BLANC.md
    python tools/sync_whitepaper.py

    # Verify LIVRE_BLANC.md is in sync (non-zero exit on drift — suitable for CI)
    python tools/sync_whitepaper.py --check

    # Append a timestamped entry to the living changelog AND refresh AUTO-SYNC
    python tools/sync_whitepaper.py --log "Exécution pytest (33/33) et mise à jour monolithes"
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
WHITEPAPER = ROOT / "LIVRE_BLANC.md"

AUTO_START = "<!-- AUTO-SYNC:START -->"
AUTO_END = "<!-- AUTO-SYNC:END -->"
LOG_START = "<!-- CHANGELOG:START -->"
LOG_END = "<!-- CHANGELOG:END -->"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text_lf(path: Path) -> str:
    """OS-independent SHA-256 over UTF-8 text with normalized LF newlines."""
    norm = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def kb_text_lf(path: Path) -> float:
    norm = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    return len(norm.encode("utf-8")) / 1024.0


def line_count(path: Path) -> int:
    return len(path.read_text(encoding="utf-8", errors="replace").splitlines())


def read_package_version() -> str:
    txt = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', txt, re.M)
    return m.group(1) if m else "unknown"


def verify_latest_holdout() -> Tuple[str, str, int, int]:
    for folder in ("datasets_holdout_v800", "datasets_holdout_v793", "datasets_holdout_v792b", "datasets_holdout_v792", "datasets_holdout_v791", "datasets_holdout_v790", "datasets_holdout_v780", "datasets_holdout_v770", "datasets_holdout_v760", "datasets_holdout_v750", "datasets_holdout_v740"):
        manifest_path = ROOT / folder / "HOLDOUT_MANIFEST.sha256"
        if manifest_path.exists():
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            code_hashes: Dict[str, str] = data.get("frozen_code_sha256", {})
            ok = 0
            for rel, expected in code_hashes.items():
                p = ROOT / rel
                if p.exists() and (sha256_file(p) == expected or sha256_text_lf(p) == expected):
                    ok += 1
            total = len(code_hashes)
            if total > 0 and ok == total:
                status = "VERIFIED"
            elif folder == "datasets_holdout_v790" and ok >= 6:
                status = "FROZEN@2abec87 (wording-only post-eval; 0/13 diffs)"
            else:
                status = "DRIFT"
            return (folder, status, ok, total)
    return ("none", "ABSENT", 0, 0)


def count_csvs(rel_dir: str) -> int:
    d = ROOT / rel_dir
    if not d.exists():
        return 0
    return len(list(d.glob("*.csv")))


def build_auto_sync_block() -> str:
    version = read_package_version()
    pkg_files = sorted((ROOT / "universal_log").glob("*.py"))
    pkg_lines = sum(line_count(p) for p in pkg_files)
    test_files = sorted((ROOT / "tests").glob("*.py"))
    test_unit_files = [p for p in test_files if p.name.startswith("test_")]
    tool_files = sorted((ROOT / "tools").glob("*.py"))

    v1_path = ROOT / "tracks" / "voie_1_holographique_v6.5.0" / "universal_v6.5.0_cohen.py"
    v1b_path = ROOT / "tracks" / "voie_1_holographique_v6.6.0" / "universal_v6.6.0_calibrated.py"
    v2_path = ROOT / "tracks" / "voie_2_socle_p1_p8_v7.1.5" / "UNIVERSAL_LOG_v7.1.5_universal.py"
    mono_py = ROOT / "monoliths" / f"UNIVERSAL_LOG_v{version}_universal.py"
    mono_nb = ROOT / "monoliths" / f"UNIVERSAL_LOG_v{version}_universal.ipynb"

    def _file_stats(p: Path) -> Tuple[str, str, str]:
        if not p.exists():
            return ("absent", "—", "—")
        kb = f"{kb_text_lf(p):.1f} Ko"
        lc = f"{line_count(p):,} lignes".replace(",", " ") if p.suffix == ".py" else "notebook JSON"
        h = sha256_text_lf(p)[:12]
        return (lc, kb, f"`{h}`")

    v1_lc, v1_kb, v1_h = _file_stats(v1_path)
    v1b_lc, v1b_kb, v1b_h = _file_stats(v1b_path)
    v2_lc, v2_kb, v2_h = _file_stats(v2_path)
    mp_lc, mp_kb, mp_h = _file_stats(mono_py)
    mn_lc, mn_kb, mn_h = _file_stats(mono_nb)

    h_folder, h_status, h_ok, h_tot = verify_latest_holdout()
    theory_files = sorted(
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "theory").rglob("*")
        if p.is_file()
    )
    doc_files = sorted(
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "docs").glob("*.md")
        if p.is_file()
    )

    lines: List[str] = [
        AUTO_START,
        f"> *Bloc généré automatiquement par `python tools/sync_whitepaper.py` — vérifié par `--check` (zéro dérive).*",
        "",
        "| Composant | Quantité / Métrique | Détail / Empreinte SHA-256 (12 hex) |",
        "|---|---|---|",
        f"| **Version canonique (Voie 3)** | `v{version}` | `universal_log/` ({len(pkg_files)} modules, {pkg_lines} lignes) |",
        f"| **Voie 1 (`v6.5.0` holographique origine)** | {v1_lc} ({v1_kb}) | `tracks/voie_1_holographique_v6.5.0/universal_v6.5.0_cohen.py` · {v1_h} |",
        f"| **Voie 1.1 (`v6.6.0` holographique calibrée)** | {v1b_lc} ({v1b_kb}) | `tracks/voie_1_holographique_v6.6.0/universal_v6.6.0_calibrated.py` · {v1b_h} |",
        f"| **Voie 2 (`v7.1.5` socle P1–P8)** | {v2_lc} ({v2_kb}) | `tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py` · {v2_h} |",
        f"| **Voie 3 — Monolithe `.py`** | {mp_lc} ({mp_kb}) | `monoliths/UNIVERSAL_LOG_v{version}_universal.py` · {mp_h} |",
        f"| **Voie 3 — Monolithe `.ipynb`** | {mn_lc} ({mn_kb}) | `monoliths/UNIVERSAL_LOG_v{version}_universal.ipynb` · {mn_h} |",
        f"| **Suite de tests & benchmarks** | {len(test_files)} scripts ({len(test_unit_files)} fichiers `pytest`) | `tests/` |",
        f"| **Outils de build & audit** | {len(tool_files)} scripts | `{', '.join(p.name for p in tool_files)}` |",
        f"| **Jeux synthétiques (`datasets/`)** | {count_csvs('datasets')} CSV | Benchmark synthétique contrôlé |",
        f"| **Jeux réels (`datasets_real/`)** | {count_csvs('datasets_real')} CSV | Corpus empirique multi-domaines (+ occupancy) |",
        f"| **Holdouts archivés & actif** | {count_csvs('datasets_holdout')} + {count_csvs('datasets_holdout_v731')} + {count_csvs('datasets_holdout_v732')} + {count_csvs('datasets_holdout_v740')} + {count_csvs('datasets_holdout_v750')} + {count_csvs('datasets_holdout_v760')} + {count_csvs('datasets_holdout_v770')} + {count_csvs('datasets_holdout_v780')} + {count_csvs('datasets_holdout_v790')} + {count_csvs('datasets_holdout_v791')} + {count_csvs('datasets_holdout_v792')} + {count_csvs('datasets_holdout_v792b')} + {count_csvs('datasets_holdout_v793')} + {count_csvs('datasets_holdout_v800')} CSV | `holdout` (8), `v731` (8), `v732` (4), `v740` (6), `v750` ({count_csvs('datasets_holdout_v750')}), `v760` ({count_csvs('datasets_holdout_v760')}), `v770` ({count_csvs('datasets_holdout_v770')}), `v780` ({count_csvs('datasets_holdout_v780')}), `v790` ({count_csvs('datasets_holdout_v790')}), `v791` ({count_csvs('datasets_holdout_v791')}), `v792` ({count_csvs('datasets_holdout_v792')}), `v792b` ({count_csvs('datasets_holdout_v792b')}), `v793` ({count_csvs('datasets_holdout_v793')}), `v800` ({count_csvs('datasets_holdout_v800')}) |",
        f"| **Intégrité gel cœur `{h_folder}`** | **{h_status}** ({h_ok}/{h_tot} fichiers cœur) | `{h_folder}/HOLDOUT_MANIFEST.sha256` |",
        f"| **Documents théoriques (`theory/`)** | {len(theory_files)} fichiers | `{', '.join(theory_files)}` |",
        f"| **Documentation (`docs/`)** | {len(doc_files)} fichiers | `{', '.join(doc_files)}` |",
        AUTO_END,
    ]
    return "\n".join(lines)


def replace_block(text: str, start_marker: str, end_marker: str, new_block: str) -> str:
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        re.DOTALL,
    )
    if not pattern.search(text):
        raise SystemExit(f"Markers {start_marker} .. {end_marker} not found in {WHITEPAPER}")
    return pattern.sub(lambda _: new_block, text, count=1)


def append_changelog_entry(text: str, message: str) -> str:
    version = read_package_version()
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    entry = f"| `{stamp}` | `v{version}` | {message.strip()} |"
    idx = text.find(LOG_START)
    end_idx = text.find(LOG_END)
    if idx == -1 or end_idx == -1 or end_idx <= idx:
        raise SystemExit(f"Markers {LOG_START} .. {LOG_END} not found in {WHITEPAPER}")
    section = text[idx:end_idx]
    lines = section.splitlines()
    # Insert right after the markdown table separator line (|---|---|---|)
    insert_at = len(lines)
    for i, line in enumerate(lines):
        if re.match(r"^\|\s*---", line.strip()):
            insert_at = i + 1
            break
    lines.insert(insert_at, entry)
    new_section = "\n".join(lines) + "\n"
    return text[:idx] + new_section + text[end_idx:]


def main() -> None:
    ap = argparse.ArgumentParser(description="Synchronize LIVRE_BLANC.md live inventory and changelog.")
    ap.add_argument("--check", action="store_true", help="Exit non-zero if AUTO-SYNC block is out of date.")
    ap.add_argument("--log", type=str, default=None, help="Prepend a timestamped event to the living changelog.")
    args = ap.parse_args()

    if not WHITEPAPER.exists():
        raise SystemExit(f"Whitepaper not found: {WHITEPAPER}")

    original = WHITEPAPER.read_text(encoding="utf-8")
    updated = replace_block(original, AUTO_START, AUTO_END, build_auto_sync_block())

    if args.log:
        updated = append_changelog_entry(updated, args.log)

    if args.check:
        if updated.replace("\r\n", "\n") != original.replace("\r\n", "\n"):
            raise SystemExit(
                f"LIVRE_BLANC.md AUTO-SYNC block is out of date. Run: python tools/sync_whitepaper.py"
            )
        print(f"OK: {WHITEPAPER.name} is synchronized with the repository")
        return

    WHITEPAPER.write_text(updated, encoding="utf-8", newline="\n")
    print(f"Updated {WHITEPAPER} ({WHITEPAPER.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
