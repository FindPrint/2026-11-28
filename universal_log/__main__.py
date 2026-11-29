# -*- coding: utf-8 -*-
"""Module entry point for ``python -m universal_log``."""

from .cli import cli_entry

if __name__ == "__main__":
    raise SystemExit(cli_entry())
