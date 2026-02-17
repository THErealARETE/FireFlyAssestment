"""CLI: load data, run analyzer, optional output and S3 upload."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .comparator import analyze
from .s3_upload import upload_report_to_s3


def load_json(path: Path) -> Any:
    """Load JSON from file."""
    with path.open() as f:
        return json.load(f)


def _ensure_list(value: Any) -> list[dict[str, Any]]:
    """Normalize JSON root to a list of resources."""
    if isinstance(value, list):
        return value
    return [value] if isinstance(value, dict) else []


def run_analyzer(
    cloud_path: str | Path,
    iac_path: str | Path,
) -> list[dict[str, Any]]:
    """Load cloud and IaC JSON files and return the analyzer report."""
    cloud_resources = _ensure_list(load_json(Path(cloud_path)))
    iac_resources = _ensure_list(load_json(Path(iac_path)))
    return analyze(cloud_resources, iac_resources)


def main() -> None:
    """Entrypoint: --cloud, --iac, -o, --upload-s3."""
    import argparse
    parser = argparse.ArgumentParser(description="Cloud to IaC resources analyzer")
    parser.add_argument("--cloud", default="data/cloud_resources.json", help="Cloud resources JSON")
    parser.add_argument("--iac", default="data/iac_resources.json", help="IaC resources JSON")
    parser.add_argument("--output", "-o", help="Write report to file (default: stdout)")
    parser.add_argument(
        "--upload-s3",
        action="store_true",
        help="Upload report to S3 (LocalStack) after generating",
    )
    args = parser.parse_args()

    report = run_analyzer(args.cloud, args.iac)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w") as f:
            json.dump(report, f, indent=2)
        print(f"Report written to {out_path}")
    else:
        print(json.dumps(report, indent=2))

    if args.upload_s3:
        sys.exit(upload_report_to_s3(report))
    sys.exit(0)


if __name__ == "__main__":
    main()
