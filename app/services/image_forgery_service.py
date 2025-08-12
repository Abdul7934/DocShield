from __future__ import annotations

from typing import Dict, Any

try:
    import cv2  # type: ignore
    import numpy as np  # type: ignore
except Exception:
    cv2 = None
    np = None


class ImageForgeryService:
    def __init__(self, blur_threshold: float = 100.0) -> None:
        self.blur_threshold = blur_threshold

    def analyze_image(self, file_path: str) -> Dict[str, Any]:
        if cv2 is None:
            return {"note": "OpenCV not installed; image forensics disabled"}
        try:
            image = cv2.imread(file_path)
            if image is None:
                return {"error": "Could not read image"}
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Blur detection via Laplacian variance
            lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            is_blurry = lap_var < self.blur_threshold

            # Edge density via Canny
            edges = cv2.Canny(gray, 100, 200)
            edge_density = float(np.count_nonzero(edges)) / float(edges.size) if np is not None else 0.0

            return {
                "blur_variance": round(lap_var, 2),
                "is_blurry": bool(is_blurry),
                "edge_density": round(edge_density, 4),
                "notes": [
                    "Image seems blurry" if is_blurry else "Image clarity acceptable",
                ],
            }
        except Exception as e:
            return {"error": f"Image analysis failed: {e}"} 