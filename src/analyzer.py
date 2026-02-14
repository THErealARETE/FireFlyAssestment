"""
Cloud to Infrastructure-as-Code (IaC) resources analyzer.

Compares cloud resources against IaC-defined resources and produces
a testing report with state (Missing / Match / Modified) and change log.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

STATE_MISSING = "Missing"
STATE_MATCH = "Match"
STATE_MODIFIED = "Modified"
KEY_CLOUD_RESOURCE = "CloudResourceItem"
KEY_IAC_RESOURCE = "IacResourceItem"
KEY_STATE = "State"
KEY_CHANGELOG = "ChangeLog"
KEY_KEYNAME = "KeyName"
KEY_CLOUD_VALUE = "CloudValue"
KEY_IAC_VALUE = "IacValue"


def flatten_dict(d: dict[str, Any], parent_key: str = "") -> dict[str, Any]:
    """Flatten nested dict so 'tags.totalAmount' becomes a single key (granular ChangeLog)."""
    items: list[tuple[str, Any]] = []
    for k, v in d.items():
        new_key = f"{parent_key}.{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key).items())
        else:
            items.append((new_key, v))
    return dict(items)


def get_resource_key(resource: dict[str, Any]) -> str:
    """Produce a unique key for matching cloud resource to IaC resource (id or type+name)."""
    if "id" in resource:
        return resource["id"]
    return f"{resource.get('type', '')}:{resource.get('name', '')}"


def compare_values(cloud_val: Any, iac_val: Any) -> bool:
    """Return True if values are considered equal (including dict/list comparison)."""
    if type(cloud_val) != type(iac_val):
        return False
    if isinstance(cloud_val, dict):
        return flatten_dict(cloud_val) == flatten_dict(iac_val)
    if isinstance(cloud_val, list):
        return cloud_val == iac_val
    return cloud_val == iac_val


def build_changelog(cloud_flat: dict[str, Any], iac_flat: dict[str, Any]) -> list[dict[str, Any]]:
    """Build list of { KeyName, CloudValue, IacValue } for differing properties."""
    all_keys = set(cloud_flat) | set(iac_flat)
    changelog = []
    for key in sorted(all_keys):
        c_val = cloud_flat.get(key)
        i_val = iac_flat.get(key)
        if not compare_values(c_val, i_val):
            changelog.append({
                KEY_KEYNAME: key,
                KEY_CLOUD_VALUE: _serializable_value(c_val),
                KEY_IAC_VALUE: _serializable_value(i_val),
            })
    return changelog


def _serializable_value(v: Any) -> Any:
    """Ensure value is JSON-serializable (e.g. for report output)."""
    if v is None or isinstance(v, (str, int, float, bool)):
        return v
    if isinstance(v, (dict, list)):
        return v
    return str(v)


def analyze_resource(
    cloud_resource: dict[str, Any],
    iac_lookup: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Analyze a single cloud resource against IaC resources.

    Returns object with CloudResourceItem, IacResourceItem, State, ChangeLog.
    """
    key = get_resource_key(cloud_resource)
    iac_resource = iac_lookup.get(key)

    if iac_resource is None:
        return {
            KEY_CLOUD_RESOURCE: cloud_resource,
            KEY_IAC_RESOURCE: {},
            KEY_STATE: STATE_MISSING,
            KEY_CHANGELOG: [],
        }

    cloud_flat = flatten_dict(cloud_resource)
    iac_flat = flatten_dict(iac_resource)
    changelog = build_changelog(cloud_flat, iac_flat)
    state = STATE_MATCH if not changelog else STATE_MODIFIED

    return {
        KEY_CLOUD_RESOURCE: cloud_resource,
        KEY_IAC_RESOURCE: iac_resource,
        KEY_STATE: state,
        KEY_CHANGELOG: changelog,
    }


def build_iac_lookup(iac_resources: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Build id -> resource map for IaC resources."""
    return {get_resource_key(r): r for r in iac_resources}


def analyze(
    cloud_resources: list[dict[str, Any]],
    iac_resources: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Run the full analyzer: for each cloud resource, produce analysis entry.

    Returns list of analysis objects (testing report).
    """
    iac_lookup = build_iac_lookup(iac_resources)
    return [analyze_resource(cr, iac_lookup) for cr in cloud_resources]


def load_json(path: Path) -> Any:
    """Load JSON from file."""
    with path.open() as f:
        return json.load(f)


def run_analyzer(
    cloud_path: str | Path,
    iac_path: str | Path,
) -> list[dict[str, Any]]:
    """
    Load cloud and IaC JSON files and return the analyzer report.

    Args:
        cloud_path: Path to cloud resources JSON file.
        iac_path: Path to IaC resources JSON file.

    Returns:
        List of analysis objects (the testing report).
    """
    cloud_path = Path(cloud_path)
    iac_path = Path(iac_path)
    cloud_resources = load_json(cloud_path)
    iac_resources = load_json(iac_path)
    if not isinstance(cloud_resources, list):
        cloud_resources = [cloud_resources]
    if not isinstance(iac_resources, list):
        iac_resources = [iac_resources]
    return analyze(cloud_resources, iac_resources)


def main() -> None:
    """CLI entry: read data paths, run analyzer, print report as JSON."""
    import argparse
    parser = argparse.ArgumentParser(description="Cloud to IaC resources analyzer")
    parser.add_argument(
        "--cloud",
        default="data/cloud_resources.json",
        help="Path to cloud resources JSON",
    )
    parser.add_argument(
        "--iac",
        default="data/iac_resources.json",
        help="Path to IaC resources JSON",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Write report to JSON file (default: stdout)",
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


if __name__ == "__main__":
    main()
