from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()


def init_db() -> None:
    # Import models so metadata is populated, then create tables
    from app.models.analysis_record import AnalysisRecord  # noqa: F401
    from app.models.user import User  # noqa: F401

    Base.metadata.create_all(bind=engine) 