#!/usr/bin/env python3
from __future__ import annotations

import shutil

report = {}

# Tesseract
try:
    import pytesseract

    report["tesseract_version"] = str(pytesseract.get_tesseract_version())
except Exception as e:
    report["tesseract_error"] = str(e)

# OpenCV
try:
    import cv2

    report["opencv_version"] = cv2.__version__
except Exception as e:
    report["opencv_error"] = str(e)

# spaCy
try:
    import spacy

    report["spacy_version"] = spacy.__version__
    try:
        spacy.load("en_core_web_sm")
        report["spacy_model"] = "en_core_web_sm: OK"
    except Exception as e:
        report["spacy_model"] = f"Missing: {e}"
except Exception as e:
    report["spacy_error"] = str(e)

print("SETUP REPORT:")
for k, v in report.items():
    print(f"- {k}: {v}") 