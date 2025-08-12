#!/usr/bin/env python3
from __future__ import annotations

import sys

try:
    import spacy
    from spacy.cli import download
except Exception:
    print("spaCy not installed; skipping model download.")
    sys.exit(0)

MODEL = "en_core_web_sm"

try:
    spacy.load(MODEL)
    print(f"Model '{MODEL}' already installed.")
except Exception:
    print(f"Downloading '{MODEL}'...")
    download(MODEL)
    print("Done.") 