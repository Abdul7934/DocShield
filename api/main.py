from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.pipeline.analyzer import DocumentAnalyzer
from app.config import UPLOAD_FOLDER

app = FastAPI(title="DocuShield API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analyzer = DocumentAnalyzer()


class TextRequest(BaseModel):
    text: str


@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok"}


@app.post("/analyze-text")
async def analyze_text(payload: TextRequest) -> Dict[str, Any]:
    res = analyzer.analyze_text_only(payload.text)
    return res.to_dict()


@app.post("/analyze-file")
async def analyze_file(file: UploadFile = File(...)) -> Dict[str, Any]:
    suffix = Path(file.filename).suffix or ".bin"
    dest = Path(UPLOAD_FOLDER) / f"{uuid.uuid4().hex}{suffix}"
    content = await file.read()
    dest.write_bytes(content)
    res = analyzer.analyze_file(dest.as_posix())
    return res.to_dict() 