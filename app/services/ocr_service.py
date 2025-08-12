from __future__ import annotations

from typing import Optional
from pathlib import Path

from PIL import Image
import pytesseract
from PyPDF2 import PdfReader

from app.config import OCR_LANGUAGE


class OCRService:
    def __init__(self, language: str = OCR_LANGUAGE) -> None:
        self.language = language

    def extract_text_from_image(self, file_path: str) -> str:
        path = Path(file_path)
        if not path.exists():
            return ""
        try:
            with Image.open(path) as img:
                img = img.convert("RGB")
                text = pytesseract.image_to_string(img, lang=self.language)
                return text.strip()
        except Exception:
            return ""

    def extract_text_from_pdf(self, file_path: str) -> str:
        path = Path(file_path)
        if not path.exists():
            return ""
        try:
            reader = PdfReader(path.as_posix())
            texts = []
            for page in reader.pages:
                try:
                    t = page.extract_text() or ""
                except Exception:
                    t = ""
                if t:
                    texts.append(t)
            return "\n".join(texts).strip()
        except Exception:
            return "" 