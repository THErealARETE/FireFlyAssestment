"""Tests for the cloud-to-IaC analyzer."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.analyzer import (
    KEY_CHANGELOG,
    KEY_CLOUD_VALUE,
    KEY_IAC_RESOURCE,
    KEY_IAC_VALUE,
    KEY_KEYNAME,
    KEY_STATE,
    STATE_MATCH,
    STATE_MISSING,
    STATE_MODIFIED,
    analyze,
    build_changelog,
    flatten_dict,
    get_resource_key,
    run_analyzer,
)


def test_flatten_dict():
    d = {"tags": {"totalAmount": "17kb", "env": "prod"}}
    flat = flatten_dict(d)
    assert flat == {"tags.totalAmount": "17kb", "tags.env": "prod"}


def test_flatten_dict_with_list_index_paths():
    d = {"rules": [{"port": 80}, {"port": 443}]}
    flat = flatten_dict(d)
    assert flat == {"rules[0].port": 80, "rules[1].port": 443}


def test_get_resource_key_by_id():
    r = {"id": "bucket-1", "type": "aws_s3_bucket"}
    assert get_resource_key(r) == "bucket-1"


def test_get_resource_key_by_type_name():
    r = {"type": "aws_s3_bucket", "name": "foo"}
    assert get_resource_key(r) == "aws_s3_bucket:foo"


def test_build_changelog():
    cloud_flat = {"tags.totalAmount": "17kb"}
    iac_flat = {"tags.totalAmount": "22kb"}
    log = build_changelog(cloud_flat, iac_flat)
    assert len(log) == 1
    assert log[0][KEY_KEYNAME] == "tags.totalAmount"
    assert log[0][KEY_CLOUD_VALUE] == "17kb"
    assert log[0][KEY_IAC_VALUE] == "22kb"


def test_analyze_missing():
    cloud = [{"id": "only-in-cloud", "type": "aws_s3_bucket"}]
    iac = []
    report = analyze(cloud, iac)
    assert len(report) == 1
    assert report[0][KEY_STATE] == STATE_MISSING
    assert report[0][KEY_IAC_RESOURCE] == {}
    assert report[0][KEY_CHANGELOG] == []


def test_analyze_match():
    res = {"id": "r1", "type": "aws_instance", "name": "web"}
    report = analyze([res], [res])
    assert len(report) == 1
    assert report[0][KEY_STATE] == STATE_MATCH
    assert report[0][KEY_CHANGELOG] == []


def test_analyze_modified():
    cloud = [{"id": "r1", "tags": {"size": "10"}}]
    iac = [{"id": "r1", "tags": {"size": "20"}}]
    report = analyze(cloud, iac)
    assert len(report) == 1
    assert report[0][KEY_STATE] == STATE_MODIFIED
    assert len(report[0][KEY_CHANGELOG]) == 1
    assert report[0][KEY_CHANGELOG][0][KEY_KEYNAME] == "tags.size"
    assert report[0][KEY_CHANGELOG][0][KEY_CLOUD_VALUE] == "10"
    assert report[0][KEY_CHANGELOG][0][KEY_IAC_VALUE] == "20"


def test_run_analyzer_integration():
    base = Path(__file__).resolve().parent.parent
    cloud_path = base / "data" / "cloud_resources.json"
    iac_path = base / "data" / "iac_resources.json"
    if not cloud_path.exists() or not iac_path.exists():
        pytest.skip("data files not found")
    report = run_analyzer(cloud_path, iac_path)
    assert len(report) == 3
    states = {r[KEY_STATE] for r in report}
    assert STATE_MISSING in states
    assert STATE_MATCH in states
    assert STATE_MODIFIED in states
    modified = next(r for r in report if r[KEY_STATE] == STATE_MODIFIED)
    assert any(
        e[KEY_KEYNAME] == "tags.totalAmount"
        and e[KEY_CLOUD_VALUE] == "17kb"
        and e[KEY_IAC_VALUE] == "22kb"
        for e in modified[KEY_CHANGELOG]
    )


def test_analyze_modified_list_index_paths():
    cloud = [{"id": "r1", "rules": [{"port": 80}]}]
    iac = [{"id": "r1", "rules": [{"port": 443}]}]
    report = analyze(cloud, iac)
    assert len(report) == 1
    assert report[0][KEY_STATE] == STATE_MODIFIED
    assert len(report[0][KEY_CHANGELOG]) == 1
    assert report[0][KEY_CHANGELOG][0][KEY_KEYNAME] == "rules[0].port"
    assert report[0][KEY_CHANGELOG][0][KEY_CLOUD_VALUE] == 80
    assert report[0][KEY_CHANGELOG][0][KEY_IAC_VALUE] == 443
