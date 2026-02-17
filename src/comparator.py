"""
Compare cloud resources to IaC definitions with index-based list diffing.

Produces a flat key-value view with paths like tags.foo and rules[0].port
for changelog entries.
"""

from __future__ import annotations

from typing import Any

from . import models


def _flatten_value(value: Any, prefix: str) -> list[tuple[str, Any]]:
    """Recursively flatten dict/list into (path, value) pairs. Single place for dict vs list handling."""
    if isinstance(value, dict):
        out: list[tuple[str, Any]] = []
        for k, v in value.items():
            key = f"{prefix}.{k}" if prefix else k
            out.extend(_flatten_value(v, key))
        return out
    if isinstance(value, list):
        out = []
        for i, item in enumerate(value):
            key = f"{prefix}[{i}]"
            out.extend(_flatten_value(item, key))
        return out
    return [(prefix, value)] if prefix else []


def flatten_dict(d: dict[str, Any], parent_key: str = "") -> dict[str, Any]:
    """Flatten nested dict/list into dotted and index-based keys (e.g. tags.foo, rules[0].port)."""
    items: list[tuple[str, Any]] = []
    for k, v in d.items():
        key = f"{parent_key}.{k}" if parent_key else k
        items.extend(_flatten_value(v, key))
    return dict(items)


def get_resource_key(resource: dict[str, Any]) -> str:
    """Unique key for matching cloud resource to IaC (id or type:name)."""
    if "id" in resource:
        return resource["id"]
    return f"{resource.get('type', '')}:{resource.get('name', '')}"


def _serializable_value(v: Any) -> Any:
    """JSON-serializable value for report output."""
    if v is None or isinstance(v, (str, int, float, bool)):
        return v
    if isinstance(v, (dict, list)):
        return v
    return str(v)


def compare_values(cloud_val: Any, iac_val: Any) -> bool:
    """True if values are equal (dict/list compared via flattened form)."""
    if type(cloud_val) != type(iac_val):
        return False
    if isinstance(cloud_val, (dict, list)):
        return dict(_flatten_value(cloud_val, "")) == dict(_flatten_value(iac_val, ""))
    return cloud_val == iac_val


def build_changelog(
    cloud_flat: dict[str, Any], iac_flat: dict[str, Any]
) -> list[dict[str, Any]]:
    """Build changelog entries { KeyName, CloudValue, IacValue } for differing keys."""
    all_keys = set(cloud_flat) | set(iac_flat)
    changelog = []
    for key in sorted(all_keys):
        c_val = cloud_flat.get(key)
        i_val = iac_flat.get(key)
        if not compare_values(c_val, i_val):
            changelog.append({
                models.KEY_KEYNAME: key,
                models.KEY_CLOUD_VALUE: _serializable_value(c_val),
                models.KEY_IAC_VALUE: _serializable_value(i_val),
            })
    return changelog


def analyze_resource(
    cloud_resource: dict[str, Any],
    iac_lookup: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Single resource analysis: CloudResourceItem, IacResourceItem, State, ChangeLog."""
    key = get_resource_key(cloud_resource)
    iac_resource = iac_lookup.get(key)

    if iac_resource is None:
        return {
            models.KEY_CLOUD_RESOURCE: cloud_resource,
            models.KEY_IAC_RESOURCE: {},
            models.KEY_STATE: models.STATE_MISSING,
            models.KEY_CHANGELOG: [],
        }

    cloud_flat = flatten_dict(cloud_resource)
    iac_flat = flatten_dict(iac_resource)
    changelog = build_changelog(cloud_flat, iac_flat)
    state = models.STATE_MATCH if not changelog else models.STATE_MODIFIED

    return {
        models.KEY_CLOUD_RESOURCE: cloud_resource,
        models.KEY_IAC_RESOURCE: iac_resource,
        models.KEY_STATE: state,
        models.KEY_CHANGELOG: changelog,
    }


def build_iac_lookup(iac_resources: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Map resource key -> IaC resource."""
    return {get_resource_key(r): r for r in iac_resources}


def analyze(
    cloud_resources: list[dict[str, Any]],
    iac_resources: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Full report: one analysis entry per cloud resource."""
    iac_lookup = build_iac_lookup(iac_resources)
    return [analyze_resource(cr, iac_lookup) for cr in cloud_resources]
