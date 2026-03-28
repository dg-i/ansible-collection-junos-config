"""Tests for the render Ansible filter."""

import pytest
from ansible.errors import AnsibleFilterError

from ansible_collections.dgi.junos_config.plugins.filter.junos_config import render


def test_render_produces_structured_output(sample_config):
    """render() returns structured (curly-brace) Junos config."""
    result = render(sample_config)
    assert isinstance(result, str)
    assert "host-name router1;" in result


def test_render_interfaces(interfaces_config):
    """render() handles a typical interfaces config."""
    result = render(interfaces_config)
    assert "xe-0/0/0" in result
    assert "description" in result
    assert "mtu 9192" in result


def test_render_empty_config():
    """render() handles an empty config dict."""
    result = render({})
    assert isinstance(result, str)


def test_render_strips_ansible_meta_keys():
    """render() strips _ansible and _meta_ keys before conversion."""
    data = {
        "system": {
            "host-name": "router1",
            "_ansible_host": "should-be-stripped",
            "_meta_ticket": "also-stripped",
        },
    }
    result = render(data)
    assert "host-name router1;" in result
    assert "_ansible" not in result
    assert "_meta_" not in result


def test_render_path_filters_to_subtree(interfaces_config):
    """render(path=...) returns only the subtree at the given path."""
    result = render(interfaces_config, path="interfaces")
    assert "interfaces {" in result
    assert "xe-0/0/0" in result
    assert "mtu 9192" in result


def test_render_path_relative_strips_prefix(interfaces_config):
    """render(path=..., relative=True) strips the path prefix from output."""
    result = render(interfaces_config, path="interfaces", relative=True)
    # The "interfaces {" wrapper should be gone
    assert not result.startswith("interfaces")
    # Content should still be present, starting at the matched level
    assert "xe-0/0/0" in result
    assert "mtu 9192" in result


def test_render_relative_without_path_raises(sample_config):
    """render(relative=True) without path raises ValueError."""
    with pytest.raises(ValueError, match="relative.*requires.*path"):
        render(sample_config, relative=True)


def test_render_handles_non_native_dict_types(sample_config):
    """render() handles dict subclasses (e.g. Ansible lazy objects)."""

    class LazyDict(dict):
        """Simulates Ansible's AnsibleMapping."""

    class LazyStr(str):
        """Simulates Ansible's AnsibleUnicode."""

    def make_lazy(obj):
        if isinstance(obj, dict):
            return LazyDict({LazyStr(k): make_lazy(v) for k, v in obj.items()})
        if isinstance(obj, list):
            return [make_lazy(item) for item in obj]
        if isinstance(obj, str):
            return LazyStr(obj)
        return obj

    lazy_data = make_lazy(sample_config)
    result = render(lazy_data)
    assert isinstance(result, str)
    assert "host-name router1;" in result


def test_render_strict_raises_on_invalid_field():
    """render(strict=True) raises AnsibleFilterError on invalid field values."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    with pytest.raises(AnsibleFilterError, match="bogus-auth"):
        render(data, strict=True)


def test_render_strict_passes_valid_config(sample_config):
    """render(strict=True) returns normal output when config is valid."""
    result = render(sample_config, strict=True)
    assert isinstance(result, str)
    assert "host-name router1;" in result


def test_render_strict_error_includes_field_path():
    """render(strict=True) error message includes the dotted field path."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    with pytest.raises(AnsibleFilterError, match="system.authentication-order"):
        render(data, strict=True)


def test_render_default_ignores_invalid_fields():
    """render() without strict silently renders invalid field values."""
    data = {
        "system": {
            "authentication-order": "bogus-auth",
        },
    }
    result = render(data)
    assert "authentication-order bogus-auth;" in result

