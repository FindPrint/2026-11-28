# -*- coding: utf-8 -*-
"""Backward-compatibility CLI and symbol shim for UNIVERSAL_LOG (Voie 3 — v7.5.0).

All canonical v7.5.0 implementation lives in the modular ``universal_log`` package.
For the preserved standalone Voie 2 (v7.1.5) script, see:
    tracks/voie_2_socle_p1_p8_v7.1.5/UNIVERSAL_LOG_v7.1.5_universal.py
Prefer ``python -m universal_log`` or ``from universal_log import analyze, UniversalConfig``.
"""

from __future__ import annotations

from universal_log import *  # noqa: F401, F403
from universal_log.cli import main

if __name__ == "__main__":
    main()
