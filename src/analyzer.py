"""
Cloud to IaC resources analyzer.

Backward-compatible entrypoint: use comparator + cli.
Run: python -m src.analyzer [--cloud path] [--iac path] [-o report.json] [--upload-s3]
"""

from __future__ import annotations

from .cli import main, run_analyzer
from .comparator import analyze, build_changelog, flatten_dict, get_resource_key
from .models import (
    KEY_CHANGELOG,
    KEY_CLOUD_RESOURCE,
    KEY_CLOUD_VALUE,
    KEY_IAC_RESOURCE,
    KEY_IAC_VALUE,
    KEY_KEYNAME,
    KEY_STATE,
    STATE_MATCH,
    STATE_MISSING,
    STATE_MODIFIED,
)

__all__ = [
    "analyze",
    "run_analyzer",
    "main",
    "flatten_dict",
    "get_resource_key",
    "build_changelog",
    "STATE_MISSING",
    "STATE_MATCH",
    "STATE_MODIFIED",
    "KEY_CLOUD_RESOURCE",
    "KEY_IAC_RESOURCE",
    "KEY_STATE",
    "KEY_CHANGELOG",
    "KEY_KEYNAME",
    "KEY_CLOUD_VALUE",
    "KEY_IAC_VALUE",
]


if __name__ == "__main__":
    main()
