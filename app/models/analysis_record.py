from __future__ import annotations

from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db import Base


class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_path = Column(Text, nullable=False)

    score = Column(Integer, nullable=False)
    risk_label = Column(String(50), nullable=False)
    risk_color = Column(String(20), nullable=False)

    ocr_text = Column(Text, nullable=True)
    nlp = Column(JSON, nullable=True)
    image = Column(JSON, nullable=True)
    cross_verify = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationship - commented out to avoid circular import
    # user = relationship("User", back_populates="analyses", lazy="joined") 