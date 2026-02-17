#!/usr/bin/env python3
"""Run analyzer and upload report to S3. Thin wrapper around src.cli and src.s3_upload."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.cli import run_analyzer
from src.s3_upload import upload_report_to_s3

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--cloud", default=str(ROOT / "data" / "cloud_resources.json"))
    p.add_argument("--iac", default=str(ROOT / "data" / "iac_resources.json"))
    args = p.parse_args()
    report = run_analyzer(args.cloud, args.iac)
    sys.exit(upload_report_to_s3(report))
