from __future__ import annotations

from typing import Dict, Any, List

from app.config import TRUSTED_NAMES


class CrossVerifier:
    def __init__(self, trusted_names: List[str] | None = None) -> None:
        self.trusted_names = [n.lower() for n in (trusted_names or TRUSTED_NAMES)]

    def verify_names(self, name_candidates: List[str]) -> Dict[str, Any]:
        candidates_lower = [n.lower() for n in name_candidates]
        trusted_matches = [n for n in name_candidates if n.lower() in self.trusted_names]
        unknown_names = [n for n in name_candidates if n.lower() not in self.trusted_names]

        result = {
            "trusted_matches": trusted_matches,
            "unknown_names": unknown_names,
            "has_names": len(name_candidates) > 0,
            "has_mismatch": len(name_candidates) > 0 and len(trusted_matches) == 0,
        }
        return result 