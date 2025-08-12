import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

UPLOAD_FOLDER_NAME = os.getenv("UPLOAD_FOLDER", "uploads")
REPORTS_FOLDER_NAME = os.getenv("REPORTS_FOLDER", "reports")

UPLOAD_FOLDER = (BASE_DIR / UPLOAD_FOLDER_NAME).as_posix()
REPORTS_FOLDER = (BASE_DIR / REPORTS_FOLDER_NAME).as_posix()

MAX_CONTENT_LENGTH_MB = int(os.getenv("MAX_CONTENT_LENGTH_MB", "20"))
OCR_LANGUAGE = os.getenv("OCR_LANGUAGE", "eng")

TRUSTED_NAMES = [
    name.strip()
    for name in os.getenv("TRUSTED_NAMES", "John Doe,Jane Smith").split(",")
    if name.strip()
]

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{(BASE_DIR / 'docushield.db').as_posix()}",
)

# Ensure important directories exist
Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
Path(REPORTS_FOLDER).mkdir(parents=True, exist_ok=True) 