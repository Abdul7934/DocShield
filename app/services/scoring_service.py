from __future__ import annotations

from typing import Dict, Any, Tuple


class ScoringService:
    def __init__(self) -> None:
        pass

    def compute_score(
        self, *, text: str, nlp: Dict[str, Any], image: Dict[str, Any], cross: Dict[str, Any]
    ) -> Tuple[int, str, str]:
        risk_points = 0
        max_points = 100

        # NLP signals
        if nlp.get("has_fake_keywords"):
            risk_points += 30
        invalid_dates = nlp.get("invalid_dates", [])
        if invalid_dates:
            risk_points += min(20, 5 * len(invalid_dates))
        anomalies = nlp.get("anomalies", [])
        if anomalies:
            risk_points += min(15, 5 * len(anomalies))

        # Image signals
        if image.get("is_blurry"):
            risk_points += 20
        if isinstance(image.get("edge_density"), (int, float)) and image.get("edge_density", 0) > 0.15:
            risk_points += 10

        # Cross verification
        if cross.get("has_names") and cross.get("has_mismatch"):
            risk_points += 25
        elif cross.get("trusted_matches"):
            risk_points -= 10  # Bonus for positive match

        # Normalize and clamp
        score = max(0, min(max_points, risk_points))

        if score >= 70:
            label, color = "High Risk", "#dc3545"  # red
        elif score >= 40:
            label, color = "Suspicious", "#ffc107"  # yellow
        else:
            label, color = "Safe", "#28a745"  # green

        return int(score), label, color 