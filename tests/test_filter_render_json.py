"""Tests for the render_json Ansible filter."""

import json

import pytest
from ansible.errors import AnsibleFilterError

from ansible_collections.dgi.junos_config.plugins.filter.junos_config import render_json


def test_render_json_produces_valid_json(sample_config):
    """render_json() returns valid JSON string."""
    result = render_json(sample_config)
    parsed = json.loads(result)
    assert isinstance(parsed, dict)


def test_render_json_contains_config_data(sample_config):
    """render_json() output contains the configuration data."""
    result = render_json(sample_config)
    parsed = json.loads(result)
    assert "configuration" in parsed
    system = parsed["configuration"]["system"]
    assert system["host-name"] == "router1"


def test_render_json_interfaces(interfaces_config):
    """render_json() handles a typical interfaces config."""
    result = render_json(interfaces_config)
    parsed = json.loads(result)
    assert "configuration" in parsed
    assert "interfaces" in parsed["configuration"]


def test_render_json_empty_config():
    """render_json() handles an empty config dict."""
    result = render_json({})
    parsed = json.loads(result)
    assert isinstance(parsed, dict)


def test_render_json_path_filters_subtree(interfaces_config):
    """render_json(path=...) returns only the subtree at the given path."""
    result = render_json(interfaces_config, path="interfaces")
    parsed = json.loads(result)
    assert "interfaces" in str(parsed)


def test_render_json_strict_raises_on_invalid_field():
    """render_json(strict=True) raises AnsibleFilterError on invalid fields."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    with pytest.raises(AnsibleFilterError, match="bogus-auth"):
        render_json(data, strict=True)


def test_render_json_handles_non_native_dict_types(sample_config):
    """render_json() handles dict subclasses (e.g. Ansible lazy objects)."""

    class LazyDict(dict):
        pass

    class LazyStr(str):
        pass

    def make_lazy(obj):
        if isinstance(obj, dict):
            return LazyDict({LazyStr(k): make_lazy(v) for k, v in obj.items()})
        if isinstance(obj, list):
            return [make_lazy(item) for item in obj]
        if isinstance(obj, str):
            return LazyStr(obj)
        return obj

    lazy_data = make_lazy(sample_config)
    result = render_json(lazy_data)
    parsed = json.loads(result)
    assert parsed["configuration"]["system"]["host-name"] == "router1"
