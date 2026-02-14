#!/usr/bin/env python3
"""
Run the analyzer and upload the report JSON to LocalStack S3

Requires: LocalStack running (e.g. docker compose up -d).
Config: optional .env for endpoint, bucket, and credentials (defaults work for local LocalStack).
Usage: python scripts/upload_report_to_s3.py [--cloud path] [--iac path]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

if load_dotenv is not None:
    load_dotenv(ROOT / ".env")

from src.analyzer import run_analyzer

_DEFAULT_BUCKET = "analyzer-reports"
_DEFAULT_KEY = "analyzer-report.json"
_DEFAULT_ENDPOINT = "http://localhost:4566"
_DEFAULT_REGION = "us-east-1"


def _env(key: str, default: str) -> str:
    return os.environ.get(key, default).strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cloud", default=str(ROOT / "data" / "cloud_resources.json"))
    parser.add_argument("--iac", default=str(ROOT / "data" / "iac_resources.json"))
    args = parser.parse_args()

    report = run_analyzer(args.cloud, args.iac)
    report_json = json.dumps(report, indent=2)

    try:
        import boto3
    except ImportError:
        print("Install boto3: pip install boto3", file=sys.stderr)
        return 1

    endpoint = _env("AWS_ENDPOINT_URL", _DEFAULT_ENDPOINT)
    region = _env("AWS_DEFAULT_REGION", _DEFAULT_REGION)
    bucket = _env("S3_BUCKET", _DEFAULT_BUCKET)
    key = _env("S3_REPORT_KEY", _DEFAULT_KEY)

    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        region_name=region,
        aws_access_key_id=_env("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=_env("AWS_SECRET_ACCESS_KEY", "test"),
    )

    try:
        client.create_bucket(Bucket=bucket)
    except client.exceptions.BucketAlreadyOwnedByYou:
        pass
    except Exception as e:
        print(f"Create bucket failed: {e}", file=sys.stderr)
        return 1

    client.put_object(
        Bucket=bucket,
        Key=key,
        Body=report_json.encode("utf-8"),
        ContentType="application/json",
    )
    print(f"Uploaded report to s3://{bucket}/{key} (LocalStack @ {endpoint})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
