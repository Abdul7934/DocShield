from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, Optional
from pathlib import Path

from app.services.ocr_service import OCRService
from app.services.nlp_service import NLPService
from app.services.image_forgery_service import ImageForgeryService
from app.services.cross_verify_service import CrossVerifier
from app.services.scoring_service import ScoringService
from app.services.ml_tamper_service import MLTamperClassifier


@dataclass
class AnalysisResult:
    ocr_text: str
    nlp: Dict[str, Any]
    image: Dict[str, Any]
    cross_verify: Dict[str, Any]
    score: int
    risk_label: str
    risk_color: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ocr_text": self.ocr_text,
            "nlp": self.nlp,
            "image": self.image,
            "cross_verify": self.cross_verify,
            "score": self.score,
            "risk_label": self.risk_label,
            "risk_color": self.risk_color,
        }


class DocumentAnalyzer:
    def __init__(self) -> None:
        self.ocr_service = OCRService()
        self.nlp_service = NLPService()
        self.image_service = ImageForgeryService()
        self.cross_verifier = CrossVerifier()
        self.scoring_service = ScoringService()
        self.ml_tamper = MLTamperClassifier()

    def _augment_with_ml(self, image_metrics: Dict[str, Any]) -> Dict[str, Any]:
        blur_var = image_metrics.get("blur_variance")
        edge_density = image_metrics.get("edge_density")
        if isinstance(blur_var, (int, float)) and isinstance(edge_density, (int, float)):
            tampered, proba = self.ml_tamper.predict(
                blur_variance=float(blur_var), edge_density=float(edge_density)
            )
            image_metrics = dict(image_metrics)
            image_metrics.update({
                "ml_tamper": bool(tampered),
                "ml_tamper_proba": round(float(proba), 3),
            })
        return image_metrics

    def analyze_file(self, file_path: str) -> AnalysisResult:
        path = Path(file_path)
        text: str = ""
        image_metrics: Dict[str, Any] = {}

        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".tiff", ".bmp"}:
            text = self.ocr_service.extract_text_from_image(file_path)
            image_metrics = self.image_service.analyze_image(file_path)
            image_metrics = self._augment_with_ml(image_metrics)
        elif path.suffix.lower() in {".pdf"}:
            text = self.ocr_service.extract_text_from_pdf(file_path)
            image_metrics = {"note": "Image forensics skipped for PDFs in MVP"}
        else:
            text = ""
            image_metrics = {"warning": f"Unsupported file type: {path.suffix}"}

        nlp_metrics = self.nlp_service.analyze_text(text)
        cross_metrics = self.cross_verifier.verify_names(nlp_metrics.get("name_candidates", []))
        score, risk_label, risk_color = self.scoring_service.compute_score(
            text=text, nlp=nlp_metrics, image=image_metrics, cross=cross_metrics
        )

        return AnalysisResult(
            ocr_text=text,
            nlp=nlp_metrics,
            image=image_metrics,
            cross_verify=cross_metrics,
            score=score,
            risk_label=risk_label,
            risk_color=risk_color,
        )

    def analyze_text_only(self, text: str) -> AnalysisResult:
        image_metrics = {"note": "No image analysis for text-only mode"}
        nlp_metrics = self.nlp_service.analyze_text(text)
        cross_metrics = self.cross_verifier.verify_names(nlp_metrics.get("name_candidates", []))
        score, risk_label, risk_color = self.scoring_service.compute_score(
            text=text, nlp=nlp_metrics, image=image_metrics, cross=cross_metrics
        )
        return AnalysisResult(
            ocr_text=text,
            nlp=nlp_metrics,
            image=image_metrics,
            cross_verify=cross_metrics,
            score=score,
            risk_label=risk_label,
            risk_color=risk_color,
        ) 