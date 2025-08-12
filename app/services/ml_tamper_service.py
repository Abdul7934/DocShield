from __future__ import annotations

from typing import Dict, Any, Tuple

try:
    from sklearn.linear_model import LogisticRegression  # type: ignore
    import numpy as np  # type: ignore
except Exception:
    LogisticRegression = None  # type: ignore
    np = None  # type: ignore


class MLTamperClassifier:
    def __init__(self) -> None:
        self.model = None
        # For demo: create a tiny logistic model on synthetic data if sklearn is available
        if LogisticRegression is not None and np is not None:
            try:
                X = np.array([
                    [20.0, 0.05],   # sharp, low edges → genuine
                    [150.0, 0.20],  # very sharp, high edges → genuine
                    [50.0, 0.18],   # moderate blur + high edges → tampered
                    [30.0, 0.02],   # blurry, low edges → tampered
                    [200.0, 0.10],  # very sharp → genuine
                    [70.0, 0.25],   # patterns → tampered
                ])
                y = np.array([0, 0, 1, 1, 0, 1])  # 1=tampered
                self.model = LogisticRegression().fit(X, y)
            except Exception:
                self.model = None

    def predict(self, *, blur_variance: float | None, edge_density: float | None) -> Tuple[bool, float]:
        if blur_variance is None or edge_density is None:
            return False, 0.0
        if self.model is not None and np is not None:
            try:
                proba = float(self.model.predict_proba([[blur_variance, edge_density]])[0][1])
                return proba >= 0.5, proba
            except Exception:
                pass
        # Heuristic fallback
        tampered_score = 0
        if blur_variance < 80:
            tampered_score += 0.4
        if edge_density > 0.15:
            tampered_score += 0.4
        proba = min(1.0, tampered_score)
        return proba >= 0.5, proba 