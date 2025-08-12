from __future__ import annotations

from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session

from app.models.analysis_record import AnalysisRecord


class AnalysisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, original_filename: str, stored_path: str, result: Dict[str, Any], user_id: Optional[int] = None) -> AnalysisRecord:
        record = AnalysisRecord(
            user_id=user_id,
            original_filename=original_filename,
            stored_path=stored_path,
            score=int(result["score"]),
            risk_label=str(result["risk_label"]),
            risk_color=str(result["risk_color"]),
            ocr_text=result.get("ocr_text", ""),
            nlp=result.get("nlp"),
            image=result.get("image"),
            cross_verify=result.get("cross_verify"),
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get(self, record_id: int) -> Optional[AnalysisRecord]:
        return self.db.get(AnalysisRecord, record_id)

    def get_by_user(self, user_id: int, limit: int = 50) -> List[AnalysisRecord]:
        """Get analysis records for a specific user"""
        return self.db.query(AnalysisRecord).filter(
            AnalysisRecord.user_id == user_id
        ).order_by(AnalysisRecord.created_at.desc()).limit(limit).all()

    def get_all(self, limit: int = 100) -> List[AnalysisRecord]:
        """Get all analysis records (for admin)"""
        return self.db.query(AnalysisRecord).order_by(
            AnalysisRecord.created_at.desc()
        ).limit(limit).all() 