#!/usr/bin/env python3
"""Compatibility wrapper that forwards to the standalone NeoData skill script."""

from __future__ import annotations

import runpy
from pathlib import Path

TARGET = Path(__file__).resolve().parents[2] / "neodata-financial-search" / "scripts" / "query_neodata.py"


if __name__ == "__main__":
    runpy.run_path(str(TARGET), run_name="__main__")
