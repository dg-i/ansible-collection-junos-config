"""Tests for the render_set Ansible filter."""

import pytest
from ansible.errors import AnsibleFilterError

from ansible_collections.dgi.junos_config.plugins.filter.junos_config import render_set


def test_render_set_produces_set_commands(sample_config):
    """render_set() returns set-command output."""
    result = render_set(sample_config)
    assert isinstance(result, str)
    assert "set system host-name router1" in result


def test_render_set_interfaces(interfaces_config):
    """render_set() handles a typical interfaces config."""
    result = render_set(interfaces_config)
    assert "set interfaces" in result
    assert "xe-0/0/0" in result
    assert "mtu 9192" in result


def test_render_set_empty_config():
    """render_set() handles an empty config dict."""
    result = render_set({})
    assert isinstance(result, str)


def test_render_set_path_filters_subtree(interfaces_config):
    """render_set(path=...) returns only set commands for the subtree."""
    result = render_set(interfaces_config, path="interfaces")
    assert "set interfaces" in result
    assert "xe-0/0/0" in result


def test_render_set_strict_raises_on_invalid_field():
    """render_set(strict=True) raises AnsibleFilterError on invalid fields."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    with pytest.raises(AnsibleFilterError, match="bogus-auth"):
        render_set(data, strict=True)


def test_render_set_handles_non_native_dict_types(sample_config):
    """render_set() handles dict subclasses (e.g. Ansible lazy objects)."""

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
    result = render_set(lazy_data)
    assert "set system host-name router1" in result
