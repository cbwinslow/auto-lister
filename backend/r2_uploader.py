from typing import List
from pathlib import Path
import boto3, mimetypes, uuid
from .settings import get_settings

def make_r2_client():
    s = get_settings()
    if not (s.R2_ACCOUNT_ID and s.R2_ACCESS_KEY_ID and s.R2_SECRET_ACCESS_KEY):
        return None
    endpoint_url = f"https://{s.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=s.R2_ACCESS_KEY_ID,
        aws_secret_access_key=s.R2_SECRET_ACCESS_KEY,
    )
    return s3

def upload_images_to_r2(local_paths: List[Path]) -> List[str]:
    s = get_settings()
    s3 = make_r2_client()
    if not s3 or not s.R2_BUCKET:
        return [p.as_uri() for p in local_paths]
    urls: List[str] = []
    for p in local_paths:
        key = f"uploads/{uuid.uuid4().hex[:8]}-{p.name}"
        ctype, _ = mimetypes.guess_type(p.name)
        with p.open("rb") as f:
            s3.put_object(Bucket=s.R2_BUCKET, Key=key, Body=f, ContentType=ctype or "application/octet-stream")
        if s.R2_PUBLIC_BASE:
            urls.append(f"{s.R2_PUBLIC_BASE.rstrip('/')}/{key}")
        else:
            endpoint = f"https://{s.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
            urls.append(f"{endpoint}/{s.R2_BUCKET}/{key}")
    return urls
