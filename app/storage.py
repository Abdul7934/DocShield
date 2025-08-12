from __future__ import annotations

import os
from pathlib import Path
from typing import Tuple

from app.config import UPLOAD_FOLDER

try:
    import boto3  # type: ignore
except Exception:
    boto3 = None

AWS_S3_BUCKET = os.getenv("S3_BUCKET")
AWS_REGION = os.getenv("AWS_REGION")
AWS_S3_PREFIX = os.getenv("S3_PREFIX", "docushield/")


def save_file(file_bytes: bytes, filename: str) -> Tuple[str, str]:
    # Returns (storage_kind, path_or_url)
    if AWS_S3_BUCKET and boto3 is not None:
        s3 = boto3.client("s3", region_name=AWS_REGION)
        key = f"{AWS_S3_PREFIX}{filename}"
        s3.put_object(Bucket=AWS_S3_BUCKET, Key=key, Body=file_bytes)
        url = f"https://{AWS_S3_BUCKET}.s3.amazonaws.com/{key}"
        return "s3", url
    # Fallback: local
    dest = Path(UPLOAD_FOLDER) / filename
    dest.write_bytes(file_bytes)
    return "local", dest.as_posix() 