"""S3 upload for analyzer report (LocalStack). Single place for env and boto3 logic."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent.parent

_DEFAULTS = {
    "AWS_ENDPOINT_URL": "http://localhost:4566",
    "AWS_DEFAULT_REGION": "us-east-1",
    "S3_BUCKET": "analyzer-reports",
    "S3_REPORT_KEY": "analyzer-report.json",
    "AWS_ACCESS_KEY_ID": "test",
    "AWS_SECRET_ACCESS_KEY": "test",
}


def _load_env() -> None:
    try:
        from dotenv import load_dotenv
        load_dotenv(_REPO_ROOT / ".env")
    except ImportError:
        pass


def _env(key: str) -> str:
    return os.environ.get(key, _DEFAULTS.get(key, "")).strip()


def upload_report_to_s3(report: list[dict[str, Any]]) -> int:
    """Upload report JSON to S3 (LocalStack). Returns 0 on success, 1 on error."""
    _load_env()
    try:
        import boto3
    except ImportError:
        print("Install boto3: pip install boto3", file=sys.stderr)
        return 1

    client = boto3.client(
        "s3",
        endpoint_url=_env("AWS_ENDPOINT_URL"),
        region_name=_env("AWS_DEFAULT_REGION"),
        aws_access_key_id=_env("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=_env("AWS_SECRET_ACCESS_KEY"),
    )
    bucket = _env("S3_BUCKET")
    key = _env("S3_REPORT_KEY")
    endpoint = _env("AWS_ENDPOINT_URL")

    try:
        client.create_bucket(Bucket=bucket)
    except client.exceptions.BucketAlreadyOwnedByYou:
        pass
    except Exception as e:
        print(f"Create bucket failed: {e}", file=sys.stderr)
        return 1

    body = json.dumps(report, indent=2).encode("utf-8")
    client.put_object(Bucket=bucket, Key=key, Body=body, ContentType="application/json")
    print(f"Uploaded report to s3://{bucket}/{key} (LocalStack @ {endpoint})")
    return 0
