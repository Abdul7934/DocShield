from __future__ import annotations

import re
from datetime import datetime, date
from typing import Dict, Any, List, Optional

try:
    import spacy  # type: ignore
except Exception:
    spacy = None  # Optional

FAKE_KEYWORDS = {
    "sample",
    "test",
    "dummy",
    "placeholder",
    "lorem",
    "ipsum",
}

DATE_PATTERNS = [
    r"\b(\d{4})-(\d{2})-(\d{2})\b",  # YYYY-MM-DD
    r"\b(\d{2})/(\d{2})/(\d{4})\b",  # MM/DD/YYYY or DD/MM/YYYY
]

NAME_HINT_PATTERNS = [
    r"\bName\s*:\s*([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)+)\b",
    r"\bIssued\s+to\s*:\s*([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)+)\b",
]

CAPITALIZED_NAME_PATTERN = r"\b([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)\b"


class NLPService:
    def __init__(self) -> None:
        self._nlp = None
        if spacy is not None:
            try:
                self._nlp = spacy.load("en_core_web_sm")
            except Exception:
                self._nlp = None

    def _parse_dates(self, text: str) -> List[str]:
        found: List[str] = []
        for pattern in DATE_PATTERNS:
            for m in re.finditer(pattern, text):
                found.append(m.group(0))
        return list(sorted(set(found)))

    def _validate_dates(self, dates_found: List[str]) -> List[str]:
        invalid: List[str] = []
        today = date.today()
        for ds in dates_found:
            try:
                if "-" in ds:
                    parsed = datetime.strptime(ds, "%Y-%m-%d").date()
                else:
                    # Try DD/MM/YYYY then MM/DD/YYYY; flag if either results in future beyond 1 day
                    first = None
                    for fmt in ("%d/%m/%Y", "%m/%d/%Y"):
                        try:
                            first = datetime.strptime(ds, fmt).date()
                            break
                        except Exception:
                            continue
                    if first is None:
                        continue
                    parsed = first
                # Heuristic rules
                if parsed > today:
                    invalid.append(f"Future date: {ds}")
                if parsed.year < 1900:
                    invalid.append(f"Unrealistic date: {ds}")
            except Exception:
                invalid.append(f"Unparsed date: {ds}")
        return invalid

    def _find_names(self, text: str) -> List[str]:
        names: List[str] = []
        for pattern in NAME_HINT_PATTERNS:
            for m in re.finditer(pattern, text, flags=re.IGNORECASE):
                names.append(m.group(1).strip())
        # Fallback: capitalized sequences that look like names
        for m in re.finditer(CAPITALIZED_NAME_PATTERN, text):
            cand = m.group(1).strip()
            if 4 <= len(cand) <= 80:
                names.append(cand)
        # Optionally refine with spaCy NER
        if self._nlp is not None:
            try:
                doc = self._nlp(text)
                for ent in doc.ents:
                    if ent.label_ in {"PERSON"}:
                        names.append(ent.text.strip())
            except Exception:
                pass
        # Deduplicate while preserving order
        seen = set()
        uniq: List[str] = []
        for n in names:
            key = n.lower()
            if key not in seen:
                seen.add(key)
                uniq.append(n)
        return uniq[:10]

    def _find_fake_keywords(self, text: str) -> List[str]:
        lowered = text.lower()
        return [kw for kw in FAKE_KEYWORDS if kw in lowered]

    def _pattern_anomalies(self, text: str) -> List[str]:
        anomalies: List[str] = []
        if re.search(r"\s{3,}", text):
            anomalies.append("Excessive spacing detected")
        if re.search(r"[^\x09\x0A\x0D\x20-\x7E]", text):
            anomalies.append("Non-ASCII characters present")
        if len(text.strip()) == 0:
            anomalies.append("Empty or unreadable text")
        return anomalies

    def analyze_text(self, text: str) -> Dict[str, Any]:
        text = text or ""
        dates_found = self._parse_dates(text)
        invalid_dates = self._validate_dates(dates_found)
        names = self._find_names(text)
        fake_kws = self._find_fake_keywords(text)
        anomalies = self._pattern_anomalies(text)
        return {
            "dates": dates_found,
            "invalid_dates": invalid_dates,
            "name_candidates": names,
            "fake_keywords_found": fake_kws,
            "has_fake_keywords": len(fake_kws) > 0,
            "anomalies": anomalies,
        } 